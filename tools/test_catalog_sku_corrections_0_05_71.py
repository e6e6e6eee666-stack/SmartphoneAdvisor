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
    "auditFindings": 120,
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
print("PASS: 0.05.71 Japan SKU and normal-price corrections")
