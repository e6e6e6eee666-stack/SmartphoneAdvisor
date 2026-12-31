#!/usr/bin/env python3
import importlib.util
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
CATALOG = json.loads((ROOT / "app/src/main/assets/phones.json").read_text(encoding="utf-8"))
assert 'versionCode = 214' in BUILD
assert 'versionName = "0.05.72"' in BUILD
assert CATALOG["generatedFrom"] == "SmartphoneAdvisor 0.05.72; 2027-01-01"
assert CATALOG["counts"] == {
    "phoneModels": 210, "variants": 339, "salesListings": 649,
    "priceOptions": 337, "auditFindings": 122,
}
fixes = {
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
urls = [s.get("url") for p in CATALOG["phones"] for v in p["variants"] for s in v.get("sales", [])]
for old, new in fixes.items():
    assert old not in urls, old
    assert new in urls, new

spec = importlib.util.spec_from_file_location("catalog_monitor", ROOT / "tools/catalog_auto_monitor.py")
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    fixture = tmp / "phones.json"
    fixture.write_text(json.dumps({"generatedFrom": "fixture-generatedFrom", "counts": {}, "phones": [{
        "manufacturer": "Maker", "model": "Phone A", "variants": [{"storageGb": 128,
            "sales": [{"channel": "DOCOMO", "url": "https://www.docomo.ne.jp/p/"}]}]
    }]}), encoding="utf-8")
    def fetch(url, timeout=12):
        return 200, "<html><body>99,800円</body></html>".encode("utf-8"), "text/html"
    report = monitor.run_monitor(
        fixture, tmp / "state.json", tmp / "report.json", limit=1, fetcher=fetch,
        source_zip="SmartphoneAdvisor_0.05.72_source.zip",
        source_zip_sha256="abc123", app_version="0.05.72"
    )
    assert report["catalogVersion"] == "fixture-generatedFrom"
    assert report["sourceArchive"] == {
        "fileName": "SmartphoneAdvisor_0.05.72_source.zip",
        "sha256": "abc123",
        "appVersion": "0.05.72",
        "catalogGeneratedFrom": "fixture-generatedFrom",
    }
print("PASS: 0.05.72 official URL repairs and monitor provenance")
