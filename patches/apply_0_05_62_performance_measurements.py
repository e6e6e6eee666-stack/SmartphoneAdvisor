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

# Version advance from the CI-validated 0.05.61 archive.
rel = "app/build.gradle.kts"
s = read(rel)
if 'versionName = "0.05.61"' not in s or "versionCode = 203" not in s:
    raise SystemExit("Expected 0.05.61 / versionCode 203")
s = s.replace('versionName = "0.05.61"', 'versionName = "0.05.62"').replace("versionCode = 203", "versionCode = 204")
write(rel, s)

# Null-safe, condition-aware idempotence. SQLite IS handles both values and NULL.
rel = "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
s = read(rel)
old = '''    @Query("SELECT EXISTS(SELECT 1 FROM performance_measurement WHERE deviceVariantId = :deviceVariantId AND testType = :testType AND testName = :testName AND testVersion = :testVersion AND scoreType = :scoreType AND scoreValue = :scoreValue AND sourceUrl = :sourceUrl)")
    suspend fun hasPerformanceMeasurement(deviceVariantId: Long, testType: String, testName: String, testVersion: String?, scoreType: String?, scoreValue: Double?, sourceUrl: String): Boolean
'''
new = '''    @Query("SELECT EXISTS(SELECT 1 FROM performance_measurement WHERE deviceVariantId = :deviceVariantId AND testType = :testType AND testName = :testName AND testVersion IS :testVersion AND scoreType IS :scoreType AND scoreValue IS :scoreValue AND testConditions IS :testConditions AND sourceUrl = :sourceUrl)")
    suspend fun hasPerformanceMeasurement(deviceVariantId: Long, testType: String, testName: String, testVersion: String?, scoreType: String?, scoreValue: Double?, testConditions: String?, sourceUrl: String): Boolean
'''
write(rel, once(s, old, new, "null-safe performance deduplication query"))

# Make each performance row a like-for-like comparison: exact test/version/score type/conditions.
rel = "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
s = read(rel)
old = '''    val performanceRows: List<Pair<String, (ComparisonRow) -> String>> = listOf(
        "AnTuTu実測" to { item -> performanceValue(item, comparisonMeasurements, "ANTUTU") },
        "Geekbench実測" to { item -> performanceValue(item, comparisonMeasurements, "GEEKBENCH") },
        "ゲーム平均FPS" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "averageFps", "fps") },
        "ゲーム最低FPS" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "minimumFps", "fps") },
        "ゲーム安定性" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "stabilityPercent", "%") },
        "ゲーム最高温度" to { item -> performanceMetric(item, comparisonMeasurements, "GAME", "maximumTemperatureC", "℃") },
        "タッチ遅延実測" to { item -> performanceValue(item, comparisonMeasurements, "TOUCH_LATENCY") }
    )
    val allRows = rows + performanceRows
'''
new = '''    val performanceKeys = comparisonMeasurements.distinctBy { measurement ->
        listOf(measurement.testType, measurement.testName, measurement.testVersion, measurement.scoreType, measurement.scoreUnit, normalizePerformanceConditions(measurement.testConditions))
    }
    val performanceRows = buildList<Pair<String, (ComparisonRow) -> String>> {
        performanceKeys.forEach { key ->
            val suffix = listOfNotNull(key.testVersion, normalizePerformanceConditions(key.testConditions)).joinToString(" / ")
            val prefix = listOf(key.testName, suffix).filter { it.isNotBlank() }.joinToString(" / ")
            val recordFor: (ComparisonRow) -> PerformanceMeasurementEntity? = { item ->
                comparisonMeasurements.firstOrNull { record ->
                    record.deviceVariantId == item.deviceVariantId &&
                        record.testType == key.testType &&
                        record.testName == key.testName &&
                        record.testVersion == key.testVersion &&
                        record.scoreType == key.scoreType &&
                        record.scoreUnit == key.scoreUnit &&
                        normalizePerformanceConditions(record.testConditions) == normalizePerformanceConditions(key.testConditions)
                }
            }
            fun addMetricRow(metricLabel: String, selector: (PerformanceMeasurementEntity) -> String?) {
                add("$prefix / $metricLabel" to { item -> recordFor(item)?.let(selector) ?: "未測定" })
            }
            if (key.scoreValue != null) {
                addMetricRow(performanceScoreTypeLabel(key.scoreType)) { record ->
                    record.scoreValue?.let { if (it % 1.0 == 0.0) "%.0f".format(it) else "%.1f".format(it) }?.plus(record.scoreUnit?.let { " $it" } ?: "")
                }
            }
            if (key.averageFps != null) addMetricRow("平均FPS") { it.averageFps?.let { value -> "%.1f fps".format(value) } }
            if (key.minimumFps != null) addMetricRow("最低FPS") { it.minimumFps?.let { value -> "%.1f fps".format(value) } }
            if (key.maximumFps != null) addMetricRow("最高FPS") { it.maximumFps?.let { value -> "%.1f fps".format(value) } }
            if (key.stabilityPercent != null) addMetricRow("安定度") { it.stabilityPercent?.let { value -> "%.1f%%".format(value) } }
            if (key.averageTemperatureC != null) addMetricRow("平均温度") { it.averageTemperatureC?.let { value -> "%.1f℃".format(value) } }
            if (key.maximumTemperatureC != null) addMetricRow("最高温度") { it.maximumTemperatureC?.let { value -> "%.1f℃".format(value) } }
            if (key.averagePowerW != null) addMetricRow("平均消費電力") { it.averagePowerW?.let { value -> "%.2f W".format(value) } }
        }
    }
    val allRows = rows + performanceRows
'''
s = once(s, old, new, "condition-aligned comparison rows")
write(rel, s)

# Remove old first-match helpers; use score type labels for benchmark sub-scores.
start = s.index("private fun performanceValue(")
end = s.index("private fun priceTypeLabelJa(", start)
helpers = '''private fun normalizePerformanceConditions(conditions: String?): String? = conditions
    ?.replace("AndroPlus explicitly tested 16GB+512GB. ", "")
    ?.replace("16GB+512GB review unit. ", "")
    ?.trim()

private fun performanceScoreTypeLabel(scoreType: String?): String = when (scoreType) {
    "SINGLE_CORE" -> "シングルコア"
    "MULTI_CORE" -> "マルチコア"
    "SINGLE_CORE_UNBOOSTED" -> "シングルコア（ブースト回避）"
    "MULTI_CORE_UNBOOSTED" -> "マルチコア（ブースト回避）"
    "BEST_SCORE" -> "最高スコア"
    "LOWEST_SCORE" -> "最低スコア"
    "POWER_PER_FPS" -> "1FPSあたり消費電力"
    "SEQUENTIAL_READ" -> "連続読込"
    "SEQUENTIAL_WRITE" -> "連続書込"
    "RANDOM_READ_Q1T1" -> "ランダム読込（Q1T1）"
    "RANDOM_WRITE_Q1T1" -> "ランダム書込（Q1T1）"
    "LATENCY" -> "遅延"
    "SCORE" -> "スコア"
    else -> scoreType ?: "スコア"
}

'''
s = s[:start] + helpers + s[end:]
write(rel, s)

# Add independently measured results only to the explicitly reviewed 16GB/512GB variant.
rel = "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"
s = read(rel)
source_anchor = '            val source = "https://androplus.jp/entry/redmagic-12-pro-review/"\n'
pos = s.index(source_anchor)
start = s.index("            val records = listOf(", pos)
end = s.index("\n        }\n\n        // 0.2.20", start)
records = '''            val records = listOf(
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "TOUCH_LATENCY", testName = "WALT touch latency", testVersion = "AndroPlus measurement", scoreType = "LATENCY", scoreValue = 24.4, scoreUnit = "ms", testConditions = "AndroPlus explicitly tested 16GB+512GB. WALT measurement at 185Hz display refresh; not an app input-to-photon measurement.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "TOUCH_LATENCY", testName = "WALT touch latency", testVersion = "AndroPlus measurement", scoreType = "LATENCY", scoreValue = 33.9, scoreUnit = "ms", testConditions = "AndroPlus explicitly tested 16GB+512GB. WALT measurement at 120Hz display refresh; not an app input-to-photon measurement.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GEEKBENCH", testName = "Geekbench", testVersion = "7", scoreType = "SINGLE_CORE_UNBOOSTED", scoreValue = 3196.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Package-name spoofed version to avoid benchmark-specific performance boost.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GEEKBENCH", testName = "Geekbench", testVersion = "7", scoreType = "MULTI_CORE_UNBOOSTED", scoreValue = 11604.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Package-name spoofed version to avoid benchmark-specific performance boost.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GEEKBENCH", testName = "Geekbench", testVersion = "7", scoreType = "SINGLE_CORE", scoreValue = 3431.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Normal benchmark app package; benchmark-only boost may affect result.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GEEKBENCH", testName = "Geekbench", testVersion = "7", scoreType = "MULTI_CORE", scoreValue = 11479.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Normal benchmark app package; benchmark-only boost may affect result.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "3DMARK", testName = "Wild Life Extreme Stress Test", testVersion = null, scoreType = "BEST_SCORE", scoreValue = 8259.0, scoreUnit = "points", stabilityPercent = 56.3, testConditions = "16GB+512GB review unit. Package-name spoofed test; repeated stress loop, score fell to 4650 around loop 12.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "3DMARK", testName = "Wild Life Extreme Stress Test", testVersion = null, scoreType = "LOWEST_SCORE", scoreValue = 4650.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Package-name spoofed test; repeated stress loop, score fell to 4650 around loop 12.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "PCMARK", testName = "PCMark Work 3.0", testVersion = "3.0", scoreType = "SCORE", scoreValue = 14675.0, scoreUnit = "points", testConditions = "16GB+512GB review unit. Package-name spoofed version to avoid benchmark-specific performance boost.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GAME", testName = "原神", testVersion = null, scoreType = "POWER_PER_FPS", scoreValue = 88.9, scoreUnit = "mW/FPS", averageFps = 60.4, maximumTemperatureC = 38.0, durationMinutes = 30, deviceMode = "PERFORMANCE", testConditions = "16GB+512GB review unit. Performance mode; all graphics options highest; 60FPS setting; Nod-Krai; 30 minutes. Scene measurement. Temperature is battery temperature.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GAME", testName = "崩壊：スターレイル", testVersion = null, scoreType = "POWER_PER_FPS", scoreValue = 126.5, scoreUnit = "mW/FPS", averageFps = 60.4, maximumTemperatureC = 45.0, durationMinutes = 30, deviceMode = "PERFORMANCE", testConditions = "16GB+512GB review unit. Performance mode; all graphics options highest; 60FPS setting; Penacony Golden Hour; Acheron technique repeated; liquid cooling OFF; 30 minutes. Temperature is battery temperature.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "GAME", testName = "崩壊：スターレイル", testVersion = null, scoreType = "POWER_PER_FPS", scoreValue = 136.3, scoreUnit = "mW/FPS", averageFps = 60.3, maximumTemperatureC = 46.0, durationMinutes = 30, deviceMode = "PERFORMANCE", testConditions = "16GB+512GB review unit. Performance mode; all graphics options highest; 60FPS setting; Penacony Golden Hour; Acheron technique repeated; liquid cooling ON; 30 minutes. Temperature is battery temperature.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "STORAGE", testName = "Custom storage benchmark (CPDT unavailable)", testVersion = null, scoreType = "SEQUENTIAL_READ", scoreValue = 3438.0, scoreUnit = "MB/s", testConditions = "16GB+512GB review unit. Custom benchmark because CPDT could not launch due to zte-framework.jar.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "STORAGE", testName = "Custom storage benchmark (CPDT unavailable)", testVersion = null, scoreType = "SEQUENTIAL_WRITE", scoreValue = 1142.0, scoreUnit = "MB/s", testConditions = "16GB+512GB review unit. Custom benchmark because CPDT could not launch due to zte-framework.jar.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "STORAGE", testName = "Custom storage benchmark (CPDT unavailable)", testVersion = null, scoreType = "RANDOM_READ_Q1T1", scoreValue = 57.4, scoreUnit = "MB/s", testConditions = "16GB+512GB review unit. Custom benchmark; random Q1T1 read.", sourceUrl = source, checkedAt = measuredAt),
                PerformanceMeasurementEntity(deviceVariantId = redmagicVariantId, testType = "STORAGE", testName = "Custom storage benchmark (CPDT unavailable)", testVersion = null, scoreType = "RANDOM_WRITE_Q1T1", scoreValue = 178.0, scoreUnit = "MB/s", testConditions = "16GB+512GB review unit. Custom benchmark; random Q1T1 write.", sourceUrl = source, checkedAt = measuredAt)
            )
            records.forEach { record ->
                if (!db.phoneDao().hasPerformanceMeasurement(record.deviceVariantId, record.testType, record.testName, record.testVersion, record.scoreType, record.scoreValue, record.testConditions, record.sourceUrl!!)) {
                    db.phoneDao().insertPerformanceMeasurements(listOf(record))
                }
            }'''
s = s[:start] + records + s[end:]
write(rel, s)

# Expand the runtime test to check the full evidence set and repeat-seed idempotence.
rel = "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
s = read(rel)
old = '''            val compared = database.phoneDao().getPerformanceMeasurementsForDevices(listOf(variantId))
            assertEquals(2, compared.count { it.testType == "TOUCH_LATENCY" })
            SeedData.ensureSeeded(database)
            val second = database.phoneDao().getPerformanceMeasurements(variantId).filter { it.testType == "TOUCH_LATENCY" }
            assertEquals(2, second.size)
'''
new = '''            val compared = database.phoneDao().getPerformanceMeasurementsForDevices(listOf(variantId))
            assertEquals(2, compared.count { it.testType == "TOUCH_LATENCY" })
            val geekbench = compared.filter { it.testType == "GEEKBENCH" }
            assertEquals(4, geekbench.size)
            assertEquals(setOf(3196.0, 11604.0, 3431.0, 11479.0), geekbench.mapNotNull { it.scoreValue }.toSet())
            assertTrue(geekbench.any { it.testConditions?.contains("Package-name spoofed") == true })
            assertEquals(2, compared.count { it.testType == "3DMARK" })
            assertTrue(compared.any { it.testType == "3DMARK" && it.stabilityPercent == 56.3 })
            assertEquals(1, compared.count { it.testType == "PCMARK" })
            val games = compared.filter { it.testType == "GAME" }
            assertEquals(3, games.size)
            assertEquals(setOf(60.4, 60.3), games.mapNotNull { it.averageFps }.toSet())
            assertTrue(games.all { it.durationMinutes == 30 && it.maximumTemperatureC != null })
            assertEquals(4, compared.count { it.testType == "STORAGE" })
            val beforeReseedCount = compared.size
            SeedData.ensureSeeded(database)
            val afterReseed = database.phoneDao().getPerformanceMeasurements(variantId)
            assertEquals(beforeReseedCount, afterReseed.size)
'''
write(rel, once(s, old, new, "expanded performance runtime assertions"))

# Python guard for condition alignment, source-specific data, and null-safe dedup.
rel = "tools/test_comparison_performance_measurements_0_05_62.py"
write(rel, '''from pathlib import Path
import json
root = Path(__file__).resolve().parents[1]
main = (root / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
dao = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt").read_text(encoding="utf-8")
seed = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt").read_text(encoding="utf-8")
runtime = (root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt").read_text(encoding="utf-8")
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionName = "0.05.62"' in gradle and "versionCode = 204" in gradle
assert "testVersion IS :testVersion" in dao and "testConditions IS :testConditions" in dao
assert main.count("normalizePerformanceConditions") >= 3 and "distinctBy { measurement" in main
assert "distinctBy { measurement" in main
assert "performanceScoreTypeLabel" in main
for value in ("3196.0", "11604.0", "3431.0", "11479.0", "8259.0", "4650.0", "14675.0", "60.4", "60.3", "3438.0", "1142.0", "57.4", "178.0"):
    assert value in seed, value
assert "hasPerformanceMeasurement(record.deviceVariantId, record.testType, record.testName, record.testVersion, record.scoreType, record.scoreValue, record.testConditions" in seed
assert "beforeReseedCount" in runtime and "afterReseed.size" in runtime
manifest = json.loads((root / "tools/current_regression_manifest.json").read_text(encoding="utf-8"))
assert "test_comparison_performance_measurements_0_05_62.py" in manifest["tests"]
print("0.05.62 condition-aligned performance comparison: PASS")
''')
# Update the 0.05.61 guard to accept the newer condition-aligned row renderer.
rel = "tools/test_comparison_performance_measurements_0_05_61.py"
s = read(rel).replace("""assert '"AnTuTu実測"' in main and '"タッチ遅延実測"' in main""", """assert "performanceKeys" in main and "performanceScoreTypeLabel" in main""").replace("""assert '"未測定"' in main""", """assert '未測定' in main""")
write(rel, s)

manifest = json.loads(read("tools/current_regression_manifest.json"))
if "test_comparison_performance_measurements_0_05_62.py" not in manifest["tests"]:
    manifest["tests"].append("test_comparison_performance_measurements_0_05_62.py")
write("tools/current_regression_manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

# Advance existing version-specific guards without weakening their assertions.
for rel in ["tools/test_xiaomi_doogee_catalog_0_05_53.py", "tools/test_performance_data_schema_0_05_52.py"]:
    s = read(rel).replace("versionCode = 203", "versionCode = 204").replace("0.05.61", "0.05.62")
    write(rel, s)

readme = read("README.md")
write("README.md", "# SmartphoneAdvisor — 0.05.62更新記録\n- versionName 0.05.62 / versionCode 204。性能測定の照合を測定条件単位に変更し、REDMAGIC 12 Pro 16GB/512GBのGeekbench 7・3DMark・PCMark・原神・崩壊：スターレイル・ストレージ実測を追加。NULLを含む重複登録防止を修正。\n\n" + readme)
write("WORK_LOG_0.05.62.md", """# SmartphoneAdvisor 0.05.62

- Base: CI-validated 0.05.61.
- Fixed idempotence matching for nullable testVersion/scoreType/scoreValue and exact test conditions using SQLite IS.
- Comparison rows now align only records with identical test type, test name, test version, score type, units and test conditions. No first-record-only collision across games.
- Added AndroPlus review measurements for the explicitly tested REDMAGIC 12 Pro 16GB/512GB: Geekbench 7 (normal and package-spoofed), 3DMark Wild Life Extreme Stress Test, PCMark Work 3.0, Genshin 30-minute run, Star Rail 30-minute runs with liquid cooling off/on, and four storage throughput measurements.
- Benchmark/game/storage records are variant-specific and carry conditions, date and source URL.
- Android/Python CI pending; no physical-device validation.
""")
print("0.05.62 patch applied")
