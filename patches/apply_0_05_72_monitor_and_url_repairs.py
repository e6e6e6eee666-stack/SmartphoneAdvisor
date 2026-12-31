#!/usr/bin/env python3
"""Apply official URL repairs and catalog-monitor source provenance for 0.05.72."""
from __future__ import annotations
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
catalog_path = root / "app/src/main/assets/phones.json"
gradle_path = root / "app/build.gradle.kts"
if not catalog_path.is_file() or not gradle_path.is_file():
    raise SystemExit("Expected Android project files are missing")
gradle = gradle_path.read_text(encoding="utf-8")
if 'versionCode = 213' not in gradle or 'versionName = "0.05.71"' not in gradle:
    raise SystemExit("Expected SmartphoneAdvisor 0.05.71 / versionCode 213; refusing unsafe patch")
catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
phones = catalog.get("phones")
if not isinstance(phones, list):
    raise SystemExit("phones.json schema mismatch")

# Correct the ten official sales URLs that returned HTTP 404 in monitor run #21.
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
        for variant in phone.get("variants", []):
            for sale in variant.get("sales", []):
                if sale.get("url") == old_url:
                    sale["url"] = new_url
                    matched += 1
    if matched == 0:
        raise SystemExit(f"Expected monitor-reported broken URL was not found: {old_url}")
    url_change_counts[old_url] = matched

catalog.setdefault("auditFindings", []).append({
    "model": "国内キャリア公式販売ページ",
    "action": "CORRECTED_10_BROKEN_OFFICIAL_SALES_URLS",
    "evidence": "Updated every catalog sales row using the ten HTTP 404 URLs from catalog monitor run #21 to currently indexed official carrier product pages. URL corrections only; no price, model, capacity, or availability inference. Sources: au Galaxy S26 Ultra https://www.au.com/mobile/product/smartphone/galaxy_s26_ultra/ ; au らくらくスマートフォン Lite https://www.au.com/mobile/product/smartphone/rakusuma_lite/ ; au Xperia 1 VIII https://www.au.com/mobile/product/smartphone/xperia_1_viii/ ; DOCOMO iPhone Air https://www.docomo.ne.jp/iphone/air/ ; iPhone 17 https://www.docomo.ne.jp/iphone/17/ ; iPhone 17e https://www.docomo.ne.jp/iphone/17e/ ; iPhone 17 Pro/Pro Max https://www.docomo.ne.jp/iphone/17-pro/ ; iPhone 18 Pro/Pro Max https://www.docomo.ne.jp/iphone/18-pro/"
})

catalog["generatedFrom"] = "SmartphoneAdvisor 0.05.72; 2027-01-01"
catalog["counts"] = {
    "phoneModels": len(phones),
    "variants": sum(len(p.get("variants", [])) for p in phones),
    "salesListings": sum(len(v.get("sales", [])) for p in phones for v in p.get("variants", [])),
    "priceOptions": sum(len(s.get("priceOptions", [])) for p in phones for v in p.get("variants", []) for s in v.get("sales", [])),
    "auditFindings": len(catalog.get("auditFindings", [])),
}
if catalog["counts"] != {
    "phoneModels": 210, "variants": 339, "salesListings": 649,
    "priceOptions": 337, "auditFindings": 122,
}:
    raise SystemExit(f"Unexpected 0.05.72 catalog counts: {catalog['counts']}")

gradle = gradle.replace("versionCode = 213", "versionCode = 214", 1).replace('versionName = "0.05.71"', 'versionName = "0.05.72"', 1)
if 'versionCode = 214' not in gradle or 'versionName = "0.05.72"' not in gradle:
    raise SystemExit("Failed to advance app version metadata")
catalog_path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
gradle_path.write_text(gradle, encoding="utf-8")

# Regenerate all catalog-derived price-gap snapshots only after phones.json is written.
catalog_raw = catalog_path.read_bytes()
gap_rows = []
for phone in catalog["phones"]:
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
gap_csv = root / "CATALOG_PRICE_GAP_AUDIT_2026-12-10.csv"
fields = ["releaseYear", "manufacturer", "model", "storageGb", "channel", "retailer", "availability", "salesUrl"]
with gap_csv.open("w", encoding="utf-8-sig", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=fields)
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

# Update the current catalog regression to the 0.05.72 app version and 122 audit findings.
sku_test = root / "tools/test_catalog_sku_corrections_0_05_71.py"
test_text = sku_test.read_text(encoding="utf-8")
for before, after in [
    ('versionCode = 213', 'versionCode = 214'),
    ('versionName = "0.05.71"', 'versionName = "0.05.72"'),
    ('"SmartphoneAdvisor 0.05.71; 2027-01-01"', '"SmartphoneAdvisor 0.05.72; 2027-01-01"'),
    ('"auditFindings": 121', '"auditFindings": 122'),
    ('0.05.71 Japan SKU and normal-price corrections', '0.05.72 Japan SKU and normal-price corrections'),
]:
    if before not in test_text:
        raise SystemExit(f"Current SKU regression patch anchor missing: {before}")
    test_text = test_text.replace(before, after, 1)
url_assertions = """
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
all_urls = [sale.get("url") for phone in catalog["phones"] for variant in phone["variants"] for sale in variant.get("sales", [])]
for old_url, new_url in url_fixes.items():
    assert old_url not in all_urls, f"broken official sales URL remains: {old_url}"
    assert new_url in all_urls, f"replacement official sales URL missing: {new_url}"
"""
if "broken official sales URL remains" not in test_text:
    test_text = test_text.replace('print("PASS: 0.05.72 Japan SKU and normal-price corrections")', url_assertions + '\nprint("PASS: 0.05.72 Japan SKU, URL and normal-price corrections")')
sku_test.write_text(test_text, encoding="utf-8")

# Extend the official catalog monitor with immutable source archive identity.
monitor_path = root / "tools/catalog_auto_monitor.py"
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
        '            "fileName": Path(source_zip).name if source_zip else None, "sha256": source_zip_sha256,\n'
        '            "appVersion": app_version,\n'
        '            "catalogGeneratedFrom": catalog.get("generatedFrom", "UNKNOWN"),\n'
        '        },'
    ),
    (
        'f"- 実行日時: {now}", f"- 公式URL総数: {len(sources)}",',
        'f"- 実行日時: {now}",\n'
        '        f"- ソースZIP: {Path(source_zip).name if source_zip else \'UNKNOWN\'}",\n'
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

# Add a focused regression for source ZIP/app version/catalog provenance.
monitor_test = root / "tools/test_catalog_auto_monitor_0_05_45.py"
monitor_test_text = monitor_test.read_text(encoding="utf-8")
# Keep the shared official DOCOMO pages classified by the app's safe-link labeler.
main_activity = root / "app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt"
kotlin = main_activity.read_text(encoding="utf-8")
au_branch = '        "www.au.com" -> path == "/iphone/product/iphone-18-pro"'
docomo_branch = '        "www.docomo.ne.jp" -> path == "/iphone/17-pro" || path == "/iphone/18-pro"'
if docomo_branch not in kotlin:
    if kotlin.count(au_branch) != 1:
        raise SystemExit("DOCOMO shared-link classifier insertion anchor is not unique")
    kotlin = kotlin.replace(au_branch, docomo_branch + "\n" + au_branch, 1)
    main_activity.write_text(kotlin, encoding="utf-8")

# Preserve historical CSV URLs while validating the corrected current JSON URL.
historical_sales_test = root / "tools/test_historical_sales_regressions_0_04_75.py"
historical_text = historical_sales_test.read_text(encoding="utf-8")
old_assert = "    assert any(s.get('channel') == channel and s.get('retailer') == retailer and s.get('url') == url for s in variant.get('sales', [])), f'current JSON missing iPhone 18 Pro 2TB {channel}'"
new_assert = "    assert any(s.get('channel') == channel and s.get('retailer') == retailer and s.get('url') == ('https://www.docomo.ne.jp/iphone/18-pro/' if channel == 'DOCOMO' else url) for s in variant.get('sales', [])), f'current JSON missing iPhone 18 Pro 2TB {channel}'"
if historical_text.count(old_assert) != 1:
    raise SystemExit("Historical iPhone 18 Pro current URL assertion anchor is not unique")
historical_text = historical_text.replace(old_assert, new_assert, 1)
historical_sales_test.write_text(historical_text, encoding="utf-8")

monitor_method = '''
    def test_report_records_source_archive_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            catalog = tmp / "phones.json"
            catalog.write_text(json.dumps({"generatedFrom": "fixture-catalog-0.05.71", "counts": {}, "phones": [{
                "manufacturer": "Maker", "model": "Phone A", "variants": [{"storageGb": 128,
                    "sales": [{"channel": "DOCOMO", "url": "https://www.docomo.ne.jp/p/"}]}]
            }]}), encoding="utf-8")
            def fake_fetch(url, timeout=12):
                return 200, "<html><body>99,800円</body></html>".encode("utf-8"), "text/html"
            report = monitor.run_monitor(
                catalog, tmp / "state.json", tmp / "report.json", limit=1,
                fetcher=fake_fetch, source_zip="SmartphoneAdvisor_0.05.72_source.zip",
                source_zip_sha256="abc123", app_version="0.05.72"
            )
            self.assertEqual(report["catalogVersion"], "fixture-catalog-0.05.71")
            self.assertEqual(report["sourceArchive"], {
                "fileName": "SmartphoneAdvisor_0.05.72_source.zip",
                "sha256": "abc123",
                "appVersion": "0.05.72",
                "catalogGeneratedFrom": "fixture-catalog-0.05.71",
            })
'''
if "def test_report_records_source_archive_identity" not in monitor_test_text:
    marker = '\n\nif __name__ == "__main__":'
    if monitor_test_text.count(marker) != 1:
        raise SystemExit("Catalog monitor test insertion anchor is not unique")
    monitor_test_text = monitor_test_text.replace(marker, '\n' + monitor_method + marker, 1)
monitor_test.write_text(monitor_test_text, encoding="utf-8")

repo_root = Path(__file__).resolve().parents[1]
doc_source = repo_root / "docs/CATALOG_URL_MONITOR_REPAIRS_0.05.72_2027-01-01.md"
new_test_source = repo_root / "tools/test_catalog_url_monitor_provenance_0_05_72.py"
if not doc_source.is_file() or not new_test_source.is_file():
    raise SystemExit("0.05.72 evidence document or regression test is missing")
(project_docs := root / "docs").mkdir(parents=True, exist_ok=True)
(project_tools := root / "tools").mkdir(parents=True, exist_ok=True)
(project_docs / doc_source.name).write_bytes(doc_source.read_bytes())
(project_tools / new_test_source.name).write_bytes(new_test_source.read_bytes())

print("0.05.72 official URL and monitor provenance corrections applied")
print(json.dumps(catalog["counts"], ensure_ascii=False, sort_keys=True))
print("Corrected ten monitor-reported official sales URLs; no price/availability inference")
print("Added source ZIP filename/SHA-256/app version/catalog generatedFrom to monitor report")
