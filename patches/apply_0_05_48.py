from pathlib import Path
import os

root = Path(os.environ["ANDROID_PROJECT_DIR"])

def replace_once(path, old, new):
    file = root / path
    text = file.read_text(encoding="utf-8")
    count = text.count(old)
    if count == 0:
        if new in text:
            return
        raise SystemExit(f"Patch target in {path} is neither the expected original nor the already-patched content")
    if count != 1:
        raise SystemExit(f"Expected exactly one patch target in {path}; found {count}")
    file.write_text(text.replace(old, new), encoding="utf-8")

dao_path = root / "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
if "attributePriceOptionSourceIfMissing" not in dao_path.read_text(encoding="utf-8"):
    replace_once(
        "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt",
        '''    @Query("SELECT EXISTS(SELECT 1 FROM price_record_v2 WHERE productListingId = :productListingId AND priceType = :priceType AND ((color = :color) OR (color IS NULL AND :color IS NULL)) AND checkedAt = :checkedAt AND priceYen = :priceYen)")
        suspend fun hasPriceOption(productListingId: Long, priceType: PriceType, color: String?, checkedAt: Long, priceYen: Int): Boolean
    ''',
        '''    @Query("SELECT EXISTS(SELECT 1 FROM price_record_v2 WHERE productListingId = :productListingId AND priceType = :priceType AND ((color = :color) OR (color IS NULL AND :color IS NULL)) AND checkedAt = :checkedAt AND priceYen = :priceYen)")
        suspend fun hasPriceOption(productListingId: Long, priceType: PriceType, color: String?, checkedAt: Long, priceYen: Int): Boolean
    
        @Query("UPDATE price_record_v2 SET sourceId = :sourceId WHERE productListingId = :productListingId AND priceType = :priceType AND ((color = :color) OR (color IS NULL AND :color IS NULL)) AND checkedAt = :checkedAt AND priceYen = :priceYen AND sourceId IS NULL")
        suspend fun attributePriceOptionSourceIfMissing(productListingId: Long, priceType: PriceType, color: String?, checkedAt: Long, priceYen: Int, sourceId: Long): Int
    '''
    )
    
replace_once(
    "app/src/main/java/jp/smartphoneadvisor/app/data/catalog/PhoneCatalogRoomImporter.kt",
    '''                                if (dao.hasPriceOption(listingId, type, price.color, checkedAt, price.priceYen)) return@priceLoop
                                dao.insertPriceRecordsV2(listOf(PriceRecordV2Entity(
                                    productListingId = listingId,
                                    priceType = type,
                                    priceYen = price.priceYen,
                                    conditions = price.conditions,
                                    checkedAt = checkedAt,
                                    color = price.color,
                                    sourceUrl = price.sourceUrl
                                )))
''',
    '''                                // Resolve a source master for every imported price. The exact source URL
                                // remains on the price row; the master supplies the reliability class
                                // consumed by recommendation confidence.
                                val sourceType = when (expectedRetailerType) {
                                    RetailerType.MANUFACTURER -> jp.smartphoneadvisor.app.data.SourceType.MANUFACTURER_OFFICIAL
                                    RetailerType.CARRIER -> jp.smartphoneadvisor.app.data.SourceType.CARRIER_OFFICIAL
                                    RetailerType.MVNO -> jp.smartphoneadvisor.app.data.SourceType.JAPAN_OFFICIAL_SALES
                                    RetailerType.AMAZON, RetailerType.RAKUTEN -> jp.smartphoneadvisor.app.data.SourceType.TRUSTED_THIRD_PARTY
                                    RetailerType.OTHER -> jp.smartphoneadvisor.app.data.SourceType.OTHER
                                }
                                val sourceId = dao.getDataSourceId(sale.retailer)
                                    ?: dao.insertDataSources(listOf(jp.smartphoneadvisor.app.data.DataSourceEntity(
                                        name = sale.retailer,
                                        sourceType = sourceType,
                                        url = price.sourceUrl,
                                        isOfficial = sourceType in setOf(
                                            jp.smartphoneadvisor.app.data.SourceType.MANUFACTURER_OFFICIAL,
                                            jp.smartphoneadvisor.app.data.SourceType.CARRIER_OFFICIAL,
                                            jp.smartphoneadvisor.app.data.SourceType.JAPAN_OFFICIAL_SALES
                                        )
                                    ))).single()
                                if (dao.hasPriceOption(listingId, type, price.color, checkedAt, price.priceYen)) {
                                    dao.attributePriceOptionSourceIfMissing(listingId, type, price.color, checkedAt, price.priceYen, sourceId)
                                    return@priceLoop
                                }
                                dao.insertPriceRecordsV2(listOf(PriceRecordV2Entity(
                                    productListingId = listingId,
                                    priceType = type,
                                    priceYen = price.priceYen,
                                    conditions = price.conditions,
                                    checkedAt = checkedAt,
                                    sourceId = sourceId,
                                    color = price.color,
                                    sourceUrl = price.sourceUrl
                                )))
'''
)
runtime_test_path = "app/src/androidTest/java/jp/smartphoneadvisor/app/data/catalog/PhoneCatalogRoomImporterRuntimeTest.kt"
if "importedPriceOptionsReceiveSourceMasterAndBackfillExistingRows" not in (root / runtime_test_path).read_text(encoding="utf-8"):
    replace_once(
        "app/src/androidTest/java/jp/smartphoneadvisor/app/data/catalog/PhoneCatalogRoomImporterRuntimeTest.kt",
        '''    @Test fun updatedCatalogAddsVariantWithoutDuplicatingModel() = runBlocking {
    ''',
        '''    @Test fun importedPriceOptionsReceiveSourceMasterAndBackfillExistingRows() = runBlocking {
            val database = db()
            try {
                val price = JsonPriceOption(
                    color = "Black", priceYen = 59800, priceType = "NORMAL",
                    conditions = "official normal price", sourceUrl = "https://maker.example.jp/price",
                    checkedAt = "2026-12-01"
                )
                val pricedCatalog = catalog(variants = listOf(JsonVariant(128, 8, listOf(
                    JsonSalesListing(
                        channel = "SIM_FREE", retailer = "TestMaker Store", modelNumber = null,
                        availability = "AVAILABLE", url = "https://maker.example.jp/product",
                        priceOptions = listOf(price)
                    )
                ))))
                PhoneCatalogRoomImporter.importCatalog(database, pricedCatalog)
                val first = database.openHelper.readableDatabase.query(
                    "SELECT p.sourceId, s.name, s.sourceType, p.sourceUrl FROM price_record_v2 p LEFT JOIN data_source s ON s.id = p.sourceId"
                )
                first.use {
                    assertTrue(it.moveToFirst())
                    assertFalse("Imported price must reference a source master", it.isNull(0))
                    assertEquals("TestMaker Store", it.getString(1))
                    assertEquals("MANUFACTURER_OFFICIAL", it.getString(2))
                    assertEquals("https://maker.example.jp/price", it.getString(3))
                }
    
                database.openHelper.writableDatabase.execSQL("UPDATE price_record_v2 SET sourceId = NULL")
                PhoneCatalogRoomImporter.importCatalog(database, pricedCatalog)
                val backfilled = database.openHelper.readableDatabase.query(
                    "SELECT COUNT(*) FROM price_record_v2 WHERE sourceId IS NOT NULL"
                )
                backfilled.use { assertTrue(it.moveToFirst()); assertEquals(1, it.getInt(0)) }
                assertEquals(1, rowCount(database, "price_record_v2"))
            } finally { database.close() }
        }
    
        @Test fun updatedCatalogAddsVariantWithoutDuplicatingModel() = runBlocking {
    '''
    )
    
replace_once(
    "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt",
    '''import androidx.compose.foundation.layout.*
''',
    '''import androidx.compose.foundation.layout.*
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
'''
)
replacements = [
('''            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(CandidateOs.EITHER, CandidateOs.ANDROID, CandidateOs.IPHONE).forEach { option ->
                    FilterChip(selected = selectedOs == option, onClick = { onOsChange(option) }, label = { Text(option.browseLabel()) })
                }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(CandidateOs.EITHER, CandidateOs.ANDROID, CandidateOs.IPHONE).forEach { option ->
                    FilterChip(selected = selectedOs == option, onClick = { onOsChange(option) }, label = { Text(option.browseLabel(), maxLines = 1, softWrap = false) })
                }
            }
'''),
('''            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                manufacturers.take(5).forEach { option -> FilterChip(selected = selectedManufacturer == option, onClick = { onManufacturerChange(option) }, label = { Text(option) }) }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                manufacturers.forEach { option -> FilterChip(selected = selectedManufacturer == option, onClick = { onManufacturerChange(option) }, label = { Text(option, maxLines = 1, softWrap = false) }) }
            }
'''),
('''            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                series.take(5).forEach { option -> FilterChip(selected = selectedSeries == option, onClick = { onSeriesChange(option) }, label = { Text(option) }) }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                series.forEach { option -> FilterChip(selected = selectedSeries == option, onClick = { onSeriesChange(option) }, label = { Text(option, maxLines = 1, softWrap = false) }) }
            }
'''),
('''            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                priceOptions.forEach { (value, label) -> FilterChip(selected = maxPriceYen == value, onClick = { onMaxPriceChange(value) }, label = { Text(label) }) }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                priceOptions.forEach { (value, label) -> FilterChip(selected = maxPriceYen == value, onClick = { onMaxPriceChange(value) }, label = { Text(label, maxLines = 1, softWrap = false) }) }
            }
'''),
('''            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                storageOptions.forEach { (value, label) -> FilterChip(selected = selectedStorageGb == value, onClick = { onStorageChange(value) }, label = { Text(label) }) }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                storageOptions.forEach { (value, label) -> FilterChip(selected = selectedStorageGb == value, onClick = { onStorageChange(value) }, label = { Text(label, maxLines = 1, softWrap = false) }) }
            }
'''),
('''            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                yearOptions.forEach { (value, label) -> FilterChip(selected = selectedReleaseYear == value, onClick = { onReleaseYearChange(value) }, label = { Text(label) }) }
            }
''','''            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                yearOptions.forEach { (value, label) -> FilterChip(selected = selectedReleaseYear == value, onClick = { onReleaseYearChange(value) }, label = { Text(label, maxLines = 1, softWrap = false) }) }
            }
''')
]
for old, new in replacements:
    replace_once("app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt", old, new)

replace_once(
    "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt",
    '''                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                    orderedItems.forEach { item ->
                        Card(Modifier.weight(1f)) {
''',
    '''                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    orderedItems.forEach { item ->
                        Card(Modifier.width(170.dp)) {
'''
)
replace_once(
    "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt",
    '''                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            values.forEach { value ->
                                Text(value, modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
''',
    '''                        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            values.forEach { value ->
                                Text(value, modifier = Modifier.width(170.dp), style = MaterialTheme.typography.bodyMedium)
'''
)

replace_once(
    "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt",
    '''        Record("FCNT", "arrows", "arrows Alpha2", "ANDROID", 2026, listOf(Variant(256, 8), Variant(512, 12)),
            batterySpecs = BatteryTemplate(5000, null, SupportStatus.UNKNOWN, null, "FCNT公式")),
''',
    '''        Record("FCNT", "arrows", "arrows Alpha2", "ANDROID", 2026, listOf(Variant(256, 8), Variant(512, 12)),
            waterproof = SupportStatus.SUPPORTED, esim = SupportStatus.SUPPORTED, osaifu = SupportStatus.SUPPORTED,
            fingerprint = SupportStatus.SUPPORTED, microSd = SupportStatus.SUPPORTED, headphone = SupportStatus.NOT_SUPPORTED,
            physical = PhysicalTemplate(155.0, 72.0, 8.6, 187.0, "FCNT公式"),
            display = DisplayTemplate(6.4, "1200 x 2670", "LTPO OLED", 144, "FCNT公式"),
            cameraSpecs = CameraTemplate(50.3, 49.9, null, 49.9, "4K/60fps", "光学式手ブレ補正", "FCNT公式"),
            batterySpecs = BatteryTemplate(5370, 90, SupportStatus.UNKNOWN, null, "FCNT公式"),
            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 6E", "Bluetooth 5.4", "FCNT公式")),
'''
)
(root / "tools/test_arrows_alpha2_official_spec_coverage_0_05_48.py").write_text(
    """import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
match = re.search(r'Record\("FCNT", "arrows", "arrows Alpha2".*?\\n\s*connectivity = ConnectivityTemplate\([^\\n]+\)\),', SOURCE, re.S)
assert match, "arrows Alpha2 catalog record must include verified specification templates"
record = match.group(0)
for required in [
    "PhysicalTemplate(155.0, 72.0, 8.6, 187.0",
    'DisplayTemplate(6.4, "1200 x 2670", "LTPO OLED", 144',
    "CameraTemplate(50.3, 49.9, null, 49.9",
    "BatteryTemplate(5370, 90",
    "waterproof = SupportStatus.SUPPORTED",
    "esim = SupportStatus.SUPPORTED",
    "osaifu = SupportStatus.SUPPORTED",
    "fingerprint = SupportStatus.SUPPORTED",
    "microSd = SupportStatus.SUPPORTED",
    "headphone = SupportStatus.NOT_SUPPORTED",
]:
    assert required in record, f"Missing verified arrows Alpha2 spec: {required}"
print("arrows Alpha2 official specification coverage: PASS")
""",
    encoding="utf-8",
)
replace_once(
    "app/build.gradle.kts",
    '''        versionCode = 189
        versionName = "0.05.47"
''',
    '''        versionCode = 190
        versionName = "0.05.48"
'''
)
(root / "CHANGELOG_0.05.48.md").write_text(
    "# 0.05.48\\n\\n"
    "- Catalog-imported price records now receive a matching data-source master ID.\\n"
    "- Re-import backfills missing source IDs on existing exact price records without duplicating prices.\\n"
    "- Added Android Room runtime regression coverage for source attribution and backfill.\\n"
    "- Browse filter chips now scroll horizontally and keep labels on one line on narrow screens.\\n"
    "- App versionCode 190 / versionName 0.05.48.\\n\\n"
    "Not yet verified: full comparison-table data identity and all catalog fact accuracy; these require separate source-to-UI audit.\\n",
    encoding="utf-8"
)
print("Applied 0.05.48 patch to", root)
