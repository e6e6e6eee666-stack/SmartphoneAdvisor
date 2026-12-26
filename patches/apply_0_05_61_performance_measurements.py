from pathlib import Path
import json, sys

root = Path(sys.argv[1])

def read(rel):
    return (root / rel).read_text(encoding="utf-8")

def write(rel, value):
    (root / rel).write_text(value, encoding="utf-8")

def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, got {count}")
    return source.replace(old, new, 1)

# Strictly advance from the CI-validated 0.05.60 base.
gradle = read("app/build.gradle.kts")
if 'versionName = "0.05.60"' not in gradle or "versionCode = 202" not in gradle:
    raise SystemExit("Expected 0.05.60 / versionCode 202")
gradle = gradle.replace('versionName = "0.05.60"', 'versionName = "0.05.61"').replace("versionCode = 202", "versionCode = 203")
write("app/build.gradle.kts", gradle)

# DAO: fetch all measurements for the current comparison selection and deduplicate seeded evidence.
rel = "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
s = read(rel)
anchor = '    @Query("SELECT * FROM performance_measurement WHERE deviceVariantId = :deviceVariantId ORDER BY checkedAt DESC")\n    suspend fun getPerformanceMeasurements(deviceVariantId: Long): List<PerformanceMeasurementEntity>\n'
extra = anchor + '''
    @Query("SELECT * FROM performance_measurement WHERE deviceVariantId IN (:deviceVariantIds) ORDER BY checkedAt DESC, id DESC")
    suspend fun getPerformanceMeasurementsForDevices(deviceVariantIds: List<Long>): List<PerformanceMeasurementEntity>

    @Query("SELECT EXISTS(SELECT 1 FROM performance_measurement WHERE deviceVariantId = :deviceVariantId AND testType = :testType AND testName = :testName AND testVersion = :testVersion AND scoreType = :scoreType AND scoreValue = :scoreValue AND sourceUrl = :sourceUrl)")
    suspend fun hasPerformanceMeasurement(deviceVariantId: Long, testType: String, testName: String, testVersion: String?, scoreType: String?, scoreValue: Double?, sourceUrl: String): Boolean
'''
write(rel, once(s, anchor, extra, "PhoneDao measurement queries"))

# MainActivity: load measurement rows and use the same formatter path as all comparison rows.
rel = "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
s = read(rel)
s = once(s, "import jp.smartphoneadvisor.app.data.ComparisonPriceRow\n", "import jp.smartphoneadvisor.app.data.ComparisonPriceRow\nimport jp.smartphoneadvisor.app.data.PerformanceMeasurementEntity\n", "MainActivity import")
s = once(s, "    var comparisonPrices by remember { mutableStateOf<List<ComparisonPriceRow>>(emptyList()) }\n", "    var comparisonPrices by remember { mutableStateOf<List<ComparisonPriceRow>>(emptyList()) }\n    var comparisonMeasurements by remember { mutableStateOf<List<PerformanceMeasurementEntity>>(emptyList()) }\n", "comparison state")
s = once(s, '''                dao.getComparisonItems(comparisonIds) to dao.getComparisonPrices(comparisonIds)
            }
            comparisonItems = loaded.first
            comparisonPrices = loaded.second
''', '''                Triple(
                    dao.getComparisonItems(comparisonIds),
                    dao.getComparisonPrices(comparisonIds),
                    if (comparisonIds.isEmpty()) emptyList() else dao.getPerformanceMeasurementsForDevices(comparisonIds)
                )
            }
            comparisonItems = loaded.first
            comparisonPrices = loaded.second
            comparisonMeasurements = loaded.third
''', "comparison loader")
s = once(s, "                    comparisonPrices = comparisonPrices,\n                    comparisonIds = comparisonIds,\n", "                    comparisonPrices = comparisonPrices,\n                    comparisonMeasurements = comparisonMeasurements,\n                    comparisonIds = comparisonIds,\n", "ComparisonScreen call")
s = once(s, "    comparisonPrices: List<ComparisonPriceRow>,\n    comparisonIds: List<Long>,\n", "    comparisonPrices: List<ComparisonPriceRow>,\n    comparisonMeasurements: List<PerformanceMeasurementEntity>,\n    comparisonIds: List<Long>,\n", "ComparisonScreen parameter")
old = "    val visibleRows = if (differentOnly) rows.filter { row -> items.map(row.second).distinct().size > 1 } else rows\n"
new = '''    val performanceRows: List<Pair<String, (ComparisonRow) -> String>> = listOf(
        "AnTuTu実測" to { item -> performanceValue(item, comparisonMeasurements, "ANTUTU") },
        "Geekbench実測" to { item -> performanceValue(item, comparisonMeasurements, "GEEKBENCH") },
        "ゲーム平均FPS" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "averageFps", "fps") },
        "ゲーム最低FPS" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "minimumFps", "fps") },
        "ゲーム安定性" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "stabilityPercent", "%") },
        "ゲーム最高温度" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "maximumTemperatureC", "℃") },
        "タッチ遅延実測" to { item -> performanceValue(item, comparisonMeasurements, "TOUCH_LATENCY") }
    )
    val allRows = rows + performanceRows
    val visibleRows = if (differentOnly) allRows.filter { row -> items.map(row.second).distinct().size > 1 } else allRows
'''
s = once(s, old, new, "comparison measured rows")
helper_anchor = "private fun priceTypeLabelJa(priceType: String): String = when (priceType) {\n"
helpers = '''private fun performanceValue(item: ComparisonRow, measurements: List<PerformanceMeasurementEntity>, type: String): String {
    val records = measurements.filter { it.deviceVariantId == item.deviceVariantId && it.testType.equals(type, true) }
    if (records.isEmpty()) return "未測定"
    return records.take(3).joinToString("\\n") { record ->
        val value = record.scoreValue?.let { if (it % 1.0 == 0.0) "%.0f".format(it) else "%.1f".format(it) } ?: "数値なし"
        val unit = record.scoreUnit?.let { " $it" } ?: ""
        val version = record.testVersion?.let { " ($it)" } ?: ""
        val condition = record.testConditions?.let { "\\n$it" } ?: ""
        "${record.testName}$version：$value$unit$condition"
    }
}

private fun performanceMetric(item: ComparisonRow, measurements: List<PerformanceMeasurementEntity>, type: String, field: String, unit: String): String {
    val record = measurements.firstOrNull { it.deviceVariantId == item.deviceVariantId && it.testType.equals(type, true) } ?: return "未測定"
    val value = when (field) {
        "averageFps" -> record.averageFps
        "minimumFps" -> record.minimumFps
        "stabilityPercent" -> record.stabilityPercent
        "maximumTemperatureC" -> record.maximumTemperatureC
        else -> null
    } ?: return "未測定"
    val conditions = record.testConditions?.let { "\\n$it" } ?: ""
    return "${"%.1f".format(value)} $unit\\n${record.testName}$conditions"
}

'''
s = once(s, helper_anchor, helpers + helper_anchor, "comparison measurement formatters")
write(rel, s)

# Seed only the two WALT values explicitly measured on the 16GB/512GB REDMAGIC review unit.
rel = "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"
s = read(rel)
anchor = "        // 0.2.20: 購入先情報の初期データ。公式購入ページだけを登録し、価格条件は別レコードで管理する。\n"
seed = '''        // 0.05.61: Variant-specific WALT measurements from the explicitly tested 16GB/512GB review unit.
        val redmagicManufacturerId = db.phoneDao().getManufacturerId("REDMAGIC")
        val redmagicModelId = redmagicManufacturerId?.let { db.phoneDao().getModelIdByIdentity(it, "REDMAGIC 12 Pro", "ANDROID", 2026) }
        val redmagicVariantId = redmagicModelId?.let { db.phoneDao().getDeviceVariantIdByModelIdStorageAndRam(it, 512, 16) }
        if (redmagicVariantId != null) {
            val source = "https://androplus.jp/entry/redmagic-12-pro-review/"
            val measuredAt = 1798329600000L
            val records = listOf(
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "TOUCH_LATENCY", testName = "WALT touch latency", testVersion = "AndroPlus measurement", scoreType = "LATENCY", scoreValue = 24.4, scoreUnit = "ms", testConditions = "AndroPlus explicitly tested 16GB+512GB. WALT measurement at 185Hz display refresh; not an app input-to-photon measurement.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "TOUCH_LATENCY", testName = "WALT touch latency", testVersion = "AndroPlus measurement", scoreType = "LATENCY", scoreValue = 33.9, scoreUnit = "ms", testConditions = "AndroPlus explicitly tested 16GB+512GB. WALT measurement at 120Hz display refresh; not an app input-to-photon measurement.", sourceUrl = source, checkedAt = measuredAt)
            )
            records.forEach { record ->
                if (!db.phoneDao().hasPerformanceMeasurement(record.deviceVariantId, record.testType, record.testName, record.testVersion, record.scoreType, record.scoreValue, record.sourceUrl!!)) {
                    db.phoneDao().insertPerformanceMeasurements(listOf(record))
                }
            }
        }

'''
write(rel, once(s, anchor, seed + anchor, "performance seed insertion"))

# Runtime test proves the values are tied to the right variant and are not duplicated on reseed.
rel = "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
s = read(rel)
method = '''
    @Test fun redmagic12ProTouchLatencyMeasurementsAreVariantSpecificAndIdempotent() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        try {
            SeedData.ensureSeeded(database)
            val variant = database.openHelper.readableDatabase.query("SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'REDMAGIC' AND m.modelName = 'REDMAGIC 12 Pro' AND dv.storageGb = 512 AND dv.ramGb = 16")
            val variantId = variant.use { assertTrue(it.moveToFirst()); it.getLong(0) }
            val first = database.phoneDao().getPerformanceMeasurements(variantId).filter { it.testType == "TOUCH_LATENCY" }
            assertEquals(2, first.size)
            assertEquals(setOf(24.4, 33.9), first.mapNotNull { it.scoreValue }.toSet())
            assertTrue(first.all { it.testConditions?.contains("16GB+512GB") == true && it.sourceUrl?.contains("androplus.jp") == true })
            assertTrue(first.any { it.testConditions?.contains("185Hz") == true })
            assertTrue(first.any { it.testConditions?.contains("120Hz") == true })
            val compared = database.phoneDao().getPerformanceMeasurementsForDevices(listOf(variantId))
            assertEquals(2, compared.count { it.testType == "TOUCH_LATENCY" })
            SeedData.ensureSeeded(database)
            val second = database.phoneDao().getPerformanceMeasurements(variantId).filter { it.testType == "TOUCH_LATENCY" }
            assertEquals(2, second.size)
        } finally { database.close() }
    }
'''
if "redmagic12ProTouchLatencyMeasurementsAreVariantSpecificAndIdempotent" not in s:
    s = s.rstrip()[:-1] + method + "\n}\n"
write(rel, s)

# Python static guard, and update the existing shared-row assertion to include measured rows.
rel = "tools/test_comparison_row_value_single_source.py"
s = read(rel).replace(
    "val visibleRows = if (differentOnly) rows.filter { row -> items.map(row.second).distinct().size > 1 } else rows",
    "val visibleRows = if (differentOnly) allRows.filter { row -> items.map(row.second).distinct().size > 1 } else allRows"
)
write(rel, s)
rel = "tools/test_comparison_performance_measurements_0_05_61.py"
write(rel, '''from pathlib import Path
import json
root = Path(__file__).resolve().parents[1]
main = (root / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
dao = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt").read_text(encoding="utf-8")
seed = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt").read_text(encoding="utf-8")
runtime = (root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt").read_text(encoding="utf-8")
assert "getPerformanceMeasurementsForDevices" in dao
assert "comparisonMeasurements = loaded.third" in main
assert '"AnTuTu実測"' in main and '"タッチ遅延実測"' in main
assert '"未測定"' in main
assert "WALT touch latency" in seed and "24.4" in seed and "33.9" in seed
assert "16GB+512GB" in seed and "androplus.jp" in seed
assert "hasPerformanceMeasurement" in seed
assert "redmagic12ProTouchLatencyMeasurementsAreVariantSpecificAndIdempotent" in runtime
manifest = json.loads((root / "tools/current_regression_manifest.json").read_text(encoding="utf-8"))
assert "test_comparison_performance_measurements_0_05_61.py" in manifest["tests"]
print("0.05.61 comparison performance measurement integration: PASS")
''')
manifest = json.loads(read("tools/current_regression_manifest.json"))
if "test_comparison_performance_measurements_0_05_61.py" not in manifest["tests"]:
    manifest["tests"].append("test_comparison_performance_measurements_0_05_61.py")
write("tools/current_regression_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

# Existing Xiaomi/DOOGEE catalog guard must follow the active app release.
rel = "tools/test_xiaomi_doogee_catalog_0_05_53.py"
s = read(rel)
s = s.replace("assert 'versionCode = 202' in build and 'versionName = \\"0.05.60\\"' in build",
              "assert 'versionCode = 203' in build and 'versionName = \\"0.05.61\\"' in build")
write(rel, s)

# The schema test is version-aware and must follow the current release.
rel = "tools/test_performance_data_schema_0_05_52.py"
s = read(rel)
s = s.replace("assert 'versionCode = 202' in gradle and 'versionName = \"0.05.60\"' in gradle",
              "assert 'versionCode = 203' in gradle and 'versionName = \"0.05.61\"' in gradle")
s = s.replace("and version 0.05.60", "and version 0.05.61")
write(rel, s)

readme = read("README.md")
write("README.md", "# SmartphoneAdvisor — 0.05.61更新記録\n- versionName 0.05.61 / versionCode 203。測定データをRoomから比較画面へ接続し、測定条件・出典付きの性能行を追加。REDMAGIC 12 Pro 16GB/512GBのWALTタッチ遅延2条件を登録。\n\n" + readme)
write("WORK_LOG_0.05.61.md", """# SmartphoneAdvisor 0.05.61

- Base: validated 0.05.60 / versionCode 202.
- Comparison screen loads PerformanceMeasurementEntity rows for selected variants.
- Added comparison rows for AnTuTu, Geekbench, average/minimum FPS, stability, maximum temperature, and touch latency; absent evidence is shown as 未測定.
- Added source-backed WALT touch-latency measurements for the explicitly tested REDMAGIC 12 Pro 16GB/512GB variant: 24.4ms at 185Hz and 33.9ms at 120Hz (AndroPlus).
- No benchmark score is assigned to an unconfirmed storage/RAM variant.
- Added Room runtime coverage for variant specificity, query visibility, and repeat-seed idempotence.
- Python regression and Android CI pending; no physical-device validation.
""")
print("0.05.61 performance measurement integration applied")
