# Physical RAM evidence backfill — 0.05.70

確認日: 2026-12-29 (JST)

## 反映結果
- 0.05.69 bundled phones.jsonで物理RAM未登録だった50バリエーションのうち46件を根拠付きで補完。
- 残る4件は iPhone Duo（256/512/1024/2048GB）。Xcode 27はiPhone Duoをまだ識別していないとする報道があり、同じSoCという理由だけで12GBと推定することは避けた。
- 反映値は物理RAM。仮想RAM/メモリ拡張とは別。容量違いは同一モデルの公表・確認値を各容量バリエーションに反映した。
- AppleはXcode由来の機種識別情報を確認したMacRumors報道、Samsung/Xiaomiは日本公式仕様を根拠とした。

| メーカー | 機種 | 物理RAM | 対象ストレージ | 根拠 |
|---|---|---:|---|---|
| Apple | iPhone 18 Pro / 18 Pro Max | 12GB | 全登録容量 | [MacRumors / Xcode 27](https://www.macrumors.com/2026/09/09/iphone-18-pro-and-pro-max-ram/) |
| Apple | iPhone 16 / 16 Plus / 16 Pro / 16 Pro Max | 8GB | 全登録容量 | [MacRumors / Xcode 16](https://www.macrumors.com/2024/09/09/ALL-IPHONE-16-MODELS-HAVE-8GB-RAM/) |
| Apple | iPhone 16e | 8GB | 128/256/512GB | [MacRumors / Xcode](https://www.macrumors.com/2025/02/19/iphone-16e-has-8gb-of-ram/) |
| Apple | iPhone 17 | 8GB | 256/512GB | [MacRumors / Xcode 26](https://www.macrumors.com/2025/09/09/IPHONE-17-PRO-IPHONE-AIR-RAM-AMOUNTS/) |
| Apple | iPhone Air / 17 Pro / 17 Pro Max | 12GB | 全登録容量 | [MacRumors / Xcode 26](https://www.macrumors.com/2025/09/09/IPHONE-17-PRO-IPHONE-AIR-RAM-AMOUNTS/) |
| Apple | iPhone 17e | 8GB | 256/512GB | [MacRumors / Xcode](https://www.macrumors.com/2026/03/05/iphone-17e-has-8gb-of-ram/) |
| Samsung | Galaxy S24 | 8GB | 256/512GB | [Samsung Japan official PDF](https://images.samsung.com/is/content/samsung/assets/jp/explore/news/galaxy-s24-launch/NewsRelease_galaxy-s24-launch_240409_v4.pdf#page=5) |
| Samsung | Galaxy Z Fold6 | 12GB | 256/512GB | [Samsung Japan official page](https://www.samsung.com/jp/smartphones/galaxy-z/galaxy-z-fold6-crafted-black-256gb-sm-f956qakasjp/) |
| Samsung | Galaxy Z Flip6 | 12GB | 256/512GB | [Samsung Japan official page](https://www.samsung.com/jp/smartphones/galaxy-z/galaxy-z-flip6-blue-256gb-sm-f741qlbasjp/) |
| Samsung | Galaxy A55 5G | 8GB | 128GB | [Samsung Japan official PDF](https://images.samsung.com/is/content/samsung/assets/jp/explore/news/galaxy-a55-launch-docomo/NewsRelease_galaxy-a55-launch-docomo_240523.pdf#page=4) |
| Xiaomi | Xiaomi 14 | 12GB | 256GB | [Xiaomi Japan official FAQ](https://www.mi.com/jp/support/faq/details/KA-612276/) |

## 未解決
| 機種 | 容量 | 状態 | 理由 |
|---|---:|---|---|
| iPhone Duo | 256/512/1024/2048GB | 未反映 | Xcode側で機種別RAM情報を確認できず。A20 Proが同じという理由による推定は採用しない。 |

## 集計
- 更新したRAM値: 46バリエーション
- 残るRAM未確認: 4バリエーション（iPhone Duoのみ）
- phones.json generatedFrom: SmartphoneAdvisor 0.05.70; 2026-12-29
- phones.json SHA-256: `967039ad17af2b69f40a959c4f041e8d814b5c0ea853c87431448fc426ab4f4b`
- catalog: 210 models / 340 variants / 648 sales listings / 335 price options / 120 audit findings
- iPhone 17の256GBに同一キー（256GB/8GB RAM）の重複が1件あったため、販売情報・価格情報を維持して統合。variants countは341から340へ修正。
- RAM値は物理RAM容量であり、RAM規格（LPDDR世代）や実効メモリ使用量を示すものではない。
