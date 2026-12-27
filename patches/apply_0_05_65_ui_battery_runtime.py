#!/usr/bin/env python3
from pathlib import Path
import re, sys
root = Path(sys.argv[1])
def read(p): return (root/p).read_text(encoding="utf-8")
def write(p,s): (root/p).write_text(s,encoding="utf-8")
def once(s,a,b,n):
    c=s.count(a)
    if c!=1: raise SystemExit(f"{n}: expected 1 anchor, found {c}")
    return s.replace(a,b,1)

p="app/build.gradle.kts"; s=read(p)
if 'versionCode = 206' not in s or 'versionName = "0.05.64"' not in s: raise SystemExit("base version mismatch")
s=once(s,'versionCode = 206','versionCode = 207','versionCode')
s=once(s,'versionName = "0.05.64"','versionName = "0.05.65"','versionName'); write(p,s)

p="app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"; s=read(p)
s=once(s,'COMMON, BATTERY_CHARGE, SIZE','COMMON, SIZE','screen enum')
block='''                )
                Screen.BATTERY_CHARGE -> ChoiceScreen(
                    "充電できる環境はありますか？", "共通質問 · 充電環境",
                    listOf("こまめに充電できる", "外出中はあまり充電できない", "モバイルバッテリーをよく使う", "よく分からない"),
                    batteryCharge, { it }, { batteryCharge = it }, { screen = Screen.COMMON }, { screen = Screen.SIZE }
                )
                Screen.SIZE -> ChoiceScreen('''
s=once(s,block,'''                )
                Screen.SIZE -> ChoiceScreen(''',"remove battery environment question")
s=once(s,'{ screen = Screen.USE }, { screen = Screen.BATTERY_CHARGE }','{ screen = Screen.USE }, { screen = Screen.SIZE }','battery next')
s=once(s,'sizePreference, { it }, { sizePreference = it }, { screen = Screen.BATTERY_CHARGE }, { screen = Screen.STORAGE }','sizePreference, { it }, { sizePreference = it }, { screen = Screen.COMMON }, { screen = Screen.STORAGE }','size back')
s=s.replace('            Screen.BATTERY_CHARGE -> Screen.COMMON\n','')
s=s.replace('            Screen.SIZE -> Screen.BATTERY_CHARGE\n','            Screen.SIZE -> Screen.COMMON\n')
s=once(s,'batteryChargePreference = batteryCharge,','batteryChargePreference = null,','ignore legacy charge preference')
s=s.replace('battery = value("battery"); batteryCharge = value("battery_charge")','battery = value("battery"); batteryCharge = null')
s=s.replace('battery = values["battery"]?.takeIf { it.isNotBlank() }\n                batteryCharge = values["battery_charge"]?.takeIf { it.isNotBlank() }','battery = values["battery"]?.takeIf { it.isNotBlank() }\n                batteryCharge = null')
s=s.replace('"battery" to "バッテリー", "battery_charge" to "充電", "size_preference" to "サイズ・重量",','"battery" to "バッテリー重視度", "size_preference" to "サイズ・重量",')
s=once(s,'import androidx.compose.ui.Modifier\n','import androidx.compose.ui.Modifier\nimport androidx.compose.ui.graphics.Color\n','color import')
old='''                                orderedItems.forEachIndexed { index, phone ->
                                    if (index > 0) Spacer(Modifier.width(1.dp).height(44.dp).background(MaterialTheme.colorScheme.outlineVariant))
                                    Text(
                                        row.second(phone),
                                        modifier = Modifier.weight(1f).padding(horizontal = 4.dp),
                                        style = MaterialTheme.typography.bodyMedium,
                                        textAlign = TextAlign.Center
                                    )
                                }'''
new='''                                val cellValues = orderedItems.map { row.second(it) }
                                orderedItems.forEachIndexed { index, phone ->
                                    if (index > 0) Spacer(Modifier.width(1.dp).height(44.dp).background(MaterialTheme.colorScheme.outlineVariant))
                                    val rankBackground = comparisonCellBackground(row.first, cellValues, index)
                                    val cellModifier = Modifier.weight(1f).then(
                                        if (rankBackground != null) Modifier.background(rankBackground, MaterialTheme.shapes.small).padding(horizontal = 4.dp, vertical = 4.dp)
                                        else Modifier.padding(horizontal = 4.dp)
                                    )
                                    Text(
                                        row.second(phone),
                                        modifier = cellModifier,
                                        style = MaterialTheme.typography.bodyMedium,
                                        textAlign = TextAlign.Center
                                    )
                                }'''
s=once(s,old,new,'comparison cell renderer')
helper='''
private fun comparisonCellBackground(label: String, values: List<String>, index: Int): Color? {
    if (values.size < 2 || index !in values.indices) return null
    val metric = label.substringAfterLast(" / ").trim()
    val lower = metric == "重量" || metric.contains("遅延") || metric.contains("温度") || metric.contains("消費電力")
    val higher = metric == "バッテリー" || metric == "充電" || metric == "OS更新サポート" ||
        metric == "RAM" || metric == "ストレージ" || metric.contains("FPS") ||
        metric.contains("安定度") || metric.contains("スコア") || metric.contains("読込") ||
        metric.contains("書込") || metric.contains("稼働時間")
    if (!lower && !higher) return null
    val nums = values.map { v ->
        if (v.contains("未確認") || v.contains("未測定") || v.contains("登録なし")) null
        else Regex("-?\\\\d+(?:\\\\.\\\\d+)?").find(v)?.value?.toDoubleOrNull()
    }
    val current = nums[index] ?: return null
    val distinct = nums.filterNotNull().distinct().sorted()
    if (distinct.size < 2) return null
    val best = if (lower) distinct.first() else distinct.last()
    val worst = if (lower) distinct.last() else distinct.first()
    return when (current) {
        best -> Color(0xFFDCEBFF)
        worst -> if (values.size >= 3 && distinct.size >= 3) Color(0xFFFFE0E0) else null
        else -> null
    }
}
'''
anchor='\nprivate fun normalizePerformanceConditions(conditions: String?): String? = conditions'
s=once(s,anchor,'\n'+helper+anchor,'rank helper'); write(p,s)

for p in ["app/src/main/res/values/strings.xml","app/src/debug/res/values/strings.xml"]:
    s=read(p)
    s,n=re.subn(r'<string name="app_name">[^<]*</string>','<string name="app_name">【スマ選】スマホ選び診断</string>',s,count=1)
    if n!=1: raise SystemExit("app_name resource missing: "+p)
    write(p,s)

test='''from pathlib import Path
root=Path(__file__).resolve().parents[1]
main=(root/"app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
gradle=(root/"app/build.gradle.kts").read_text(encoding="utf-8")
for p in ["app/src/main/res/values/strings.xml","app/src/debug/res/values/strings.xml"]:
    assert '<string name="app_name">【スマ選】スマホ選び診断</string>' in (root/p).read_text(encoding="utf-8")
assert 'versionCode = 207' in gradle and 'versionName = "0.05.65"' in gradle
assert '充電できる環境はありますか？' not in main and 'モバイルバッテリーをよく使う' not in main
assert 'Screen.BATTERY_CHARGE ->' not in main and 'batteryChargePreference = null' in main
assert 'comparisonCellBackground(row.first, cellValues, index)' in main
assert 'Color(0xFFDCEBFF)' in main and 'Color(0xFFFFE0E0)' in main
print("0.05.65 UI regression checks: PASS")
'''
write("tools/test_ui_battery_question_and_rank_0_05_65.py",test)

# Update maintained cross-version guards that assert current build metadata.
for rel in [
    "tools/test_performance_data_schema_0_05_52.py",
    "tools/test_xiaomi_doogee_catalog_0_05_53.py",
    "tools/test_comparison_performance_measurements_0_05_62.py",
    "tools/test_oppo_find_x10_measurements_and_amazon_0_05_63.py",
]:
    t = read(rel)
    if 'versionName = "0.05.64"' not in t or "versionCode = 206" not in t:
        raise SystemExit(f"Unexpected version guard in {rel}")
    t = t.replace('versionName = "0.05.64"', 'versionName = "0.05.65"')
    t = t.replace("versionCode = 206", "versionCode = 207")
    write(rel, t)

note="""# SmartphoneAdvisor 0.05.65 — UI corrections and battery-runtime research

## Implemented
- App label is 【スマ選】スマホ選び診断 in both normal and debug builds. Version remains build metadata.
- Removed the charging-environment question. Battery importance remains and size follows it directly.
- Legacy charging-environment answers are ignored during restore and recommendation scoring.
- Objective directional comparison metrics use subtle blue for best and red for worst; ties share rank. Missing/unmeasured values and ambiguous metrics remain neutral.

## Battery runtime evidence gathered; not yet imported as variant-specific catalog data
- Samsung Galaxy S26: PhoneArena reports browsing 15h48m, video 8h54m, gaming 10h06m, composite 6h37m; 4,300mAh. https://www.phonearena.com/reviews/samsung-galaxy-s26-review_id7907
- REDMAGIC 12 Pro: PhoneArena reports browsing 23h34m, video 14h48m, gaming 13h31m, composite 10h08m; 8,400mAh. https://www.phonearena.com/reviews/redmagic-12-pro-review-the-new-king-of-gaming-phones_id8083
- PhoneArena conditions: fixed 200 nits, Wi-Fi only, 100% battery health; browsing uses scripted pages, video uses playlist streaming, gaming uses a 3D GPU workload. https://www.phonearena.com/phones/benchmarks/battery
- Google Pixel 11 base: Expert Reviews reports 25h25m in its looping-video test. This is a different publisher/protocol and must not be directly ranked against PhoneArena data. https://www.expertreviews.co.uk/technology/phones/google-pixel-11-review
- GSMArena reports Pixel 11 Active Use Score 15h40m. This is a composite score, not continuous gaming duration. https://www.gsmarena.com/our_google_pixel_11_battery_life_and_charging_tests_are_ready-news-74513.php

## Next battery-data implementation
- These third-party pages do not establish the exact Japanese RAM/storage SKU for every test. Do not copy model-level results onto an exact 512GB variant.
- Add a dedicated battery_runtime_measurement table with modelId, nullable deviceVariantId, scenario, runtime minutes, test-suite identity/version, brightness, network, workload/settings, firmware/region, tested-SKU note, source URL and checked timestamp.
- Model-level and exact-variant evidence must remain distinguishable. Compare only records with the same test protocol and conditions. Display test method and source.
- For gaming, prefer full-duration play tests with named game, graphics/FPS, brightness, network, duration and measured battery drain. Never derive hours from mAh or extrapolate a short run to full discharge.
"""
write("BATTERY_RUNTIME_RESEARCH_AND_SCHEMA_PLAN_0.05.65.md",note)
readme=read("README.md")
write("README.md","# SmartphoneAdvisor — 0.05.65更新記録\n- versionName 0.05.65 / versionCode 207。アプリ名を【スマ選】スマホ選び診断に統一し、充電環境質問を廃止。比較画面は方向性が明確な数値項目のみ最良を青・最下位を赤で表示。\n\n"+readme)
write("WORK_LOG_0.05.65.md","# SmartphoneAdvisor 0.05.65\n\n- Base: 0.05.64.\n- Unified main/debug launcher labels; version number stays internal.\n- Removed charging-environment question and ignored legacy preference in recommendation scoring.\n- Added directional ranking tint for objective numeric comparison metrics; unknowns and ambiguous metrics stay neutral.\n- Documented battery runtime evidence and safe model-level/variant-level schema plan; no unverified SKU assignment or invented runtime.\n- Python, Gradle, JVM and emulator validation pending.\n")
print("Prepared 0.05.65 patch.")
