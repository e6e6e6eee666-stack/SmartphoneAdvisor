# SmartphoneAdvisor 0.05.71 — 国内SKU・通常価格補正

確認日: 2027-01-01 (JST)
基準データ: 0.05.70 generated catalog (CIでの作成・検証待ち)

## 変更対象

### arrows Alpha (2025) / FCNT:arrows Alpha:2025
- FCNT公式F-51F仕様とNTTドコモ公式製品ページはいずれもRAM 12GB / ROM 512GB。
- 現行カタログのF-51F DOCOMO販売行は誤って12GB/256GBに紐付いていた。
- 12GB/512GB variantへ販売行を移し、公式ドコモオンラインショップの支払総額89,540円（税込）をNORMAL価格として登録する。
- 根拠: https://www.fcnt.com/spec/f-51f-dcm/ 、https://www.docomo.ne.jp/product/f51f/
- 12GB/256GB variantは他の販売行・固有情報がなく、F-51Fの公式構成とも不一致のため削除する。
- ドコモ価格は2026-12-11掲載価格を2027-01-01に確認。返却プログラム、WELCOME割、分割残価は除外。

### OPPO Find X9 / OPPO:OPPO Find X9:2025
- 16GB/512GBのSIMフリー公式オンラインストア販売行を追加する。既存のau/Y!mobile販売行には価格を誤帰属させない。
- 通常表示価格159,800円（税込）をSIM_FREEのpriceOptionsへ登録する。
- 10,000円OFFクーポン、ポイント、分割払いは通常価格に含めない。
- 根拠: https://shop.oppojapan.com/view/item/000000000105

### au +1 collection
- FCNT発売発表でKDDI取扱い、2025-12-12発売、12GB/512GBを確認。
- au Online Shopの現行掲載は82,500円・在庫なしと検索結果で確認されたが、FCNT発表の5,000円（税抜）キャンペーンとの関係を切り分けられていない。
- 通常価格として82,500円を登録しない。通常価格の確定と現行販売状態は保留。
- 根拠: https://www.fcnt.com/news/29614/ 、https://onlineshop.au.com/disp/CSfLastGoodsPage_001.jsp?GOODS_NO=14356

## 404となっていた公式販売URLの修正
監視Run #21でHTTP 404となった10種類のURLについて、公式サイト上の現行製品ページを確認し、該当する全販売行のURLのみ修正。価格・容量・販売状態は変更していない。

- au Galaxy S26 Ultra: https://www.au.com/mobile/product/smartphone/galaxy_s26_ultra/
- au らくらくスマートフォン Lite: https://www.au.com/mobile/product/smartphone/rakusuma_lite/
- au Xperia 1 VIII: https://www.au.com/mobile/product/smartphone/xperia_1_viii/
- ドコモ iPhone Air: https://www.docomo.ne.jp/iphone/air/
- ドコモ iPhone 17: https://www.docomo.ne.jp/iphone/17/
- ドコモ iPhone 17e: https://www.docomo.ne.jp/iphone/17e/
- ドコモ iPhone 17 Pro / Pro Max: https://www.docomo.ne.jp/iphone/17-pro/
- ドコモ iPhone 18 Pro / Pro Max: https://www.docomo.ne.jp/iphone/18-pro/

## 0.05.71の期待カタログ集計
- phoneModels: 210
- variants: 339
- salesListings: 649
- priceOptions: 337
- auditFindings: 122

## 検証
- パッチは0.05.70 / versionCode 212を前提とし、モデルID・容量・販売行・重複・既存価格を検査してから変更する。
- Python回帰テストで容量variant、販売経路、通常価格、集計値、アプリversionを検証する。
- Androidビルド/JVM/エミュレーター検証はCI完了まで未確認。
