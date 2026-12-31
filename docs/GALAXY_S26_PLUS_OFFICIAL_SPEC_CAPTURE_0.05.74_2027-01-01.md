# Galaxy S26+ — 日本向け公式仕様追加台帳（0.05.74）

確認日: 2027-01-01（JST）  
対象: Samsung Galaxy S26+ 日本正規販売モデル / 12GB RAM・256GBおよび512GB

## 登録値

| 項目 | 登録値 |
|---|---|
| 本体寸法・重量 | 158.4 × 75.8 × 7.3 mm / 190 g |
| ディスプレイ | 6.7型 Dynamic AMOLED 2X / 3120 × 1440 / 最大120Hz |
| 背面カメラ | 50MP + 10MP + 12MP |
| 前面カメラ | 12MP |
| 動画 | UHD 8K 30fps、FHD 240/120fps、UHD 120fps slow motion |
| 電池 | 4,900mAh（標準） |
| 有線充電 | 45W。Samsungの試験条件で約30分に最大約69% |
| ワイヤレス | Qi2対応。日本向けサポート情報は20W以上区分を示すが、最大W数は今回確認した国内一次資料で確定できず、数値は登録しない |
| SoC | Snapdragon 8 Elite Gen 5 for Galaxy |
| CPU | Octa-core、4.74GHz / 3.6GHz |
| 冷却 | 新設計Vapor chamber。Samsung公称で熱性能約29%改善（S25比） |
| 通信 | 5G Sub6、デュアルSIM（nanoSIM + eSIM / dual eSIM）、Wi-Fi 7、Bluetooth 6.0、NFC、UWB |
| おサイフケータイ | 日本正規販売モデル対応 |
| 防水防塵 | IP68。淡水最大1.5m・最大30分の試験条件（Samsung注記） |
| OS | 発売時Android 16。Android 17版マニュアルも2026-10-16付で掲載 |
| 更新保証 | OS 7世代、セキュリティ7年間。国内製品ページの有効期限は2033-02-28 |
| 国内容量 | 256GB / 512GB、どちらもRAM 12GB |

## 今回あえて登録しない値・未対応フィールド
- GPUの正式な型番、RAM規格、ストレージ規格、SoC製造プロセス: 日本向け一次資料で明確な値を確認できなかったため未登録。
- ワイヤレス充電の最大W数: Samsung Japanのサポート資料はQi2と20W以上区分を示すが、上限数値を特定できないため数値化しない。
- UWB、NFC詳細、対応バンド一覧、USB 3.2 Gen 1、IP68試験条件は一次資料で確認したが、現行Connectivity/耐久データモデルの個別列がないため、今回は誤った列へ詰め込まず根拠資料に保持。別途データモデル拡張対象。\n- ピーク輝度2,600nitsもSamsung公式FAQで確認したが、現行DisplaySpecsEntityに輝度列がないため、現時点では比較値として登録しない。画面縦横実寸mmも未確認。
- 実使用バッテリー時間、ゲームFPS、長時間負荷時温度・消費電力は独立した実測未確認。最大31時間はメーカー動画再生公称値として区別。
- 画面縦横の実寸mmは公式値未確認。対角・解像度から推測しない。

## 公式一次資料
- Samsung Japan 法人向け Galaxy S26+ 512GB 詳細仕様: https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-512gb-sm-s947qzwesjp/
- Samsung Japan 法人向け Galaxy S26+ 256GB 詳細仕様: https://www.samsung.com/jp/business/smartphones/galaxy-s/galaxy-s26-plus-white-256gb-sm-s947qzwasjp/
- Samsung Japan Galaxy S26シリーズ製品ページ（バッテリー/充電説明）: https://www.samsung.com/jp/smartphones/galaxy-s26/
- Samsung Japan 充電対応一覧（45W有線/Qi2）: https://www.samsung.com/jp/support/mobile-devices/my-device-displays-a-water-drop-icon-and-will-not-charge/
- Samsung Japan ワイヤレス充電対応一覧（Qi2）: https://www.samsung.com/jp/support/mobile-devices/issues-with-wireless-charging/
- Samsung Japan Newsroom（国内販売・OS/セキュリティ支援情報）: https://news.samsung.com/jp/galaxy-s26-launch
- Qualcomm Snapdragon 8 Elite Gen 5 platform: https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-elite-gen-5

## データモデル上の注意
- CatalogExpansionは2 variant（256GB/512GB、各12GB RAM）へ共通の同一機種仕様を登録。
- ComputeSpecsEntityは既存行がない場合のみ挿入し、既存データを上書きしない。
- メーカー公称の最大120Hz、最大31時間動画再生、IP68試験条件は、それぞれ最大値・公称条件・規格試験として区別し、実測FPS/実使用時間/水中常用性能と混同しない。
