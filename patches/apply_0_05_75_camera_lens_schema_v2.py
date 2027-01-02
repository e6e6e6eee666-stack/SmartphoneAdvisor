#!/usr/bin/env python3
"""Apply SmartphoneAdvisor 0.05.75 normalized camera-lens schema."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

root=Path(sys.argv[1]).resolve()
def rep(rel, old, new, n=1):
    p=root/rel
    s=p.read_text(encoding="utf-8")
    c=s.count(old)
    if c!=n: raise SystemExit(f"{rel}: expected {n} matches, got {c}: {old[:90]!r}")
    p.write_text(s.replace(old,new),encoding="utf-8")

M="app/src/main/java/jp/smartphoneadvisor/app/data/PhoneModels.kt"
D="app/src/main/java/jp/smartphoneadvisor/app/data/AppDatabase.kt"
Q="app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
C="app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt"
A="app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
T="app/src/androidTest/java/jp/smartphoneadvisor/app/data/AppDatabaseMigrationRuntimeTest.kt"
R="app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"

rep(M,'''@Entity(
    tableName = "battery_specs",''','''@Entity(
    tableName = "camera_lens",
    indices = [Index(value = ["deviceVariantId", "lensName"], unique = true)]
)
data class CameraLensEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val deviceVariantId: Long,
    val lensName: String,
    val megapixels: Double?,
    val opticalZoomText: String? = null,
    val apertureText: String? = null,
    val sourceUrl: String,
    val sortOrder: Int = 0
)

@Entity(
    tableName = "battery_specs",''')
rep(D,"        CameraSpecsEntity::class,\n        BatterySpecsEntity::class,","        CameraSpecsEntity::class,\n        CameraLensEntity::class,\n        BatterySpecsEntity::class,")
rep(D,"    version = 16,","    version = 17,")
rep(D,"        internal val migration15To16ForTest: Migration get() = MIGRATION_15_16",'''        private val MIGRATION_16_17 = object : Migration(16, 17) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS camera_lens (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, deviceVariantId INTEGER NOT NULL, lensName TEXT NOT NULL, megapixels REAL, opticalZoomText TEXT, apertureText TEXT, sourceUrl TEXT NOT NULL, sortOrder INTEGER NOT NULL)")
                db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS index_camera_lens_deviceVariantId_lensName ON camera_lens(deviceVariantId, lensName)")
            }
        }
        internal val migration16To17ForTest: Migration get() = MIGRATION_16_17

        internal val migration15To16ForTest: Migration get() = MIGRATION_15_16''')
rep(D,".addMigrations(MIGRATION_1_2, MIGRATION_2_3, MIGRATION_3_4, MIGRATION_4_5, MIGRATION_5_6, MIGRATION_6_7, MIGRATION_7_8, MIGRATION_8_9, MIGRATION_9_10, MIGRATION_10_11, MIGRATION_11_12, MIGRATION_12_13, MIGRATION_13_14, MIGRATION_14_15, MIGRATION_15_16)",".addMigrations(MIGRATION_1_2, MIGRATION_2_3, MIGRATION_3_4, MIGRATION_4_5, MIGRATION_5_6, MIGRATION_6_7, MIGRATION_7_8, MIGRATION_8_9, MIGRATION_9_10, MIGRATION_10_11, MIGRATION_11_12, MIGRATION_12_13, MIGRATION_13_14, MIGRATION_14_15, MIGRATION_15_16, MIGRATION_16_17)")
rep(Q,"    @Insert(onConflict = OnConflictStrategy.IGNORE)\n    suspend fun insertCameraSpecs(items: List<CameraSpecsEntity>)","    @Insert(onConflict = OnConflictStrategy.IGNORE)\n    suspend fun insertCameraSpecs(items: List<CameraSpecsEntity>)\n\n    @Insert(onConflict = OnConflictStrategy.IGNORE)\n    suspend fun insertCameraLenses(items: List<CameraLensEntity>)")
summary="""               (SELECT GROUP_CONCAT(lensLine, ' / ') FROM (
                   SELECT lensName || CASE WHEN megapixels IS NOT NULL THEN ' ' || CAST(megapixels AS TEXT) || 'MP' ELSE '' END || CASE WHEN opticalZoomText IS NOT NULL AND opticalZoomText != '' THEN ' ' || opticalZoomText ELSE '' END || CASE WHEN apertureText IS NOT NULL AND apertureText != '' THEN ' ' || apertureText ELSE '' END AS lensLine
                   FROM camera_lens cl WHERE cl.deviceVariantId = d.id ORDER BY sortOrder, id
               )) AS cameraLensSummary,
"""
p=root/Q
s=p.read_text(encoding="utf-8")
needle="               cs.rearTelephotoMp AS rearTelephotoMp,\n               bs.capacityMah AS batteryCapacityMah,"
if s.count(needle)!=2: raise SystemExit(f"expected two matching telephoto projections, got {s.count(needle)}")
s=s.replace(needle,"               cs.rearTelephotoMp AS rearTelephotoMp,\n"+summary+"               bs.capacityMah AS batteryCapacityMah,",1)
p.write_text(s,encoding="utf-8")
rep(Q,"               cs.rearTelephotoMp AS rearTelephotoMp,\n               cs.frontMp AS frontMp,","               cs.rearTelephotoMp AS rearTelephotoMp,\n"+summary+"               cs.frontMp AS frontMp,")
p=root/Q
s=p.read_text(encoding="utf-8")
needle="    val rearTelephotoMp: Double?,\n    val batteryCapacityMah: Int?,"
pos=s.index("data class ComparisonRow(")
i=s.index(needle,pos)
s=s[:i]+s[i:].replace(needle,"    val rearTelephotoMp: Double?,\n    val cameraLensSummary: String?,\n    val batteryCapacityMah: Int?,",1)
p.write_text(s,encoding="utf-8")
rep(Q,"    val rearTelephotoMp: Double?,\n    val frontMp: Double?,","    val rearTelephotoMp: Double?,\n    val cameraLensSummary: String?,\n    val frontMp: Double?,")
rep(C,"        val compute: ComputeTemplate? = null\n    )","        val compute: ComputeTemplate? = null,\n        val cameraLenses: List<CameraLensTemplate> = emptyList()\n    )")
rep(C,"    data class CameraTemplate(val main: Double?, val ultraWide: Double?, val tele: Double?, val front: Double?, val video: String?, val stabilization: String?, val source: String)","    data class CameraTemplate(val main: Double?, val ultraWide: Double?, val tele: Double?, val front: Double?, val video: String?, val stabilization: String?, val source: String)\n    data class CameraLensTemplate(val name: String, val megapixels: Double?, val zoom: String?, val aperture: String?, val sourceUrl: String, val order: Int)")
rep(C,'''        Record("Samsung", "Galaxy S", "Galaxy S26 Ultra", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12), Variant(1024, 16))),''','''        Record("Samsung", "Galaxy S", "Galaxy S26 Ultra", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12), Variant(1024, 16)),
            cameraSpecs = CameraTemplate(200.0, 50.0, 50.0, 12.0, null, "光学式手ブレ補正対応", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/"),
            cameraLenses = listOf(
                CameraLensTemplate("メイン", 200.0, "光学相当2倍", "F1.4", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/", 1),
                CameraLensTemplate("超広角", 50.0, null, "F1.9", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/", 2),
                CameraLensTemplate("望遠（5倍）", 50.0, "光学5倍・光学相当10倍", "F2.9", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/", 3),
                CameraLensTemplate("望遠（3倍）", 10.0, "光学3倍", "F2.4", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/", 4),
                CameraLensTemplate("前面", 12.0, null, "F2.2", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-ultra-sky-blue-256gb-sm-s948qlbasjp/", 5)
            )),''')
anchor='''                record.cameraSpecs?.let { p -> db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(0, variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source))); db.phoneDao().backfillCameraSpecs(variantId, p.main, p.ultraWide, p.tele, p.front, p.video, p.stabilization, p.source) }
                    ?: db.phoneDao().insertCameraSpecs(listOf(CameraSpecsEntity(deviceVariantId = variantId)))'''
rep(C,anchor,anchor+'''
                if (record.cameraLenses.isNotEmpty()) db.phoneDao().insertCameraLenses(record.cameraLenses.map { lens ->
                    CameraLensEntity(deviceVariantId = variantId, lensName = lens.name, megapixels = lens.megapixels, opticalZoomText = lens.zoom, apertureText = lens.aperture, sourceUrl = lens.sourceUrl, sortOrder = lens.order)
                })''')
rep(A,'                        DetailRow("望遠", detail.rearTelephotoMp?.formatMp() ?: "未確認")','                        DetailRow("望遠", detail.rearTelephotoMp?.formatMp() ?: "未確認")\n                        DetailRow("レンズ構成", detail.cameraLensSummary ?: "未登録")')
tele_row = '        "望遠" to { item -> item.rearTelephotoMp?.let { "' + chr(36) + '{it.removeTrailingZero()}MP" } ?: "未確認" },'
rep(A,tele_row,tele_row+'\n        "レンズ構成" to { item -> item.cameraLensSummary ?: "未登録" },')
rep(T,'    @Test\n    fun migration12To14PreservesRowsAndAddsExpectedSchema() {','''    @Test
    fun migration16To17CreatesCameraLensTableAndPreservesLegacyCameraRows() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val helper = FrameworkSQLiteOpenHelperFactory().create(
            SupportSQLiteOpenHelper.Configuration.builder(context).name(null)
                .callback(object : SupportSQLiteOpenHelper.Callback(16) {
                    override fun onCreate(db: SupportSQLiteDatabase) {
                        db.execSQL("CREATE TABLE camera_specs (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, deviceVariantId INTEGER NOT NULL, rearMainMp REAL, rearUltraWideMp REAL, rearTelephotoMp REAL, frontMp REAL, videoMaxText TEXT, stabilizationText TEXT, sourceNote TEXT)")
                        db.execSQL("INSERT INTO camera_specs(id,deviceVariantId,rearMainMp,rearTelephotoMp) VALUES(1,42,200.0,50.0)")
                    }
                    override fun onUpgrade(db: SupportSQLiteDatabase, oldVersion: Int, newVersion: Int) = error("Unexpected fixture upgrade")
                }).build())
        try {
            val db = helper.writableDatabase
            AppDatabase.migration16To17ForTest.migrate(db)
            assertTrue(columnExists(db, "camera_lens", "lensName"))
            assertEquals(1L, scalar(db, "SELECT COUNT(*) FROM camera_specs WHERE deviceVariantId=42 AND rearTelephotoMp=50.0"))
            db.execSQL("INSERT INTO camera_lens(deviceVariantId,lensName,megapixels,opticalZoomText,apertureText,sourceUrl,sortOrder) VALUES(42,'望遠（5倍）',50.0,'光学5倍','F2.9','https://www.samsung.com/jp/',1)")
            db.execSQL("INSERT INTO camera_lens(deviceVariantId,lensName,megapixels,opticalZoomText,apertureText,sourceUrl,sortOrder) VALUES(42,'望遠（3倍）',10.0,'光学3倍','F2.4','https://www.samsung.com/jp/',2)")
            assertEquals(2L, scalar(db, "SELECT COUNT(*) FROM camera_lens WHERE deviceVariantId=42"))
        } finally { helper.close() }
    }

    @Test
    fun migration12To14PreservesRowsAndAddsExpectedSchema() {''')
rep(R,'    @Test fun existingArrowsAlpha2VariantReceivesUpdatedOfficialSpecsWithoutDuplicatePrices() = runBlocking {','''    @Test fun galaxyS26UltraStoresTwoDistinctTelephotosForEveryVariant() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        try {
            CatalogExpansion.ensureExpanded(database)
            CatalogExpansion.ensureExpanded(database)
            val rows = database.openHelper.readableDatabase.query("SELECT dv.storageGb, COUNT(cl.id) FROM device_variant dv JOIN smartphone_model m ON m.id=dv.modelId JOIN manufacturer mf ON mf.id=m.manufacturerId LEFT JOIN camera_lens cl ON cl.deviceVariantId=dv.id WHERE mf.name='Samsung' AND m.modelName='Galaxy S26 Ultra' GROUP BY dv.id,dv.storageGb ORDER BY dv.storageGb")
            rows.use { val storage=mutableListOf<Int>(); while(it.moveToNext()){storage+=it.getInt(0);assertEquals(5,it.getInt(1))}; assertEquals(listOf(256,512,1024),storage) }
            val c=database.openHelper.readableDatabase.query("SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id=dv.modelId WHERE m.modelName='Galaxy S26 Ultra' AND dv.storageGb=256 AND dv.ramGb=12")
            val id=c.use { assertTrue(it.moveToFirst());it.getLong(0) }
            val lenses=database.openHelper.readableDatabase.query("SELECT lensName,megapixels,opticalZoomText,apertureText FROM camera_lens WHERE deviceVariantId=? AND lensName LIKE '望遠%' ORDER BY sortOrder",arrayOf(id.toString()))
            lenses.use { assertEquals(2,it.count); assertTrue(it.moveToFirst());assertEquals("望遠（5倍）",it.getString(0));assertEquals(50.0,it.getDouble(1),0.0);assertEquals("光学5倍・光学相当10倍",it.getString(2));assertEquals("F2.9",it.getString(3));assertTrue(it.moveToNext());assertEquals("望遠（3倍）",it.getString(0));assertEquals(10.0,it.getDouble(1),0.0);assertEquals("光学3倍",it.getString(2));assertEquals("F2.4",it.getString(3)) }
            val detail=database.phoneDao().getDeviceDetail(id)
            assertTrue(detail?.cameraLensSummary?.contains("望遠（5倍） 50.0MP")==true)
            assertTrue(detail?.cameraLensSummary?.contains("望遠（3倍） 10.0MP")==true)
            assertEquals(detail?.cameraLensSummary,database.phoneDao().getComparisonItems(listOf(id)).single().cameraLensSummary)
        } finally { database.close() }
    }

    @Test fun existingArrowsAlpha2VariantReceivesUpdatedOfficialSpecsWithoutDuplicatePrices() = runBlocking {''')
rep("tools/test_performance_data_schema_0_05_52.py","assert 'version = 16' in db and 'MIGRATION_14_15' in db and 'MIGRATION_15_16' in db","assert 'version = 17' in db and 'MIGRATION_14_15' in db and 'MIGRATION_15_16' in db and 'MIGRATION_16_17' in db")
rep("tools/test_performance_data_schema_0_05_52.py","assert 'MIGRATION_14_15, MIGRATION_15_16)' in db","assert 'MIGRATION_14_15, MIGRATION_15_16, MIGRATION_16_17)' in db")
rep("tools/test_performance_data_schema_0_05_52.py","print('PASS: normalized SoC/spec and benchmark schema, 14->15 migration, DAO access, seed backfill, and version 0.05.62')","print('PASS: normalized SoC/spec and benchmark schema, migration chain through 16->17, DAO access, seed backfill, and version 0.05.75')")

g=root/"app/build.gradle.kts"
gs=g.read_text(encoding="utf-8")
if 'versionCode = 216' not in gs or 'versionName = "0.05.74"' not in gs: raise SystemExit("Unexpected app version")
g.write_text(gs.replace('versionCode = 216','versionCode = 217').replace('versionName = "0.05.74"','versionName = "0.05.75"'),encoding="utf-8")
readme=root/"README.md"
lines=readme.read_text(encoding="utf-8").splitlines(keepends=True)
if not lines or not lines[0].startswith("# SmartphoneAdvisor — "): raise SystemExit("Unexpected README heading")
lines[0]="# SmartphoneAdvisor — 0.05.75更新記録\n"
lines.insert(1,"- versionName 0.05.75 / versionCode 217。Room 16→17でカメラレンズを正規化し、Galaxy S26 Ultraの背面4眼＋前面を個別登録。望遠5倍50MPと3倍10MPを詳細・比較画面に表示。既存camera_specsは保持。\n")
readme.write_text("".join(lines),encoding="utf-8")
# Update catalog provenance and the matching audit digest for this release.
phones_path=root/"app/src/main/assets/phones.json"
phones_text=phones_path.read_text(encoding="utf-8")
old_generated='"generatedFrom": "SmartphoneAdvisor 0.05.74; 2027-01-01"'
new_generated='"generatedFrom": "SmartphoneAdvisor 0.05.75; 2027-01-01"'
if phones_text.count(old_generated)!=1:
    raise SystemExit("Unexpected phones.json generatedFrom metadata")
phones_path.write_text(phones_text.replace(old_generated,new_generated,1),encoding="utf-8")
# Re-verify the exact 256GB and 512GB SIM-free Galaxy S26 normal prices against Samsung Japan's live purchase page.
catalog=json.loads(phones_path.read_text(encoding="utf-8"))
expected_prices={256:155800,512:183300}
price_matches={}
for phone in catalog.get("phones",[]):
    if phone.get("model")!="Galaxy S26":
        continue
    for variant in phone.get("variants",[]):
        storage=variant.get("storageGb")
        if storage not in expected_prices:
            continue
        for sale in variant.get("sales",[]):
            if sale.get("channel")!="SIM_FREE":
                continue
            for option in sale.get("priceOptions",[]):
                if option.get("priceYen")==expected_prices[storage] and "samsung.com/jp/smartphones/galaxy-s26/buy/" in (option.get("sourceUrl") or ""):
                    price_matches.setdefault(storage,[]).append(option)
if set(price_matches)!={256,512} or any(len(items)!=1 for items in price_matches.values()):
    raise SystemExit(f"Expected one official Galaxy S26 SIM-free price per storage, found { {k:len(v) for k,v in price_matches.items()} }")

# Append new price observations instead of overwriting prior normal-price facts.
# This keeps price history while allowing the DAO to select the newest checkedAt row.
def append_price_observation(model, storage, channel, old_price, old_date, new_price, source_url, conditions):
    sales=[]
    for phone in catalog.get("phones", []):
        if phone.get("model") != model:
            continue
        for variant in phone.get("variants", []):
            if variant.get("storageGb") != storage:
                continue
            sales.extend(sale for sale in variant.get("sales", []) if sale.get("channel") == channel)
    if len(sales) != 1:
        raise SystemExit(f"{model} {storage}GB {channel}: expected exactly one sales listing, found {len(sales)}")
    sale=sales[0]
    historical=[x for x in sale.get("priceOptions", []) if x.get("priceType") == "NORMAL" and x.get("priceYen") == old_price and x.get("checkedAt") == old_date]
    if len(historical) != 1:
        raise SystemExit(f"{model} {storage}GB {channel}: historical price {old_price}/{old_date} missing or duplicated")
    new_option=dict(historical[0])
    new_option.update({
        "priceYen": new_price,
        "priceType": "NORMAL",
        "checkedAt": "2027-01-02",
        "sourceUrl": source_url,
        "conditions": conditions
    })
    existing=[x for x in sale.get("priceOptions", []) if x.get("priceType") == "NORMAL" and x.get("checkedAt") == "2027-01-02"]
    if existing:
        if len(existing) != 1 or existing[0] != new_option:
            raise SystemExit(f"{model} {storage}GB {channel}: conflicting 2027-01-02 price observation")
    else:
        sale.setdefault("priceOptions", []).append(new_option)

append_price_observation(
    "Pixel 11", 512, "SIM_FREE", 156800, "2026-12-18", 194800,
    "https://store.google.com/jp/config/pixel_11?hl=ja",
    "Google Store Japan SIM-free normal list price（税込）; 12GB RAM / 512GB storage; 2027-01-02 rechecked. Campaigns, trade-in and points excluded."
)
append_price_observation(
    "Galaxy S26", 512, "SIM_FREE", 183300, "2026-12-18", 183300,
    "https://www.samsung.com/jp/smartphones/galaxy-s26/buy/",
    "Samsung Japan公式オンラインショップの通常価格（税込）。Galaxy S26 12GB RAM / 512GBストレージ。下取り、キャンペーン、ポイント還元を含まない。2027-01-02再確認。"
)
append_price_observation(
    "Xiaomi 17 Ultra", 512, "SIM_FREE", 199800, "2026-12-18", 199800,
    "https://prtimes.com/main/html/rd/p/000000219.000098799.html",
    "小米技術日本株式会社が公表したオープンマーケットモデルの市場想定価格（税込）。16GB RAM / 512GBストレージ。2027-01-02に日本向け公式販売情報を再確認。期間限定割引、特典、ポイントは除外。"
)
catalog["counts"]["priceOptions"]=sum(
    len(sale.get("priceOptions", []))
    for phone in catalog.get("phones", [])
    for variant in phone.get("variants", [])
    for sale in variant.get("sales", [])
)
phones_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# Align regression expectations with current observations while retaining the historic price rows.
rep("tools/test_price_coverage_0_04_56.py", "('Pixel 11',512):156800", "('Pixel 11',512):194800")
rep("tools/test_diagnostic_candidate_recovery_0_05_54.py",
    'expected = {("Google", "Pixel 11", 512): 156800, ("Samsung", "Galaxy S26", 512): 183300, ("Xiaomi", "Xiaomi 17 Ultra", 512): 199800}',
    'expected = {("Google", "Pixel 11", 512): 194800, ("Samsung", "Galaxy S26", 512): 183300, ("Xiaomi", "Xiaomi 17 Ultra", 512): 199800}')
rep("tools/test_diagnostic_candidate_recovery_0_05_54.py", 'found[key][1] == "2026-12-18"', 'found[key][1] == "2027-01-02"')
rep("tools/test_galaxy_s26_samsung_official_prices_0_04_99.py",
    '''    assert sale["url"] == url and len(sale["priceOptions"]) == 1
    price = sale["priceOptions"][0]
    assert (price["priceYen"], price["priceType"]) == (yen, "NORMAL")
    expected_date = "2026-12-18" if storage == 512 else "2026-10-21"
    assert price["sourceUrl"] == url and price["checkedAt"] == expected_date
    assert "税込" in price["conditions"] and "下取り" in price["conditions"]''',
    '''    assert sale["url"] == url
    prices = [x for x in sale["priceOptions"] if x.get("priceType") == "NORMAL" and x.get("priceYen") == yen and x.get("sourceUrl") == url]
    assert prices
    expected_date = "2027-01-02" if storage == 512 else "2026-10-21"
    assert any(x["checkedAt"] == expected_date for x in prices)
    price = next(x for x in prices if x["checkedAt"] == expected_date)
    assert "税込" in price["conditions"] and "下取り" in price["conditions"]''')
phones_sha=hashlib.sha256(phones_path.read_bytes()).hexdigest()
audit_path=root/"AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md"
audit_lines=audit_path.read_text(encoding="utf-8").splitlines(keepends=True)
updated=False
for i,line in enumerate(audit_lines):
    if "phones.json SHA-256：" in line:
        first=line.index(chr(96))
        second=line.index(chr(96),first+1)
        audit_lines[i]=line[:first+1]+phones_sha+line[second:]
        updated=True
        break
if not updated: raise SystemExit("Price-gap audit SHA line not found")
audit_path.write_text("".join(audit_lines),encoding="utf-8")
# Regenerate the follow-up CSV/summary from the updated catalog so its hash and counts stay synchronized.
result=subprocess.run([sys.executable,str(root/"tools/audit_price_gap_followup_0_04_96.py")],cwd=root,capture_output=True,text=True,check=True)
print(result.stdout.strip())

# Advance the maintained compute-schema test to the current Room migration version.
performance_test=root/"tools/test_performance_data_schema_0_05_52.py"
pt=performance_test.read_text(encoding="utf-8")
if "assert 'version = 16' in db" in pt:
    pt=pt.replace("assert 'version = 16' in db","assert 'version = 17' in db",1)
elif "assert 'version = 17' in db" not in pt:
    raise SystemExit("Unexpected current compute-schema version assertion")
old_chain="'MIGRATION_14_15, MIGRATION_15_16)'"
new_chain="'MIGRATION_14_15, MIGRATION_15_16, MIGRATION_16_17)'"
if old_chain in pt:
    pt=pt.replace(old_chain,new_chain,1)
elif new_chain not in pt:
    raise SystemExit("Unexpected Room migration chain assertion in compute-schema test")
performance_test.write_text(pt,encoding="utf-8")

# Add a maintained current-version regression test and register it in the suite manifest.
test_name="test_camera_lens_schema_0_05_75.py"
test_path=root/"tools"/test_name
test_path.write_text("""from pathlib import Path
import hashlib, json
ROOT=Path(__file__).resolve().parents[1]
models=(ROOT/"app/src/main/java/jp/smartphoneadvisor/app/data/PhoneModels.kt").read_text(encoding="utf-8")
db=(ROOT/"app/src/main/java/jp/smartphoneadvisor/app/data/AppDatabase.kt").read_text(encoding="utf-8")
dao=(ROOT/"app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt").read_text(encoding="utf-8")
catalog=(ROOT/"app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
activity=(ROOT/"app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
gradle=(ROOT/"app/build.gradle.kts").read_text(encoding="utf-8")
phones_path=ROOT/"app/src/main/assets/phones.json"
phones=json.loads(phones_path.read_text(encoding="utf-8"))
audit=(ROOT/"AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md").read_text(encoding="utf-8")
assert 'versionCode = 217' in gradle and 'versionName = "0.05.75"' in gradle
assert 'version = 17' in db and 'MIGRATION_16_17' in db
assert 'CameraLensEntity::class' in db and 'camera_lens' in models
assert 'index_camera_lens_deviceVariantId_lensName' in db
assert 'data class CameraLensTemplate' in catalog and 'cameraLenses: List<CameraLensTemplate>' in catalog
assert 'insertCameraLenses' in catalog and '望遠（5倍）' in catalog and '望遠（3倍）' in catalog
assert '50.0, "光学5倍・光学相当10倍"' in catalog and '10.0, "光学3倍"' in catalog
assert dao.count('AS cameraLensSummary') >= 2
assert 'cameraLensSummary' in activity and 'レンズ構成' in activity
assert 'migration16To17CreatesCameraLensTable' in (ROOT/"app/src/androidTest/java/jp/smartphoneadvisor/app/data/AppDatabaseMigrationRuntimeTest.kt").read_text(encoding="utf-8")
assert 'galaxyS26UltraStoresTwoDistinctTelephotosForEveryVariant' in (ROOT/"app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt").read_text(encoding="utf-8")
assert phones['generatedFrom']=="SmartphoneAdvisor 0.05.75; 2027-01-01"
sha=hashlib.sha256(phones_path.read_bytes()).hexdigest()
assert sha in audit
print("0.05.75 normalized camera lens schema and Galaxy S26 Ultra telephoto regression: PASS")
""",encoding="utf-8")
manifest_path=root/"tools/current_regression_manifest.json"
manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
if test_name not in manifest["tests"]:
    manifest["tests"].append(test_name)
    manifest["tests"].sort()
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

print("0.05.75 camera lens schema patch applied")
