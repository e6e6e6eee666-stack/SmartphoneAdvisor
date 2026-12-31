#!/usr/bin/env python3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
gradle = (ROOT / "app/build.gradle.kts").read_text(encoding="utf-8")
assert 'versionCode = 213' in gradle
assert 'versionName = "0.05.71"' in gradle
catalog = json.loads((ROOT / "app/src/main/assets/phones.json").read_text(encoding="utf-8"))
assert catalog["generatedFrom"] == "SmartphoneAdvisor 0.05.71; 2027-01-01"
assert catalog["counts"] == {
    "phoneModels": 210,
    "variants": 339,
    "salesListings": 649,
    "priceOptions": 337,
    "auditFindings": 122,
}

arrows = [p for p in catalog["phones"] if p["id"] == "FCNT:arrows Alpha:2025"]
assert len(arrows) == 1
variants = arrows[0]["variants"]
assert [(v["ramGb"], v["storageGb"]) for v in variants] == [(12, 512)]
docomo = [s for s in variants[0]["sales"] if s.get("channel") == "DOCOMO" and s.get("modelNumber") == "F-51F"]
assert len(docomo) == 1
assert docomo[0]["url"] == "https://www.docomo.ne.jp/product/f51f/"
assert len(docomo[0]["priceOptions"]) == 1
assert docomo[0]["priceOptions"][0]["priceYen"] == 89540
assert docomo[0]["priceOptions"][0]["priceType"] == "NORMAL"
assert docomo[0]["priceOptions"][0]["checkedAt"] == "2027-01-01"

oppo = [p for p in catalog["phones"] if p["id"] == "OPPO:OPPO Find X9:2025"]
assert len(oppo) == 1
ov = [v for v in oppo[0]["variants"] if v["ramGb"] == 16 and v["storageGb"] == 512]
assert len(ov) == 1
official = [s for s in ov[0]["sales"] if s.get("channel") == "SIM_FREE" and s.get("url") == "https://shop.oppojapan.com/view/item/000000000105"]
assert len(official) == 1
assert official[0]["retailer"] == "OPPO公式オンラインショップ"
assert len(official[0]["priceOptions"]) == 1
assert official[0]["priceOptions"][0]["priceYen"] == 159800
assert official[0]["priceOptions"][0]["priceType"] == "NORMAL"
assert not any(s.get("channel") == "SIM_FREE" and s.get("url") == "https://shop.oppojapan.com/view/item/000000000105" for s in ov[0]["sales"] if s is not official[0])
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
print("PASS: 0.05.71 Japan SKU and normal-price corrections")
