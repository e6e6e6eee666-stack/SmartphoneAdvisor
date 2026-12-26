from pathlib import Path
import sys

root = Path(sys.argv[1])

def read(rel):
    return (root / rel).read_text(encoding="utf-8")

def write(rel, value):
    (root / rel).write_text(value, encoding="utf-8")

# Add the high-performance-mode AnTuTu storage sub-score reported by the review.
rel = "app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"
s = read(rel)
anchor = '''                PerformanceMeasurementEntity(deviceVariantId = oppoVariantId, testType = "ANTUTU", testName = "AnTuTu", testVersion = "12.0.3", scoreType = "HIGH_PERFORMANCE_MODE", scoreValue = 3629698.0, scoreUnit = "points", deviceMode = "HIGH_PERFORMANCE", testConditions = "$ramCondition High-performance mode; separate run from the repeated normal-mode series.", sourceUrl = source, checkedAt = measuredAt),
'''
extra = anchor + '''                PerformanceMeasurementEntity(deviceVariantId = oppoVariantId, testType = "STORAGE", testName = "AnTuTu Storage", testVersion = "12.0.3", scoreType = "HIGH_PERFORMANCE_MODE_STORAGE_SCORE", scoreValue = 145035.0, scoreUnit = "points", deviceMode = "HIGH_PERFORMANCE", testConditions = "$ramCondition High-performance mode; AnTuTu storage sub-score; not sequential throughput in MB/s.", sourceUrl = source, checkedAt = measuredAt),
'''
if s.count(anchor) != 1:
    raise SystemExit(f"Expected one high-performance AnTuTu anchor, found {s.count(anchor)}")
s = s.replace(anchor, extra, 1)
# Preserve the battery-temperature trajectory from each of the four consecutive AnTuTu runs.
for old, new in [
    ("Consecutive run 1 of 4; normal mode.", "Consecutive run 1 of 4; normal mode; battery temperature 25.0°C to 35.5°C."),
    ("Consecutive run 2 of 4; normal mode.", "Consecutive run 2 of 4; normal mode; battery temperature 35.8°C to 39.6°C."),
    ("Consecutive run 3 of 4; normal mode.", "Consecutive run 3 of 4; normal mode; battery temperature 39.6°C to 41.8°C."),
    ("Consecutive run 4 of 4; normal mode.", "Consecutive run 4 of 4; normal mode; battery temperature 41.8°C to 42.7°C."),
]:
    if s.count(old) != 1:
        raise SystemExit(f"Expected one AnTuTu run condition {old!r}, found {s.count(old)}")
    s = s.replace(old, new, 1)
write(rel, s)

# The base patch records 21 rows; this additional storage score makes 22.
rel = "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
s = read(rel)
if s.count("assertEquals(20, measurements.size)") != 1:
    raise SystemExit("Expected one original OPPO measurement count assertion")
s = s.replace("assertEquals(20, measurements.size)", "assertEquals(22, measurements.size)", 1)
if s.count("assertEquals(20, database.phoneDao().getPerformanceMeasurements(variantId).size)") != 1:
    raise SystemExit("Expected one original OPPO reseed count assertion")
s = s.replace("assertEquals(20, database.phoneDao().getPerformanceMeasurements(variantId).size)", "assertEquals(22, database.phoneDao().getPerformanceMeasurements(variantId).size)", 1)
anchor = '            assertTrue(measurements.any { it.scoreValue == 3629698.0 && it.deviceMode == "HIGH_PERFORMANCE" })\n'
if s.count(anchor) != 1:
    raise SystemExit("Expected one OPPO high-performance AnTuTu assertion")
s = s.replace(anchor, anchor + '            assertTrue(measurements.any { it.testType == "STORAGE" && it.scoreValue == 145035.0 && it.deviceMode == "HIGH_PERFORMANCE" })\n', 1)
write(rel, s)

# Strengthen the static regression guard for the additional storage measurement and run temperatures.
rel = "tools/test_oppo_find_x10_measurements_and_amazon_0_05_63.py"
s = read(rel)
anchor = "assert '12GB RAM expansion enabled' in seed\n"
if s.count(anchor) != 1:
    raise SystemExit("Expected one OPPO RAM expansion static assertion")
s = s.replace(anchor, anchor + "assert '145035.0' in seed and 'battery temperature 41.8°C to 42.7°C' in seed\n", 1)
write(rel, s)

rel = "WORK_LOG_0.05.63.md"
s = read(rel)
s = s.replace("- Recorded AnTuTu 11.1.5 and 12.0.3 runs,", "- Recorded AnTuTu 11.1.5 and 12.0.3 normal/high-performance runs, including high-performance storage sub-score and four-run battery-temperature trajectory,")
write(rel, s)
print("0.05.63 OPPO storage/thermal refinement applied")
