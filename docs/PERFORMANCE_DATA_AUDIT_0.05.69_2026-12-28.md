# SmartphoneAdvisor 0.05.69 実ソース性能データ監査（2026-12-28）

## 監査対象と方法
- GitHub Actions run 52267723012 の source artifact ID 18039142354 をダウンロードし、内包された `SmartphoneAdvisor_0.05.69_source.zip` を展開して確認。
- 監査対象はアプリソース内の `app/src/main/assets/phones.json`、`SeedData.kt`、`PhoneModels.kt`、`PhoneDao.kt`。
- これはソース登録内容の監査であり、実機端末のDB内容を直接ダンプしたものではない。

## カタログの基準値
`phones.json` の `counts` と実データ配列を再集計:
- モデル: 210
- バリエーション: 341
- 物理RAM容量が null: 50（14.7%）
- 物理RAM容量が記録済み: 291（85.3%）
- 発売年別モデル数: 2026年 67、2025年 68、2024年 64、2023年 7、2022年 3、2021年 1
- 発売年別バリエーション数: 2026年 124、2025年 110、2024年 96、2023年 7、2022年 3、2021年 1

注意: JSONの `generatedFrom` は「SmartphoneAdvisor 0.05.58; 2026-12-22 ...」のまま。0.05.69ソースZIPに含まれるアセットだが、生成元メタデータは0.05.58を指している。0.05.69の全DBカタログ件数と同一と断定せず、現状は「同梱 phones.json の件数」として扱う。

## Compute specs（SoC/CPU/GPU/RAM/ストレージ/冷却）
`SeedData.seedVerifiedComputeSpecs` にある検証済みVariant factは11件:
- Pixel 11: 256GB/12GB、512GB/12GB（2）
- Galaxy S26: 256GB/12GB、512GB/12GB（2）
- arrows Alpha2: 256GB/8GB、512GB/12GB（2）
- Xperia 1 VIII: 256GB/12GB、512GB/12GB、512GB/16GB、1024GB/16GB（4）
- nubia Z80 Ultra: 512GB/16GB（1）

同梱JSONの341バリエーションに対する単純比率は3.2%。ただしこの比率は「Compute factのVariant数」であり、項目別充足率ではない。SoCが埋まっていてもGPU/RAM種別/ストレージ規格/冷却が空欄のVariantがある。特にPixel 11 256GB、Galaxy S26両Variant、arrows Alpha2両Variant、Xperia 1 VIII全Variantは、現行factでGPU・RAM種別・冷却等の未登録項目が残る。nubia Z80 Ultra 512GB/16GBはSoC、RAM種別、UFS規格、冷却を登録済みだが、CPU/GPU詳細は未登録。

## PerformanceMeasurement（実測値）
`SeedData.kt` にある `PerformanceMeasurementEntity(...)` initializer は37件で、対象は2つの正確なVariantのみ:
- REDMAGIC 12 Pro 16GB/512GB: 16件
- OPPO Find X10 12GB/512GB: 21件

REDMAGIC 12 ProはAndroPlusのレビューを出典とし、WALTタッチ遅延、Geekbench 7、3DMark Wild Life Extreme Stress Test、PCMark、原神/崩壊：スターレイル30分測定、ストレージ速度を登録。WALTは185Hzと120Hzを別測定としている。記事には旧モデルとの比較表もあるが、現状アプリ登録は12 Proの明示Variantのみ。
出典: https://androplus.jp/entry/redmagic-12-pro-review/

OPPO Find X10はちびめがねレビューを出典とし、AnTuTu、Geekbench、3DMark、ストレージスコア、原神FPS/温度、バッテリー測定を登録。レビュー端末条件として物理12GB RAMとRAM拡張ONを記録。
出典: https://chibimegane.jp/oppo-find-x10-review/

この37件は測定行数であり、37機種のデータではない。計測対象Variantカバレッジは341件中2件（0.6%）。同一モデルの別容量/メモリVariantへ測定値を横展開してはならない。

## 追加調査で発見した未登録候補（まだDB投入しない）
ちびめがねの2026-12-07 Pixel 11/Galaxy S26比較レビューは、Android端末のAnTuTu 11、3DMark Wild Life Stress Test 20回、原神最高設定60FPS約15分、ゲーム後背面温度を同一レビュー内で計測している。
- Galaxy S26: AnTuTu 11 総合3,847,996 / CPU 1,159,872 / GPU 1,524,052。3DMark最高28,046、最低15,836、安定性56.5%、FPS 61〜205。原神平均57.0FPS、45FPS以上維持98.7%、15分後背面44.1℃。
- Pixel 11: AnTuTu 11 総合1,873,493 / CPU 839,248 / GPU 400,837。3DMark最高11,888、最低8,854、安定性74.5%、FPS 40〜89。原神平均37.7FPS。15分後背面41.2℃。
- 記事は同一場所/同タイミングでの比較とする一方、レビュー端末の正確なストレージ/RAM variant、ゲーム実測時のファームウェア・ゲームビルド等が本文で確定できない。したがって現時点では参考調査候補であり、DBの特定Variantに紐付けていない。
出典: https://chibimegane.jp/pixel11-galaxy-s26-iphone17/
参照箇所: 主要仕様、ベンチマーク、3DMark 20回、原神15分、表面温度。

## 重大な残課題
1. 物理RAM容量が未記録のVariant 50件を、モデル公式仕様と販売地域/Variantを照合して補完する。
2. Compute facts 11件を構造化ファイル化し、SoCだけでなくCPU/GPU/RAM種別/ストレージ/冷却を項目単位で充足させる。
3. 実測PerformanceMeasurementは2 Variantのみ。Pixel/Galaxy候補のように出典が見つかっても、レビュー機の容量・RAMが不明なら無理にVariantへ割り当てない。
4. 各測定値のOS/ファームウェア、アプリ/ベンチマーク版、画質設定、測定時間、環境温度、電源モード、測定温度部位を可能な範囲で保持する。
5. 比較画面では異なる測定条件を混ぜず、同一テスト・バージョン・設定・時間・温度測定部位が合わない場合は別枠表示にする。
6. `phones.json` の generatedFrom が0.05.58のままのため、カタログアセット生成・更新手順を確認し、最新版との一致を保証する。

## 次の実装順
- まず50件の物理RAM欠損をモデル別に抽出し、メーカー公式ソースで埋められるものから更新。
- 次にCompute factをKotlin直書きから出典付き構造化データへ分離し、項目ごとの検証テストを追加。
- 並行してPixel 11/Galaxy S26レビューのVariant特定可否を追加調査。特定できない場合は未割当研究資料として保持。
- PerformanceMeasurementはレビュー単位でデータセットを追加し、比較画面の同条件判定と実測値の表示を回帰テスト。
- 実機テストはユーザーの保留方針を維持し、再開指示まで行わない。


## 物理RAM容量欠損50件のメーカー別内訳
- Apple: 42 variants / 13 models（iPhone 16系、16e、17系、17e、Air、Duo、18 Pro系を含む）
- Samsung: 7 variants / 4 models（Galaxy S24、Z Fold6、Z Flip6、A55 5G）
- Xiaomi: 1 variant / 1 model（Xiaomi 14）

この内訳から、Appleは公式仕様でRAM容量を公表していないモデルが多く、Android端末と同じ方法では埋められない可能性が高い。分解調査・信頼できる実測記事など第三者一次資料に近い証拠を探し、容量別に確認できる場合のみ登録する。Apple公式がRAM容量を開示していないことを、根拠のない推定値で埋めてはならない。Samsung/Xiaomiも日本販売Variant・容量とRAMの対応を公式資料で確認してから修正する。
