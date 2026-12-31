# motorola signature — 公式仕様追加台帳（0.05.73）

確認日: 2027-01-01（JST）  
対象: 日本向け motorola signature / 12GB RAM・256GB storage

## 追加した値

| 項目 | 登録値 | 根拠 |
|---|---:|---|
| 本体サイズ | 162.1 × 76.4 × 6.99 mm | Motorola Japan公式仕様 |
| 重量 | 186 g | Motorola Japan公式仕様 |
| 画面 | 6.8型 Extreme AMOLED | Motorola Japan公式仕様 |
| 解像度 | 2780 × 1264 | Motorola Japan公式仕様 |
| 最大リフレッシュレート | 165 Hz（最大値） | Motorola Japan公式仕様 |
| 背面カメラ | 50MP + 50MP + 50MP | Motorola Japan公式仕様 |
| 前面カメラ | 50MP | Motorola Japan公式仕様 |
| 動画 | 8K Dolby Vision 30fps、4K Dolby Vision 60/30fps | Motorola Japan公式仕様 |
| 手ぶれ補正 | メインOIS、望遠OIS | Motorola Japan公式仕様 |
| 電池 | 5,200mAh | Motorola Japan公式仕様 |
| 有線充電 | 90W | Motorola Japan公式仕様 |
| ワイヤレス充電 | Qi 15W、逆ワイヤレス10W | Motorola Japan公式仕様 |
| SoC | Snapdragon 8 Gen 5 | Motorola Japan公式仕様 |
| 製造プロセス | 3nm | Motorola Japan公式仕様 |
| CPU最大クロック | 3.8GHz | Motorola Japan公式仕様 |
| 冷却 | 銅メッシュ、液体金属、6,002mm²ベイパーチャンバー | Motorola Japan公式仕様 |
| 通信 | 5G、デュアルSIM（nanoSIM + eSIM）、Wi-Fi 7、Bluetooth 6 | Motorola Japan公式仕様 |
| OS | Android 16 | Motorola Japan公式仕様 |
| 更新保証 | 最大7年間 | Motorola Japan公式仕様 |
| 防水防塵・耐久 | IP68/IP69、MIL-STD-810H | Motorola Japan公式仕様 |
| おサイフケータイ | 対応 | Motorola Japan公式仕様 |

## 未登録・未確定のまま保持する項目
- GPUの正式名称、RAM規格、ストレージ規格: 今回参照した日本公式仕様で確認できないため未入力。
- バッテリー実使用時間、ゲーム別平均/最低FPS、長時間負荷時の温度・消費電力: 同一条件の信頼できる実測が未確認のため未入力。
- IP68/IP69とMIL-STD-810Hの個別試験条件・試験項目・回数: 規格準拠表示だけでは個々の試験条件を確定できないため、別途詳細調査対象。
- 画面の実寸（縦×横mm）: 公式ページに寸法がなく未入力。筐体寸法や画素比から推測しない。

## 公式一次資料
- Motorola Japan 詳細仕様: https://www.motorola.co.jp/products/signature/specs/
- Motorola Japan 製品ページ: https://www.motorola.com/jp/ja/p/phones/motorola-signature/signature/pmipmje43mf
- Motorola Japan 発売発表（発売日・国内構成・7年間更新保証・通常価格）: https://www.motorola.co.jp/news/2026-11-25-signature/
- SoftBank公式仕様（国内取扱いの通信・CPU周波数補足）: https://www.softbank.jp/mobile/products/smartphone/motorola-signature/

## 実装上の注意
- CatalogExpansion.RecordにComputeTemplateを追加し、SoC/製造プロセス/CPU最大クロック/冷却情報をRoomのComputeSpecsEntityへ登録する。
- ComputeSpecsEntityは既存レコードを上書きせず、未登録時のみ挿入する。既存データを壊さない。
- 最大165Hzは最大値として保持し、常時165Hz・全アプリ165fpsとは表示しない。
- 公式記載のないGPU/RAM規格/UFS規格/実測性能は推定で補完しない。
