#!/usr/bin/env python3
"""Apply the evidence-backed motorola signature specification completion for 0.05.73."""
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
        raise SystemExit("usage: apply_0_05_73_motorola_signature_specs.py ANDROID_PROJECT_DIR")
    project = Path(sys.argv[1]).resolve()
    repo = Path(__file__).resolve().parents[1]
    gradle = project / "app/build.gradle.kts"
    catalog = project / "app/src/main/java/jp/smartphoneadvisor/app/data/CatalogExpansion.kt"
    phones = project / "app/src/main/assets/phones.json"
    for path in (gradle, catalog, phones):
        if not path.is_file():
            raise SystemExit(f"Required source file missing: {path}")

    g = gradle.read_text(encoding="utf-8")
    g = replace_once(g, 'versionCode = 214', 'versionCode = 215', "versionCode")
    g = replace_once(g, 'versionName = "0.05.72"', 'versionName = "0.05.73"', "versionName")
    gradle.write_text(g, encoding="utf-8")

    s = catalog.read_text(encoding="utf-8")
    s = replace_once(
        s,
        '        val software: SoftwareTemplate? = null\n    )',
        '        val software: SoftwareTemplate? = null,\n        val compute: ComputeTemplate? = null\n    )',
        "Record compute template field",
    )
    s = replace_once(
        s,
        '    data class SoftwareTemplate(val os: String?, val years: Int?, val security: String?, val source: String)\n',
        '    data class SoftwareTemplate(val os: String?, val years: Int?, val security: String?, val source: String)\n'
        '    data class ComputeTemplate(\n'
        '        val socName: String?, val fabricationProcessNm: Double?, val cpuCoreConfiguration: String?,\n'
        '        val cpuMaxClockMhz: Int?, val gpuName: String?, val ramType: String?, val storageType: String?,\n'
        '        val coolingSystem: String?, val sourceUrl: String?, val checkedAt: Long?\n'
        '    )\n',
        "ComputeTemplate declaration",
    )
    old_record = '''        Record("Motorola", "signature", "motorola signature", "ANDROID", 2026, listOf(Variant(256, 12)),
            osaifu = SupportStatus.SUPPORTED, waterproof = SupportStatus.SUPPORTED, wireless = SupportStatus.SUPPORTED,
            batterySpecs = BatteryTemplate(5200, 90, SupportStatus.SUPPORTED, null, "モトローラ公式（Qi 15W対応）"))'''
    new_record = '''        Record("Motorola", "signature", "motorola signature", "ANDROID", 2026, listOf(Variant(256, 12)),
            osaifu = SupportStatus.SUPPORTED, waterproof = SupportStatus.SUPPORTED, wireless = SupportStatus.SUPPORTED,
            fingerprint = SupportStatus.SUPPORTED,
            physical = PhysicalTemplate(162.1, 76.4, 6.99, 186.0, "https://www.motorola.co.jp/products/signature/specs/"),
            display = DisplayTemplate(6.8, "2780 x 1264", "Extreme AMOLED", 165, "https://www.motorola.co.jp/products/signature/specs/"),
            cameraSpecs = CameraTemplate(50.0, 50.0, 50.0, 50.0, "8K Dolby Vision 30fps; 4K Dolby Vision 60/30fps; front 4K", "Main OIS; periscope telephoto OIS; adaptive stabilization", "https://www.motorola.co.jp/products/signature/specs/"),
            batterySpecs = BatteryTemplate(5200, 90, SupportStatus.SUPPORTED, "15W Qi wireless; 10W wireless reverse; 5W wired reverse", "https://www.motorola.co.jp/products/signature/specs/"),
            connectivity = ConnectivityTemplate(SupportStatus.SUPPORTED, 2, SupportStatus.SUPPORTED, "Wi-Fi 7", "Bluetooth 6", "https://www.motorola.co.jp/products/signature/specs/"),
            software = SoftwareTemplate("Android 16", 7, "最大7年間", "https://www.motorola.co.jp/products/signature/specs/"),
            compute = ComputeTemplate("Snapdragon 8 Gen 5", 3.0, null, 3800, null, null, null,
                "ArcticMesh Cooling System: copper mesh + liquid metal + 6,002mm² vapor chamber",
                "https://www.motorola.co.jp/products/signature/specs/", 1798729200000L))'''
    s = replace_once(s, old_record, new_record, "motorola signature record")
    anchor = '''                record.software?.let { p -> db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source))); db.phoneDao().backfillSoftwareSpecs(variantId, p.os, p.years, p.security, p.source) }
                    ?: db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(deviceVariantId = variantId)))

                db.phoneDao().backfillRecommendationAttributes('''
    replacement = '''                record.software?.let { p -> db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(0, variantId, p.os, p.years, p.security, p.source))); db.phoneDao().backfillSoftwareSpecs(variantId, p.os, p.years, p.security, p.source) }
                    ?: db.phoneDao().insertSoftwareSpecs(listOf(SoftwareSpecsEntity(deviceVariantId = variantId)))
                record.compute?.let { p ->
                    if (db.phoneDao().getComputeSpecs(variantId) == null) {
                        db.phoneDao().insertComputeSpecs(listOf(ComputeSpecsEntity(
                            deviceVariantId = variantId,
                            socName = p.socName,
                            fabricationProcessNm = p.fabricationProcessNm,
                            cpuCoreConfiguration = p.cpuCoreConfiguration,
                            cpuMaxClockMhz = p.cpuMaxClockMhz,
                            gpuName = p.gpuName,
                            ramType = p.ramType,
                            storageType = p.storageType,
                            coolingSystem = p.coolingSystem,
                            sourceUrl = p.sourceUrl,
                            checkedAt = p.checkedAt
                        )))
                    }
                }

                db.phoneDao().backfillRecommendationAttributes('''
    s = replace_once(s, anchor, replacement, "Compute specs insertion mapping")
    catalog.write_text(s, encoding="utf-8")

    p = phones.read_text(encoding="utf-8")
    p = replace_once(p, "SmartphoneAdvisor 0.05.72; 2027-01-01", "SmartphoneAdvisor 0.05.73; 2027-01-01", "catalog generatedFrom")
    phones.write_text(p, encoding="utf-8")

    # Rebuild catalog-derived price-gap snapshots after changing phones.json metadata.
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
    summary = re.sub(r"(?m)^- 2026年モデル：\\d+件$", f"- 2026年モデル：{sum(1 for row in gap_rows if str(row['releaseYear']) == '2026')}件", summary)
    summary = re.sub(r"(?m)^- 全年：\\d+件$", f"- 全年：{len(gap_rows)}件", summary)
    summary = re.sub(r"(?m)^- phones.json SHA-256：`[0-9a-f]+`$", f"- phones.json SHA-256：`{digest}`", summary)
    summary_path.write_text(summary, encoding="utf-8")
    subprocess.run(["python3", "tools/audit_price_gap_followup_0_04_96.py"], cwd=project, check=True)

    for rel in (
        "tools/test_catalog_expansion_motorola_signature_0_05_73.py",
        "docs/MOTOROLA_SIGNATURE_OFFICIAL_SPEC_CAPTURE_0.05.73_2027-01-01.md",
    ):
        src = repo / rel
        if not src.is_file():
            raise SystemExit(f"Patch support file missing: {src}")
        dst = project / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    print("Prepared 0.05.73: completed motorola signature official spec blocks and added ComputeSpecsEntity mapping.")

if __name__ == "__main__":
    main()
