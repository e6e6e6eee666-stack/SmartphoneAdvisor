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
print("0.05.71 catalog SKU corrections applied")
print(json.dumps(catalog["counts"], ensure_ascii=False, sort_keys=True))
print("Moved DOCOMO F-51F to 12GB/512GB and removed unsupported 12GB/256GB variant")
print("Added DOCOMO normal price 89,540 JPY and OPPO SIM-free normal price 159,800 JPY")
