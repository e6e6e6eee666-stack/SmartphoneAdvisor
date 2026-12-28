#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
def rep(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected 1 anchor, got {n}")
    return text.replace(old, new, 1)

gradle = root / "app/build.gradle.kts"
g = gradle.read_text()
g = rep(g, "versionCode = 207", "versionCode = 208", "versionCode")
g = rep(g, 'versionName = "0.05.65"', 'versionName = "0.05.66"', "versionName")
gradle.write_text(g)

# Update historical regression guards that intentionally pin the previous release.
for name in [
    "test_performance_data_schema_0_05_52.py",
    "test_xiaomi_doogee_catalog_0_05_53.py",
    "test_comparison_performance_measurements_0_05_62.py",
    "test_oppo_find_x10_measurements_and_amazon_0_05_63.py",
]:
    test_file = root / "tools" / name
    test_text = test_file.read_text(encoding="utf-8")
    if 'versionCode = 207' not in test_text or 'versionName = "0.05.65"' not in test_text:
        raise SystemExit(f"Expected prior-version guard missing in {name}")
    test_text = test_text.replace("versionCode = 207", "versionCode = 208")
    test_text = test_text.replace('versionName = "0.05.65"', 'versionName = "0.05.66"')
    test_file.write_text(test_text, encoding="utf-8")

cp = root / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt"
c = cp.read_text()
a = c.index('Record("Google", "Pixel", "Pixel 11"')
b = c.index('Record("Google", "Pixel", "Pixel 11 Pro"', a)
block = c[a:b]
block = rep(block,
    'batterySpecs = BatteryTemplate(4985, 30, SupportStatus.SUPPORTED, "30時間以上", "Google公式"),\n            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7", "Bluetooth 6", "Google公式"),',
    'cameraSpecs = CameraTemplate(48.0, 13.0, 10.8, 10.5, "背面4K/60fps・前面4K/60fps", "広角・望遠OIS／電子式手ぶれ補正", "Google公式日本仕様"),\n            batterySpecs = BatteryTemplate(4985, 30, SupportStatus.SUPPORTED, "標準4,985mAh（最小4,840mAh）。30W以上PPSで約30分最大55%。Qi2.2最大25W。", "Google公式日本仕様"),\n            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 6E (802.11ax)", "Bluetooth 6", "Google公式日本仕様"),',
    "Pixel 11 correction")
c = c[:a] + block + c[b:]

a = c.index('Record("Samsung", "Galaxy S", "Galaxy S26"')
b = c.index('Record("Samsung", "Galaxy S", "Galaxy S26+"', a)
block = c[a:b]
block = rep(block, 'headphone = SupportStatus.NOT_SUPPORTED),',
    'headphone = SupportStatus.NOT_SUPPORTED,\n            physical = PhysicalTemplate(149.6, 71.7, 7.2, 167.0, "Samsung Japan公式仕様"),\n            display = DisplayTemplate(6.3, "2340 x 1080", "Dynamic AMOLED 2X", 120, "Samsung Japan公式仕様"),\n            cameraSpecs = CameraTemplate(50.0, 12.0, 10.0, 12.0, null, "光学式手ぶれ補正対応", "Samsung Japan公式仕様"),\n            batterySpecs = BatteryTemplate(4300, null, SupportStatus.SUPPORTED, "標準4,300mAh。動画再生最大約31時間（メーカー公称）。", "Samsung Japan公式仕様"),\n            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7 (802.11a/b/g/n/ac/ax/be)", "Bluetooth 5.4", "Samsung Japan公式仕様")),',
    "Galaxy S26 official templates")
c = c[:a] + block + c[b:]

a = c.index('Record("FCNT", "arrows", "arrows Alpha2"')
b = c.index('Record("nubia", "Fold", "nubia Fold"', a)
block = c[a:b]
block = rep(block, 'DisplayTemplate(6.4, "1200 x 2670", "LTPO OLED", 144, "FCNT公式")',
    'DisplayTemplate(6.4, "1200 x 2670", "OLED", 144, "FCNT公式")', "Alpha2 panel")
block = rep(block, 'BatteryTemplate(5370, 90, SupportStatus.UNKNOWN, null, "FCNT公式")',
    'BatteryTemplate(5370, null, SupportStatus.UNKNOWN, "USB PD 3.0急速充電対応。公式仕様ページに最大充電W数の記載なし。", "FCNT公式")', "Alpha2 charge wattage")
c = c[:a] + block + c[b:]

# Replace populated templates on already-installed rows; keep IGNORE for empty placeholders.
pairs = [
('insertPhysicalSpecs(listOf(PhysicalSpecsEntity(0, variantId, p.h, p.w, p.t, p.weight, p.source)))','insertPhysicalSpecs(listOf(PhysicalSpecsEntity(0, variantId, p.h, p.w, p.t, p.weight, p.source))); db.phoneDao().backfillPhysicalSpecs(variantId, p.h, p.w, p.t, p.weight, p.source)'),
('insertDisplaySpecs(listOf(DisplaySpecsEntity(0, variantId, null, null, p.diagonal, p.resolution, p.panel, p.refresh, p.source)))','insertDisplaySpecs(listOf(DisplaySpecsEntity(0, variantId, null, null, p.diagonal, p.resolution, p.panel, p.refresh, p.source))); db.phoneDao().backfillDisplaySpecs(variantId, p.diagonal, p.resolution, p.panel, p.refresh, p.source)'),
('insertCameraSpecs(listOf(CameraSpecsEntity(0, variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source)))','insertCameraSpecs(listOf(CameraSpecsEntity(0, variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source))); db.phoneDao().backfillCameraSpecs(variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source)'),
('insertBatterySpecs(listOf(BatterySpecsEntity(0, variantId, p.mah, p.chargingW, p.wireless, p.claim, null, p.source)))','insertBatterySpecs(listOf(BatterySpecsEntity(0, variantId, p.mah, p.chargingW, p.wireless, p.claim, null, p.source))); db.phoneDao().backfillBatterySpecs(variantId, p.mah, p.chargingW, p.wireless, p.claim, p.source)'),
('insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(0, variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source)))','insertConnectivitySpecs(listOf(ConnectivitySpecsEntity(0, variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source))); db.phoneDao().backfillConnectivitySpecs(variantId, p.fiveG, p.simCount, p.esim, p.wifi, p.bluetooth, p.source)'),
('insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source)))','insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source))); db.phoneDao().backfillSoftwareSpecs(variantId, p.os, p.years, p.security, p.source)')]
for old, new in pairs:
    c = rep(c, old, new, "insert then preserve existing fields with COALESCE backfill")
cp.write_text(c)

sp = root / "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"
s = sp.read_text()
s = rep(s, '        CatalogExpansion.ensureExpanded(db)\n',
    '        CatalogExpansion.ensureExpanded(db)\n        seedVerifiedComputeSpecs(db)\n', "compute seed call")
anchor = '    private suspend fun seedPurchaseData(db: AppDatabase) {'
func = r'''
    private data class VerifiedComputeFact(
        val manufacturer: String, val model: String, val year: Int,
        val storageGb: Int, val ramGb: Int, val socName: String,
        val cpuCoreConfiguration: String? = null, val cpuMaxClockMhz: Int? = null,
        val storageType: String? = null, val sourceUrl: String
    )

    private suspend fun seedVerifiedComputeSpecs(db: AppDatabase) {
        val checkedAt = 1798416000000L // 2026-12-28 UTC
        val facts = listOf(
            VerifiedComputeFact("Google", "Pixel 11", 2026, 256, 12, "Google Tensor G6", sourceUrl = "https://store.google.com/jp/product/pixel_11_specs?hl=ja"),
            VerifiedComputeFact("Google", "Pixel 11", 2026, 512, 12, "Google Tensor G6", storageType = "Zoned UFS", sourceUrl = "https://store.google.com/jp/product/pixel_11_specs?hl=ja"),
            VerifiedComputeFact("Samsung", "Galaxy S26", 2026, 256, 12, "Snapdragon 8 Elite Gen 5 for Galaxy", "Octa-core (4.74GHz + 3.6GHz)", 4740, sourceUrl = "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-black-256gb-sm-s942qzkesjp/"),
            VerifiedComputeFact("Samsung", "Galaxy S26", 2026, 512, 12, "Snapdragon 8 Elite Gen 5 for Galaxy", "Octa-core (4.74GHz + 3.6GHz)", 4740, sourceUrl = "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-black-256gb-sm-s942qzkesjp/"),
            VerifiedComputeFact("FCNT", "arrows Alpha2", 2026, 256, 8, "MediaTek Dimensity 8350 Extreme", "Octa-core (3.35GHz + 3.2GHz + 2.2GHz)", 3350, sourceUrl = "https://www.fcnt.com/spec/m10-rm/"),
            VerifiedComputeFact("FCNT", "arrows Alpha2", 2026, 512, 12, "MediaTek Dimensity 8350 Extreme", "Octa-core (3.35GHz + 3.2GHz + 2.2GHz)", 3350, sourceUrl = "https://www.fcnt.com/spec/m10-rm/"),
            VerifiedComputeFact("Sony", "Xperia 1 VIII", 2026, 256, 12, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://www.sony.jp/xperia/products/xperia1m8/spec.html"),
            VerifiedComputeFact("Sony", "Xperia 1 VIII", 2026, 512, 12, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://www.sony.jp/xperia/products/xperia1m8/spec.html"),
            VerifiedComputeFact("Sony", "Xperia 1 VIII", 2026, 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://www.sony.jp/xperia/products/xperia1m8/spec.html"),
            VerifiedComputeFact("Sony", "Xperia 1 VIII", 2026, 1024, 16, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://www.sony.jp/xperia/products/xperia1m8/spec.html"),
            VerifiedComputeFact("nubia", "nubia Z80 Ultra", 2026, 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://jp.nubia.com/products/nubia-z80-ultra")
        )
        facts.forEach { fact ->
            val manufacturerId = db.phoneDao().getManufacturerId(fact.manufacturer)
                ?: error("Missing manufacturer for verified compute fact: \${fact.manufacturer}")
            val modelId = db.phoneDao().getModelIdByIdentity(manufacturerId, fact.model, "ANDROID", fact.year)
                ?: error("Missing model for verified compute fact: \${fact.model}")
            val variantId = db.phoneDao().getDeviceVariantIdByModelIdStorageAndRam(modelId, fact.storageGb, fact.ramGb)
                ?: error("Missing exact variant for verified compute fact: \${fact.model} \${fact.ramGb}GB/\${fact.storageGb}GB")
            db.phoneDao().replaceComputeSpecs(listOf(ComputeSpecsEntity(
                deviceVariantId = variantId, socName = fact.socName,
                cpuCoreConfiguration = fact.cpuCoreConfiguration, cpuMaxClockMhz = fact.cpuMaxClockMhz,
                storageType = fact.storageType, sourceUrl = fact.sourceUrl, checkedAt = checkedAt
            )))
        }
    }

'''
s = rep(s, anchor, func + anchor, "compute seed helper")
sp.write_text(s)

# Update previous incorrect Alpha2 test assertions.
rp = root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
r = rp.read_text()
r = rep(r, 'assertEquals("LTPO OLED", it.getString(6))', 'assertEquals("OLED", it.getString(6))', "Alpha2 panel test")
r = rep(r, 'assertEquals(90, it.getInt(9))', 'assertTrue(it.isNull(9))', "Alpha2 charge power test")
test = r'''
    @Test fun officialJapanSpecificationsAndComputeFactsAreBackfilledForExactVariants() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        try {
            SeedData.ensureSeeded(database)
            SeedData.ensureSeeded(database)
            fun verify(manufacturer: String, model: String, storage: Int, ram: Int, soc: String) {
                val cursor = database.openHelper.readableDatabase.query(
                    "SELECT cs.socName, cs.sourceUrl FROM compute_specs cs JOIN device_variant dv ON dv.id = cs.deviceVariantId JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = ? AND m.modelName = ? AND dv.storageGb = ? AND dv.ramGb = ?",
                    arrayOf(manufacturer, model, storage.toString(), ram.toString())
                )
                cursor.use { assertTrue(it.moveToFirst()); assertEquals(soc, it.getString(0)); assertTrue(it.getString(1).startsWith("https://")) }
            }
            verify("Google", "Pixel 11", 256, 12, "Google Tensor G6")
            verify("Google", "Pixel 11", 512, 12, "Google Tensor G6")
            verify("Samsung", "Galaxy S26", 256, 12, "Snapdragon 8 Elite Gen 5 for Galaxy")
            verify("Samsung", "Galaxy S26", 512, 12, "Snapdragon 8 Elite Gen 5 for Galaxy")
            verify("FCNT", "arrows Alpha2", 256, 8, "MediaTek Dimensity 8350 Extreme")
            verify("FCNT", "arrows Alpha2", 512, 12, "MediaTek Dimensity 8350 Extreme")
            verify("Sony", "Xperia 1 VIII", 256, 12, "Qualcomm Snapdragon 8 Elite Gen 5")
            verify("Sony", "Xperia 1 VIII", 512, 12, "Qualcomm Snapdragon 8 Elite Gen 5")
            verify("Sony", "Xperia 1 VIII", 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5")
            verify("Sony", "Xperia 1 VIII", 1024, 16, "Qualcomm Snapdragon 8 Elite Gen 5")
            verify("nubia", "nubia Z80 Ultra", 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5")
            val count = database.openHelper.readableDatabase.query(
                "SELECT COUNT(*) FROM compute_specs WHERE sourceUrl IN ('https://store.google.com/jp/product/pixel_11_specs?hl=ja', 'https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-black-256gb-sm-s942qzkesjp/', 'https://www.fcnt.com/spec/m10-rm/', 'https://www.sony.jp/xperia/products/xperia1m8/spec.html', 'https://jp.nubia.com/products/nubia-z80-ultra')"
            )
            count.use { assertTrue(it.moveToFirst()); assertEquals(11, it.getInt(0)) }
            val pixel = database.openHelper.readableDatabase.query(
                "SELECT c.wifiText, cam.rearMainMp, cam.rearUltraWideMp, cam.rearTelephotoMp, cam.frontMp FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId JOIN connectivity_specs c ON c.deviceVariantId = dv.id JOIN camera_specs cam ON cam.deviceVariantId = dv.id WHERE mf.name = 'Google' AND m.modelName = 'Pixel 11' AND dv.storageGb = 256 AND dv.ramGb = 12"
            )
            pixel.use {
                assertTrue(it.moveToFirst()); assertEquals("Wi-Fi 6E (802.11ax)", it.getString(0))
                assertEquals(48.0, it.getDouble(1), 0.0); assertEquals(13.0, it.getDouble(2), 0.0)
                assertEquals(10.8, it.getDouble(3), 0.0); assertEquals(10.5, it.getDouble(4), 0.0)
            }
            val galaxy = database.openHelper.readableDatabase.query(
                "SELECT p.heightMm, p.widthMm, p.thicknessMm, p.weightG, d.diagonalInch, d.resolutionText, d.panelType, d.refreshRateHz, b.capacityMah, cam.rearMainMp, cam.rearUltraWideMp, cam.rearTelephotoMp, cam.frontMp FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId JOIN physical_specs p ON p.deviceVariantId = dv.id JOIN display_specs d ON d.deviceVariantId = dv.id JOIN battery_specs b ON b.deviceVariantId = dv.id JOIN camera_specs cam ON cam.deviceVariantId = dv.id WHERE mf.name = 'Samsung' AND m.modelName = 'Galaxy S26' AND dv.storageGb = 256 AND dv.ramGb = 12"
            )
            galaxy.use {
                assertTrue(it.moveToFirst()); assertEquals(149.6, it.getDouble(0), 0.0); assertEquals(71.7, it.getDouble(1), 0.0)
                assertEquals(7.2, it.getDouble(2), 0.0); assertEquals(167.0, it.getDouble(3), 0.0)
                assertEquals(6.3, it.getDouble(4), 0.0); assertEquals("2340 x 1080", it.getString(5))
                assertEquals("Dynamic AMOLED 2X", it.getString(6)); assertEquals(120, it.getInt(7)); assertEquals(4300, it.getInt(8))
                assertEquals(50.0, it.getDouble(9), 0.0); assertEquals(12.0, it.getDouble(10), 0.0)
                assertEquals(10.0, it.getDouble(11), 0.0); assertEquals(12.0, it.getDouble(12), 0.0)
            }
        } finally { database.close() }
    }
'''
if "officialJapanSpecificationsAndComputeFactsAreBackfilledForExactVariants" not in r:
    r = r.rsplit("\n}", 1)[0] + test + "\n}\n"
rp.write_text(r)

tp = root / "tools/test_official_specs_0_05_66.py"
tp.write_text(r'''from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
catalog = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text()
seed = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt").read_text()
runtime = (ROOT / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt").read_text()
gradle = (ROOT / "app/build.gradle.kts").read_text()
assert 'versionCode = 208' in gradle and 'versionName = "0.05.66"' in gradle
pixel = catalog[catalog.index('Record("Google", "Pixel", "Pixel 11"'):catalog.index('Record("Google", "Pixel", "Pixel 11 Pro"')]
assert 'CameraTemplate(48.0, 13.0, 10.8, 10.5' in pixel and '"Wi-Fi 6E (802.11ax)"' in pixel
assert '"Wi-Fi 7"' not in pixel
alpha = catalog[catalog.index('Record("FCNT", "arrows", "arrows Alpha2"'):catalog.index('Record("nubia", "Fold", "nubia Fold"')]
assert '"OLED", 144' in alpha and 'BatteryTemplate(5370, null,' in alpha
assert 'LTPO OLED' not in alpha and 'BatteryTemplate(5370, 90,' not in alpha
s26 = catalog[catalog.index('Record("Samsung", "Galaxy S", "Galaxy S26"'):catalog.index('Record("Samsung", "Galaxy S", "Galaxy S26+"')]
for v in ['PhysicalTemplate(149.6, 71.7, 7.2, 167.0', 'DisplayTemplate(6.3, "2340 x 1080", "Dynamic AMOLED 2X", 120', 'CameraTemplate(50.0, 12.0, 10.0, 12.0', 'BatteryTemplate(4300, null']:
    assert v in s26
for v in ['Google Tensor G6', 'Snapdragon 8 Elite Gen 5 for Galaxy', 'MediaTek Dimensity 8350 Extreme', 'Qualcomm Snapdragon 8 Elite Gen 5']:
    assert v in seed
assert 'seedVerifiedComputeSpecs(db)' in seed
assert 'officialJapanSpecificationsAndComputeFactsAreBackfilledForExactVariants' in runtime
assert 'backfillPhysicalSpecs' in catalog and 'backfillDisplaySpecs' in catalog and 'backfillBatterySpecs' in catalog
print("PASS: 0.05.66 official specs and 11 exact-variant compute facts")
''', encoding="utf-8")

(root / "WORK_LOG_0.05.66.md").write_text(
    "# SmartphoneAdvisor 0.05.66\n\n"
    "- Correct Pixel 11 Wi-Fi 7 mislabel to official Japan Wi-Fi 6E and add official camera details.\n"
    "- Correct arrows Alpha2 panel type to OLED; remove unsupported 90W charge-power value because FCNT publishes USB PD 3.0 but no maximum wattage.\n"
    "- Add official Japan Galaxy S26 physical, display, camera and battery specifications.\n"
    "- Add source-backed SoC/CPU facts for 11 exact variants across Pixel 11, Galaxy S26, arrows Alpha2, Xperia 1 VIII and nubia Z80 Ultra. Unpublished values remain null.\n"
    "- Use replace-on-conflict for populated catalog templates so existing installs receive corrections.\n"
    "- Add static regression and Android runtime tests. CI and physical-device validation pending.\n",
    encoding="utf-8")
readme = root / "README.md"
readme.write_text("# SmartphoneAdvisor — 0.05.66更新記録\n- versionName 0.05.66 / versionCode 208。Pixel 11・Galaxy S26・arrows Alpha2の日本公式仕様を訂正・拡充し、11バリエーションのSoC/CPU情報を出典付きで登録。\n\n" + readme.read_text(encoding="utf-8"), encoding="utf-8")
print("Prepared SmartphoneAdvisor 0.05.66 official-spec corrections.")
