from pathlib import Path
import os

root = Path(os.environ["ANDROID_PROJECT_DIR"])
main = root / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
s = main.read_text(encoding="utf-8")

old_home = '''                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(20.dp)) {
                        Text("まずは診断から", style = MaterialTheme.typography.titleLarge)
                        Spacer(Modifier.height(8.dp))
                        Text("用途や予算などを答えると、条件に合うスマホを2〜5台提案します。")
                        Spacer(Modifier.height(16.dp))
                        Button(onClick = onSingleStart, modifier = Modifier.fillMaxWidth()) {
                            Text("かんたん1台診断を始める →")
                        }
                        Spacer(Modifier.height(8.dp))
                        OutlinedButton(onClick = onStart, modifier = Modifier.fillMaxWidth()) {
                            Text("詳しい診断を使う")
                        }
                    }
                }'''
new_home = '''                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(20.dp)) {
                        Text("まずは診断方法を選んでください", style = MaterialTheme.typography.titleLarge)
                        Spacer(Modifier.height(16.dp))
                        Text("簡単1台診断", style = MaterialTheme.typography.titleMedium)
                        Spacer(Modifier.height(4.dp))
                        Text("スマホ選びに迷っている方におすすめ。いくつかの質問に答えるだけで、希望に合う1台を提案します。")
                        Spacer(Modifier.height(10.dp))
                        Button(onClick = onSingleStart, modifier = Modifier.fillMaxWidth()) {
                            Text("簡単1台診断を始める →")
                        }
                        Spacer(Modifier.height(18.dp))
                        Text("詳細3台診断", style = MaterialTheme.typography.titleMedium)
                        Spacer(Modifier.height(4.dp))
                        Text("条件をじっくり比較して選びたい方におすすめ。詳しい質問に答えて、希望に合うスマホを3台に絞り込みます。")
                        Spacer(Modifier.height(10.dp))
                        Button(onClick = onStart, modifier = Modifier.fillMaxWidth()) {
                            Text("詳細3台診断を始める →")
                        }
                    }
                }'''
if new_home not in s:
    if s.count(old_home) != 1:
        raise SystemExit(f"Home UI target mismatch: {s.count(old_home)}")
    s = s.replace(old_home, new_home, 1)

old_multi = '''                Card(Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Checkbox(checked = option in selected, onCheckedChange = { onToggle(option) })
                        Text(option, Modifier.padding(start = 8.dp))
                    }
                }'''
new_multi = '''                Card(
                    Modifier.fillMaxWidth().selectable(
                        selected = option in selected,
                        onClick = { onToggle(option) },
                        role = Role.Checkbox
                    )
                ) {
                    Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                        Checkbox(checked = option in selected, onCheckedChange = null)
                        Text(option, Modifier.padding(start = 8.dp))
                    }
                }'''
if new_multi not in s:
    if s.count(old_multi) != 1:
        raise SystemExit(f"MultiChoice target mismatch: {s.count(old_multi)}")
    s = s.replace(old_multi, new_multi, 1)

old_required = '''            Card(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = option in selected, onCheckedChange = { onToggle(option) })
                    Text(option, Modifier.padding(start = 8.dp))
                }
            }'''
new_required = '''            Card(
                Modifier.fillMaxWidth().padding(vertical = 4.dp).selectable(
                    selected = option in selected,
                    onClick = { onToggle(option) },
                    role = Role.Checkbox
                )
            ) {
                Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Checkbox(checked = option in selected, onCheckedChange = null)
                    Text(option, Modifier.padding(start = 8.dp))
                }
            }'''
if new_required not in s:
    if s.count(old_required) != 1:
        raise SystemExit(f"MustHave target mismatch: {s.count(old_required)}")
    s = s.replace(old_required, new_required, 1)
main.write_text(s, encoding="utf-8")

build = root / "app/build.gradle.kts"
b = build.read_text(encoding="utf-8")
if 'versionName = "0.05.55"' not in b:
    if 'versionCode = 196' not in b or 'versionName = "0.05.54"' not in b:
        raise SystemExit("Unexpected base version; refusing to bump")
    b = b.replace("versionCode = 196", "versionCode = 197", 1)
    b = b.replace('versionName = "0.05.54"', 'versionName = "0.05.55"', 1)
build.write_text(b, encoding="utf-8")

for name in ("test_performance_data_schema_0_05_52.py", "test_xiaomi_doogee_catalog_0_05_53.py"):
    p = root / "tools" / name
    t = p.read_text(encoding="utf-8")
    t = t.replace("versionCode = 196", "versionCode = 197")
    t = t.replace('versionName = "0.05.54"', 'versionName = "0.05.55"')
    t = t.replace("version 0.05.54", "version 0.05.55")
    t = t.replace("0.05.54 version", "0.05.55 version")
    p.write_text(t, encoding="utf-8")

readme = root / "README.md"
r = readme.read_text(encoding="utf-8")
if not r.startswith("# SmartphoneAdvisor — 0.05.55更新記録"):
    if not r.startswith("# SmartphoneAdvisor — 0.05.54更新記録"):
        raise SystemExit("Unexpected README version header")
    r = r.replace(
        "# SmartphoneAdvisor — 0.05.54更新記録",
        "# SmartphoneAdvisor — 0.05.55更新記録\n- versionName 0.05.55 / versionCode 197。複数選択のカード全体をタップ可能にし、ホーム画面の簡単1台診断・詳細3台診断を同じ紫色ボタンに統一。説明文も用途別に整理。\n\n# SmartphoneAdvisor — 0.05.54更新記録",
        1,
    )
readme.write_text(r, encoding="utf-8")

(root / "WORK_LOG_0.05.55.md").write_text("""# SmartphoneAdvisor 0.05.55 — diagnosis selection UX

## Changes
- Multi-choice cards and required-feature cards now use the entire card as a checkbox-style selection target; the checkbox remains a visual state indicator.
- Home diagnosis choices now use two matching filled primary buttons.
- Names are unified as 「簡単1台診断」 and 「詳細3台診断」, with separate audience-focused descriptions.
- Detailed diagnosis description reflects the existing recommendation limit of three; simple diagnosis remains a one-device flow.

## Base and version
- Based on the exact 0.05.54 source archive selected by GitHub Actions run #138.
- versionName: 0.05.55 / versionCode: 197.

## Validation status
- Source-level assertions and archive integrity: PASS locally.
- Python regression, Android build, JVM tests, emulator tests: pending GitHub Actions.
- Physical Pixel UI test: not run.
""", encoding="utf-8")

print("Prepared SmartphoneAdvisor 0.05.55 UI changes")
