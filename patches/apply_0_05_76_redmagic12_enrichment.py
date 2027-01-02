#!/usr/bin/env python3
"""Apply SmartphoneAdvisor 0.05.76 REDMAGIC 12 Pro catalog enrichment."""
from pathlib import Path
import hashlib, json, re, subprocess, sys

root = Path(sys.argv[1]).resolve()
def replace_once(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"{path}: expected one anchor, got {s.count(old)}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

catalog_path = root / "app/src/main/assets/phones.json"
catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
catalog["generatedFrom"] = "SmartphoneAdvisor 0.05.76; 2027-01-02"
model = next((p for p in catalog["phones"] if p.get("model") == "REDMAGIC 12 Pro"), None)
if model is None or len(model.get("variants", [])) != 3:
    raise SystemExit("REDMAGIC 12 Pro must already exist with three variants")
normal_prices = {256: 179800, 512: 199800, 1024: 234800}
press_release = "https://jp.redmagic.gg/blogs/product-information/redmagic-12-pro"
added = 0
for variant in model["variants"]:
    storage = variant["storageGb"]
    if storage not in normal_prices:
        raise SystemExit(f"Unexpected storage: {storage}")
    for sale in variant.get("sales", []):
        if sale.get("channel") != "SIM_FREE":
            continue
        old_rows = [p for p in sale.get("priceOptions", []) if p.get("priceType") == "NORMAL"]
        if not old_rows:
            raise SystemExit(f"Missing historic price: {storage}GB")
        colors = sorted({p.get("color") for p in old_rows if p.get("color")})
        for color in colors:
            exists = [p for p in sale.get("priceOptions", []) if p.get("checkedAt") == "2027-01-02" and p.get("color") == color]
            if exists:
                if len(exists) != 1 or exists[0].get("priceYen") != normal_prices[storage] or exists[0].get("sourceUrl") != press_release:
                    raise SystemExit(f"Conflicting current price: {storage}GB {color}")
                continue
            sale.setdefault("priceOptions", []).append({
                "color": color, "priceYen": normal_prices[storage], "priceType": "NORMAL",
                "conditions": "REDMAGIC日本公式の発売告知に記載された税込通常価格。先行予約割引・早割クーポン・期間限定特典を除外。2027-01-02再確認。",
                "sourceUrl": press_release, "checkedAt": "2027-01-02"
            })
            added += 1
catalog["counts"]["priceOptions"] = sum(len(s.get("priceOptions", [])) for p in catalog["phones"] for v in p.get("variants", []) for s in v.get("sales", []))
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

old_record = '''        Record("REDMAGIC", "REDMAGIC", "REDMAGIC 12 Pro", "ANDROID", 2026,
            listOf(Variant(256, 12), Variant(512, 16), Variant(1024, 16)),
            gaming = AttributeLevel.EXCELLENT, camera = AttributeLevel.GOOD, battery = AttributeLevel.EXCELLENT,
            general = AttributeLevel.GOOD, video = AttributeLevel.GOOD,
            waterproof = SupportStatus.SUPPORTED, osaifu = SupportStatus.SUPPORTED, fingerprint = SupportStatus.SUPPORTED,
            wireless = SupportStatus.SUPPORTED, esim = SupportStatus.NOT_SUPPORTED, headphone = SupportStatus.NOT_SUPPORTED,
            physical = PhysicalTemplate(163.03, 75.96, 8.55, 223.0, "REDMAGIC日本公式・Global公式"),
            display = DisplayTemplate(6.85, "2688 x 1216", "AMOLED", 185, "REDMAGIC日本公式"),
            cameraSpecs = CameraTemplate(50.0, 50.0, null, 16.0, null, "OIS", "REDMAGIC日本公式"),
            batterySpecs = BatteryTemplate(8400, 80, SupportStatus.SUPPORTED, null, "REDMAGIC日本公式"),
            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.NOT_SUPPORTED, "Wi-Fi 7", "Bluetooth 6.0", "REDMAGIC公式"),
            software = SoftwareTemplate("REDMAGIC OS 12 / Android 17", null, null, "REDMAGIC日本公式")),'''
new_record = '''        Record("REDMAGIC", "REDMAGIC", "REDMAGIC 12 Pro", "ANDROID", 2026,
            listOf(Variant(256, 12), Variant(512, 16), Variant(1024, 16)),
            gaming = AttributeLevel.EXCELLENT, camera = AttributeLevel.GOOD, battery = AttributeLevel.EXCELLENT,
            general = AttributeLevel.GOOD, video = AttributeLevel.GOOD,
            waterproof = SupportStatus.SUPPORTED, osaifu = SupportStatus.SUPPORTED, fingerprint = SupportStatus.SUPPORTED,
            wireless = SupportStatus.SUPPORTED, esim = SupportStatus.NOT_SUPPORTED, headphone = SupportStatus.UNKNOWN,
            physical = PhysicalTemplate(163.03, 75.96, 8.55, 223.0, "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            display = DisplayTemplate(6.85, "2688 x 1216", "AMOLED", 185, "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            cameraSpecs = CameraTemplate(50.0, 50.0, null, 16.0, null, "OIS（背面メイン）", "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            cameraLenses = listOf(
                CameraLensTemplate("背面メイン（広角）", 50.0, null, "F1.89", "https://jp.redmagic.gg/pages/redmagic-12-pro-specs", 1),
                CameraLensTemplate("背面超広角", 50.0, null, "F2.2", "https://jp.redmagic.gg/pages/redmagic-12-pro-specs", 2),
                CameraLensTemplate("前面（画面下）", 16.0, null, "F2.0", "https://jp.redmagic.gg/pages/redmagic-12-pro-specs", 3)
            ),
            batterySpecs = BatteryTemplate(8400, 80, SupportStatus.SUPPORTED,
                "最大80W有線・ワイヤレス充電、逆充電対応。日本で80Wワイヤレス充電を使うには専用スタンドが必要だが、同スタンドは日本未発売。",
                "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.NOT_SUPPORTED, "Wi-Fi 7（HBS非対応）", "Bluetooth 6.0", "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            software = SoftwareTemplate("REDMAGIC OS 12 / Android 17", null, null, "https://jp.redmagic.gg/pages/redmagic-12-pro-specs"),
            compute = ComputeTemplate("Snapdragon 8 Elite Extreme Gen 6", 2.0,
                "Qualcomm Oryon CPU 2+6コア（最大5.0GHz）", 5000, "Adreno（正確な型番は公式非公表）",
                "LPDDR5X Ultra Pro", "UFS 4.1 Pro",
                "AquaCore 3.0：デュアルループ水冷、25,500rpmターボファン、ベイパーチャンバー、複合液体金属4.0",
                "https://jp.redmagic.gg/pages/redmagic-12-pro-specs", 1798848000000L)),'''
replace_once("app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt", old_record, new_record)

gradle = root / "app/build.gradle.kts"
g = gradle.read_text(encoding="utf-8")
if 'versionCode = 217' not in g or 'versionName = "0.05.75"' not in g:
    raise SystemExit("Unexpected app version")
gradle.write_text(g.replace('versionCode = 217', 'versionCode = 218', 1).replace('versionName = "0.05.75"', 'versionName = "0.05.76"', 1), encoding="utf-8")

readme = root / "README.md"
lines = readme.read_text(encoding="utf-8").splitlines(keepends=True)
if not lines or not lines[0].startswith("# SmartphoneAdvisor — "):
    raise SystemExit("Unexpected README header")
lines[0] = "# SmartphoneAdvisor — 0.05.76更新記録\n"
lines.insert(1, "- versionName 0.05.76 / versionCode 218。既存REDMAGIC 12 Proを重複登録せず、公式SoC・CPU・メモリ/ストレージ規格・冷却機構・背面/前面レンズ・充電条件を拡充。旧価格履歴を保持して公式通常価格の再確認行を追加。未確認の3.5mm端子は非対応断定を解除。\n")
readme.write_text("".join(lines), encoding="utf-8")

test75 = root / "tools/test_camera_lens_schema_0_05_75.py"
t = test75.read_text(encoding="utf-8").replace("versionCode = 217", "versionCode = 218").replace('versionName = "0.05.75"', 'versionName = "0.05.76"').replace("SmartphoneAdvisor 0.05.75; 2027-01-01", "SmartphoneAdvisor 0.05.76; 2027-01-02")
test75.write_text(t, encoding="utf-8")

runtime_path = "app/src/androidTest/java/jp/smartphoneadvisor/app/data/CatalogExpansionBackfillRuntimeTest.kt"
anchor = "    @Test fun existingArrowsAlpha2VariantReceivesUpdatedOfficialSpecsWithoutDuplicatePrices() = runBlocking {"
runtime_test = '''    @Test fun redmagic12ProStoresVerifiedComputeAndThreeCameraLensesForEveryVariant() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        try {
            CatalogExpansion.ensureExpanded(database)
            CatalogExpansion.ensureExpanded(database)
            val db = database.openHelper.readableDatabase
            val variants = db.query("SELECT dv.id, dv.storageGb FROM device_variant dv JOIN smartphone_model m ON m.id=dv.modelId JOIN manufacturer mf ON mf.id=m.manufacturerId WHERE mf.name='REDMAGIC' AND m.modelName='REDMAGIC 12 Pro' ORDER BY dv.storageGb")
            variants.use {
                val capacities = mutableListOf<Int>()
                while (it.moveToNext()) {
                    val id = it.getLong(0)
                    capacities += it.getInt(1)
                    val compute = db.query("SELECT socName,fabricationProcessNm,cpuMaxClockMhz,ramType,storageType,coolingSystem FROM compute_specs WHERE deviceVariantId=?", arrayOf(id.toString()))
                    compute.use { c ->
                        assertTrue(c.moveToFirst())
                        assertEquals("Snapdragon 8 Elite Extreme Gen 6", c.getString(0))
                        assertEquals(2.0, c.getDouble(1), 0.0)
                        assertEquals(5000, c.getInt(2))
                        assertEquals("LPDDR5X Ultra Pro", c.getString(3))
                        assertEquals("UFS 4.1 Pro", c.getString(4))
                        assertTrue(c.getString(5).contains("25,500rpm"))
                    }
                    val lenses = db.query("SELECT COUNT(*) FROM camera_lens WHERE deviceVariantId=?", arrayOf(id.toString()))
                    lenses.use { c -> assertTrue(c.moveToFirst()); assertEquals(3, c.getInt(0)) }
                }
                assertEquals(listOf(256, 512, 1024), capacities)
            }
        } finally { database.close() }
    }

'''
replace_once(runtime_path, anchor, runtime_test + anchor)

test_name = "test_redmagic_12_pro_specs_0_05_76.py"
test_content = '''from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
catalog = json.loads((ROOT / "app/src/main/assets/phones.json").read_text(encoding="utf-8"))
phones = [p for p in catalog["phones"] if p.get("model") == "REDMAGIC 12 Pro"]
assert len(phones) == 1
phone = phones[0]
assert len(phone["variants"]) == 3
expected = {256: 179800, 512: 199800, 1024: 234800}
for variant in phone["variants"]:
    storage = variant["storageGb"]
    assert storage in expected
    sales = [s for s in variant["sales"] if s.get("channel") == "SIM_FREE"]
    assert len(sales) == 1
    options = sales[0]["priceOptions"]
    assert any(p.get("checkedAt") == "2026-12-22" for p in options)
    current = [p for p in options if p.get("checkedAt") == "2027-01-02"]
    assert current and all(p["priceYen"] == expected[storage] for p in current)
    assert all(p["sourceUrl"] == "https://jp.redmagic.gg/blogs/product-information/redmagic-12-pro" for p in current)
source = (ROOT / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
record = source.split('Record("REDMAGIC", "REDMAGIC", "REDMAGIC 12 Pro"', 1)[1].split('Record("REDMAGIC", "REDMAGIC", "REDMAGIC 11 Pro"', 1)[0]
for token in ["Snapdragon 8 Elite Extreme Gen 6", "LPDDR5X Ultra Pro", "UFS 4.1 Pro", "25,500rpm", "背面メイン（広角）", "背面超広角", "前面（画面下）", "F1.89", "F2.2", "F2.0"]:
    assert token in record, token
assert "headphone = SupportStatus.UNKNOWN" in record
gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionCode = 218' in gradle and 'versionName = "0.05.76"' in gradle
assert catalog["generatedFrom"] == "SmartphoneAdvisor 0.05.76; 2027-01-02"
print("REDMAGIC 12 Pro normalized specs, price-history preservation and source attribution: PASS")
'''
(root / "tools" / test_name).write_text(test_content, encoding="utf-8")
manifest_path = root / "tools/current_regression_manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
if test_name not in manifest["tests"]:
    manifest["tests"].append(test_name)
    manifest["tests"].sort()
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

audit = root / "AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md"
audit_text = audit.read_text(encoding="utf-8")
digest = hashlib.sha256(catalog_path.read_bytes()).hexdigest()
audit_text, n = re.subn(r"(?m)^- phones\.json SHA-256：\x60[0-9a-f]+\x60$", f"- phones.json SHA-256：{chr(96)}{digest}{chr(96)}", audit_text)
if n != 1:
    raise SystemExit(f"Expected one catalog SHA in audit, got {n}")
audit.write_text(audit_text, encoding="utf-8")
subprocess.run([sys.executable, str(root / "tools/audit_price_gap_followup_0_04_96.py")], cwd=root, check=True)
print(f"0.05.76 REDMAGIC 12 Pro enrichment applied; appended {added} dated price observations; phones.json SHA-256 {digest}")
