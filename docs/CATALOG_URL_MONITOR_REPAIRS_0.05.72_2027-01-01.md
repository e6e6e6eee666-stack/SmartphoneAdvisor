# SmartphoneAdvisor 0.05.72 — 公式販売URL・監視元証跡の修正

確認日: 2027-01-01 (JST)
基準: CI成功済み0.05.71 source ZIP（run #322）

## 1. 公式販売URLの修正

カタログ監視Run #21でHTTP 404となった10種類のURLについて、公式サイトの現行製品ページを確認。該当する全販売行のURLのみを置換し、価格・容量・販売状態は変更しない。

| 旧URLの機種 | 新しい公式URL |
|---|---|
| au Galaxy S26 Ultra | https://www.au.com/mobile/product/smartphone/galaxy_s26_ultra/ |
| au らくらくスマートフォン Lite | https://www.au.com/mobile/product/smartphone/rakusuma_lite/ |
| au Xperia 1 VIII | https://www.au.com/mobile/product/smartphone/xperia_1_viii/ |
| ドコモ iPhone Air | https://www.docomo.ne.jp/iphone/air/ |
| ドコモ iPhone 17 | https://www.docomo.ne.jp/iphone/17/ |
| ドコモ iPhone 17e | https://www.docomo.ne.jp/iphone/17e/ |
| ドコモ iPhone 17 Pro / Pro Max | https://www.docomo.ne.jp/iphone/17-pro/ |
| ドコモ iPhone 18 Pro / Pro Max | https://www.docomo.ne.jp/iphone/18-pro/ |

## 2. 監視レポートのソース識別情報

既存のcatalogVersionはphones.json.generatedFromを表し、アプリのversionNameとは別情報。互換性のためcatalogVersionは維持し、以下をsourceArchiveとして独立記録する。
- 入力ZIPファイル名
- 入力ZIP SHA-256
- app/build.gradle.ktsのversionName
- phones.jsonのgeneratedFrom

Markdownレポートにも同じ情報を出力。workflowは選択したZIPのSHA-256とapp versionNameを取得し、監視ツールに渡す。

## 追加したアプリ側リンク分類・履歴回帰補正
- ドコモiPhone 17 Pro/Pro Maxおよび18 Pro/Pro Maxは、それぞれ共通の公式製品ページを使うため、MainActivityの安全な外部リンク分類に `www.docomo.ne.jp` と `/iphone/17-pro`・`/iphone/18-pro` を追加。
- 過去の販売URLスナップショットは旧URLのまま検証し、現行phones.jsonのiPhone 18 Pro DOCOMO販売行のみ新URLを許容するよう、歴史的販売回帰テストを分離して更新。
- 監視元fixtureのHTML本文はUTF-8 bytesへ明示変換し、非ASCII bytes literalによるテスト構文エラーを防止。

## 3. 0.05.72期待カタログ集計
- phoneModels: 210
- variants: 339
- salesListings: 649
- priceOptions: 337
- auditFindings: 122

## 4. 検証
- 10旧URLが残らず、10新URLが存在することを回帰テストで確認。
- sourceArchiveの4項目がJSONレポートに正しく出ることをfixture testで確認。
- Android build/JVM/instrumented testsはCI結果待ち。
