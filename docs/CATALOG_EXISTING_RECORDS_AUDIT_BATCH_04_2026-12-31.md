# 既存カタログ登録・販売SKU・価格差分監査（第4バッチ照合、2026-12-31）

## 監査対象と再現性
- 基準ソース: GitHub Actions run #272（ID 52267723012）の成功artifact ID 18039142354、およびrun #278（ID 52327427093）の選択元artifact ID 18064295505。
- run #278の選択元ZIPを実際にダウンロードし、run #272の成功ソースartifactと内包する `SmartphoneAdvisor_0.05.69_source.zip` のSHA-256が同一であることを確認: `7404672974679200df9580dffd5c514b8e18235ee703fd42cb0d4fb7eac909c2`。
- 展開した `app/src/main/assets/phones.json` をJSON解析。ファイルSHA-256: `d82f08c4b6887c336b528528f4cdf9d1d381407d0eab0d27a6489478bd6177c7`。
- カタログ総数: 210モデル / 341バリエーション / 648販売リスティング / 335価格オプション / 120監査所見。
- 対象は第4バッチ7モデル。7モデルすべて既存登録済み。重複するモデルを新規追加しない。対象7モデル合計12バリエーション、26販売リスティング、19価格オプション。

## 既存レコード照合

| モデル | 登録済みバリエーション | 販売リスティング | 価格オプション | 主な確認事項 |
|---|---:|---:|---:|---|
| motorola signature | 12GB/256GB ×1 | 3 | 3 | SIMフリー2色＋SoftBank。通常価格は既存記録あり。型番・販路差の精査が残る |
| REDMAGIC 12 Pro | 12/256、16/512、16/1TB | 3 | 5 | 容量別通常価格は登録済み。色構成と冷却ファン/防水条件の詳細を別管理 |
| AQUOS sense11 | 8/128、12/256 | 4 | 4 | 12/256はSIMフリー限定。8/128はSIMフリー/SoftBank/ドコモ販売情報あり |
| OPPO Find X10 Pro Max | 12/512 ×1 | 2 | 2 | OPPO直販・IIJmio価格あり。販路別SKU/型番・対応バンド確認が残る |
| OPPO Find X9 | 16/512 ×1 | 2 | 0 | au/Y!mobileの販売情報はあるが、価格オプションが0件。SIMフリー/オープン市場版の販売登録も再確認 |
| arrows Alpha2 | 8/256、12/512 | 9 | 5 | 販売先は複数登録。512GB側の通常価格不足が大きい |
| arrows Alpha（2025） | 12/256、12/512 | 3 | 0 | 重大な容量・販路の不整合。公式確認では512GBのみ |

## 新たに公式一次情報で確認した重要な仕様

### motorola signature
- Motorola Japan公式仕様: Android 16、Snapdragon 8 Gen 5、物理RAM 12GB、ストレージ256GB、6.8型 Extreme AMOLED、2780×1264、最大165Hz、5200mAh、90W有線/15W無線充電、186g、IP68/IP69、MIL-STD-810H。
- カメラ: 50MP Sony LYTIA 828メイン（OIS）+50MP超広角+50MP 3倍ペリスコープ望遠（Sony LYTIA 600/OIS）、前面50MP。メイン/超広角/前面4K動画対応等の詳細は公式仕様表に記載。
- 国内通信: 5G n1/n2/n3/n5/n7/n8/n20/n26/n28/n38/n40/n41/n66/n77/n78、LTE B1/B2/B3/B4/B5/B7/B8/B11/B12/B13/B17/B18/B19/B20/B26/B28/B38/B39/B40/B41/B42/B66。Wi-Fi 7、Bluetooth 6、nanoSIM+eSIM、NFC/おサイフケータイ対応、USB 3.2。
- Motorola Japanの2026-11-25発売発表は2026-12-04発売、公式オンライン通常価格179,800円（税込）、OSアップデートとセキュリティアップデートを7年間保証と明記。既存カタログの179,800円と整合。更新保証は「OS/セキュリティ各7年」の公式表現を保存し、OSメジャーアップデート回数へ勝手に変換しない。
- 公式: https://www.motorola.co.jp/products/signature/specs/ ; https://www.motorola.co.jp/news/2026-11-25-signature/

### AQUOS sense11
- Sharp Japan公式発表/仕様: 型番SH-M37、Android 17、Snapdragon 7s Gen 3（2.5+2.4+1.8GHz）、8GB/128GBまたは12GB/256GB（12/256はSIMフリー限定）、約6.2型Pro IGZO OLED 2340×1080、1～240Hz可変駆動、5000mAh（標準容量）、約157g。
- カメラ: 背面50.3MP広角（F1.9/OIS）+50.3MP超広角（F2.2）、前面32MP（F2.2）。
- 国内通信: 5G n1/n3/n7/n8/n28/n38/n40/n41/n77/n78/n79、LTE B1/B2/B3/B5/B7/B8/B12/B17/B18/B19/B21/B28/B38/B39/B40/B41/B42。nanoSIM+eSIM、microSD、おサイフケータイ/NFC、IPX5/IPX8/IPX9/IP6X、MIL-STD-810H、発売後6年間のセキュリティアップデート。
- 重要な表示注意: 240Hzは、登録ゲーム等の設定時に120Hz表示へ黒画面を挿入し、60回/秒の状態変化に対し4倍の状態変化を実現する説明。全アプリでネイティブ240fps表示できる意味ではない。比較DBでは通常リフレッシュレート/ゲーミング時の表示状態変化を分け、単純に「240Hz画面」とだけ表示しない。
- 公式: https://corporate.jp.sharp/news/261117-a.html ; https://corporate.jp.sharp/news/261117-b.html

## 重大な不整合・修正前に要確認

### arrows Alpha（2025年版）の256GBバリエーション
- 0.05.69カタログは「arrows Alpha」12GB/256GBと12GB/512GBの2バリエーションを保持。256GB側にはドコモ型番F-51Fの販売リスティングが紐付いている。
- FCNT公式のF-51F発売発表および型番別仕様ページは、RAM12GB/ROM512GB、microSD最大2TBと明記。au +1 collection向けFCNT発表もRAM12GB/ROM512GBのみを明記。
- 現時点で確認できたFCNT一次情報では、arrows Alpha（2025）の256GB SKUは裏付けられない。256GBバリエーションとF-51F販売紐付けは誤登録の疑いが強い。**直ちに削除はせず**、ドコモ製品ページ/価格履歴/既存販売ソースを再確認し、F-51Fを512GBへ正しく移し替える際は販売・価格・監査履歴を保持する。
- また、公式発表にあるau +1 collection（2025-12-12発売）の販売リスティングがカタログに見当たらない。現状の512GB販売情報は楽天/Mineoのみ。au +1 collectionチャネルの欠落として扱う。
- 公式: https://www.fcnt.com/news/28135/ ; https://www.fcnt.com/spec/f-51f-dcm/ ; https://www.fcnt.com/news/29614/

### OPPO Find X9
- 公式発表は国内オープンモデルの仕様として16GB/512GB、Dimensity 9500、7025mAh、6.6型2760×1256 AMOLED/最大120Hz、80W有線/50W無線を明記。ただし取扱い各社で一部仕様差あり。
- 現カタログにはau/Y!mobileの販売リスティングだけがあり、価格オプションは0件。OPPO公式発表は各取扱い先へ価格を照会する形式。各社の通常一括価格を別々に確認し、キャンペーン/MNP/返却条件の金額を混ぜない。
- 公式: https://www.oppo.com/jp/newsroom/press/findx9-release/ ; https://www.oppo.com/jp/smartphones/series-find-x/find-x9/specs/

## 0.05.70 CI障害の現状（run #278実ログ）
- run #278（ID 52327427093）は0.05.69ソースを選択し、0.05.70物理RAM補完ステップで停止。
- 実行コマンド `base64 -d patches/apply_0_05_70_ram_backfill.py.gz.b64 | gzip -d > patches/apply_0_05_70_ram_backfill.py` に対し、ログに `base64: error: invalid input` と `gzip: stdin: invalid compressed data--format violated` が記録されている。
- Python回帰、Gradleビルド、JVM、Androidエミュレーター試験は実行されていない。0.05.70は未検証。
- 次の修正は、元のPythonスクリプトを正本としてBase64/Gzipを再生成し、decode・gzip -t・Python compile・ローカル回帰を通してからCI再実行する。壊れたBase64文字列を手作業で補修しない。

## 今回の監査結論
1. 第4バッチ7機種はすべて0.05.69に登録済み。新規機種を追加するのではなく、既存行の正確性と詳細仕様を補完する。
2. 7機種12バリエーションに対し、販売26件・価格19件。OPPO Find X9とarrows Alpha（2025）は価格オプション0件。
3. arrows Alpha（2025）の256GB/F-51F紐付けは公式512GB情報と矛盾。削除・移動前に販売証跡を再照合する。
4. 今回の公式調査でmotorola signatureとAQUOS sense11の詳細仕様を追加確認したが、まだJSON/Room/SeedData/UIへ新規フィールドとして完全反映したわけではない。
5. 0.05.69は最後のCI成功版。0.05.70はBase64/Gzip準備工程で停止し、後続テスト未実施。実機テストは保留。
