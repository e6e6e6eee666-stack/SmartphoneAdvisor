from pathlib import Path
root = Path(__file__).resolve().parents[1]
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
catalog = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
phones = (root / "app/src/main/assets/phones.json").read_text(encoding="utf-8")
assert 'versionCode = 216' in gradle
assert 'versionName = "0.05.74"' in gradle
assert "SmartphoneAdvisor 0.05.74; 2027-01-01" in phones
start = catalog.index('Record("Samsung", "Galaxy S", "Galaxy S26+"')
next_record = catalog.find('\n        Record(', start + 1)
record = catalog[start:next_record if next_record >= 0 else len(catalog)]
assert record.rstrip().endswith('),'), 'Galaxy S26+ Record must remain comma-separated in records list'
for token in (
    'Variant(256, 12), Variant(512, 12)',
    'PhysicalTemplate(158.4, 75.8, 7.3, 190.0',
    'DisplayTemplate(6.7, "3120 x 1440", "Dynamic AMOLED 2X", 120',
    'CameraTemplate(50.0, 12.0, 10.0, 12.0',
    'BatteryTemplate(4900, 45, SupportStatus.SUPPORTED',
    'ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7',
    'SoftwareTemplate("Android 16 at launch; Android 17 manual dated 2026-10-16", 7, "2033-02-28"',
    'ComputeTemplate("Snapdragon 8 Elite Gen 5 for Galaxy", null, "Octa-core; 4.74GHz + 3.6GHz", 4740',
    'headphone = SupportStatus.NOT_SUPPORTED',
    'wireless = SupportStatus.SUPPORTED',
    'Samsung claims approximately 29% better thermal performance vs Galaxy S25',
):
    assert token in record, f"Galaxy S26+ record missing: {token}"
assert 'db.phoneDao().getComputeSpecs(variantId) == null' in catalog
assert 'db.phoneDao().insertComputeSpecs(listOf(ComputeSpecsEntity(' in catalog
assert (root / "AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md").is_file()
print("0.05.74 Galaxy S26+ official specification coverage: PASS")
