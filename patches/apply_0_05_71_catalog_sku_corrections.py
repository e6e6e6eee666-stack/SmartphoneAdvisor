#!/usr/bin/env python3
"""Apply evidence-backed Japan SKU and normal-price corrections for 0.05.71."""
from __future__ import annotations
import json
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
catalog_path = root / "app/src/main/assets/phones.json"
gradle_path = root / "app/build.gradle.kts"
if not catalog_path.is_file() or not gradle_path.is_file():
    raise SystemExit("Expected Android project files are missing")

gradle = gradle_path.read_text(encoding="utf-8")
if 'versionCode = 212' not in gradle or 'versionName = "0.05.70"' not in gradle:
    raise SystemExit("Expected SmartphoneAdvisor 0.05.70 / versionCode 212; refusing unsafe patch")

catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
phones = catalog.get("phones")
if not isinstance(phones, list):
    raise SystemExit("phones.json schema mismatch")

def model(model_id):
    matches = [p for p in phones if p.get("id") == model_id]
    if len(matches) != 1:
        raise SystemExit(f"Expected exactly one model {model_id}; found {len(matches)}")
    return matches[0]

def variant(phone, ram, storage):
    matches = [v for v in phone.get("variants", []) if v.get("ramGb") == ram and v.get("storageGb") == storage]
    if len(matches) != 1:
        raise SystemExit(f"Expected one {phone.get('model')} {ram}GB/{storage}GB variant; found {len(matches)}")
    return matches[0]

def price_option(price, source, conditions):
    return {"color": "全色共通", "priceYen": price, "priceType": "NORMAL",
            "conditions": conditions, "sourceUrl": source, "checkedAt": "2027-01-01"}

# arrows Alpha F-51F is officially 12GB/512GB, not 12GB/256GB.
arrows = model("FCNT:arrows Alpha:2025")
a256 = variant(arrows, 12, 256)
a512 = variant(arrows, 12, 512)
docomo_url = "https://www.docomo.ne.jp/product/f51f/"
misplaced = [s for s in a256.get("sales", []) if s.get("channel") == "DOCOMO" and s.get("modelNumber") == "F-51F"]
if len(misplaced) != 1:
    raise SystemExit(f"Expected one misplaced DOCOMO F-51F listing on 256GB; found {len(misplaced)}")
if any(s.get("channel") == "DOCOMO" and s.get("modelNumber") == "F-51F" for s in a512.get("sales", [])):
    raise SystemExit("DOCOMO F-51F already exists on 512GB; refusing duplicate migration")
if set(a256.keys()) - {"ramGb", "storageGb", "sales"} or len(a256.get("sales", [])) != 1:
    raise SystemExit("256GB variant contains additional data; refusing destructive removal")
docomo_sale = misplaced[0]
if docomo_sale.get("url") != docomo_url:
    raise SystemExit("DOCOMO F-51F URL does not match verified official product page")
docomo_price = price_option(
    89540, docomo_url,
    "ドコモオンラインショップ掲載の支払総額／現金販売価格（税込）。2026年12月11日掲載価格。返却プログラム、分割残価、WELCOME割等の割引を含まない。"
)
if docomo_sale.get("priceOptions") not in (None, [], [docomo_price]):
    raise SystemExit("F-51F has conflicting price options; manual reconciliation required")
docomo_sale["priceOptions"] = [docomo_price]
a512.setdefault("sales", []).append(docomo_sale)
a256["sales"].remove(docomo_sale)
arrows["variants"].remove(a256)
catalog.setdefault("auditFindings", []).append({
    "model": "arrows Alpha",
    "year": "2025",
    "storageGb": 256,
    "ramGb": 12,
    "action": "CORRECTED_VARIANT_TO_OFFICIAL_CAPACITY",
    "evidence": "Removed the unsupported Japan 12GB/256GB variant and migrated DOCOMO F-51F sales to 12GB/512GB. FCNT F-51F official specification and DOCOMO product page both identify 12GB RAM / 512GB ROM. https://www.fcnt.com/spec/f-51f-dcm/ ; https://www.docomo.ne.jp/product/f51f/"
})

# Repair official carrier URLs that the 2026-12-30 monitor found as HTTP 404.
url_fixes = {
    "https://www.au.com/mobile/product/smartphone/galaxy_s26ultra/": "https://www.au.com/mobile/product/smartphone/galaxy_s26_ultra/",
    "https://www.au.com/mobile/product/smartphone/rakuraku_smartphone_lite/": "https://www.au.com/mobile/product/smartphone/rakusuma_lite/",
    "https://www.au.com/mobile/product/smartphone/xperia1m8/": "https://www.au.com/mobile/product/smartphone/xperia_1_viii/",
    "https://www.docomo.ne.jp/product/iphone-air/": "https://www.docomo.ne.jp/iphone/air/",
    "https://www.docomo.ne.jp/product/iphone17/": "https://www.docomo.ne.jp/iphone/17/",
    "https://www.docomo.ne.jp/product/iphone17e/": "https://www.docomo.ne.jp/iphone/17e/",
    "https://www.docomo.ne.jp/product/iphone17pro/": "https://www.docomo.ne.jp/iphone/17-pro/",
    "https://www.docomo.ne.jp/product/iphone17promax/": "https://www.docomo.ne.jp/iphone/17-pro/",
    "https://www.docomo.ne.jp/product/iphone18pro/": "https://www.docomo.ne.jp/iphone/18-pro/",
    "https://www.docomo.ne.jp/product/iphone18promax/": "https://www.docomo.ne.jp/iphone/18-pro/",
}
url_change_counts = {}
for old_url, new_url in url_fixes.items():
    matched = 0
    for phone in phones:
        for v in phone.get("variants", []):
            for sale in v.get("sales", []):
                if sale.get("url") == old_url:
                    sale["url"] = new_url
                    matched += 1
    if matched == 0:
        raise SystemExit(f"Expected monitor-reported broken URL was not found: {old_url}")
    url_change_counts[old_url] = matched
catalog.setdefault("auditFindings", []).append({
    "model": "国内キャリア公式販売ページ",
    "action": "CORRECTED_10_BROKEN_OFFICIAL_SALES_URLS",
    "evidence": "Updated every catalog sales row using the ten HTTP 404 URLs from catalog monitor run #21 to the currently indexed official carrier product pages. URL corrections only; no price, model, capacity, or availability inference. Sources: au Galaxy S26 Ultra https://www.au.com/mobile/product/smartphone/galaxy_s26_ultra/ ; au らくらくスマートフォン Lite https://www.au.com/mobile/product/smartphone/rakusuma_lite/ ; au Xperia 1 VIII https://www.au.com/mobile/product/smartphone/xperia_1_viii/ ; DOCOMO iPhone Air https://www.docomo.ne.jp/iphone/air/ ; iPhone 17 https://www.docomo.ne.jp/iphone/17/ ; iPhone 17e https://www.docomo.ne.jp/iphone/17e/ ; iPhone 17 Pro/Pro Max https://www.docomo.ne.jp/iphone/17-pro/ ; iPhone 18 Pro/Pro Max https://www.docomo.ne.jp/iphone/18-pro/"
})

# OPPO Find X9: add the distinct SIM-free official-store sales channel.
oppo = model("OPPO:OPPO Find X9:2025")
oppo_variant = variant(oppo, 16, 512)
oppo_url = "https://shop.oppojapan.com/view/item/000000000105"
oppo_sales = [s for s in oppo_variant.get("sales", []) if s.get("channel") == "SIM_FREE" and s.get("url") == oppo_url]
if len(oppo_sales) > 1:
    raise SystemExit("Duplicate OPPO official SIM-free sales listings already exist")
oppo_price = price_option(
    159800, oppo_url,
    "OPPO公式オンラインショップのSIMフリー16GB/512GB通常表示価格（税込）。10,000円OFFクーポン、分割払い、ポイント等を含まない。"
)
if oppo_sales:
    sale = oppo_sales[0]
    if sale.get("retailer") != "OPPO公式オンラインショップ" or sale.get("priceOptions") not in (None, [], [oppo_price]):
        raise SystemExit("Existing OPPO SIM-free listing has conflicting metadata or price")
    sale["priceOptions"] = [oppo_price]
else:
    oppo_variant.setdefault("sales", []).append({
        "channel": "SIM_FREE", "retailer": "OPPO公式オンラインショップ",
        "modelNumber": None, "availability": "AVAILABLE", "url": oppo_url,
        "priceOptions": [oppo_price]
    })

catalog["generatedFrom"] = "SmartphoneAdvisor 0.05.71; 2027-01-01"

# Reconcile historical regression guards and dated catalog-derived audit snapshots.
duplicate_test = root / "tools/test_duplicate_model_identity_0_04_73.py"
duplicate_text = duplicate_test.read_text(encoding="utf-8")
if "!=340" not in duplicate_text:
    raise SystemExit("Expected the 0.05.70 variant-count guard in duplicate identity test")
duplicate_text = duplicate_text.replace("!=340", "!=339", 1)
duplicate_text = duplicate_text.replace("expected 340 variants after duplicate merge", "expected 339 variants after 0.05.71 verified SKU correction")
duplicate_text = duplicate_text.replace("341 variants", "339 variants")
duplicate_test.write_text(duplicate_text, encoding="utf-8")

historical_test = root / "tools/test_historical_catalog_preservation_0_05_46.py"
historical_text = historical_test.read_text(encoding="utf-8")
needle = "VARIANT_FIX={\n"
addition = "VARIANT_FIX={\n ('fcnt|arrows alpha|2025|android',12,256):('fcnt|arrows alpha|2025|android',12,512), # F-51F official SKU is 12GB/512GB; historical sales move to the verified capacity.\n"
if historical_text.count(needle) != 1:
    raise SystemExit("Historical variant correction map anchor is not unique")
historical_text = historical_text.replace(needle, addition, 1)
historical_test.write_text(historical_text, encoding="utf-8")

catalog["counts"] = {
    "phoneModels": len(phones),
    "variants": sum(len(p.get("variants", [])) for p in phones),
    "salesListings": sum(len(v.get("sales", [])) for p in phones for v in p.get("variants", [])),
    "priceOptions": sum(len(s.get("priceOptions", [])) for p in phones for v in p.get("variants", []) for s in v.get("sales", [])),
    "auditFindings": len(catalog.get("auditFindings", [])),
}
gradle = gradle.replace("versionCode = 212", "versionCode = 213", 1).replace('versionName = "0.05.70"', 'versionName = "0.05.71"', 1)
if 'versionCode = 213' not in gradle or 'versionName = "0.05.71"' not in gradle:
    raise SystemExit("Failed to advance app version metadata")

catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")

# Rebuild the exact CSV consumed by the historical price-gap reconciliation test.
import csv, hashlib, re, subprocess
catalog_raw = catalog_path.read_bytes()
gap_rows = []
for phone in catalog["phones"]:
    for v in phone.get("variants", []):
        for sale in v.get("sales", []):
            if sale.get("priceOptions"):
                continue
            gap_rows.append({
                "releaseYear": phone.get("releaseYear", ""),
                "manufacturer": phone.get("manufacturer", ""),
                "model": phone.get("model", ""),
                "storageGb": v.get("storageGb", ""),
                "channel": sale.get("channel", ""),
                "retailer": sale.get("retailer", ""),
                "availability": sale.get("availability", ""),
                "salesUrl": sale.get("url", ""),
            })
gap_csv = root / "CATALOG_PRICE_GAP_AUDIT_2026-12-10.csv"
gap_fields = ["releaseYear", "manufacturer", "model", "storageGb", "channel", "retailer", "availability", "salesUrl"]
with gap_csv.open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=gap_fields)
    writer.writeheader()
    writer.writerows(gap_rows)
summary_path = root / "AUDIT_PRICE_GAP_COMPLETION_2026-12-10.md"
summary = summary_path.read_text(encoding="utf-8")
digest = hashlib.sha256(catalog_raw).hexdigest()
summary = re.sub(r"(?m)^- 2026年モデル：\d+件$", f"- 2026年モデル：{sum(1 for row in gap_rows if str(row['releaseYear']) == '2026')}件", summary)
summary = re.sub(r"(?m)^- 全年：\d+件$", f"- 全年：{len(gap_rows)}件", summary)
summary = re.sub(r"(?m)^- phones.json SHA-256：`[0-9a-f]+`$", f"- phones.json SHA-256：`{digest}`", summary)
summary_path.write_text(summary, encoding="utf-8")
subprocess.run(["python3", "tools/audit_price_gap_followup_0_04_96.py"], cwd=root, check=True)


# The regression runner executes inside the extracted source tree, not the repository checkout.
repo_root = Path(__file__).resolve().parents[1]
test_source = repo_root / "tools/test_catalog_sku_corrections_0_05_71.py"
doc_source = repo_root / "docs/CATALOG_SKU_PRICE_CORRECTIONS_0.05.71_2027-01-01.md"
if not test_source.is_file() or not doc_source.is_file():
    raise SystemExit("0.05.71 regression test or evidence document is missing from repository")
project_tools = root / "tools"
project_docs = root / "docs"
project_tools.mkdir(parents=True, exist_ok=True)
project_docs.mkdir(parents=True, exist_ok=True)
(project_tools / test_source.name).write_bytes(test_source.read_bytes())
(project_docs / doc_source.name).write_bytes(doc_source.read_bytes())

# Distinguish app release version from catalog generatedFrom in future monitor reports.
monitor_path = project_tools / "catalog_auto_monitor.py"
monitor_text = monitor_path.read_text(encoding="utf-8")
replacements = [
    (
        "limit: int = DEFAULT_LIMIT, timeout: int = 12, fetcher=fetch_page) -> dict:",
        "limit: int = DEFAULT_LIMIT, timeout: int = 12, fetcher=fetch_page,\n"
        "                source_zip: str | None = None, source_zip_sha256: str | None = None,\n"
        "                app_version: str | None = None) -> dict:"
    ),
    (
        '"catalogVersion": catalog.get("generatedFrom", "UNKNOWN"),',
        '"catalogVersion": catalog.get("generatedFrom", "UNKNOWN"),\n'
        '        "sourceArchive": {\n'
        '            "fileName": source_zip, "sha256": source_zip_sha256,\n'
        '            "appVersion": app_version,\n'
        '            "catalogGeneratedFrom": catalog.get("generatedFrom", "UNKNOWN"),\n'
        '        },'
    ),
    (
        'f"- 実行日時: {now}", f"- 公式URL総数: {len(sources)}",',
        'f"- 実行日時: {now}",\n'
        '        f"- ソースZIP: {source_zip or \'UNKNOWN\'}",\n'
        '        f"- ソースZIP SHA-256: {source_zip_sha256 or \'UNKNOWN\'}",\n'
        '        f"- アプリversionName: {app_version or \'UNKNOWN\'}",\n'
        '        f"- カタログgeneratedFrom: {catalog.get(\'generatedFrom\', \'UNKNOWN\')}",\n'
        '        f"- 公式URL総数: {len(sources)}",'
    ),
    (
        'parser.add_argument("--timeout", type=int, default=12)\n'
        '    args = parser.parse_args()',
        'parser.add_argument("--timeout", type=int, default=12)\n'
        '    parser.add_argument("--source-zip", type=str, default=None)\n'
        '    parser.add_argument("--source-zip-sha256", type=str, default=None)\n'
        '    parser.add_argument("--app-version", type=str, default=None)\n'
        '    args = parser.parse_args()'
    ),
    (
        'report = run_monitor(args.catalog, args.state, args.report, args.limit, args.timeout)',
        'report = run_monitor(args.catalog, args.state, args.report, args.limit, args.timeout,\n'
        '                         source_zip=args.source_zip, source_zip_sha256=args.source_zip_sha256,\n'
        '                         app_version=args.app_version)'
    )
]
for before, after in replacements:
    if monitor_text.count(before) != 1:
        raise SystemExit(f"catalog monitor metadata patch anchor mismatch: {before[:90]!r}")
    monitor_text = monitor_text.replace(before, after, 1)
monitor_path.write_text(monitor_text, encoding="utf-8")

monitor_test = project_tools / "test_catalog_auto_monitor_0_05_45.py"
test_text = monitor_test.read_text(encoding="utf-8")
new_test = '''
    def test_report_records_source_archive_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            catalog = tmp / "phones.json"
            catalog.write_text(json.dumps({"generatedFrom": "fixture-catalog-0.05.70", "counts": {}, "phones": [{
                "manufacturer": "Maker", "model": "Phone A", "variants": [{"storageGb": 128,
                    "sales": [{"channel": "DOCOMO", "url": "https://www.docomo.ne.jp/p/"}]}]
            }]}), encoding="utf-8")
            def fake_fetch(url, timeout=12):
                return 200, b"<html><body>99,800円</body></html>", "text/html"
            report = monitor.run_monitor(
                catalog, tmp / "state.json", tmp / "report.json", limit=1,
                fetcher=fake_fetch, source_zip="SmartphoneAdvisor_0.05.70_source.zip",
                source_zip_sha256="abc123", app_version="0.05.70"
            )
            self.assertEqual(report["catalogVersion"], "fixture-catalog-0.05.70")
            self.assertEqual(report["sourceArchive"], {
                "fileName": "SmartphoneAdvisor_0.05.70_source.zip",
                "sha256": "abc123",
                "appVersion": "0.05.70",
                "catalogGeneratedFrom": "fixture-catalog-0.05.70",
            })
'''
    if "def test_report_records_source_archive_identity" not in test_text:
        test_text = test_text.replace(
            '\n\nif __name__ == "__main__":',
            '\n' + new_test + '\n\nif __name__ == "__main__":',
            1
        )
        if "def test_report_records_source_archive_identity" not in test_text:
            raise SystemExit("Failed to add monitor source provenance regression test")
        monitor_test.write_text(test_text, encoding="utf-8")
print("0.05.71 catalog SKU corrections applied")
print(json.dumps(catalog["counts"], ensure_ascii=False, sort_keys=True))
print("Moved DOCOMO F-51F to 12GB/512GB and removed unsupported 12GB/256GB variant")
print("Added DOCOMO normal price 89,540 JPY and OPPO SIM-free normal price 159,800 JPY")
