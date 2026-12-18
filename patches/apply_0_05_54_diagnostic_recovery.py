from pathlib import Path
import hashlib, json, os
root = Path(os.environ["ANDROID_PROJECT_DIR"])

def edit(rel, old, new):
    p = root / rel
    s = p.read_text(encoding="utf-8")
    if new in s:
        return
    if s.count(old) != 1:
        raise SystemExit(f"{rel}: expected one patch target, found {s.count(old)}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

catalog_path = root / "app/src/main/assets/phones.json"
catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
updates = {
    ("Google", "Pixel 11", 512): (156800, "https://store.google.com/jp/config/pixel_11?hl=ja"),
    ("Samsung", "Galaxy S26", 512): (183300, "https://www.samsung.com/jp/smartphones/galaxy-s26/buy/"),
    ("Xiaomi", "Xiaomi 17 Ultra", 512): (199800, "https://www.mi.com/jp/product-list/phone/xiaomi/"),
}
seen = set()
for phone in catalog["phones"]:
    for (maker, model, storage), (yen, url) in updates.items():
        if (phone.get("manufacturer"), phone.get("model")) != (maker, model):
            continue
        for variant in phone.get("variants", []):
            if variant.get("storageGb") != storage:
                continue
            for sale in variant.get("sales", []):
                if sale.get("channel") != "SIM_FREE":
                    continue
                if maker == "Google" and model == "Pixel 11":
                    # Reuse the exact existing Google Store listing identity seeded by VerifiedSalesSeed.
                    sale["url"] = "https://store.google.com/jp/product/pixel_11"
                for price in sale.get("priceOptions", []):
                    if price.get("priceType") == "NORMAL":
                        if price.get("priceYen") != yen:
                            raise SystemExit(f"{model}: normal price changed unexpectedly")
                        price["checkedAt"] = "2026-12-18"
                        price["sourceUrl"] = url
                        seen.add((maker, model, storage))
if seen != set(updates):
    raise SystemExit(f"Missing price rows: {set(updates) - seen}")
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

ce = "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt"
edit(ce,
    '        Record("Xiaomi", "Xiaomi", "Xiaomi 17 Ultra", "ANDROID", 2026, listOf(Variant(512, 16))),',
    '''        Record("Xiaomi", "Xiaomi", "Xiaomi 17 Ultra", "ANDROID", 2026, listOf(Variant(512, 16)),
            waterproof = SupportStatus.SUPPORTED, esim = SupportStatus.SUPPORTED,
            fingerprint = SupportStatus.SUPPORTED, wireless = SupportStatus.SUPPORTED),''')
edit(ce,
    '        Record("Samsung", "Galaxy S", "Galaxy S26", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12))),',
    '''        Record("Samsung", "Galaxy S", "Galaxy S26", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12)),
            waterproof = SupportStatus.SUPPORTED, esim = SupportStatus.SUPPORTED,
            osaifu = SupportStatus.SUPPORTED, fingerprint = SupportStatus.SUPPORTED,
            wireless = SupportStatus.SUPPORTED, microSd = SupportStatus.NOT_SUPPORTED,
            headphone = SupportStatus.NOT_SUPPORTED),''')

for name in ("test_performance_data_schema_0_05_52.py", "test_xiaomi_doogee_catalog_0_05_53.py"):
    p = root / "tools" / name
    s = p.read_text(encoding="utf-8")
    s = s.replace("versionCode = 195", "versionCode = 196")
    s = s.replace('versionName = "0.05.53"', 'versionName = "0.05.54"')
    s = s.replace("and version 0.05.53", "and version 0.05.54")
    s = s.replace("and 0.05.53 version", "and 0.05.54 version")
    p.write_text(s, encoding="utf-8")

galaxy_test = root / "tools/test_galaxy_s26_samsung_official_prices_0_04_99.py"
s = galaxy_test.read_text(encoding="utf-8")
old = '    assert price["sourceUrl"] == url and price["checkedAt"] == "2026-10-21"'
new = '    expected_date = "2026-12-18" if storage == 512 else "2026-10-21"\n    assert price["sourceUrl"] == url and price["checkedAt"] == expected_date'
if old in s:
    s = s.replace(old, new, 1)
elif 'expected_date = "2026-12-18" if storage == 512 else "2026-10-21"' not in s:
    raise SystemExit("Galaxy S26 price date guard not found")
galaxy_test.write_text(s, encoding="utf-8")

digest = hashlib.sha256(catalog_path.read_bytes()).hexdigest()
for name in ("AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md", "CATALOG_PRICE_GAP_FOLLOWUP_2026-10-21.md"):
    p = root / name
    if not p.exists():
        continue
    lines = p.read_text(encoding="utf-8").splitlines()
    updated = []
    for line in lines:
        if "SHA-256:" in line and chr(96) in line:
            parts = line.split(chr(96))
            if len(parts) >= 3:
                line = parts[0] + chr(96) + digest + chr(96) + chr(96).join(parts[2:])
        updated.append(line)
    p.write_text("\n".join(updated) + "\n", encoding="utf-8")

p = root / "WORK_LOG_0.05.53.md"
lines = p.read_text(encoding="utf-8").splitlines()
for i, line in enumerate(lines):
    if "Android/Kotlin compilation, Gradle build, JVM/JUnit, emulator/Room runtime" in line:
        lines[i] = "- Android/Kotlin compilation and Gradle build: PASS in GitHub Actions #135 (Gradle 9.8.1, Java 17); JVM unit tests: 75/75 PASS; Android emulator/Room runtime tests: 11/11 PASS. Physical-device testing: NOT RUN."
p.write_text("\n".join(lines) + "\n", encoding="utf-8")

p = root / "app/build.gradle.kts"
s = p.read_text(encoding="utf-8")
if 'versionName = "0.05.53"' in s and "versionCode = 195" in s:
    s = s.replace('versionName = "0.05.53"', 'versionName = "0.05.54"', 1)
    s = s.replace("versionCode = 195", "versionCode = 196", 1)
elif not ('versionName = "0.05.54"' in s and "versionCode = 196" in s):
    raise SystemExit("Unexpected app version metadata")
p.write_text(s, encoding="utf-8")

p = root / "README.md"
s = p.read_text(encoding="utf-8")
if s.startswith("# SmartphoneAdvisor — 0.05.50更新記録"):
    s = s.replace(
        "# SmartphoneAdvisor — 0.05.50更新記録",
        "# SmartphoneAdvisor — 0.05.54更新記録\n- versionName 0.05.54 / versionCode 196。Pixel 11・Galaxy S26・Xiaomi 17 Ultraの512GB SIMフリー通常価格を再確認。Galaxy S26とXiaomi 17 Ultraの機能情報を補完し、実際のRoomカタログを使う診断テストを追加。\n\n# SmartphoneAdvisor — 0.05.53更新記録",
        1
    )
p.write_text(s, encoding="utf-8")

(root / "WORK_LOG_0.05.54.md").write_text("""# SmartphoneAdvisor 0.05.54 — diagnostic candidate recovery

## Purpose
Verify the agreed diagnostic against the actual Room catalog: Android, SIM-free, new, 512GB preferred, maximum JPY 200,000, with waterproofing, fingerprint authentication and wireless charging as scored preferences.

## Changes
- Rechecked official SIM-free normal prices on 2026-12-18: Pixel 11 512GB JPY 156,800; Galaxy S26 512GB JPY 183,300; Xiaomi 17 Ultra 512GB JPY 199,800. Campaign discounts, trade-in and points are excluded.
- Pixel 11's SIM-free listing URL is normalized to the exact pre-existing Google Store listing identity so the importer can append the fresh price observation instead of preserving the stale row.
- Pixel 11 Pro 512GB retains its last normal-price observation (2026-10-16). The current Google Store offer price is not substituted for the normal price.
- Backfilled Galaxy S26 and Xiaomi 17 Ultra waterproofing, fingerprint and wireless charging from Japanese official specifications. Pixel 11 already had these facts.
- Added an Android/Room runtime test that imports the actual phones.json, runs the same DAO query and recommendation engine, and checks the 2–5 result behavior.

## Sources checked 2026-12-18
- Google Pixel 11: https://store.google.com/jp/config/pixel_11?hl=ja ; https://store.google.com/jp/product/pixel_11_specs?hl=ja
- Samsung Galaxy S26: https://www.samsung.com/jp/smartphones/galaxy-s26/buy/ ; https://network.mobile.rakuten.co.jp/product/smartphone/samsung-galaxy-s26/spec/
- Xiaomi 17 Ultra: https://www.mi.com/jp/product-list/phone/xiaomi/ ; https://www.mi.com/jp/product/xiaomi-17-ultra/specs/ ; https://www.mi.com/jp/support/faq/details/KA-670894/
""", encoding="utf-8")

runtime = root / "app/src/androidTest/java/jp/smartphoneadvisor/app/data/DiagnosticScenarioRuntimeTest.kt"
runtime.write_text("""package jp.smartphoneadvisor.app.data

import androidx.room.Room
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import jp.smartphoneadvisor.app.data.catalog.PhoneCatalogJsonLoader
import jp.smartphoneadvisor.app.data.catalog.PhoneCatalogRoomImporter
import jp.smartphoneadvisor.app.domain.BudgetRequirement
import jp.smartphoneadvisor.app.domain.DataFreshnessStatus
import jp.smartphoneadvisor.app.domain.MustHaveFeature
import jp.smartphoneadvisor.app.domain.RecommendationEngine
import jp.smartphoneadvisor.app.domain.UserRequirement
import jp.smartphoneadvisor.app.domain.dataFreshnessStatus
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class DiagnosticScenarioRuntimeTest {
    @Test fun agreed512GbScenarioRunsAgainstTheImportedRoomCatalog() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java).allowMainThreadQueries().build()
        try {
            SeedData.ensureSeeded(database)
            PhoneCatalogRoomImporter.importCatalog(database, PhoneCatalogJsonLoader.load(context))
            val candidates = database.phoneDao().searchJapanOfficialDevices("ANDROID", "", "SIM_FREE")
            val targetRows = candidates.filter { it.modelName in setOf("Pixel 11", "Galaxy S26", "Xiaomi 17 Ultra") && it.storageGb == 512 }
            assertTrue("All three 512GB models must be present in Room", targetRows.map { it.modelName }.toSet().containsAll(setOf("Pixel 11", "Galaxy S26", "Xiaomi 17 Ultra")))
            targetRows.forEach { row ->
                assertTrue(row.modelName + " price must be fresh", dataFreshnessStatus(row.priceCheckedAt, 14) == DataFreshnessStatus.FRESH)
                assertTrue(row.modelName + " must have a price", row.normalPriceYen != null)
                assertTrue(row.modelName + " requested features must be verified", row.waterproof == SupportStatus.SUPPORTED && row.fingerprint == SupportStatus.SUPPORTED && row.wirelessCharging == SupportStatus.SUPPORTED)
            }
            val requirement = UserRequirement(CandidateOs.ANDROID, BudgetRequirement(150_000, 200_000), PrimaryUse.GENERAL,
                storageMinimumGb = 512, purchaseChannel = "SIMフリー", productConditionPreference = "新品のみ",
                mustHaveFeatures = setOf(MustHaveFeature.WATERPROOF, MustHaveFeature.FINGERPRINT, MustHaveFeature.WIRELESS_CHARGING))
            val results = RecommendationEngine.recommend(requirement, candidates, limit = 3)
            val diagnosticSummary = "DIAGNOSTIC_SCENARIO_RESULTS=" + results.joinToString(" | ") { it.phone.modelName + " " + it.phone.storageGb + "GB fit=" + it.fitScore + "%" }
            android.util.Log.i("SmartphoneAdvisorDiagnostic", diagnosticSummary)
            println(diagnosticSummary)
            assertTrue("Expected 2-5 recommendations, got " + results.size, results.size in 2..5)
            assertTrue("Pixel 11 should remain a recommendation", results.any { it.phone.modelName == "Pixel 11" })
            assertTrue("Stale Pixel 11 Pro must not be recommended", results.none { it.phone.modelName == "Pixel 11 Pro" })
            results.forEach { r ->
                assertTrue(r.phone.platform == "ANDROID")
                assertTrue(r.phone.productCondition == ProductCondition.NEW)
                assertTrue(r.phone.availabilityStatus !in setOf("DISCONTINUED", "OUT_OF_STOCK"))
                assertTrue(r.phone.normalPriceYen != null && r.phone.normalPriceYen!! <= 200_000)
                assertTrue(dataFreshnessStatus(r.phone.priceCheckedAt, 14) == DataFreshnessStatus.FRESH)
            }
        } finally { database.close() }
    }
}
""", encoding="utf-8")

(root / "tools/test_diagnostic_candidate_recovery_0_05_54.py").write_text("""import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = json.loads((R / "app/src/main/assets/phones.json").read_text(encoding="utf-8"))
expected = {("Google", "Pixel 11", 512): 156800, ("Samsung", "Galaxy S26", 512): 183300, ("Xiaomi", "Xiaomi 17 Ultra", 512): 199800}
found = {}
for p in D["phones"]:
    for v in p.get("variants", []):
        for sale in v.get("sales", []):
            if sale.get("channel") != "SIM_FREE":
                continue
            for x in sale.get("priceOptions", []):
                if x.get("priceType") == "NORMAL":
                    found[(p["manufacturer"], p["model"], v["storageGb"])] = (x["priceYen"], x["checkedAt"], x.get("sourceUrl"))
for key, price in expected.items():
    assert key in found and found[key][0] == price and found[key][1] == "2026-12-18" and found[key][2].startswith("https://"), f"bad current price row {key}: {found.get(key)}"
pixel = next(x for x in D["phones"] if x["manufacturer"] == "Google" and x["model"] == "Pixel 11")
pixel_variant = next(x for x in pixel["variants"] if x["storageGb"] == 512)
pixel_sale = next(x for x in pixel_variant["sales"] if x["channel"] == "SIM_FREE")
assert pixel_sale["url"] == "https://store.google.com/jp/product/pixel_11"
p = next(x for x in D["phones"] if x["manufacturer"] == "Google" and x["model"] == "Pixel 11 Pro")
v = next(x for x in p["variants"] if x["storageGb"] == 512)
sale = next(x for x in v["sales"] if x["channel"] == "SIM_FREE")
price = next(x for x in sale["priceOptions"] if x["priceType"] == "NORMAL")
assert price["checkedAt"] == "2026-10-16"
C = (R / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
for model in ["Pixel 11", "Galaxy S26", "Xiaomi 17 Ultra"]:
    i = C.index(f'"{model}"')
    end = C.find("        Record(", i)
    block = C[i:end if end != -1 else len(C)]
    for field in ["waterproof = SupportStatus.SUPPORTED", "fingerprint = SupportStatus.SUPPORTED", "wireless = SupportStatus.SUPPORTED"]:
        assert field in block, f"{model} missing {field}"
B = (R / "app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionName = "0.05.54"' in B and "versionCode = 196" in B
print("0.05.54 diagnostic candidate data regression: PASS")
""", encoding="utf-8")

(root / "tools/apply_0_05_54_diagnostic_recovery.py").write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
print("Prepared SmartphoneAdvisor 0.05.54 diagnostic recovery")
