from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
catalog = (root / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt").read_text(encoding="utf-8")
phones = (root / "app/src/main/assets/phones.json").read_text(encoding="utf-8")

assert 'versionCode = 215' in gradle
assert 'versionName = "0.05.73"' in gradle
assert "SmartphoneAdvisor 0.05.73; 2027-01-01" in phones

start = catalog.index('Record("Motorola", "signature", "motorola signature"')
next_record = catalog.find('\\n        Record(', start + 1)
end = next_record if next_record >= 0 else len(catalog)
record = catalog[start:end]
for token in (
    'PhysicalTemplate(162.1, 76.4, 6.99, 186.0',
    'DisplayTemplate(6.8, "2780 x 1264", "Extreme AMOLED", 165',
    'CameraTemplate(50.0, 50.0, 50.0, 50.0',
    'BatteryTemplate(5200, 90, SupportStatus.SUPPORTED',
    'ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7", "Bluetooth 6"',
    'SoftwareTemplate("Android 16", 7, "最大7年間"',
    'ComputeTemplate("Snapdragon 8 Gen 5", 3.0',
    'fingerprint = SupportStatus.SUPPORTED',
):
    assert token in record, f"motorola signature record missing: {token}"

assert 'data class ComputeTemplate(' in catalog
assert 'db.phoneDao().getComputeSpecs(variantId) == null' in catalog
assert 'db.phoneDao().insertComputeSpecs(listOf(ComputeSpecsEntity(' in catalog
assert 'sourceUrl = p.sourceUrl' in catalog
assert 'checkedAt = p.checkedAt' in catalog
print("0.05.73 motorola signature official specification coverage: PASS")
