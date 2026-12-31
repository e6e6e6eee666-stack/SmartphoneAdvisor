# 2026-12-30 カタログ監視結果レビュー・既存SKU/価格再照合

確認日: 2027-01-01 (JST)
対象基準データ: CI成功版 0.05.69 source artifact (run #272 / artifact 18039142354)
最新監視: catalog auto monitor run #21 (run ID 52856849366 / commit 286cefb15b0d89f7c842563c392c6a49a85291eb)

## 1. 自動監視 run #21 の実結果

監視artifact SmartphoneAdvisor-catalog-monitor-21 (artifact ID 18284103104) のJSON/Markdownを展開して確認。

| 項目 | 結果 |
|---|---:|
| 監視対象公式URL | 311 |
| 今回チェック | 40 |
| 変更/初回検出候補 | 29 |
| 取得エラー | 10 |
| カタログ自動変更 | なし |

- 変更候補29件はページ内容ハッシュの差分検出であり、製品仕様/価格が変わったことの確定ではない。
- 監視ポリシーどおり、候補抽出のみでphones.jsonは自動変更されていない。
- 取得エラー10件はHTTP 404。URL変更/ページ移転/削除を区別する必要があり、販売終了とは断定しない。
- 監視ツールの catalogVersion はアプリのversionNameではなく、phones.jsonの generatedFrom をそのまま記録する仕様。したがって SmartphoneAdvisor 0.05.58 とアプリversionName 0.05.69 の差は、それ自体では不整合を示さない。問題は、監視レポートに実際の入力ZIP名・SHA-256・app versionNameが含まれず、監視対象ソースの同一性を追跡できなかったこと。0.05.71で sourceArchive メタデータを追加し、ZIP名・SHA-256・app versionName・catalog generatedFromを別々に記録する修正を追加した（次回CI/監視実行で検証）。

### 404 URL（10件）

- au Galaxy S26 Ultra: https://www.au.com/mobile/product/smartphone/galaxy_s26ultra/
- au らくらくスマートフォン Lite: https://www.au.com/mobile/product/smartphone/rakuraku_smartphone_lite/
- au Xperia 1 VIII: https://www.au.com/mobile/product/smartphone/xperia1m8/
- docomo iPhone Air: https://www.docomo.ne.jp/product/iphone-air/
- docomo iPhone 17: https://www.docomo.ne.jp/product/iphone17/
- docomo iPhone 17e: https://www.docomo.ne.jp/product/iphone17e/
- docomo iPhone 17 Pro: https://www.docomo.ne.jp/product/iphone17pro/
- docomo iPhone 17 Pro Max: https://www.docomo.ne.jp/product/iphone17promax/
- docomo iPhone 18 Pro: https://www.docomo.ne.jp/product/iphone18pro/
- docomo iPhone 18 Pro Max: https://www.docomo.ne.jp/product/iphone18promax/

## 2. arrows Alpha (2025) の国内SKU不整合

0.05.69 phones.json の実データを展開して確認:
- モデルID: FCNT:arrows Alpha:2025
- 12GB/256GB variantにDOCOMO販売行 F-51F が紐付いている。
- 12GB/512GB variantには楽天モバイル/MINEOの販売行があり、DOCOMO F-51Fおよびau +1 collectionの販売行がない。

一次情報:
- FCNT F-51F公式仕様: https://www.fcnt.com/spec/f-51f-dcm/ — 内蔵RAM 12GB / ROM 512GB。256GB構成は掲載されていない。
- FCNT発売発表: https://www.fcnt.com/news/26852/ — F-51Fの12GB/512GBを明記。
- FCNT au +1 collection発売発表: https://www.fcnt.com/news/29614/ — KDDI取扱い、2025-12-12発売、12GB/512GB。期間中の5,000円（税抜）割引はキャンペーンであり、通常価格に転用しない。

判定:
- F-51F DOCOMO販売行が256GB variantに紐付くのは公式仕様と不一致。512GB variantへの移管が必要。
- 256GB variantは現時点で国内公式構成の根拠を確認できていない。誤った販売行を外した後、根拠が見つからない限り国内販売variantとして残すか否かを再判定する。販売行・価格履歴を失わないよう移管前に記録する。
- au +1 collectionは独立した販売経路として登録候補。ただしSalesChannelの分類と通常価格は未確定。キャンペーン割引額を通常価格として登録しない。
- phones.json/Room/SeedDataは今回まだ変更していない。

## 3. OPPO Find X9 通常価格の一次情報

0.05.69 phones.json:
- モデルID: OPPO:OPPO Find X9:2025
- 16GB/512GB
- 既存販売行: AU / Y_MOBILE
- 価格オプション: 0件

OPPO Japan公式製品/販売ページ:
- https://www.oppo.com/jp/product/oppo-find-x9.P.P1100841
- https://shop.oppojapan.com/view/item/000000000105

確認できたSIMフリー版16GB/512GBの表示価格は 159,800円（税込）。別表示の10,000円OFFクーポンは通常価格に含めない。
- この価格はメーカー公式オンラインストアのSIMフリー版価格。au/Y!mobileの価格として流用しない。
- 現状の販売行にSIMフリー公式ストア行がないため、ユーザーの「既存販売行へpriceOptionsを追加し、販売行を重複登録しない」方針との整合を確認してから実装する。単純にキャリア行へ誤帰属させない。
- 通常価格の根拠確認は完了。カタログへの反映は未実施。

## 4. arrows Alpha2 の型番・容量差再確認

一次情報:
- FCNT F-51G仕様: https://www.fcnt.com/spec/f-51g-dcm/
- FCNT M10 (au)仕様: https://www.fcnt.com/spec/m10-kd/
- FCNT発売発表: https://www.fcnt.com/news/35541/
- NTTドコモ製品情報: https://www.docomo.ne.jp/product/f51g/

公式に8GB/256GBと12GB/512GBの2構成を確認。F-51G型番で両構成が存在し、512GBはインディゴのみとする発売発表の注記あり。既存カタログの8/256と12/512のvariant構成は一致。IIJmio 12/512の通常価格118,800円は既存データに登録済みであり、重複追加しない。DOCOMOの12/512価格は今回未確認。

## 5. 次の作業

1. arrows Alpha F-51Fの販売行を512GB variantへ安全に移管するパッチと回帰テストを作る。256GB variantの扱いは根拠調査後に確定。
2. arrows Alpha au +1 collectionのSalesChannel/販売URL/通常価格を調査。キャンペーン値引きを除外。
3. OPPO Find X9 SIMフリー公式ストアの販売行を既存ルールに沿って追加する必要があるか判定し、159,800円をキャリア価格に誤帰属させずに登録する。
4. 監視run #21の404 URLを公式サイト内検索・メーカー/キャリアの現行製品ページで置換確認。販売終了とリンク切れを分離。
5. 監視レポートへ入力source ZIP名/SHA-256/phones.json generatedFromを記録し、311件全体を一度に完全確認したと誤認させないよう、チェック済み40/311の進捗と未チェックURLを保持する。
6. 実機テストは引き続き保留。0.05.70は復元候補3件のため未検証。0.05.69を最後のCI成功基準として維持。

## 検証範囲・未完了

- 実施: 0.05.69 artifactのphones.json展開・対象モデル/variant/sales行確認、monitor #21 artifactのJSON/Markdown確認、メーカー公式ページの仕様・価格確認。
- 未実施: phones.json修正、Room/SeedData反映、UI/診断接続、修正後回帰テスト、Android build/JVM/emulator、実機テスト。
- 監視結果の29候補はページハッシュ差分のみ。価格/仕様変更として確定していない。
