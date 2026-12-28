#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
def rep(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, got {n}")
    return text.replace(old, new, 1)

gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
g = rep(g, "versionCode = 208", "versionCode = 209", "versionCode")
g = rep(g, 'versionName = "0.05.66"', 'versionName = "0.05.67"', "versionName")
gradle.write_text(g, encoding="utf-8")

for name in [
    "test_performance_data_schema_0_05_52.py",
    "test_xiaomi_doogee_catalog_0_05_53.py",
    "test_comparison_performance_measurements_0_05_62.py",
    "test_oppo_find_x10_measurements_and_amazon_0_05_63.py",
    "test_official_specs_0_05_66.py",
]:
    path = root / "tools" / name
    t = path.read_text(encoding="utf-8")
    if "versionCode = 208" not in t or 'versionName = "0.05.66"' not in t:
        raise SystemExit(f"Previous version assertion missing in {name}")
    t = t.replace("versionCode = 208", "versionCode = 209")
    t = t.replace('versionName = "0.05.66"', 'versionName = "0.05.67"')
    path.write_text(t, encoding="utf-8")

dao_path = root / "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"
dao = dao_path.read_text(encoding="utf-8")

cmp_fn = dao.index("suspend fun getComparisonItems")
cmp_qs = dao.rfind('    @Query("""', 0, cmp_fn)
cmp_qe = dao.index('    """)', cmp_fn)
cmp_query = dao[cmp_qs:cmp_qe]
cmp_query = rep(
    cmp_query,
    "               a.osaifuKeitai AS osaifuKeitai,",
    "               comp.socName AS socName,\n"
    "               comp.fabricationProcessNm AS fabricationProcessNm,\n"
    "               comp.cpuCoreConfiguration AS cpuCoreConfiguration,\n"
    "               comp.cpuMaxClockMhz AS cpuMaxClockMhz,\n"
    "               comp.gpuName AS gpuName,\n"
    "               comp.ramType AS ramType,\n"
    "               comp.storageType AS storageType,\n"
    "               comp.coolingSystem AS coolingSystem,\n"
    "               comp.sourceUrl AS computeSourceUrl,\n"
    "               comp.checkedAt AS computeCheckedAt,\n"
    "               a.osaifuKeitai AS osaifuKeitai,",
    "comparison compute select"
)
cmp_query = rep(
    cmp_query,
    "        LEFT JOIN recommendation_attributes a ON a.deviceVariantId = d.id",
    "        LEFT JOIN recommendation_attributes a ON a.deviceVariantId = d.id\n"
    "        LEFT JOIN compute_specs comp ON comp.deviceVariantId = d.id",
    "comparison compute join"
)
dao = dao[:cmp_qs] + cmp_query + dao[cmp_qe:]

detail_fn = dao.index("suspend fun getDeviceDetail")
detail_qs = dao.rfind('    @Query("""', 0, detail_fn)
detail_qe = dao.index('    """)', detail_fn)
detail_query = dao[detail_qs:detail_qe]
detail_query = rep(
    detail_query,
    "               sw.securitySupportUntil AS securitySupportUntil",
    "               sw.securitySupportUntil AS securitySupportUntil,\n"
    "               comp.socName AS socName,\n"
    "               comp.fabricationProcessNm AS fabricationProcessNm,\n"
    "               comp.cpuCoreConfiguration AS cpuCoreConfiguration,\n"
    "               comp.cpuMaxClockMhz AS cpuMaxClockMhz,\n"
    "               comp.gpuName AS gpuName,\n"
    "               comp.ramType AS ramType,\n"
    "               comp.storageType AS storageType,\n"
    "               comp.coolingSystem AS coolingSystem,\n"
    "               comp.sourceUrl AS computeSourceUrl,\n"
    "               comp.checkedAt AS computeCheckedAt",
    "detail compute select"
)
detail_query = rep(
    detail_query,
    "        LEFT JOIN software_specs sw ON sw.deviceVariantId = d.id",
    "        LEFT JOIN software_specs sw ON sw.deviceVariantId = d.id\n"
    "        LEFT JOIN compute_specs comp ON comp.deviceVariantId = d.id",
    "detail compute join"
)
dao = dao[:detail_qs] + detail_query + dao[detail_qe:]

detail_class = dao.index("data class PhoneDetailRow(")
detail_end = dao.index("\n)", detail_class)
detail_fields = dao[detail_class:detail_end]
detail_fields = rep(
    detail_fields,
    "    val securitySupportUntil: String?",
    "    val securitySupportUntil: String?,\n"
    "    val socName: String? = null,\n"
    "    val fabricationProcessNm: Double? = null,\n"
    "    val cpuCoreConfiguration: String? = null,\n"
    "    val cpuMaxClockMhz: Int? = null,\n"
    "    val gpuName: String? = null,\n"
    "    val ramType: String? = null,\n"
    "    val storageType: String? = null,\n"
    "    val coolingSystem: String? = null,\n"
    "    val computeSourceUrl: String? = null,\n"
    "    val computeCheckedAt: Long? = null",
    "PhoneDetailRow compute fields"
)
dao = dao[:detail_class] + detail_fields + dao[detail_end:]

comparison_class = dao.index("data class ComparisonRow(")
comparison_end = dao.index("\n)", comparison_class)
comparison_fields = dao[comparison_class:comparison_end]
comparison_fields = rep(
    comparison_fields,
    "    val headphoneJack: SupportStatus?",
    "    val headphoneJack: SupportStatus?,\n"
    "    val socName: String? = null,\n"
    "    val fabricationProcessNm: Double? = null,\n"
    "    val cpuCoreConfiguration: String? = null,\n"
    "    val cpuMaxClockMhz: Int? = null,\n"
    "    val gpuName: String? = null,\n"
    "    val ramType: String? = null,\n"
    "    val storageType: String? = null,\n"
    "    val coolingSystem: String? = null,\n"
    "    val computeSourceUrl: String? = null,\n"
    "    val computeCheckedAt: Long? = null",
    "ComparisonRow compute fields"
)
dao = dao[:comparison_class] + comparison_fields + dao[comparison_end:]
dao_path.write_text(dao, encoding="utf-8")

activity_path = root / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
activity = activity_path.read_text(encoding="utf-8")
activity = rep(
    activity,
    '                item {\n                    DetailSectionCard("用途別の適性") {',
    '''                item {
                    DetailSectionCard("処理性能・メモリ") {
                        DetailRow("SoC", detail.socName ?: "未確認")
                        DetailRow("CPU構成", detail.cpuCoreConfiguration ?: "未確認")
                        DetailRow("最大CPUクロック", detail.cpuMaxClockMhz?.let { it.toString() + "MHz" } ?: "未確認")
                        DetailRow("GPU", detail.gpuName ?: "未確認")
                        DetailRow("製造プロセス", detail.fabricationProcessNm?.let { it.toString() + "nm" } ?: "未確認")
                        DetailRow("物理RAM規格", detail.ramType ?: "未確認")
                        DetailRow("ストレージ規格", detail.storageType ?: "未確認")
                        DetailRow("冷却機構", detail.coolingSystem ?: "未確認")
                        DetailRow("仕様確認日", detail.computeCheckedAt?.let {
                            java.text.SimpleDateFormat("yyyy/MM/dd", java.util.Locale.JAPAN).format(java.util.Date(it))
                        } ?: "未確認")
                        val computeSource = detail.computeSourceUrl?.let(::safeExternalWebUri)
                        if (computeSource != null) {
                            Text("出典：" + computeSource.host, style = MaterialTheme.typography.bodySmall)
                            OutlinedButton(onClick = { onOpenPurchase(computeSource.toString()) }, modifier = Modifier.fillMaxWidth()) {
                                Text("処理性能の出典を開く")
                            }
                        }
                    }
                }
                item {
                    DetailSectionCard("用途別の適性") {''',
    "detail compute UI section"
)

activity = rep(
    activity,
    '        "メインカメラ" to { item ->',
    '        "SoC" to { item -> item.socName ?: "未確認" },\n'
    '        "CPU構成" to { item -> item.cpuCoreConfiguration ?: "未確認" },\n'
    '        "最大CPUクロック" to { item -> item.cpuMaxClockMhz?.let { it.toString() + "MHz" } ?: "未確認" },\n'
    '        "GPU" to { item -> item.gpuName ?: "未確認" },\n'
    '        "製造プロセス" to { item -> item.fabricationProcessNm?.let { it.toString() + "nm" } ?: "未確認" },\n'
    '        "物理RAM規格" to { item -> item.ramType ?: "未確認" },\n'
    '        "ストレージ規格" to { item -> item.storageType ?: "未確認" },\n'
    '        "冷却機構" to { item -> item.coolingSystem ?: "未確認" },\n'
    '        "メインカメラ" to { item ->',
    "comparison compute rows"
)
activity_path.write_text(activity, encoding="utf-8")

test_path = root / "tools/test_compute_specs_ui_0_05_67.py"
test_path.write_text(r'''from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
dao = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt").read_text(encoding="utf-8")
activity = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
runtime = (ROOT / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt").read_text(encoding="utf-8")
gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionCode = 209' in gradle and 'versionName = "0.05.67"' in gradle
assert dao.count("LEFT JOIN compute_specs comp ON comp.deviceVariantId = d.id") == 2
source_aliases = {"computeSourceUrl": "sourceUrl", "computeCheckedAt": "checkedAt"}
detail_class = dao[dao.index("data class PhoneDetailRow("):dao.index("data class ComparisonPriceRow(")]
comparison_class = dao[dao.index("data class ComparisonRow("):dao.index("data class DeviceModelRow(")]
for field in ["socName", "fabricationProcessNm", "cpuCoreConfiguration", "cpuMaxClockMhz", "gpuName", "ramType", "storageType", "coolingSystem", "computeSourceUrl", "computeCheckedAt"]:
    column = source_aliases.get(field, field)
    assert f"comp.{column} AS {field}" in dao
    assert f"val {field}:" in detail_class
    assert f"val {field}:" in comparison_class
for label in ["SoC", "CPU構成", "最大CPUクロック", "GPU", "製造プロセス", "物理RAM規格", "ストレージ規格", "冷却機構"]:
    assert f'"{label}"' in activity
assert 'DetailSectionCard("処理性能・メモリ")' in activity
assert "getDeviceDetail(pixelVariantId)" in runtime
assert "getComparisonItems(listOf(pixelVariantId))" in runtime
print("PASS: compute specifications flow from Room into detail and comparison UI")
''', encoding="utf-8")

runtime_path = root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
runtime = runtime_path.read_text(encoding="utf-8")
method_start = runtime.index("officialJapanSpecificationsAndComputeFactsAreBackfilledForExactVariants")
method_end = runtime.rfind("\n}")
method = runtime[method_start:method_end]
anchor = "            val count = database.openHelper.readableDatabase.query("
addition = '''            val pixelVariantCursor = database.openHelper.readableDatabase.query(
                "SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'Google' AND m.modelName = 'Pixel 11' AND dv.storageGb = 256 AND dv.ramGb = 12"
            )
            val pixelVariantId = pixelVariantCursor.use { assertTrue(it.moveToFirst()); it.getLong(0) }
            val detail = database.phoneDao().getDeviceDetail(pixelVariantId)
            assertNotNull(detail)
            assertEquals("Google Tensor G6", detail?.socName)
            val comparison = database.phoneDao().getComparisonItems(listOf(pixelVariantId))
            assertEquals(1, comparison.size)
            assertEquals("Google Tensor G6", comparison.single().socName)
            val pixel512Cursor = database.openHelper.readableDatabase.query(
                "SELECT dv.id FROM device_variant dv JOIN smartphone_model m ON m.id = dv.modelId JOIN manufacturer mf ON mf.id = m.manufacturerId WHERE mf.name = 'Google' AND m.modelName = 'Pixel 11' AND dv.storageGb = 512 AND dv.ramGb = 12"
            )
            val pixel512Id = pixel512Cursor.use { assertTrue(it.moveToFirst()); it.getLong(0) }
            assertEquals("Zoned UFS", database.phoneDao().getDeviceDetail(pixel512Id)?.storageType)
'''
method = rep(method, anchor, addition + anchor, "DAO compute mapping runtime assertions")
runtime = runtime[:method_start] + method + runtime[method_end:]
runtime = runtime.replace("            assertNotNull(detail)\\n", "            assertTrue(detail != null)\\n")
runtime_path.write_text(runtime, encoding="utf-8")

(root / "WORK_LOG_0.05.67.md").write_text(
    "# SmartphoneAdvisor 0.05.67\n\n"
    "- Connect exact-variant compute_specs to both getDeviceDetail and getComparisonItems.\n"
    "- Display SoC, CPU configuration/max clock, GPU, fabrication process, physical RAM type, storage type and cooling system on detail and comparison screens.\n"
    "- Show compute source host and checked date on detail screen; do not apply numeric ranking to textual processor fields.\n"
    "- Add static and Android runtime checks proving DAO mappings return the stored values.\n"
    "- CI and physical-device validation pending.\n",
    encoding="utf-8"
)
readme = root / "README.md"
readme.write_text("# SmartphoneAdvisor — 0.05.67更新記録\n- versionName 0.05.67 / versionCode 209。SoC・CPU・GPU・RAM規格・ストレージ規格を詳細画面と比較画面に接続。\n\n" + readme.read_text(encoding="utf-8"), encoding="utf-8")
print("Prepared SmartphoneAdvisor 0.05.67 compute-spec UI integration.")
