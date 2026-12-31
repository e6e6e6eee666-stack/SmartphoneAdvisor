#!/usr/bin/env python3
"""Apply evidence-backed Japan Galaxy S26+ specifications for SmartphoneAdvisor 0.05.74."""
from __future__ import annotations
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    return text.replace(old, new, 1)

def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: apply_0_05_74_galaxy_s26_plus_specs.py ANDROID_PROJECT_DIR")
    project = Path(sys.argv[1]).resolve()
    repo = Path(__file__).resolve().parents[1]
    gradle = project / "app/build.gradle.kts"
    catalog = project / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt"
    phones = project / "app/src/main/assets/phones.json"
    for path in (gradle, catalog, phones):
        if not path.is_file():
            raise SystemExit(f"Required source file missing: {path}")

    g = gradle.read_text(encoding="utf-8")
    g = replace_once(g, 'versionCode = 215', 'versionCode = 216', "versionCode")
    g = replace_once(g, 'versionName = "0.05.73"', 'versionName = "0.05.74"', "versionName")
    gradle.write_text(g, encoding="utf-8")

    s = catalog.read_text(encoding="utf-8")
    old_record = '''        Record("Samsung", "Galaxy S", "Galaxy S26+", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12))),'''
    new_record = '''        Record("Samsung", "Galaxy S", "Galaxy S26+", "ANDROID", 2026, listOf(Variant(256, 12), Variant(512, 12)),
            osaifu = SupportStatus.SUPPORTED, waterproof = SupportStatus.SUPPORTED, esim = SupportStatus.SUPPORTED,
            fingerprint = SupportStatus.SUPPORTED, wireless = SupportStatus.SUPPORTED, headphone = SupportStatus.NOT_SUPPORTED,
            physical = PhysicalTemplate(158.4, 75.8, 7.3, 190.0, "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            display = DisplayTemplate(6.7, "3120 x 1440", "Dynamic AMOLED 2X", 120, "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            cameraSpecs = CameraTemplate(50.0, 12.0, 10.0, 12.0, "UHD 8K (7680 x 4320) 30fps; slow motion FHD 240/120fps and UHD 120fps", "OIS supported on main rear camera", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            batterySpecs = BatteryTemplate(4900, 45, SupportStatus.SUPPORTED, "Video playback up to 31h; 45W wired charge about 69% in 30min under Samsung test conditions; Qi2 wireless charging supported (maximum output not confirmed in JP support source)", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7 (802.11a/b/g/n/ac/ax/be; 2.4/5/6GHz)", "Bluetooth 6.0", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            software = SoftwareTemplate("Android 16 at launch; Android 17 manual dated 2026-10-16", 7, "2033-02-28", "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/"),
            compute = ComputeTemplate("Snapdragon 8 Elite Gen 5 for Galaxy", null, "Octa-core; 4.74GHz + 3.6GHz", 4740, null, null, null,
                "New vapor chamber; Samsung claims approximately 29% better thermal performance vs Galaxy S25",
                "https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/", 1798729200000L)),'''
    s = replace_once(s, old_record, new_record, "Galaxy S26+ record")
    catalog.write_text(s, encoding="utf-8")

    p = phones.read_text(encoding="utf-8")
    p = replace_once(p, "SmartphoneAdvisor 0.05.73; 2027-01-01", "SmartphoneAdvisor 0.05.74; 2027-01-01", "catalog generatedFrom")
    phones.write_text(p, encoding="utf-8")

    # Regenerate catalog-derived price-gap snapshots after changing phones.json metadata.
    catalog_data = json.loads(phones.read_text(encoding="utf-8"))
    catalog_raw = phones.read_bytes()
    gap_rows = []
    for phone in catalog_data["phones"]:
        for variant in phone.get("variants", []):
            for sale in variant.get("sales", []):
                if sale.get("priceOptions"):
                    continue
                gap_rows.append({
                    "releaseYear": phone.get("releaseYear", ""),
                    "manufacturer": phone.get("manufacturer", ""),
                    "model": phone.get("model", ""),
                    "storageGb": variant.get("storageGb", ""),
                    "channel": sale.get("channel", ""),
                    "retailer": sale.get("retailer", ""),
                    "availability": sale.get("availability", ""),
                    "salesUrl": sale.get("url", ""),
                })
    gap_csv = project / "CATALOG_PRICE_GAP_AUDIT_2026-12-10.csv"
    fields = ["releaseYear", "manufacturer", "model", "storageGb", "channel", "retailer", "availability", "salesUrl"]
    with gap_csv.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(gap_rows)
    summary_path = project / "AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md"
    summary = summary_path.read_text(encoding="utf-8")
    digest = hashlib.sha256(catalog_raw).hexdigest()
    summary = re.sub(r"(?m)^- 2026年モデル：\d+件$", f"- 2026年モデル：{sum(1 for row in gap_rows if str(row['releaseYear']) == '2026')}件", summary)
    summary = re.sub(r"(?m)^- 全年：\d+件$", f"- 全年：{len(gap_rows)}件", summary)
    summary = re.sub(r"(?m)^- phones.json SHA-256：`[0-9a-f]+`$", f"- phones.json SHA-256：`{digest}`", summary)
    summary_path.write_text(summary, encoding="utf-8")
    subprocess.run(["python3", "tools/audit_price_gap_followup_0_04_96.py"], cwd=project, check=True)

    for rel in (
        "tools/test_catalog_expansion_galaxy_s26_plus_0_05_74.py",
        "docs/GALAXY_S26_PLUS_OFFICIAL_SPEC_CAPTURE_0.05.74_2027-01-01.md",
    ):
        src = repo / rel
        if not src.is_file():
            raise SystemExit(f"Patch support file missing: {src}")
        dst = project / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    print("Prepared 0.05.74: completed Galaxy S26+ Japan official specifications using the existing ComputeSpecsEntity mapping.")

if __name__ == "__main__":
    main()
