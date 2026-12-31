# SmartphoneAdvisor — Project Handoff

最終更新: 2026-12-31 (JST)

## 現行状態サマリー（2026-12-31時点）
- GitHub mainの最新作業コミット（この更新前）: `9f6330ffc1b14857f4d0a47f2b985df45cf3e2a8`。以後のhandoff更新コミットが最新となる。
- 最後のCI成功版: 0.05.69 / versionCode 211。0.05.70はrun #278（52327427093）でBase64/Gzip準備失敗。0.05.70のPython/Gradle/JVM/Android emulator検証は未実行。
- 最新の実ソース確認はrun #278選択元artifactとrun #272成功artifactが同一であることを確認した0.05.69。phones.jsonは210モデル/341バリエーション/648販売リスティング/335価格オプション/120監査所見。
- 実機テストはユーザー指示により保留。優先は国内SKU/仕様/通常価格/実測データの根拠付き拡充と、カタログ誤登録の是正。
- 2026-12-31追加監査: 第4バッチ7モデルは全て既存登録済み。arrows Alpha（2025）の256GB/F-51F紐付けはFCNT公式の512GB仕様と矛盾し、修正前の要再確認。



## 運用方針
- ユーザーにZIPを毎回添付させない。GitHubを継続開発の基点とし、作業側がソース取得・更新・データ収集・修正・テスト・記録を行う。
- ユーザーの主な担当は実機テストと結果・修正案の共有。実機テストは再開指示まで保留し、それ以外の作業は進める。
- 検証済み・過去記録のみ・未確認を区別し、未検証を完了扱いしない。

## GitHubの現状（2026-12-22に再確認）
- Repository: https://github.com/e6e6e6eee666-stack/SmartphoneAdvisor
- Default branch: main
- 接続済みGitHub連携の権限: admin/push = true
- 最新コミット: 1adeb08795c9269aa9e40ea5fd1a68b5e632276d（2026-12-19T14:22:51Z）
- 最新コミットは `SmartphoneAdvisor_0.05.55_catalog-auto-monitor.zip` の追加。
- GitHub mainで確認できる最新の版付きソースZIPは0.05.55。0.05.56以降のmain登録は未確認。

## GitHub Actions（main上の実ファイルを2026-12-22確認）
### .github/workflows/android-validation.yml
- mainに存在。push(main/master)とworkflow_dispatchで起動する設定。
- Java 17、Gradle 9.8.1、Android SDKを準備し、リポジトリ内の最新ZIPを展開。
- Python回帰テスト、assembleDebug、testDebugUnitTest、API 35 Pixel 2エミュレータのconnectedDebugAndroidTestを実行する構成。
- contents: write権限。全テスト成功時に検証済みZIPをGitHubへcommitする処理がある。
- 最新コミット1adeb08795c9269aa9e40ea5fd1a68b5e632276dに対するpushイベントのWorkflow Runは0件。起動・成功は未確認。
- 自動パッチ処理は0.05.47〜0.05.55の旧版系列を前提とするため、新しい版を投入する際は条件と版番号を照合する。

### .github/workflows/catalog-auto-monitor.yml
- mainに存在。毎日02:30 JST（17:30 UTC）とworkflow_dispatchで起動する設定。
- 最新ソースZIP内の監視ツールを実行し、レポートと状態をActions artifactに保存。
- contents: readのみ。phones.jsonを更新してGitHubへcommit/pushする機能はない。
- 実際の定期実行成功は未確認。

## ソース・バージョンの既知情報
- 0.05.55: GitHub mainに登録済み。
- 0.05.56: 過去にLibraryから取得・検査した記録。ZIP SHA-256: 016887d34d8fc882b67d0e7e0c9a64270e289c855195814e7d4c81d1327a48b9、versionCode 198。main登録は未確認。
- 0.05.57 / 0.05.59 / 0.05.61: 検証レポートの過去確認記録あり。各ソースZIP現物の再取得は未確認。
- 0.05.62: 過去に生成した記録はあるが、現物を再確認できていない。正本扱いしない。
- 0.05.63 / 0.05.64: 作成済みとされた過去発言があるが、成果物の実在を確認できていない。存在するものとして扱わない。

## 確定仕様・既知課題
- 日本市場の現行および過去約2年の機種を広く収録。Xiaomi、nubia/REDMAGIC、DOOGEE、Motorola/Edge、OPPO、Pixel、Galaxy、Xperia、arrows、AQUOS等を漏らさない。
- 通常価格は税込一括の公式通常価格のみ。割引・キャンペーン・ポイント・下取り・返却プログラム価格は除外。メーカー/機種/販売チャネル/容量/価格/URL/確認日/条件を保持。未確認は推測しない。
- 自動診断履歴と、ユーザーが明示的に保存する最大3件の診断パターンは別機能。履歴の自動保存を保存パターン機能の代替にしない。
- 診断結果画面には選択機種の比較導線、最初の質問からやり直す導線、最初の画面へ戻る導線を設ける。
- 0.05.56過去検査では比較・再診断・ホーム導線が確認された一方、明示的な「この診断を保存」UIとsaveCurrentDiagnosis()呼び出しが見つからず、最大3件保存が欠落している可能性を指摘。0.05.57以降の実ソースで修正済みか未確認。最新版で再検証する。
- 診断履歴は診断時点の表示情報をスナップショット保存する方針（0.05.57の検証レポートに修正記載）。実装は最新版で再確認する。

## 検証記録（過去の確認。最新版の証明ではない）
- 0.05.56: ZIP CRC、Python compileall、履歴・診断結果・推薦適合・比較行の個別テストはPASS。古い未登録テストが0.05.54/versionCode 196を期待し、0.05.56/198との不一致でFAIL。維持対象Python全件の完走は未確認。
- 0.05.47: 過去CI成功記録はPython72、JVM73、Android emulator9、失敗/skip 0。0.05.56以降のビルド証明ではない。
- 過去の作業環境確認ではJava21のみ、Gradle/Android SDK/adb/wrapperが揃わずローカルAndroidビルド不可。GitHub Actionsを優先する。
- Pixel実機テストは保留。エミュレータと実機を混同しない。

## 次の優先作業
1. GitHub mainとLibraryから0.05.56以降の実ソースZIPを再取得・照合し、正本を確定。
2. Android validation workflowの最新run/artifactを確認し、起動・検証できる状態にする。
3. Catalog monitorをレポートのみから、根拠確認済みデータを監査ログ・差分・回帰テスト付きで安全に反映しcommit/pushできる仕組みに改善。推測値は登録しない。
4. 最新ソースで診断履歴と最大3件の保存パターンを分離検証し、欠落があれば修正。
5. ZIPの再提出を求めず、GitHubを起点に取得・更新・検証・記録を継続。
6. 実機テスト再開時は同一版APKを用意し、確認項目を明確に提示。

## 更新ルール
各作業節目で本ファイルを更新し、版番号、Git commit SHA、ZIP/catalog SHA-256、テスト件数・結果を記録する。


## 2026-12-22 追加確認（GitHub CI・0.05.56差分監査）
- 最新コミットは `1360b619984eff8620ebab7529ca8baa717f0780`。このコミットで起動したAndroid validation run `50913025260` は completed/success。
- CIが実際に選択したソースは `SmartphoneAdvisor_0.05.55_catalog-auto-monitor.zip`。選択元アーティファクトをダウンロードして確認し、ZIP CRC正常、内容1022ファイル。
- 0.05.55 CI結果：Python回帰75/75 PASS、JVM/JUnit 75/75 PASS、Android instrumented/emulator 12/12 PASS（API 35 Pixel 2）、assembleDebug成功、APK artifact生成。これはGitHub Actions上のエミュレーター検証であり、実機検証ではない。
- 0.05.55カタログ：207機種、335バリエーション、638販売情報、323通常価格情報。
- Libraryに0.05.56ソースZIP現物あり。SHA-256 `016887d34d8fc882b67d0e7e0c9a64270e289c855195814e7d4c81d1327a48b9`、versionCode 198、ZIP CRC正常。
- 0.05.55と0.05.56のMainActivity差分を直接確認。0.05.56では自動診断履歴を追加する一方、0.05.55に存在した診断結果画面の「この診断を保存」UI、保存コールバック、最大3件の保存診断画面（編集・再診断・名称変更）が置き換えられている。0.05.56内に `saveCurrentDiagnosis()` の定義は残るが、呼び出し箇所が0件。したがって、ユーザー仕様である「自動診断履歴」と「明示的に保存する最大3件の診断パターン」の両立は0.05.56では未達（コード静的確認）。
- 0.05.56はGitHub mainに未登録。0.05.55がGitHub上の最新かつCI成功確認済みの基準版。0.05.56は自動履歴の変更を取り込む候補だが、そのまま最新版として採用しない。

## 次の作業順（2026-12-22更新）
1. 0.05.55をCI成功済み基準として保持し、0.05.56の診断履歴機能を差分移植する。
2. 自動履歴と最大3件の明示保存を独立させる。診断結果の保存ボタン、保存済みパターン一覧、編集/再診断/名称変更/削除、上限3件を復旧し、自動履歴は別画面・別DAO用途として維持する。
3. 診断結果画面の比較導線（2台以上選択時に有効）、診断最初からやり直す導線、ホーム導線が同時に残ることを回帰テストで固定する。
4. GitHub Actionsの版検出・自動修復処理が新しい版でも破綻しないことを確認してから、新版ZIPを作成・登録しCIを実行する。
5. その後にカタログ監視の根拠付き自動反映（監査ログ・差分・回帰テスト必須）へ進む。実機テストはユーザー再開指示まで保留。


## 2026-12-22 0.05.57確定・CI検証結果
- 0.05.57の正本ソースZIPをGitHub mainへ登録済み: `SmartphoneAdvisor_0.05.57_source.zip`。
- ソースZIP SHA-256: `a053b0a2e86830895b274f00ea7f9004e08a9eb41c642e99a819626d6d369678`。CIで作成したZIPは1,590,478 bytes。
- 登録コミット: `16bf9b8fbf6af597a3231d42aecef40692255894`（GitHub Actions botによるZIP登録）。
- 検証対象コミット: `63b853f0eb62e85e5c6b5c4af5f918cf68be11da`。Android validation run `50918502286` は completed/success。
- Python回帰テスト: 77/77 PASS。
- Gradle `assembleDebug` と `testDebugUnitTest`: BUILD SUCCESSFUL。
- Android instrumented test: `connectedDebugAndroidTest` BUILD SUCCESSFUL（API 35エミュレーター）。実機検証ではない。
- APK artifact: `SmartphoneAdvisor-debug-apk`（artifact ID `17488047761`、11,332,215 bytes）。Actions artifactsに保存済み。
- 0.05.57のDB versionは16。Migration 15→16で既存診断パターンをSAVEDとして保持し、自動生成履歴をHISTORYとして分離する実装を投入。
- 診断結果からの明示保存、保存パターン最大3件、保存パターンと自動履歴の分離を回帰テストで確認。実機での画面操作・永続化動作は未確認。
- カタログ監査の記録: 207機種、335バリエーション、638販売情報、323通常価格情報。監査スクリプトの構造検査でエラー0・警告0（価格根拠の個別再確認完了を意味しない）。
- 旧来の「main上の最新ソースは0.05.55」「0.05.56以降の登録未確認」という記述は本項で更新。現在のGitHub main正本は0.05.57。

## 0.05.57以降の次工程
1. 実機テストは引き続き保留。ユーザーから再開指示があるまで依頼しない。
2. 診断結果・保存パターン・自動履歴・比較画面のコードを再監査し、UI導線とDAO/Roomの整合を確認する。
3. カタログは既存登録数だけで完了扱いせず、メーカー別・シリーズ別に2024年以降と現在販売中モデルの抜け、容量/販路/価格根拠を照合する。
4. Catalog auto monitorは現状レポート生成中心でphones.jsonを自動更新しない。根拠URL・確認日・差分・監査ログ・回帰テストを必須にした安全な反映機構を別工程として設計・実装する。


## 2026-12-22 0.05.60 processor-data integration: CI failure and correction
- Latest main commit before this note: `a3fc7b6e3d445a576be3e2c6d58c546401a3a48a` (workflow patch-anchor correction).
- Latest completed validation attempt before the correction: Run #179 / `50930258151`, conclusion FAILURE.
- CI selected `SmartphoneAdvisor_0.05.59_source.zip` (artifact `17493612565`; selected archive SHA-256 `bfaf0be142070ca71a6c9f3c9ee8aad113c17677c576bc28277e82cbed5f4fc4`).
- 0.05.60 preparation stopped at `SeedData existing-variant compute backfill anchor missing`. This occurred before the Python regression suite, Gradle build, JVM tests, or Android emulator tests. The 78 Python tests shown in the report were the unchanged 0.05.59 tests, not a 0.05.60 validation.
- Root cause: the workflow patch relied on an exact multiline text anchor for an existing-variant branch in `SeedData.kt`. Replaced this brittle exact-match operation with bounded start/end slicing around the existing variant branch. Correction committed as `a3fc7b6e3d445a576be3e2c6d58c546401a3a48a`.
- The corrected workflow has not yet been validated by a new CI run. 0.05.60 is NOT a verified source ZIP and must not be treated as released/current.
- Source inspection confirmed `SeedData.kt` has a single matching existing-variant branch in the selected 0.05.59 ZIP. The 0.05.60 workflow patch is intended to backfill the full specification templates for existing variants as well as new installs; idempotence and Room behavior still require CI/runtime tests.
- Official-source cross-checks for the three intended Japan additions:
  - REDMAGIC 12 Pro: Japan official launch/price/spec pages confirm 12+256GB, 16+512GB, 16GB+1TB and list regular prices ¥179,800 / ¥199,800 / ¥234,800; early reservation discounts are separate and must not replace regular price. Sources: https://jp.redmagic.gg/blogs/product-information/redmagic-12-pro and https://jp.redmagic.gg/pages/redmagic-12-pro-launch
  - OPPO Find X10: OPPO Japan launch and specification pages confirm 12GB RAM with 256GB/512GB storage, Dimensity 9600M, 8,000mAh, and official direct prices ¥179,800 / ¥199,800. Sources: https://www.oppo.com/jp/newsroom/press/findx10-release/ and https://www.oppo.com/jp/smartphones/series-find-x/find-x10/specs/
  - OPPO Find X10 Pro Max: OPPO Japan launch/spec pages confirm 12GB+512GB, Dimensity 9600 Pro, 8,000mAh, and Japan sales channels; OPPO store lists ¥249,800. Sources: https://www.oppo.com/jp/newsroom/press/findx10promax-release/ and https://www.oppo.com/jp/smartphones/series-find-x/find-x10-pro-max/specs/
- Important data-quality gate: do not publish estimates or inferred support flags as confirmed physical specs. Any dimensions derived from screen geometry must remain explicitly labeled estimates. Values in the workflow-generated spec template still need field-by-field verification against the cited manufacturer pages before release.
- Next: run CI against corrected workflow; inspect all generated 0.05.60 records and test output; correct any further patch/schema failures; only then package/register 0.05.60. Keep physical-device testing paused.


## 2026-12-26: マルチウィンドウ比較（ユーザー提案・未実装）
- YouTube再生中にYahoo検索やゲームを操作する用途。分割画面、上下左右交換、表示比率・幅の変更、フローティング窓の移動・サイズ変更を比較候補とする。
- OS・メーカー・機種・バージョンとアプリ側制約を区別。動画再生継続、ゲーム同時動作は別項目。対応可否は公式根拠と実機検証を区別し、未確認を断定しない。
- 既存の診断・比較への追加範囲、優先度、画面構成は未決定。既存仕様を勝手に変更しない。
- 0.05.60 Run #184 (50934424892) は失敗。準備工程は通過したが Python 回帰 test_new_japan_smartphones_0_05_60.py が失敗（77/78）。Androidビルド・エミュレーターは未実行。原因の詳細調査と修正が次工程。0.05.60 は未検証。


## 2026-12-27: 0.05.60 Run #185 failure analysis and workflow repair
- GitHub main commit before repair: 22bd56ecaad9fc65f38216e8030d10566d93fb3f. Run #185 (51960967580) selected 0.05.59 source ZIP and successfully prepared 0.05.60.
- Python regression: 77/78. Failure was a test-generation bug in .github/workflows/android-validation.yml: appended checks referenced undefined variable `r`, while the test defines `root`. Traceback: NameError at test_new_japan_smartphones_0_05_60.py line 37. Earlier checks for three new Japan models/six variants, prices, seed, history/migration passed.
- Corrected all four generated test path references from `r/` to `root/` in workflow file. Repair commit: 79fdde0d1d247b54c0a1cb8edbd6e3315727538c.
- This repair changes CI test generation only; it does not yet prove 0.05.60 passes. No Android build/JVM/emulator validation has run after the repair. Need a new workflow run and inspect all results before packaging/registering 0.05.60.
- Latest selected source archive from Run #185 was 0.05.59, 1,605,172 bytes; artifact SHA-256: 4f71de22e8c272ef138379df81010a8c55463b02c05cc3f4bf58a0a6d29b0702.
- Physical-device tests remain paused. Continue catalog/spec verification and add a distinct, evidence-backed multitasking/multi-window comparison data model without silently changing user-facing scope.


## 2026-12-27 continuation: 0.05.60 pipeline correction and official catalog verification
- Current main commit after workflow edits: 0d96a37f510aafc736c9f25384a625ac5384da15 (workflow file content SHA eb4444f81bf74844cfb95424ce235012bb1d60ab).
- Run #185 (51960967580) failed at Python regression 77/78 because the generated test used undefined `r` instead of the test's `root`. The workflow generator's four appended references were corrected to `root` in commit 79fdde0d1d247b54c0a1cb8edbd6e3315727538c.
- Further review found REDMAGIC 12 Pro had remained PREORDER in the 0.05.59 base even though the official launch notice says regular sales began 2026-12-25 at noon. Workflow 0.05.60 now updates all three JSON variant listings and the three SimFreeCatalogSeed entries to AVAILABLE, updates the audit finding date/details, and extends the 0.05.60 generated Python test to assert the new state. Official sources: https://jp.redmagic.gg/blogs/product-information/redmagic-12-pro and https://jp.redmagic.gg/products/redmagic-12-pro .
- Official current product page displays REDMAGIC 12 Pro 12GB+256GB at ¥179,800 and labels the product as on sale; official launch notice gives normal prices of ¥179,800 (12/256), ¥199,800 (16/512), ¥234,800 (16/1TB), excluding launch discounts/coupons.
- Official OPPO Japan release/spec pages confirm Find X10 and Find X10 Pro Max launch on 2026-12-17; Find X10: 12GB/256GB or 512GB, Dimensity 9600M, 8,000mAh, 120Hz adaptive / 144Hz in some game scenes, FeliCa, IP66/IP68/IP69; Pro Max: 12GB/512GB, Dimensity 9600 Pro, 8,000mAh, same refresh caveat, IP66/IP68/IP69. Pro Max press/spec page does not list Osaifu-Keitai, so keep that field UNKNOWN, not NOT_SUPPORTED. Sources: https://www.oppo.com/jp/newsroom/press/findx10-release/ ; https://www.oppo.com/jp/smartphones/series-find-x/find-x10/specs/ ; https://www.oppo.com/jp/newsroom/press/findx10promax-release/ ; https://www.oppo.com/jp/smartphones/series-find-x/find-x10-pro-max/specs/ .
- Data-model issue to resolve: current DisplayTemplate stores a single refresh value and the catalog uses 144Hz for OPPO Find X10/Pro Max, but official spec distinguishes 1-120Hz adaptive operation and 144Hz only in some game scenes. Do not present 144Hz as a universal refresh rate. Consider separate standard max refresh and game-only peak fields in a future schema migration; not yet implemented.
- Local audit of the downloaded Run #185 selected-source artifact: nested source was SmartphoneAdvisor_0.05.59_source.zip (1,605,172 bytes). Catalog actual counts: 210 models / 341 variants / 648 sales listings / 335 price options / 120 audit findings. 318 sales listings have no price options; 268 of those are marked AVAILABLE. Largest gaps by brand: Samsung 70, Apple 68, Google 43, SHARP 31, Xiaomi 26, OPPO 18, FCNT 15, Sony 12. This is a gap inventory, not proof those prices are unobtainable. The 0.05.59 workflow subsequently adds six verified OPPO carrier/free-style sales registrations, taking listings to 654, without prices; expected no-price count therefore rises by six unless separately filled.
- Local Python baseline on extracted 0.05.59 source: all 78 maintained regression tests passed in seven batches (12 tests per batch except final 6). The first all-at-once run timed out after test 32; the seven clean batch runs completed and merged to 78/78 PASS. This is local Python-only evidence for 0.05.59, not CI, Android build, JVM, Room emulator, or 0.05.60 verification.
- Workflow file is active, but no new push-triggered workflow run was returned for repair commits. Workflow dispatch is not exposed through the connected GitHub actions; wait for scheduled run or trigger manually through GitHub Actions UI if needed. Do not claim CI passed.
- Physical-device tests remain paused. Current next actions: validate 0.05.60 CI after a new run; then fix data-model representation for refresh rates; prioritize verified current-sale price gaps and detailed official technical specs; preserve all existing catalog rows and sales registrations.


## 2026-12-27: technical-spec coverage audit
- Added `docs/TECHNICAL_SPEC_COVERAGE_AUDIT_2026-12-27.md` in commit e05e02e6193838eec3c4309b0b0cf993db0f4c41.
- 0.05.59 static audit: CatalogExpansion has 201 records, but populated templates only 20 physical, 18 display, 11 camera, 59 battery, 14 connectivity, 13 software, and zero compute templates. SeedData has one explicit compute initializer in the base source. 0.05.60 intends to add compute details for six variants across three new models only.
- Existing ComputeSpecsEntity is limited to SoC/process/CPU/GPU/RAM/storage/cooling/source metadata; measured benchmark/FPS/frame pacing/touch latency/app switching/background retention/thermal/battery runtime fields are not yet represented.
- Proposed next data-model design (not implemented): separate ordinary/adaptive display refresh from game-only peak refresh; typical vs rated battery capacity; wired vs wireless charge wattage; standardized measured-performance evidence with version, conditions, device variant and source.
- Latest main commit now includes the workflow repair, 0.05.60 REDMAGIC availability update, and technical coverage audit. No CI run is confirmed for these commits. Python 78/78 applies only to locally extracted 0.05.59.



## 2026-12-27: 0.05.60 second CI attempt, data-quality corrections and review evidence

- Latest workflow repair commit: `6aec9a2847b21fc7a79f4007bc227d10e3760b25`. It corrects two Python string-escape defects in the 0.05.60 generator: Kotlin template insertion must emit a real newline, and `phones.json` must end with a real newline rather than literal backslash+n.
- Run #193 (commit `b506bc732c25f0749e410f280510ac13248f13ee`) failed during preparation because the seed guard incorrectly assumed the REDMAGIC 12 Pro 256/512/1024GB entries all had 12GB RAM. Actual RAM is 12/16/16GB. The workflow was changed to match PREORDER status while preserving each row's RAM value.
- Run #196 (commit `18acf43f92f2dce7c69c8e19c2fffdae825e03a2`) passed the preparation step, then Python regression failed 51/78. The 51 failures shared one cause: malformed trailing literal `\\n` in `phones.json`; 27 tests passed, including the two diagnosis-history/migration tests. Android build, JVM tests and emulator tests were skipped. The second escaping repair is committed above; a new CI run is required to validate it.
- 0.05.60 remains unverified and is not a releasable source ZIP. The selected input archive is still the 0.05.59 source ZIP. Do not claim Android build/runtime success.

### Additional official-source data corrections in the 0.05.60 generation step
- OPPO Find X10 / Pro Max: the single `refreshRateHz` field now stores 120Hz (ordinary adaptive maximum); the note separately says 144Hz is available only in some game scenes. The schema should later separate these structurally.
- OPPO Find X10 Pro Max Osaifu-Keitai remains UNKNOWN because the Japanese official page does not explicitly establish unsupported status.
- OPPO Find X10 / Pro Max battery note records typical 8,000mAh and rated 7,790mAh, plus up to 80W wired and 50W wireless charging. Pro Max official spec also lists 55W PPS.
- REDMAGIC 12 Pro official availability correction is retained: all three storage variants change from PREORDER to AVAILABLE, preserving 12/16/16GB RAM variants.

### Performance data model correction and initial independent-review research
- Static source re-audit confirms `PerformanceMeasurementEntity` and its Room table/DAO already exist (AnTuTu/Geekbench score/version, average/min/max FPS, stability, average/max temperature, average power, duration, device mode, conditions, sample count, source URL and checked timestamp). The prior audit wording that those measurements were not represented was too broad.
- No application-source `PerformanceMeasurementEntity(...)` initializers were found in 0.05.59, and the DAO data is not consumed by the comparison UI. Thus the schema exists, but the measurement dataset/UI integration is effectively empty.
- A source-backed review evidence section was added to `docs/TECHNICAL_SPEC_COVERAGE_AUDIT_2026-12-27.md` (commit `a7ef031a3f56087c337b47c0450cd89d6ee19494`). Initial findings include:
  - OPPO Find X10 12GB+512GB Japan review: Geekbench 7 single/multi 1,396/5,737; 3DMark Wild Life Stress 13,109/13,060, 99.6%; AnTuTu v12.0.3 high-performance 3,629,698; Genshin 15-minute tests average 52.3fps and 57.9fps under two areas; PCMark 100%-20% 28h50m at 50% brightness; one-hour Genshin rear temperature 41.7°C. Source: https://chibimegane.jp/oppo-find-x10-review/
  - OPPO Find X10 Pro Max 12GB+512GB India review: AnTuTu v12 3,860,760; Geekbench 7 2,558/9,176; 3DMark Wild Life Extreme 6,232 / 37.32fps; stress stability 82.6%. Source: https://www.smartprix.com/bytes/oppo-find-x10-pro-max-review-with-pros-and-cons/
  - REDMAGIC 12 Pro 16GB+512GB North America review: GameBench PUBG Smooth average 111.6fps / 1% low 91.3fps; HD average 89.2fps; Ultra average 40.6fps / 1% low 28.2fps. Source: https://www.notebookcheck.net/RedMagic-12-Pro-gaming-test-How-much-of-a-difference-does-185-Hz-make.1470852.0.html
  - OPPO Find X10 app retention: Smartprix reports approximately 7–8 apps in memory including 1–2 heavy apps, with the heaviest (often a game) sometimes killed. Exact tested storage variant is not specified, so this is model-level qualitative evidence, not a variant-specific numeric row. TechRadar also reports no slowdown with many apps left open, but gives no count.
  - REDMAGIC 12 Pro 9to5Google review reports Monster Hunter Outlanders at locked 60fps for over an hour with about 10% battery consumed, and a 3DMark Solar Bay Extreme decline from 2,065 to 1,169 over 20 minutes with temperature around 50°C; exact RAM/storage variant is not stated.
- These review results are documented evidence candidates, not yet inserted into the app's Room measurement rows. Next data step: populate exact-variant measurements only where the review identifies the tested RAM/storage variant and preserve region, test version, settings, test duration and source. Keep unspecified-variant results as model-level observations until the data model can represent them without misattribution.
- Current AVAILABLE price gap inventory remains based on 0.05.59: 268 AVAILABLE listings without price options; prioritise these after 0.05.60 CI is repaired. Do not infer missing prices.

## 2026-12-27 continuation — 0.05.60 pipeline repair and measured-data expansion

- Source of truth remains GitHub main. The selected base ZIP for the current validation cycle is `SmartphoneAdvisor_0.05.59_source.zip` (SHA-256 `bc3d282f93b25719354dc687b47932535f2e34aae269beeaceb528c618132458`).
- Run #201 failed its Python regression suite on two price-gap audit checks. Both failures were caused by the generated 0.05.60 catalog mutation changing `phones.json` without regenerating the pinned price-gap CSV/Markdown audit and JSON SHA-256.
- Workflow fix committed as `6a1f1cbb353ccdd2ad73906a70aa495ab8ea3bc0`: regenerate the price-gap audit after the 0.05.60 catalog mutation.
- Run #202 then exposed a workflow script error (`NameError: subprocess is not defined`). Fixed by importing subprocess only in the 0.05.60 generation block; commit `9afd980451b3814cbc5fcd0a5fc1567f73b2a51d`.
- Run #203 (commit above) was queued/in progress at handoff update; do not call it PASS until all jobs, Python tests, Gradle/JVM tests, APK build and Android instrumentation status are read.
- New source-backed Japan review evidence appended to `TECHNICAL_SPEC_COVERAGE_AUDIT_2026-12-27.md`, commit `9127f444f825c8c00c292f02b2a3d568c460be21`:
  - REDMAGIC 12 Pro Japan 16GB+512GB (AndroPlus): WALT touch latency 24.4ms at 185Hz / 33.9ms at 120Hz; average movement rate 482Hz; full-white brightness 1,524nit; measured weight 231.5g; 30-minute Star Rail 60.4fps with liquid cooling off vs 60.3fps on, battery max 45°C vs 46°C.
  - REDMAGIC 12 Pro Mobile-com review (variant unspecified): AnTuTu v12 max 4,210,771; max device temp approx 43°C; 30-minute Genshin approx 44°C and Wuthering Waves approx 47°C. Keep model-level, not variant-specific.
  - OPPO Find X10 BIC SIM: AnTuTu v12.0.4 3,613,748; normal refresh ceiling remains 120Hz with 144Hz only in some game scenes.
- Existing `PerformanceMeasurementEntity` schema supports benchmark version, score, FPS, stability, temperatures, power, duration, conditions, sample count and source; however the 0.05.59 app source had no populated measurement records and comparison UI does not consume them. These measurements are documented research, not yet imported into user-visible comparison.
- Background-app retention remains a separate data gap. Smartprix's Find X10 report says approximately 7–8 apps retained, but does not identify exact storage variant or fixed workload; treat as qualitative/model-level only. No controlled same-app-set retention/relaunch test has been collected for the Japanese REDMAGIC 12 Pro.
- Next: finish Run #203; inspect 0.05.60 generated artifact and test report; then design a versioned import for performance_measurement rows and comparison UI display without mixing variants, regions, benchmark versions or test conditions. Expand missing official normal-price options for currently AVAILABLE sales listings (0.05.59 baseline: 318 listings missing price options, 268 AVAILABLE; workflow adds 6 OPPO sales listings, expected 324 gaps pending artifact verification).

- Additional 2026-12-27 cross-check: K-tai Watch explicitly confirms Japan OPPO Find X10 Pro Max is not Osaifu-Keitai/FeliCa compatible (12GB+512GB Japan review unit). Earlier UNKNOWN was too conservative; 0.05.60 generator and Room assertion corrected to NOT_SUPPORTED in `5e280d5a91e34dca900d73e20e37e226549b5442`. Source: https://k-tai.watch.impress.co.jp/docs/review/2165313.html.
- Further OPPO Pro Max multitasking reviews added to the technical audit: ChinaMobileMag tested a China-import 16GB+512GB unit and noted many apps/simultaneous use without slowdowns, but background retention may require power-management adjustments; Beebom reports longer app retention but no count or fixed workload. These remain qualitative and region/variant-separated. Audit commit `6d2201a324d2e166026b4b8889fa1a28a72758e9`.
- Runs #206–#208 are overlapping validation runs triggered by successive workflow/docs commits. The final relevant run must be checked against the latest main SHA; older runs may be stale and must not be used to claim current source validation.

## 2026-12-28: user device feedback and 0.05.65 in progress
- User installed/tested 0.05.64 and reports substantial improvement: 2- or 3-device comparison now works, comparison values are easier to read, and the new result flow is much better.
- New user requests:
  1. Comparison ranking tint: best = blue, middle = neutral/current appearance, worst = red. Apply only where metric direction is meaningful; do not treat higher as always better.
  2. Launcher/app name must be 「【スマ選】スマホ選び診断」 only. Do not display stale build numbering such as 0.05.48検証版 in app labels; retain version only as internal build metadata.
  3. Remove the charging-environment question (frequent charging / unable to charge outside / mobile battery use). These are not battery endurance preferences. Battery assessment should communicate measured hours for meaningful use cases such as continuous gaming and video.
- Verified 0.05.64 source archive from Run #232 selected-source artifact: the nested base source was 0.05.63; CI generated and committed the 0.05.64 source archive. The generated 0.05.64 source was independently confirmed in Run #236 report artifact: versionCode 206, versionName 0.05.64.
- 0.05.65 patch committed to GitHub:
  - Patch: patches/apply_0_05_65_ui_battery_runtime.py
  - Workflow applies it when SOURCE_VERSION == 0.05.64 and packages a validated 0.05.65 archive after all tests pass.
  - versionCode 207 / versionName 0.05.65.
  - Main and debug app labels unified to 【スマ選】スマホ選び診断.
  - Charging-environment screen removed from questionnaire path; legacy saved answer ignored by recommendation scoring.
  - Comparison tint added for directional numeric metrics only. Lower-is-better metrics include weight, latency, temperature and power; higher-is-better metrics include battery capacity, charging wattage, update years, RAM/storage and measured performance. Unknown/unmeasured and ambiguous metrics remain neutral; equal values share rank.
- CI correction history:
  - Run #234 failed because the patch guard expected 0.05.63 instead of the actual 0.05.64 source.
  - Run #235/#236 reached patch execution but exposed a comparison renderer anchor mismatch (0.05.64 had already changed to equal-width columns) and stale tests pinned to version 0.05.64.
  - Run #237 applied patch but Python regression was 74/79. Five failures: four maintained version guards still expected 0.05.64/versionCode 206; the new UI test expected the pre-0.05.64 cell-renderer call. These were corrected in the patch.
  - Run #238 (GitHub Actions run ID 52174307145) has successfully completed source extraction, 0.05.65 patch preparation and Python regression suite; the build/JVM step was still in progress at last check. Do not mark 0.05.65 validated until APK build, JVM tests, emulator tests and artifacts are verified.
- Battery runtime research gathered, but not yet added to app data/UI:
  - PhoneArena Galaxy S26: 15h48 browsing / 8h54 video / 10h06 gaming / 6h37 composite; 4,300mAh. https://www.phonearena.com/reviews/samsung-galaxy-s26-review_id7907
  - PhoneArena REDMAGIC 12 Pro: 23h34 browsing / 14h48 video / 13h31 gaming / 10h08 composite; 8,400mAh. https://www.phonearena.com/reviews/redmagic-12-pro-review-the-new-king-of-gaming-phones_id8083
  - PhoneArena's common battery protocol uses 200 nits, Wi-Fi, 100% battery health; browsing scripted, video playlist streaming, gaming 3D GPU workload. https://www.phonearena.com/phones/benchmarks/battery
  - Expert Reviews Pixel 11: 25h25 looping video, different protocol, not directly comparable with PhoneArena results. https://www.expertreviews.co.uk/technology/phones/google-pixel-11-review
  - GSMArena Pixel 11 Active Use Score 15h40 is a composite index, not continuous gaming time. https://www.gsmarena.com/our_google_pixel_11_battery_life_and_charging_tests_are_ready-news-74513.php
  - These third-party tests do not identify exact Japan RAM/storage SKU consistently. Keep evidence model-level unless the exact tested variant is documented.
- Next battery implementation should add a separate battery_runtime_measurement table with modelId, nullable deviceVariantId, scenario, runtime minutes, test-suite identity/version, brightness/network/workload, firmware/region, tested-SKU note, source URL and checkedAt. UI must show measured hours and protocol/source; only compare identical test protocols/conditions. Do not convert mAh into runtime or extrapolate short tests.
- Real-device test is now active again because user supplied 0.05.64 device results; next build should be supplied for the user only after CI validation. User remains responsible for physical operation feedback, not code edits.


## 2026-12-28: 0.05.65 CI completion and verified catalog coverage baseline

- Corrected the previous in-progress note: GitHub Actions run #238 (ID `52174307145`), head commit `216d6b2e885bafa55bc3c59542f91049062553e1`, completed successfully.
- Verified from the uploaded run artifacts:
  - Python regression: 79/79 PASS.
  - JVM unit tests: 75/75 PASS (7 test classes; zero failures/errors/skips).
  - Android instrumented tests: 17/17 PASS; zero failures/skips.
  - APK artifact upload succeeded; validated 0.05.65 source archive was generated and committed.
  - Build metadata: versionName 0.05.65 / versionCode 207; main and debug app labels both `【スマ選】スマホ選び診断`.
- Source archive extracted from the run's test-reports artifact and audited directly. Actual 0.05.65 counts: 210 models / 341 variants / 648 sales listings / 335 price options; 160 variants have at least one price option; 50 variants have null RAM; 27 variants have no sales listing. Release years: 2026:67, 2025:68, 2024:64, 2023:7, 2022:3, 2021:1.
- Updated 201 CatalogExpansion records have populated templates: physical 21, display 18, camera 11, battery 59, connectivity 14, software 13. These are source-template counts, not field-level runtime coverage.
- Compute facts are seeded for six exact variants across REDMAGIC 12 Pro (12/256, 16/512, 16/1TB), OPPO Find X10 (12/256, 12/512), OPPO Find X10 Pro Max (12/512), plus one legacy Dimensity 7050 seed.
- 38 explicit measured-performance rows exist in SeedData: REDMAGIC 12 Pro 16GB+512GB: 16; OPPO Find X10 12GB+512GB: 22. These do not cover the rest of the catalog.
- Static source search found no application-layer reads of performance-measurement DAO methods outside DAO/tests; stored evidence is not yet proven to appear in the comparison UI. Add a tested UI/data-flow connection.
- Battery runtime research is still not imported into a protocol-aware dedicated table or user-facing hours display.
- New audit: `docs/TECHNICAL_SPEC_COVERAGE_AUDIT_0.05.65.md` (commit `400d33a11b2901691841c1aab9b1cd386910b4df`). It records the exact counts, evidence boundaries and priorities.
- Current position: 0.05.65 build and automated tests verified; technical catalog completeness remains insufficient. Next work is variant-level coverage inventory, official Japanese specification backfill, AVAILABLE sales-price reconciliation, and measured-data UI integration. Do not label the catalog complete based on CI success.


### Audit correction — performance-measurement UI integration (2026-12-28)

- The 0.05.65 coverage audit initially stated that performance-measurement DAO data was not connected to the app layer. That statement was incorrect and has been corrected in `docs/TECHNICAL_SPEC_COVERAGE_AUDIT_0.05.65.md`.
- Verified implementation: `MainActivity.kt` loads `getPerformanceMeasurementsForDevices(comparisonIds)` when the comparison screen is active. The comparison composable constructs metric rows aligned by test type/name/version/score type/unit/normalized conditions. This integration already exists.
- Actual limitation: only two exact variants currently have measurement rows (REDMAGIC 12 Pro 16GB/512GB and OPPO Find X10 12GB/512GB); other selected variants therefore show `未測定` for those tests.
- Separate confirmed gap: `compute_specs` is persisted but not joined by `getComparisonItems` or `getDeviceDetail`; `getComputeSpecs` has no app-layer caller. SoC/CPU/GPU/RAM-type/storage-type data is not yet visible in detail/comparison UI.
- Method correction: inspect both DAO declarations and their call sites in MainActivity/composables before making any claim about whether data is wired to the UI.


## 2026-12-28: 0.05.69 verified and next data-coverage work

### Current verified source and CI
- GitHub main current source ZIP: `SmartphoneAdvisor_0.05.69_source.zip`.
- Source ZIP file is present in the main branch tree. GitHub Actions run #272 / ID `52267723012`, commit `207a8d18ac178ee517687c8b83e35aa8d3611aaa`, completed `success` on 2026-12-28.
- Job `android-validation` completed success. Python regression suite, APK build/JVM tests, Android instrumented tests, source ZIP packaging/commit, APK upload, and report upload all succeeded. Emulator tests are not physical-device tests.
- Artifacts: APK `18039466592` (SHA-256 digest `75628502c9ce4fd71ab87b289d8b9827b6554db854ffa18979f52485dff71ff7`); source `18039142354` (SHA-256 digest `7ece9544d3568d63085fd5f1affbe5db4dfff1fb1e1a92f9df1960e30bbbc8aa`); test reports `18038204752`. Artifacts had not expired at verification time.
- Version: 0.05.69 / versionCode 211.
- 0.05.69 connects exact-variant compute facts to quick one-phone diagnosis. Gaming reasons can display CPU configuration/clock, GPU, physical RAM type, storage type and cooling; missing SoC/GPU facts create a caution and do not reject an otherwise eligible phone.
- Runtime assertions cover Pixel 11 512GB candidate projection (Tensor G6 / Zoned UFS) and nubia Z80 Ultra 512GB (LPDDR5X / cooling detail).
- Physical-device tests remain paused as requested.

### Scope and data-coverage caveats
- The latest technical coverage audit currently stored in docs is explicitly based on 0.05.59, not 0.05.69. Its 210 models / 341 variants and its CatalogExpansion field counts must not be represented as a newly re-counted 0.05.69 inventory.
- 0.05.59 audit found that the performance-measurement table existed but had no populated `PerformanceMeasurementEntity` initializers and was not consumed by comparison UI. This remains an unresolved import/integration task until the latest source is inspected.
- The 0.05.59 audit's statement that no measurement rows were seeded is historical and cannot be carried forward as a current-state claim. Patch history confirms 0.05.61/0.05.62 imported REDMAGIC 12 Pro 16GB+512GB WALT, Geekbench, 3DMark, PCMark, game and storage measurements, and 0.05.61/0.05.62 added measurement-aware comparison rendering with condition matching. The 0.05.63 compressed OPPO patch is present and was part of the workflow sequence, but its exact imported record coverage has not yet been independently re-audited. Do not say all review evidence is unimported; recalculate latest per-model/per-variant measurement rows from 0.05.69 before deciding the remaining data gap.
- Important documentation discrepancy: the generated `WORK_LOG_0.05.69.md` claims detailed three-phone gaming reasons were grouped into one concise reason. The actual 0.05.69 patch `patches/apply_0_05_69_single_diagnosis.py` only edits `SinglePhoneDiagnosticEngine.kt`, its unit tests, Android runtime test assertions, Gradle version fields and work log; it does not edit `RecommendationEngine.kt`. Treat the detailed-engine grouping claim as NOT IMPLEMENTED and correct it in the next source revision.
- The 0.05.69 verified facts are a small subset of the catalog. Do not claim full compute-spec collection or complete review-data coverage.

### Next engineering sequence
1. Retrieve and inspect the actual 0.05.69 source archive, recalculate exact model/variant/compute/performance-measurement coverage, and correct the stale 0.05.59 audit baseline.
2. Correct the 0.05.69 work-log discrepancy in the next source version; do not silently treat the detailed 3-phone grouping as implemented.
3. Define/import source-backed `PerformanceMeasurementEntity` records from the existing research evidence, retaining exact variant, region, firmware/OS, benchmark/game version, settings, duration, environment, source URL and checked date. Do not average separate reviews or regions.
4. Connect measurement rows to comparison UI with condition-aware comparability; unlike facts without matching conditions, show separately rather than rank them.
5. Expand official technical specifications variant-by-variant, keeping physical RAM separate from virtual RAM and confirmed values separate from estimates.
6. Add controlled app-launch, app-retention, touch-latency and sustained-thermal measurements only when a source reports sufficient conditions; otherwise mark the evidence gap.
7. Keep physical-device testing paused until the user explicitly resumes it.


### 2026-12-28 source-artifact audit result (0.05.69)
- Downloaded and inspected the actual source artifact from run `52267723012`, not only repository notes.
- Added detailed audit: `docs/PERFORMANCE_DATA_AUDIT_0.05.69_2026-12-28.md`.
- Recounted bundled `phones.json`: 210 models / 341 variants; 50 variants have `ramGb=null`. Its `generatedFrom` still says 0.05.58, so treat these as bundled-asset counts, not a guarantee of the complete runtime DB.
- `seedVerifiedComputeSpecs` has 11 exact variant facts (Pixel 11×2, Galaxy S26×2, arrows Alpha2×2, Xperia 1 VIII×4, nubia Z80 Ultra×1): 11/341 = 3.2% simple variant coverage. Many fields within these rows remain null.
- `SeedData.kt` has 37 `PerformanceMeasurementEntity` records: REDMAGIC 12 Pro 16GB/512GB 16 rows, OPPO Find X10 12GB/512GB 21 rows. Only 2 exact variants have performance measurement records (2/341 = 0.6%). Measurements are variant-specific; do not spread them to other memory/storage variants.
- Verified app-side connection: `MainActivity.kt` loads `getPerformanceMeasurementsForDevices(comparisonIds)` and renders measurement keys/rows. Thus the existing 37 records are not just dead seed data; they are read for comparison. Coverage remains very sparse.
- Additional candidate evidence found in a 2026-12-07 Pixel 11 / Galaxy S26 hands-on comparison: AnTuTu 11, 3DMark 20-loop, Genshin ~15 min and post-play surface temperature. Exact review-unit RAM/storage variant is not explicit, so no DB row has been created. Source: https://chibimegane.jp/pixel11-galaxy-s26-iphone17/
- Next priority: resolve the 50 physical-RAM gaps; update stale `phones.json.generatedFrom`; expand verified compute facts with per-field provenance; identify exact test-unit variants before importing more benchmark/game results.


## 2026-12-29: 0.05.70 Japan-market physical RAM evidence backfill (CI pending)

- Base source: actual 0.05.69 GitHub Actions source artifact (artifact ID 18039142354), independently extracted and edited.
- Version prepared: 0.05.70 / versionCode 212.
- Backfilled 46 of the 50 previously-null physical RAM variant records across 17 models: Apple iPhone 16/16e/17/17e/Air/17 Pro/17 Pro Max/18 Pro/18 Pro Max; Samsung Galaxy S24/Z Fold6/Z Flip6/A55 5G; Xiaomi 14.
- Four iPhone Duo storage variants remain null because the reviewed Xcode-based source did not identify the device RAM amount. Do not infer 12GB solely from the shared A20 Pro.
- Evidence references and model/capacity mapping: docs/RAM_EVIDENCE_AUDIT_0.05.70_2026-12-29.md. Apple RAM sources use Xcode-derived device identifiers; Samsung/Xiaomi use Japan official specification pages/PDF/FAQ.
- One duplicate iPhone 17 256GB variant key was found when RAM was backfilled. The duplicate had no sales/price rows; it was merged without deleting any sales or price data. Variant count is now 340.
- Bundled catalog counts: 210 models / 340 variants / 648 sales listings / 335 price options / 120 audit findings.
- phones.json generatedFrom was corrected from stale 0.05.58 to 0.05.70 / 2026-12-29.
- phones.json SHA-256: 967039ad17af2b69f40a959c4f041e8d814b5c0ea853c87431448fc426ab4f4b.
- Local verification: Python regression suite 79/79 PASS in eight batches; catalog integrity audit 0 errors / 0 warnings; price-gap CSV/summary and IIJmio audit hashes reconciled. These are local static/Python checks only.
- GitHub Actions validation is pending: Gradle/APK build, JVM tests, Android API 35 emulator tests, artifact upload and validated ZIP commit must all complete before 0.05.70 is called verified. No physical-device test was run; physical-device testing remains paused.
- Patch is applied by the main-branch workflow only when its selected base is 0.05.69; it then creates and commits 0.05.70 after all CI stages succeed.


## 2026-12-29: durability / water / dust / drop-resistance data scope added
- User requested detailed water/dust protection and distinctive durability capabilities, explicitly including arrows Alpha2 underwater photography and drop-height claims, plus equivalent features across other models.
- Added research/data requirements document: `docs/DURABILITY_WATER_DUST_SPEC_2026-12-29.md` (commit `4fe776eba957ac3ad1a2f339d345b62dc2583a10`).
- This is a new data-coverage requirement, not yet an app implementation. It defines field-level provenance and separates IPX/IP ratings, test conditions, underwater photography, manufacturer drop tests, MIL-STD test items, cleaning/disinfection, glass protection, connector seals, aging and warranty limitations.
- Official FCNT verification for arrows Alpha2:
  - IPX6 / IPX8 / IPX9 water resistance and IP6X dust resistance.
  - Underwater photography is a separate FCNT-tested capability: freshwater only, normal temperature, within 1m depth and 30 minutes as a usage guide; avoid seawater, pools and dirty rivers. Camera-button operation underwater is explicitly described.
  - 1.8m concrete drop test relates to screen-break resistance, not a guarantee of zero damage or full device function.
  - MIL-STD-810H 23 test items; foam hand-soap washing and alcohol disinfection are listed; slot cap must be properly closed; FCNT recommends paid parts replacement every two years to maintain water/dust resistance.
  - Important distinction: the generic IPX8 test description and underwater camera feature are not the same thing. Do not infer underwater photography from IPX8.
- Other initial official-source candidate: arrows We3 has IPX6/8/9, IP6X, MIL-STD-810H 23 items and a 1.5m concrete drop test; its exact tested conditions must be retained. Kyocera TORQUE G07 official page publishes detailed MIL-STD-810H 21-item test conditions; confirm domestic model/sales-period eligibility before adding to the target catalogue.
- Primary sources are linked in the new durability document. Third-party tests and user anecdotes must be separated from manufacturer claims.
- Implementation status: requirements/audit document only. No DB migration, catalogue backfill or UI implementation has yet been made for this feature.
- CI correction discovered while checking current project state: 0.05.70 workflow run #278 (ID `52327427093`, commit `800f3e8010be12a1be275ffff4b203810ec95f03`) completed with failure before Python/JVM/Android build. The RAM-backfill preparation step failed with `base64: error: invalid input`; later test/build/artifact steps were skipped. 0.05.70 must not be described as validated or released. Fix the compressed patch/base64 payload before retrying.


## 2026-12-29 追記：耐久データ調査・0.05.70 CI障害

### 耐久・防水防塵
- 仕様定義：docs/DURABILITY_WATER_DUST_SPEC_2026-12-29.md。
- 公式根拠を確認した機種別監査：docs/DURABILITY_EVIDENCE_AUDIT_2026-12-29.md。
- FCNT arrows Alpha2：IP6X、IPX6/8/9、水中撮影（淡水・常温・水深1m以内・30分以内）、1.8mコンクリート落下（画面破損耐性の試験）、MIL-STD-810H 23項目。IPX8の一般試験条件（水深1.5m/約30分）と水中撮影の使用目安を分離。
- 京セラ TORQUE G07：IP6X、IPX5/8/9、MIL-STD-810H 21項目＋独自16項目＝37項目。水深約5m/約60分のIPX8試験、海水・泥水・落下×防水・2.2m落下等の独自試験条件を一次情報で確認。
- nubia S2 Lite：IP6X、IPX5/8/9、MIL-STD-810H準拠を日本向け公式発表で確認。個別Method/Procedure・項目数は未確認。
- 上記は3機種の調査途中結果であり、全カタログ収集やアプリ実装の完了を意味しない。

### 0.05.70 CI障害の再確認
- Run #278 / 52327427093（commit 800f3e8010be12a1be275ffff4b203810ec95f03）はRAM backfill準備工程で失敗。
- workflow実行ログで base64: error: invalid input と gzip: stdin: invalid compressed data を再確認。Python回帰・Gradle/JVM・Android emulatorは未実行。
- 対象ファイル patches/apply_0_05_70_ram_backfill.py.gz.b64 は取得内容の長さが6,703文字で、末尾パディングと整合しないBase64形式。現行パッチはそのまま再実行しない。
- 0.05.70は未検証。0.05.69を最後のCI成功基準として保持。修復にはパッチ原本の再生成/再エンコードと、デコード→gzip展開→Python構文検査を先行させる。
- Run #278: https://github.com/e6e6e6eee666-stack/SmartphoneAdvisor/actions/runs/52327427093

### 次工程
1. 耐久データの全カタログ欠損監査とメーカー別一次情報照合を継続。
2. 0.05.70 RAMパッチを再生成し、エンコードの完全性テストを追加してCIを再実行。
3. 耐久データの型/出典/条件を定義し、DB・SeedData・UI・回帰テストへ段階的に反映。
4. 実機テストは全機種データの網羅後まで保留。

## 2026-12-29 追加進捗：0.05.69耐久カタログ欠損監査
- CI成功基準の0.05.69 source artifact（run #272 / artifact 18039142354）をGitHubから取得し、内包source ZIPを展開して監査。
- phones.json: 210モデル / 341バリアント。releaseYear 2024～2026は199モデル（2026:67、2025:68、2024:64）。
- phones.json自体にはIP等級、MIL項目、独自落下、水中撮影、洗浄/除菌などの耐久詳細フィールドが存在しない。
- PhoneModels.ktには waterproof の単一SupportStatusのみ。IP等級や試験条件・出典は保持できない。
- CatalogExpansion.ktは200 Record。phones.jsonとのモデル名完全一致は199。waterproof状態はSUPPORTED 78、明示UNKNOWN 2、引数省略によるデフォルトUNKNOWN 120。UNKNOWN合計122/200。SUPPORTEDは具体的IP等級の証拠ではない。
- 詳細監査：docs/DURABILITY_CATALOG_GAP_AUDIT_0.05.69_2026-12-29.md。
- 追加の公式情報：docs/DURABILITY_OFFICIAL_SOURCES_ADDENDUM_2026-12-29.md。Pixel 11、Galaxy S26/Z Fold8系、Xperia 1 VIII、Xiaomi 17 Ultra、REDMAGIC 11 Pro、Motorola Signatureを確認。
- Galaxy Z Fold/FlipのIP48はSシリーズIP68と同一の防塵性能ではない。REDMAGIC 11 ProはIPX8＋独自防塵設計でIP6X表記なし。Xiaomi 17 UltraのIP68ラボ条件は淡水6m/30分だが、水中撮影保証とは異なる。
- 耐久詳細のアプリ収録率は0/210モデル（phones.jsonに専用フィールドなし）。既存waterproof単一フラグだけでは比較要件を満たさない。
- 0.05.69 source ZIPは最後のCI成功基準であり、現在のmainにある0.05.70準備内容を含むものではない。0.05.70は引き続き未検証。

### 次工程（継続）
1. 2024～2026年199モデルのIP等級をメーカー公式一次情報で全件照合し、型番差を監査。
2. MIL規格項目・独自落下・水中撮影・洗浄/除菌・端子キャップ・経年劣化を別項目で調査。
3. 耐久データ構造、Room migration、SeedData、詳細/比較UI、回帰テストを設計・実装。
4. 0.05.70 RAMパッチは破損Base64の原因を直し、パッチ原本の再生成とデコード/展開テストを先に行う。
5. 全機種データ網羅までは実機テスト保留。

## 2026-12-29 全領域データ収集方針の更新
- ユーザー指示: 防水・防塵に限定せず、スマートフォン全体のデータを収集する。耐久性は全領域の一項目として扱う。
- 新規基準書: `docs/FULL_CATALOG_DATA_COLLECTION_PLAN_2026-12-29.md`
  - commit: `001a87aef40212cd554dbe601cb55e55a80b253a`
  - 収集範囲: 機種/型番/国内販売、通常価格、SoC/CPU/GPU、物理RAM/仮想RAM/ストレージ、画面、電池/充電、カメラ、通信/日本機能、ゲーム実測、日常アプリ保持、熱/電力、OSサポート、耐久性、音/操作。
  - 全データに出典URL・確認日・地域/型番/容量/キャリア・確度を記録。実測値はテスト条件も必須。推定値で穴埋めしない。
  - P0（基本仕様・価格・通信等）を全対象機種で優先し、P1（ゲーム/熱/アプリ保持等）の実測を条件付きで整備。
- 2026-12-29に確認した追加ソース例:
  - AQUOS sense11公式仕様PDF: https://corporate.jp.sharp/system/files/2026-11/261117-b.pdf
  - motorola signature国内発売/更新保証情報: https://prtimes.jp/main/html/rd/p/000000047.000132917.html
  - Xperia 1 VIII連続ベンチマーク実測: https://kunkoku.jp/xperia1m8-14.html
  - Galaxy S26 3DMark/温度/FPS実測: https://gigazine.net/news/20260330-samsung-galaxy-s26-benchmark/
- 最新版確認の注意: 0.05.69はActions run #272でCI成功したソース。0.05.70はrun #278（ID 52327427093、commit 800f3e8010be12a1be275ffff4b203810ec95f03）がbase64 decode errorで失敗。0.05.70を検証済み・現行正常版として扱わない。
- GitHub mainのルートには版付きソースZIPが0.05.69まで存在。app/src/main/assets/phones.jsonはmain直下ソースではなくZIP内にあるため、GitHub上の同パス404はファイル消失を意味しない。
- 以降の優先工程: 0.05.69全対象モデルの全領域カバレッジ監査 → P0仕様の出典付き補完 → P1実測の条件別収集 → スキーマ/Room/seed/UI/診断ロジックへの反映 → 回帰検証。実機テストはユーザー指示どおり保留。
- データ収集完了と呼ぶ条件は新規基準書の「完了条件」を満たすこと。件数だけで完了扱いしない。


## 全領域データ収集の進捗（2026-12-29追記）
- ユーザー方針: 防水・防塵に限定せず、全領域（基本性能、画面、電池、カメラ、通信、日本機能、ゲーム実測、日常動作、熱/電力、OS更新、耐久、音響/操作）を収集する。
- 0.05.69成功artifact（run #272、artifact ID 18039142354）を再取得し、内包source ZIPの `phones.json` を直接解析。
- 実測カバレッジ: 210モデル / 341 variants / 648 sales listings / 335 price options / 120 auditFindings。対象2024～2026は199モデル。
- 341 variantsのうちstorageGb 341件、ramGb 291件。販売情報は341 variantsすべてにsales配列あり。詳細SoC/CPU/GPU/画面/電池/カメラ/通信/ベンチマーク/FPS/温度/OS保証等の専用フィールドはphones.jsonに存在しない。
- 全領域カバレッジ監査: `docs/FULL_CATALOG_COVERAGE_AUDIT_0.05.69_2026-12-29.md`（commit 759ea3d0c4dd4cf75302f8a55a4c15c2bbde1597）。
- 公式仕様初回収集台帳: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_01_2026-12-29.md`（commit bb60e83d10539e55085dd1b583904438a3909e03）。対象: Pixel 11、Galaxy S26、Xperia 1 VIII、REDMAGIC 11 Pro、motorola signature、AQUOS sense11。記載項目のみ公式ページで確認した段階。各機種の完全収集ではない。
- 注意: これらの仕様台帳は根拠整理であり、まだphones.json/Room/UIへ投入していない。型番・販売地域・容量構成を照合してからスキーマ設計と実装を行う。
- 次工程: 199対象モデルの型番/容量/販売経路を確定し、P0公式仕様を全件収集。並行してP1実測レビュー台帳（AnTuTu/Geekbench/3DMark/FPS/温度/消費電力/タッチ/アプリ保持）を作る。物理実機テストは保留。
- 0.05.70のbase64 decode失敗は未修正・未検証のまま。0.05.69を最後のCI成功版として扱う。


## 全領域公式仕様収集・第2バッチ（2026-12-29追記）
- 第2バッチ台帳: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_02_2026-12-29.md`（commit cbf6ebc21c8406a95eef1f554e8bd0e92cc5b4db）。
- 対象: REDMAGIC 12 Pro日本版、OPPO Reno16 5G、motorola edge 70 fusion、arrows Alpha2（au Flex Style）、AQUOS R11、Xiaomi 18 Pro。
- REDMAGIC 12 Pro: 日本版発表2026-12-11、先行予約12/18～12/25、正式販売開始12/25。通常価格（割引前）179,800円/199,800円/234,800円、構成12+256/16+512/16+1TB。11 Proとは別モデルとして扱う。公式仕様ページでSnapdragon 8 Elite Extreme Gen 6、AquaCore 3.0、8,400mAh、185Hz/瞬時タッチ5000Hz、IP68/IP69、eSIM非対応等を記録。
- OPPO Reno16 5G: 国内発売2026-08-17から順次。Snapdragon 7 Gen 4、12/256GB、6,700mAh、80W SUPERVOOC、IPX8/IPX9/IPX9K/IP6X等を記録。価格/チャネル別仕様は別途照合。
- motorola edge 70 fusion: 公式ストア表示79,800円（税込）、Snapdragon 7s Gen 3、12/256GB、6.78型144Hz、7,000mAh/68W、IP68/IP69、MIL-STD-810H、おサイフケータイ等を記録。
- arrows Alpha2: FCNT公式でau Flex Style発売2026-08-27、8/256と12/512、Dimensity 8350 Extreme、最大2TB microSD、5,370mAh、IP6X/IPX6/8/9、MIL23項目、淡水水中撮影、1.8m画面落下試験等を記録。仮想RAMは物理RAMと分離。
- AQUOS R11: Snapdragon 8s Gen 4、12GB LPDDR5X、256/512GB UFS4.1、5,100mAh/36W、Wi-Fi7、Bluetooth6.0、OS最大3回/セキュリティ5年等を記録。画面/カメラは未確認。
- Xiaomi 18 Pro: Xiaomi Japan公式仕様ページでSnapdragon 8 Elite Gen 6、12/256・512GB、6.4型LTPO 120Hz、背面2.7型、6,000mAh/90W、2億画素メイン+2億画素望遠等を記録。ただし日本語仕様ページの存在だけでは国内発売/販売済みと断定しない。
- 第1バッチ台帳: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_01_2026-12-29.md`。初回6機種（Pixel 11、Galaxy S26、Xperia 1 VIII、REDMAGIC 11 Pro、motorola signature、AQUOS sense11）。
- 第1・第2バッチは仕様の一部を一次情報から収集したもので、対象機種の全項目収集完了やJSON/Room/UI反映を意味しない。
- 次工程: 199対象モデルの国内型番/容量/販路監査を継続し、公式仕様の未取得項目を埋める。実測レビュー台帳も別途作成。特にREDMAGIC 12 Pro等ゲーム端末はFPS/持続性能/温度/電力/タッチ応答を同条件で比較する。


## 全領域公式仕様収集・第3バッチ（2026-12-29追記）
- 第3バッチ台帳: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_03_2026-12-29.md`（commit `cfac8c1809bd4d1bc4f2f38227b9274e08a6231b`）。作成後にGitHubから再取得し、保存を確認。
- 対象: Xiaomi 18 Pro Max、Sony Xperia 10 VIII、Samsung Galaxy A57 5G、nubia Z80 Ultra、DOOGEE S200。
- 国内販売確認: Xiaomi 18 Pro Max（2026-11-27発売、12+256GB 239,800円 / 12+512GB 259,800円）、Xperia 10 VIII（2026年9月中旬以降発売予定として国内発表、SIMフリー/docomo/au/SoftBank購入導線）、Galaxy A57 5G（SIMフリー2026-04-23発売、公式ページ表示8+128GB 79,800円）。
- nubia Z80 Ultra: 日本公式ストアで16+512GB 139,800円表示。ただし調査時点で在庫なし。価格と在庫状態を別管理する。
- DOOGEE S200: DOOGEEグローバル公式ページと日本の楽天「doogee ストア」販売ページを確認。ただし国内向けSKU/技適/保証主体/国内対応バンドの一次根拠が不足し、国内正規販売モデルとしての確定は保留。グローバル公式ページ内でもAndroid 16/Android 14、拡張RAM36GB/20GBの記載矛盾があり、値を確定登録しない。
- 第3バッチは一部仕様・販路確認にとどまり、全項目収集完了ではない。phones.json/Room/SeedData/UI/診断ロジックへの実装も未実施。
- 公式根拠URLは第3バッチ台帳内に機種ごとに記録。主要一次情報: Xiaomi Japan仕様/販売ページと国内発表資料、Sony公式発表/仕様、Samsung Japan発売資料/購入ページ、nubia日本公式ストア、DOOGEE公式グローバルストア。DOOGEE楽天ページは販売者情報の参考に限定。
- 次工程: DOOGEE日本向け技適/保証/販路確認、Galaxy A57とXperia 10 VIIIの未取得仕様、nubia Z80 Ultraの国内通信/FeliCa/更新保証、Xiaomi 18 Pro MaxのSoC/通信/カメラ詳細を埋める。続けて199対象モデルのP0基本仕様とP1実測値を機種別に照合する。
- 0.05.70 RAMパッチのBase64破損は未修正・未検証。0.05.69を最後のCI成功版として維持。実機テストは全機種データ網羅まで保留。


## 2026-12-31 品質基準強化・第3バッチ公式再照合
- ユーザー要望: 正確な情報を収集し、完成度の高いデータベースにする。単に登録件数を増やすのではなく、型番/国内仕様/容量/販路/出典/確認日/条件を追跡可能にし、誤った比較・推薦を防ぐ。
- 新規規程: `docs/DATA_QUALITY_AND_EVIDENCE_STANDARD_2026-12-31.md`（commit `2c2a843662682bf24cabd7b1ccd9aa1ad1905ea6`）。完成条件、根拠ランク、データ状態、分離ルール、価格/販売状態、比較投入条件、調査順を定義。
- 第3バッチ再照合追補を `docs/OFFICIAL_SPEC_CAPTURE_BATCH_03_2026-12-29.md` に追加（commit `872df4b08452cd5afc42396ccd0432146d379718`）。
- Xiaomi 18 Pro Max: 国内公式仕様ページでSnapdragon 8 Elite Extreme Gen 6、2億画素メイン/望遠、50MP超広角/前面、7050mAh、IP68の6m/30分静止真水・温度差5℃以下、NFC/おサイフケータイ、SIM構成候補を確認。国内SKUの全通信バンド・更新保証等は未確認。
- Xperia 10 VIII: 国内公式仕様でSoC/RAM/ROM/画面/カメラ/寸法/電池を再確認。SIMフリー仕様ページでnanoSIM+eSIM、5G/LTEバンド、au Starlink Directを確認。キャリアSKUへ無条件転用しない。
- Galaxy A57 5G: 国内SIMフリー型番SM-A576QDBASJP、2026-04-23発売、Samsungオンラインショップ価格79,800円（同日時点）、6.7型/5000mAh/IP68/最大6回OS・6年セキュリティを確認。SoC型番は日本公式ページ抜粋で未確認。
- nubia Z80 Ultra: 日本公式ページで16+512GB、139,800円、調査時在庫なし、12か月保証、国内アフターサービス条件、SoC/画面/カメラ/電池/通信規格/IP68/IP69を再確認。NFC/eSEのみではFeliCa/おサイフケータイ対応と判定しない。
- DOOGEE S200: 同じ公式ページ内でAndroid16/48GB total RAM (12+36) と Android14/32GB total RAM (12+20) が混在。別公式ページはAndroid16構成を説明。SKU/製造時期/ファームウェアを確定できないためCONFLICT扱いで、国内正規カタログ採用を保留。
- これらの再照合は台帳更新のみ。phones.json/Room/SeedData/UI/診断ロジックには未反映。全対象機種のデータ収集完了ではない。
- 現在の基準版は引き続き0.05.69（最後のCI成功）。0.05.70のBase64破損・CI失敗は未修正/未検証。実機テストはデータ網羅まで保留。
- 次工程: 199対象モデルの国内型番/容量/販路同定を続け、P0全項目の公式根拠を収集。並行してメーカー公式同士の矛盾、通信バンド/FeliCa/更新保証、価格の販路別状態を精査。次にP1実測データを条件別に収集し、構造化データと回帰テストへ進める。


## 2026-12-31 全領域公式仕様収集・第4バッチ
- 第4バッチ台帳: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_04_2026-12-31.md`（commit `2bd8e8adb945764268b1a2ca662aea8e73a30afb`）。作成後GitHubから再取得し、保存を確認。
- 対象: OPPO Find X10 Pro Max、OPPO Find X9、arrows Alpha2 F-51G（ドコモ）、arrows Alpha（2025 au +1 collection）、motorola edge 60、motorola razr 60、motorola razr 60 ultra。
- OPPO Find X10 Pro Max: OPPO Japan公式で2026-12-17より順次販売、Dimensity 9600 Pro、12/512GB、6.8型144Hz、8000mAh、80W有線/50W無線、トリプル2億画素カメラ、IPX8/IPX9/IP6Xを確認。通常価格/国内バンド/更新保証等は未確認。
- OPPO Find X9: 2025-12-23より順次販売、Dimensity 9500、16/512GB、7025mAh、80W/50W、6.6型120Hz、IPX8/IPX9/IP6X、おサイフケータイ対応を公式発表で確認。キャリア取扱いごとの仕様差あり。
- arrows Alpha2 F-51G: FCNT公式ドコモ型番別ページでF-51G、Android16、Dimensity 8350 Extreme、12/512・8/256GB、5370mAh、6.4型1200×2670/144Hz、USB3.1/DP1.4、SIM/バンドを確認。au Flex Style版と分離。
- arrows Alpha（2025）: FCNT公式発表で2025-12-12 au +1 collection販売、Android15、Dimensity8350 Extreme、12/512GB、5000mAh、IPX6/8/9/IP6X/MIL-STD-810Hを確認。Alpha2とは別モデル。
- motorola edge 60: 日本公式ストアでDimensity7400、8/128GB、5200mAh、6.7型2712×1220/120Hz、国内バンド、FeliCa、およびIP68試験条件（1.5m/30分）とIP6X条件（75μm以下/8時間）を確認。表示価格48,800円には期間限定セール注記があり通常価格としては不採用。
- motorola razr 60: 日本公式でDimensity7400X、6.9型120Hz/外側3.6型90Hz、12/512GB、4500mAh、IP48を確認。IP6Xと混同しない。
- motorola razr 60 ultra: Snapdragon8 Elite、7.0型165Hz/外側4.0型165Hz、16/512GB、4700mAh、IP48を確認。
- 第4バッチは公式ページで確認できた範囲の記録であり、未確認項目は各台帳に明記。JSON/Room/Seed/UI/診断ロジック未反映。全199対象モデルの収集完了ではない。
- 次工程: OPPO/キャリア別SKU価格とバンド、FeliCa/更新保証、motorola各SKUの正式型番/価格/通信/更新保証、折りたたみ耐久実測を追加調査。引き続き他メーカー/全モデルのP0を収集し、出典台帳を拡張。
- 0.05.70 CI障害は未修正。最後のCI成功版0.05.69を維持。実機テスト保留。

## 2026-12-31: 第4バッチ既存レコード監査・第5バッチ公式仕様収集
- run #278（ID 52327427093）の実ログ・ジョブ手順を確認。0.05.69を選択後、0.05.70準備ステップの `base64 -d ... | gzip -d` で `base64: error: invalid input` / `gzip: stdin: invalid compressed data--format violated`。Python回帰・Gradle・JVM・Androidエミュレーターは未実行。0.05.70未検証、0.05.69が最後のCI成功版。
- run #278の選択元artifact 18064295505をダウンロードし、run #272成功artifact 18039142354と内包ソースZIPのSHA-256が同一（`7404672974679200df9580dffd5c514b8e18235ee703fd42cb0d4fb7eac909c2`）と確認。0.05.69 phones.json SHA-256 `d82f08c4b6887c336b528528f4cdf9d1d381407d0eab0d27a6489478bd6177c7`。210モデル/341バリエーション/648販売リスティング/335価格オプション/120監査所見。
- 第4バッチ7モデル（motorola signature、REDMAGIC 12 Pro、AQUOS sense11、OPPO Find X10 Pro Max、OPPO Find X9、arrows Alpha2、arrows Alpha）は、0.05.69に全機種登録済み。新規重複登録は不要。合計12バリエーション/26販売リスティング/19価格オプション。差分監査: `docs/CATALOG_EXISTING_RECORDS_AUDIT_BATCH_04_2026-12-31.md`（commit `b6575b5d9898a0475bf04a6932ddee729e8c04fe`）。
- 重大なデータ不整合: 2025 arrows Alphaのカタログに12GB/256GBがあり、F-51F販売リスティングが紐付いているが、FCNT公式F-51Fおよびau +1 collection発表は12GB/512GBのみ。256GBは裏付けなし。削除せず保留し、販売/価格履歴を保持して512GBへ正しく移す必要がある。またau +1 collection販売情報がカタログに見当たらない。一次資料: https://www.fcnt.com/news/28135/ ; https://www.fcnt.com/spec/f-51f-dcm/ ; https://www.fcnt.com/news/29614/。
- 第5バッチ公式仕様台帳を追加: `docs/OFFICIAL_SPEC_CAPTURE_BATCH_05_2026-12-31.md`（commit `3a4a37776a2fa3377f8b647c7148e8879c709124`）。motorola signatureのSnapdragon 8 Gen 5/12+256GB/6.8型165Hz/5200mAh/90W/IP68/IP69/Wi-Fi7/Bluetooth6/USB3.2/FeliCa/7年間OS・セキュリティ更新等、AQUOS sense11のAndroid17/Snapdragon 7s Gen3/Pro IGZO OLED/240Hz表示方式の注記/5000mAh/IPX5/8/9/IP6X/6年セキュリティ更新等を公式ページで採取。
- データ表示注意: AQUOS sense11の240Hzは全アプリでネイティブ240fpsを保証する意味ではない。通常Hzとゲーム時の状態変化を分離。Motorolaの165Hz/360Hzタッチ/6200nitは最大/ピーク値。更新保証は公式表現を保存し、OSメジャー更新回数へ推定変換しない。
- OPPO Find X9は16/512GBの国内公式仕様が確認できるが、カタログに価格オプションが0件。arrows Alpha（2025）も価格0件。arrows Alpha2は512GB側の価格不足がある。既存リスティングへ通常価格を追加する前に各販売元公式の通常一括価格を確認。
- 今回は監査台帳と公式仕様台帳のみを追加。phones.json/Room/SeedData/UIの仕様値修正は未実施。実機テストは引き続き保留。
- 次工程: (1) arrows Alpha 256GB/F-51F紐付けの販売根拠を再確認し安全に訂正、(2) 2025 Alpha au +1 collectionとOPPO Find X9/Alpha2の通常価格・型番を照合、(3) 0.05.70の元Pythonスクリプトを正本としてgzip/base64を再生成しdecode/gzip -t/compile/regressionを通してからCI再実行、(4) 既存全モデルの公式仕様・SKU・性能測定カバレッジを継続監査。


## 2026-12-31 追加確認（0.05.70再開前の実ソース照合）
- run #278（52327427093）の失敗ジョブログを再取得。失敗箇所は「Prepare 0.05.70 physical RAM evidence backfill」のみで、実際のエラーは `base64: error: invalid input` に続く `gzip: stdin: invalid compressed data--format violated`。Python回帰・JVM・Android emulator/buildは未実行のまま。
- mainブランチの `patches/apply_0_05_70_ram_backfill.py.gz.b64` を再取得。内容はBase64許容文字のみだが、末尾改行を除く長さが6,703文字（4の倍数ではない）で、末尾は `==`。現状ファイルは不完全なエンコードとして扱い、文字を推測補完して実行しない。
- run #278が使用した選択元artifact（artifact ID 18064295505）をダウンロードし、内包する0.05.69ソースZIPを展開して実ファイルを確認。対象は `app/src/main/assets/phones.json`、210モデル。物理RAM未入力は50バリアント（Apple iPhone 18 Pro/Pro Max、iPhone 16系、iPhone 17系、iPhone Air/17e/Duo、Samsung Galaxy S24/Z Fold6/Z Flip6/A55 5G、Xiaomi 14等）。
- この時点ではカタログ・アプリソースを変更していない。0.05.70 RAMパッチの元スクリプトまたは完全な再生成根拠を回収し、対象Variant ID・RAM根拠・販売/価格行保持を照合してから修復する。Base64の長さ合わせだけでCIを再実行しない。
- 進行方針：追加監査資料を増やすことより、既存 `phones.json` の実データを根拠付きで埋め、アプリの読込・比較項目まで接続する作業を優先する。


## 2026-12-31 0.05.70復旧処理の追加（CI未実行）
- 0.05.70用Base64ペイロードは6,703文字で、末尾に `==` があるにもかかわらず長さが4の倍数ではない。1文字欠落の可能性が高いが、復元文字を推測で固定してはいない。
- GitHub mainに決定的な復元ヘルパー `tools/repair_0_05_70_ram_patch_encoding.py` を追加。Base64文字を1文字だけ全位置・全候補で挿入し、Base64検証・gzip CRC/展開・UTF-8・Python AST構文・必須マーカーをすべて通過する候補がちょうど1件の場合のみ元スクリプトを書き出す。0件/複数件なら停止し、パッチを実行しない。
- Android workflowの0.05.70準備工程を、直接の `base64 -d | gzip -d` から上記ヘルパー実行に置換。ヘルパーのzlib等の展開例外を候補除外として扱うよう修正済み。
- 関連コミット: helper追加 `c747fc2c37c777007bacc0b9e13478e093cd7c9b`、workflow変更 `a92374c5181a31df5c8044b58da1fd87157a0e11`、例外処理修正 `6a16f8794287d9db85e83547731451063bda02d9`。
- GitHub connector経由のContents APIコミット後、該当pushイベントのworkflow runは取得できていない。GitHub Actions上でヘルパーが実行された事実、復元候補が一意であること、0.05.70のPython/JVM/Gradle/Android emulator検証はすべて未確認。したがって0.05.70は依然未検証で、カタログ反映完了とは扱わない。
- 次工程: workflow_dispatchまたはGitHub Actions上の実行を成立させ、ヘルパーの候補件数・復元スクリプトのSHA・46件の変更差分を確認。続いてPython回帰、JVM、Android emulator、APK/source artifactまで確認する。


## 2027-01-01 再開：監視結果レビューと国内SKU/価格照合
- 最新main commit確認時点: 286cefb15b0d89f7c842563c392c6a49a85291eb。Android Run #308 (ID 52811165429) は0.05.70 RAMパッチ復元候補が3件となり停止。Python/JVM/Gradle/Android emulatorは未実施。0.05.69を最後のCI成功基準として維持。
- Catalog monitor Run #21 (ID 52856849366) は成功。artifact 18284103104の実レポート: 公式URL311件中40件確認、29件がページhash変更候補、10件取得エラー、phones.json変更なし。29件はページ内容差分であり、仕様/価格変更の確定ではない。404は10 URL。レポートcatalogVersionが0.05.58と記載される一方、同じcommitのAndroid run #308は0.05.69 ZIPを選択しており、監視入力のバージョン/ハッシュ追跡に不整合疑い。入力ZIP名・SHA・generatedFromをレポートへ記録する必要。
- 0.05.69 phones.json実データを展開監査。arrows Alpha (2025) FCNT:arrows Alpha:2025 は12GB/256GB variantにDOCOMO F-51F販売行が誤紐付け。FCNT公式F-51F仕様・発売発表は12GB/512GBのみ。512GB variantへの販売行移管が必要。au +1 collectionは2025-12-12発売/KDDI/12+512GBを公式確認。5,000円税抜の割引は期間限定キャンペーンなので通常価格に使わない。JSON変更は未実施。
- OPPO Find X9 16GB/512GB: 0.05.69にAU/Y_MOBILE販売行はあるがpriceOptions 0件。OPPO Japan公式SIMフリー販売ページの通常表示価格159,800円（税込）を確認。10,000円OFFクーポンは除外。SIMフリー価格をキャリア販売行に誤帰属させない。カタログ反映未実施。
- arrows Alpha2 F-51G/M10: FCNT公式で8GB/256GBと12GB/512GBの両方を確認。既存variant構成と一致。IIJmio 12/512の118,800円は既存登録済みのため重複追加しない。DOCOMO 12/512価格は未確認。
- 詳細台帳: docs/CATALOG_MONITOR_AND_SKU_REVIEW_2027-01-01.md。
- 次: arrows Alpha F-51F販売行の安全な移管と256GB variant根拠確認、au +1 collection分類/通常価格調査、Find X9 SIMフリー販売行の登録要否判定、404 URL置換監査、監視レポート入力source SHA追跡改善。実機テスト保留。0.05.70は復元候補が3件のため未検証。


## 2027-01-01 追加作業：RAM復元候補の重複排除と国内SKU/価格修正0.05.71
- RAM補完のCI Run #312 (ID 53044775432, commit 72fa26386b3dafda2833e1b7bb7600228e740d10) では、0.05.70 RAM backfill stepが成功し、Python regression suiteも成功。Android APK/JVM buildは確認時点で実行中、instrumented testは未開始。最終成功は未確定。
- 0.05.70復元候補が3件になる問題を調査。Run #311 logsで3候補すべてが同一の監査済みphones.json SHA-256を再現していた。異なる候補内容ではなく同一ソース内容の重複だったため、復元候補を復元後ソースSHA-256で重複排除するよう変更。commit 72fa26386b3dafda2833e1b7bb7600228e740d10。Run #312でpatch preparationとPython regression suiteがPASS。実ソース出力SHAの最終検証はCI step成功記録を参照。
- 0.05.69 artifactのphones.jsonをローカルで展開して照合。FCNT arrows Alpha (2025) のF-51F販売行は12GB/256GBに誤紐付けされており、FCNT/NTTドコモ公式仕様は12GB/512GB。ドコモオンラインショップの現金販売価格89,540円（税込、2026-12-11掲載）を公式確認。F-51Fを512GB variantへ移し、誤った256GB variantを削除する0.05.71 patchを追加。
- OPPO Find X9 16GB/512GBについて、OPPO公式オンラインストアの通常表示価格159,800円（税込）を確認。既存AU/Y_MOBILE行へ価格を誤帰属させず、独立したSIM_FREE/OPPO公式オンラインショップ販売行とpriceOptionsを追加する0.05.71 patchを追加。
- au +1 collectionはFCNTのKDDI取扱い/2025-12-12発売/12GB+512GBを公式確認。一方au Online Shop掲載82,500円は在庫なし表示で、FCNT発表の5,000円（税抜）キャンペーンとの切り分けが未完了。通常価格・現行販売状態を断定せず、0.05.71では販売行・価格を追加しない。
- 0.05.71関連ファイル: patches/apply_0_05_71_catalog_sku_corrections.py; tools/test_catalog_sku_corrections_0_05_71.py; docs/CATALOG_SKU_PRICE_CORRECTIONS_0.05.71_2027-01-01.md; workflowに0.05.71適用/ZIP作成/Artifact upload stepを追加。期待集計は210 models / 339 variants / 649 sales listings / 337 price options / 120 audit findings。
- 0.05.71のcommit群: patch 249d168926ddbce45938c2e9e4b0528473551ff5、test 1ffd975e878bdc2bedf875db29ad8004495f722c、evidence doc f7373a938ba52286a84557266c1aa0c3d4c99dc8、workflow 5f8f055eee380819b662b55fdcef26850d2a99e7。
- 現時点で0.05.71はCI未検証。Run #316 (ID 53044998642) は0.05.71 workflowを含むcommit 5f8f055...でqueued/in progress。Run #312もまだ実行中。#313-315はファイル単位commitに伴う中間runで、0.05.71 workflow変更を含まない。
- 次: Run #312最終結果確認。Run #316で0.05.71 patch step・Python regression・Android build/JVM/emulatorを検証。0.05.71 source ZIPを成功CI後に取得して実内容/ハッシュを再確認。実機テストは保留。


## 2027-01-01 検証結果更新：0.05.70 PASS、0.05.71 監査再生成修正
- Run #312 (ID 53044775432 / commit 72fa26386b3dafda2833e1b7bb7600228e740d10) は、0.05.70 RAM補完step PASS、Python regression PASS、APK build/JVM unit tests PASS、Android instrumented tests PASS。総合Runは最後の「Commit validated source ZIP」でHTTP 409 Conflictとなりfailure。並行CIが同一main branchへsource ZIPをcommitした競合が原因。0.05.70のテスト自体は成功しているが、validated ZIPのmain保存は未完了。source archive SHA-256: dbb1f0287ed3a876d28ac1f13def98fb89d7f3ffa27eaa8aec6bede06df69074。
- 0.05.71最初の実行Run #318 (ID 53045067320 / commit a830e27939ecc7fbb8c4527ac7ac062eda4b3f84) は79テスト中75 PASS/4 FAIL。失敗はデータ変更に伴う既存監査の同期不足: 価格未登録CSV、モデルvariant数期待値、歴史的variant保存補正、価格欠損監査SHA/件数。新規0.05.71 SKUテスト自体はPASS。
- 対応: 0.05.71 patchでF-51F 12/256→12/512移管を歴史的variant補正へ反映、duplicate variant guardを339へ更新、auditFindingsに公式容量補正記録を追加（合計121）、phones.json書込み後にCATALOG_PRICE_GAP_AUDIT CSV/MDを再生成し、audit_price_gap_followup_0_04_96.pyでIIJmio generic URL inventoryが参照する価格欠損集計も再生成する。修正patch commit a9649a28a829dd67b0834114702e9ac95613529f。
- 0.05.71 expected counts: 210 models / 339 variants / 649 sales listings / 337 price options / 121 audit findings.
- 0.05.70 source ZIP commitのHTTP 409を受け、workflowのvalidated source ZIP commitを5回までSHA再取得・再試行するよう変更。commit 8f32178af349d9b50e8c13e8371aa9e52da09109。
- 最新の統合検証はRun #322 (ID 53045428630 / commit a9649a28a829dd67b0834114702e9ac95613529f) queued/in progress時点。retry変更を含むRun #323以降で最終確認する。0.05.71はまだPython/Android/Room/エミュレーター検証未完了。実機テストは保留。


## 監視レポートのバージョン表記に関する訂正（2027-01-01）
- 先の記録で「catalogVersion 0.05.58 とAndroid app 0.05.69の不整合疑い」としたが、これは誤解を招く表現だった。tools/catalog_auto_monitor.py の catalogVersion は app versionName ではなく phones.json の generatedFrom を参照する。したがって両者の値が異なること自体は不整合ではない。
- 真の不足は、監視レポートが入力ZIP名・SHA-256・アプリversionNameを記録していなかったこと。0.05.71 patchで sourceArchive.fileName / sha256 / appVersion / catalogGeneratedFrom を出力するように変更し、既存の catalogVersion は互換性のため generatedFrom 値のまま維持。監視workflowも入力ZIP SHA-256とapp versionNameを取得してCLI引数に渡すよう変更。
- 関連commit: 0.05.71 patch 733a09b553f7d67151561ff0be6067510afc1064、catalog monitor workflow 5061225b6be8f7e6bef4d3d651e8f84553d34a6c。修正後の監視workflow実行結果は未確認。


## 2027-01-01 追加：監視元の証跡・公式URL修正
- catalog monitor reportのcatalogVersionがphones.json.generatedFrom由来であることを確認し、アプリversionNameとの差を不整合とした先の解釈を訂正済み。0.05.71パッチでsource ZIP filename/SHA-256/app versionName/catalog generatedFromを別々に記録する機能と回帰テストを追加。monitor workflowは最新ZIPのSHA-256とapp versionNameを抽出して引数で渡す。実際の定期監視結果はまだ未確認。
- monitor run #21で404となった10個の公式URLをWebで現行製品ページに照合。au Galaxy S26 Ultra / らくらくスマートフォン Lite / Xperia 1 VIII、DOCOMO iPhone Air / 17 / 17e / 17 Pro / 17 Pro Max / 18 Pro / 18 Pro MaxのURLを0.05.71 patchで更新。該当する全販売行を更新し、価格・容量・在庫/販売状態は変更しない。公式URL修正記録をauditFindingsへ追加。
- 0.05.71の期待集計は210 models / 339 variants / 649 sales listings / 337 price options / 122 audit findingsへ更新。0.05.71回帰テストに10旧URLの消失と10新URLの存在確認を追加。価格欠損CSV/summaryはJSON書込み後に再生成する。
- 関連commit: patch 252b3badadbeab090f2ac4566a46dd14e72564ef、regression test 23418eba237c8f3d059795a95fe706f5d415f93e、catalog evidence doc e810fd1692279a2218f2abcc1f18c02aa6297e19。
- 最新統合CIはcommit 0.05.71全修正反映後に再実行中。Python回帰79/79 PASSはURL追加前のa9649a28版までの確認であり、URL修正・監視証跡追加後の79テストは再確認が必要。Android build/JVM/emulatorも最新commitでの最終結果は未確定。


## 2027-01-01 正式検証済み版確定：0.05.71
- GitHub Actions Run #322 (ID 53045428630, commit a9649a28a829dd67b0834114702e9ac95613529f) は総合success。0.05.70 RAM補完、0.05.71 SKU/価格修正、Python回帰79/79 PASS、APK build PASS、JVM unit tests PASS、Android instrumented tests PASS、source ZIP package/commit/upload PASS。
- 検証済みsource archive: SmartphoneAdvisor_0.05.71_source.zip。内部ZIP SHA-256: 33a86e2a3e06bfd3f0b1038a02ca2994a5fa089830b5a66671aeac6b3d49a4e9。app versionCode 213 / versionName 0.05.71。phones.json generatedFrom SmartphoneAdvisor 0.05.71; 2027-01-01。集計210 models / 339 variants / 649 sales listings / 337 price options / 121 audit findings。
- arrows Alpha F-51F 12GB/512GBへの移管、DOCOMO通常価格89,540円、OPPO Find X9 SIM_FREE公式行159,800円が検証済み。au +1 collectionは価格未登録のまま。
- 0.05.71は正式なCI成功基準。実機テストはまだ行わない。
- 0.05.71完成後に追加で見つかった監視Run #21の10個のHTTP 404公式URLと、監視レポートに入力ZIP identityがない問題は、0.05.71へ後付けせず次版0.05.72として分離。0.05.71 patch/test/docは成功commit a9649a28時点の内容に復元済み。
- 0.05.72 patch: patches/apply_0_05_72_monitor_and_url_repairs.py。追加test: tools/test_catalog_url_monitor_provenance_0_05_72.py。証跡: docs/CATALOG_URL_MONITOR_REPAIRS_0.05.72_2027-01-01.md。workflowに0.05.72 apply/build/package/uploadを追加予定。新しいsource archiveはまだ未生成・未検証。
- 0.05.72では10旧URLの全該当販売行を公式新URLへ変更し、価格/容量/販売状態は変更しない。monitor JSONにsourceArchive.fileName / sha256 / appVersion / catalogGeneratedFromを追加。catalogVersionは引き続きgeneratedFrom値。
- 0.05.72 expected counts: 210 / 339 / 649 / 337 / 122 (models / variants / sales / price options / audit findings)。
- 次: 0.05.72のCIでpatch実行・Python回帰・Android build/JVM/instrumented tests・source ZIP SHAを確認。次回catalog monitor実行でsourceArchive metadataを確認。実機テストは引き続き保留。


## 2027-01-01 0.05.72 CI進捗
- 0.05.72 Run #348 (ID 53046637570 / commit 4261f9432ce0d009a965ed2231e5ec0f3e11e716): patch step 29 SUCCESS、Python回帰step 30 SUCCESS。0.05.72 URL修正・共有DOCOMOリンク分類・監視provenanceを含む状態でPython suiteを通過。
- Run #341の初回0.05.72検証では3件FAIL（共有DOCOMO URL分類、現行iPhone 18 Pro 2TB DOCOMO URL、UTF-8 bytes fixture）。Run #346では最初の2件が解消し、残ったUTF-8 fixtureだけがFAIL。bytes literalをUTF-8 encodeへ修正した最新Run #348ではPython suite PASS。
- Run #348確認時点で「Build APK and run JVM unit tests」step 32がin_progress。Android build/JVM/instrumented test、0.05.72 source ZIP作成/commit/uploadはまだ未確認。Run全体を成功扱いしない。
- 0.05.72の最終source archiveは未生成。Run #348の完了を確認し、必要なら後続の直列化されたRun #349以降でsource ZIP保存と最終検証を確認する。

## 2027-01-01 0.05.72正式検証完了・ソースZIP照合
- GitHub Actions Run #348 (ID 53046637570 / tested commit 4261f9432ce0d009a965ed2231e5ec0f3e11e716) は completed/success。Python回帰79/79 PASS、APK build PASS、JVM unit tests PASS、Android instrumented tests PASS。0.05.72 source ZIP package/commit/upload PASS、APK upload PASS、test report upload PASS。
- GitHub mainに検証済みソースZIPを登録したbot commit: bdbafe54957faa80b35ff9fba751615cc58d2ebf（2026-12-31T22:18:08Z）。branch mainの先頭で確認。
- artifact: SmartphoneAdvisor-source-0.05.72 (ID 18363202336)。ダウンロードした外側artifact ZIP SHA-256: 410ec5894b8213fd46c603360b7393eb551c427706fb6d31c6481c66c192dc97。内包する正本 SmartphoneAdvisor_0.05.72_source.zip SHA-256: 160b0c35e52d16f3d8d7d2ffa4e1d5817ebe5690877723dc59233915aa84936c。内包ZIP CRC正常、1030 entries。
- 実ソース照合: versionCode=214 / versionName=0.05.72。phones.json generatedFrom=SmartphoneAdvisor 0.05.72; 2027-01-01。counts: 210 phoneModels / 339 variants / 649 salesListings / 337 priceOptions / 122 auditFindings。
- 404修正後URLの現行JSON内出現件数: au Galaxy S26 Ultra 3、au らくらくスマートフォン Lite 1、au Xperia 1 VIII 1、DOCOMO iPhone Air 3、iPhone 17 1、iPhone 17e 2、iPhone 17 Pro/Pro Max共通URL 6、iPhone 18 Pro/Pro Max共通URL 8。合計25販売行が新URLを参照。旧URL履歴は歴史的監査テスト用に保持し、現行JSONの該当販売行を更新。
- 0.05.72は正式なCI成功版。run #348でテストしたcommitと、その後GitHub Actions botがZIPを追加したmain先頭commitを区別する。source ZIPはrun #348で生成・検証したもの。
- Catalog monitor provenance機能は0.05.72 source内に含まれるが、修正後の定期monitorが実際に走りsourceArchive.fileName/SHA/appVersion/catalogGeneratedFromをレポートへ出力した実績はまだ未確認。次回予定実行後にartifactを確認する。
- 実機テストは引き続きユーザー指示により保留。次工程はcatalog monitorの入力provenance実績確認、続いて既存210機種の未確認仕様・性能測定・国内SKU/通常価格の根拠付き補完。未確認項目をゼロと誤認せず、UNKNOWN相当の状態を明示し、未確認値を診断・比較に混入させない。

## 2027-01-01 仕様カバレッジ構造監査と0.05.73候補
- 0.05.72正本ZIPのCatalogExpansion.ktを静的集計。実Recordは200モデル。CatalogExpansion.Record内で詳細ブロックが明示登録されている数はphysical 22/200、display 19/200、camera 13/200、battery 60/200、connectivity 15/200、software 13/200。これはCatalogExpansion単体の明示値カバレッジであり、SeedData等の別登録を含むRoom全体の最終カバレッジではない。SeedData側に既存の個別仕様/測定値があるため単純加算しない。
- phones.jsonは機種/容量/販路/通常価格中心の別レイヤー（210機種/339 variants/649 sales/337 priceOptions）。詳細仕様はCatalogExpansionとSeedDataからRoomへ投入する構造。phones.jsonの件数を詳細仕様の充足率と混同しない。
- 0.05.72時点のCatalogExpansionではmotorola signatureは12GB/256GBとおサイフ/防水/ワイヤレス/5,200mAh/90Wのみで、寸法・画面・カメラ・通信・OS更新・SoCの詳細が欠けていた。日本公式仕様を追加確認し、0.05.73で以下を補完する候補を作成。
- Motorola Japan公式詳細仕様（https://www.motorola.co.jp/products/signature/specs/）で162.1×76.4×6.99mm/186g、6.8型Extreme AMOLED/2780×1264/最大165Hz、背面50MP×3/前面50MP、5,200mAh/90W/15W Qi、Wi-Fi 7/Bluetooth 6/デュアルSIM nanoSIM+eSIM、Android 16/最大7年間更新、IP68/IP69/MIL-STD-810Hを確認。SoC Snapdragon 8 Gen 5、3nm、最大3.8GHz、銅メッシュ+液体金属+6,002mm²ベイパーチャンバーもMotorola公式に記載。
- 0.05.73 patch patches/apply_0_05_73_motorola_signature_specs.py、regression tools/test_catalog_expansion_motorola_signature_0_05_73.py、証跡 docs/MOTOROLA_SIGNATURE_OFFICIAL_SPEC_CAPTURE_0.05.73_2027-01-01.md を追加。CatalogExpansion.RecordへComputeTemplateを追加し、ComputeSpecsEntity未登録時だけ挿入する実装。既存ComputeSpecsを上書きしない。
- 0.05.73 workflow patchは versionCode 215 / versionName 0.05.73を設定し、Python回帰・APK/JVM・Android emulator・source ZIP作成/commit/uploadへ流す構成を追加。0.05.72の後継package/uploadは0.05.73生成時にスキップする。
- 0.05.73は現時点で候補/未検証。CI run #355 (ID 53048062093) は前の直列CI待ちでpending。regressionのRecord抽出境界に誤りを発見し、run #355起動後にtestを修正commit 8347cee1f4c3e5cbad5f94d81b2e2127a36d2200。run #355が旧testを拾う場合は失敗し得るため、後続の最新HEAD runで修正版を検証する。
- 次工程: #351/#355以降の直列run結果確認。0.05.73のテスト失敗があればログから修正。CI成功後にZIP内のバージョン/件数/Roomマッピング/ComputeSpecs重複防止を実物照合。続けてGalaxy S26+/Ultra、Xperia 1 VIII、nubia Z80 Ultra、arrows Alpha2等の欠損詳細仕様を公式一次資料で順次補完する。実機テストは引き続き保留。

## 2027-01-01 0.05.73正式検証完了
- GitHub Actions Run #361 (ID 53048528626 / tested commit 1ab8a4f55e1fbc02f05e0c8a14a3220a5e6c152e) completed/success。Python regression 79/79 PASS、APK build PASS、JVM unit tests PASS、Android instrumented tests PASS、0.05.73 source ZIP package/commit/upload PASS、APK upload PASS。
- 0.05.73正本artifact: SmartphoneAdvisor-source-0.05.73 (artifact ID 18364890751)。外側artifact ZIP SHA-256: 707f209a2eda10fb7e58ad7ff0b12ec26ea81ff5645c2520281e78d0660f0dbb。内包正本 SmartphoneAdvisor_0.05.73_source.zip SHA-256: 8834d7132737ac42e36aba66e771f487db2f2549b2d8a31ef92c90f9afd93b57。内包ZIP 1,033 entries、CRC検査正常。
- 実ソース照合: versionCode=215 / versionName=0.05.73。phones.json generatedFrom=SmartphoneAdvisor 0.05.73; 2027-01-01。counts: 210 phoneModels / 339 variants / 649 salesListings / 337 priceOptions / 122 auditFindings。AUDIT_PRICE_GAP_COMPLETION内のphones.json SHA-256が正本JSONと一致。
- motorola signature 12GB/256GBについて、本体162.1×76.4×6.99mm/186g、6.8型2780×1264 Extreme AMOLED/最大165Hz、50MP×3背面+50MP前面、5200mAh/90W/15W Qi、Wi-Fi 7/Bluetooth 6/5G/nanoSIM+eSIM、Android 16/最大7年、Snapdragon 8 Gen 5/3nm/最大3.8GHz/公式冷却構造をCatalogExpansionからRoomへ登録する内容を反映。GPU正式名、RAM/ストレージ規格、実測性能は未登録のまま。
- ComputeSpecsEntityは既存行がない場合のみ挿入する。既存compute rowは上書きしない。Python回帰でデータ内容と登録マッピングを検証し、Android emulator testも成功。
- 初回run #360 (ID 53048324576) はphones.json更新後の価格欠損監査SHA不一致でPython 77/79となった。価格欠損CSV/集計/フォローアップ監査を再生成する処理を0.05.73 patchに追加し、run #361で79/79 PASS。これは検出済み不整合の修正であり、価格や販売件数を変更したものではない。
- repo側patch scriptの正規表現エスケープを追加修正したcommit aff22493eaad73335bc5aac54641e20208f9a5f6があり、関連run #362はこの時点でpending。0.05.73の正式検証根拠はrun #361とその正本artifact。#362が開始/完了した場合は最新mainとの整合だけ追加確認する。
- 0.05.72が正式基準版から、0.05.73が新たな正式検証済み版へ更新。次工程はGalaxy S26+の日本向け全詳細仕様の補完を優先し、その後Galaxy S26 Ultra、Xperia 1 VIII、nubia Z80 Ultra、arrows Alpha2を続ける。実機テストは引き続き保留。

## 2027-01-01 0.05.74正式検証完了
- GitHub Actions Run #375 (ID 53049940415 / tested commit c233b88864b2601724eff708c53d26f24d254d8b) completed/success。Python regression 79/79 PASS、JVM unit tests 81/81 PASS、Android instrumented tests 18/18 PASS、APK build PASS、0.05.74 source ZIP package/commit/upload PASS、APK upload PASS、test report upload PASS。
- 0.05.74正本artifact: SmartphoneAdvisor-source-0.05.74 (artifact ID 18365521471)。外側artifact ZIP SHA-256: 5995b388c154299693cd78d2e966715c4b2858c798c79bc1ec7af04efebbe611。内包正本 SmartphoneAdvisor_0.05.74_source.zip SHA-256: a0e6a31e70797489364a40f5c36219be48e22592b55ee234e97feb5675974c20。内包ZIP 1,036 entries、CRC検査正常。
- Debug APK artifact ID 18365117538。app-debug.apk SHA-256: 8eaa2d42cf521791eccc4e5d1c2244217888983157a9c426127b8961a19f0d03（32,501,813 bytes）。
- 実ソース照合: versionCode=216 / versionName=0.05.74。phones.json generatedFrom=SmartphoneAdvisor 0.05.74; 2027-01-01。counts: 210 phoneModels / 339 variants / 649 salesListings / 337 priceOptions / 122 auditFindings。AUDIT_PRICE_GAP_COMPLETION内のphones.json SHA-256が正本JSONと一致。
- Galaxy S26+ 日本向け12GB/256GB・12GB/512GBをCatalogExpansionへ登録。158.4×75.8×7.3mm/190g、6.7型3120×1440 Dynamic AMOLED 2X/最大120Hz、背面50+12+10MP/前面12MP、4,900mAh/45W/Qi2、5G/nanoSIM+eSIM/Wi-Fi 7/Bluetooth 6.0、Android16発売時/Android17マニュアル掲載、7世代OS/7年セキュリティ、Snapdragon 8 Elite Gen 5 for Galaxy/最大4.74GHz/新Vapor chamber（Samsung公称S25比熱性能約29%改善）を登録。
- 未登録のまま維持: GPU型番、RAM/ストレージ規格、SoC製造プロセス、Qi2最大W数、実測FPS/実使用バッテリー時間、画面縦横実寸mm。UWB/NFC詳細/対応バンド/USB詳細/輝度2,600nits/IP68個別条件は根拠資料に記録したが現行DBスキーマに専用列がないため誤った項目へ混入させない。
- 初回0.05.74 run #373はGalaxy S26+ Record終端のカンマ不足でKotlinビルド失敗。修正後のrun #375でPython 79件、JVM 81件、Android instrumented 18件が全件成功。回帰テストにRecordの末尾カンマ検証を追加。
- 0.05.74が現時点の正式検証済み最新版。次工程はGalaxy S26 Ultraの複数望遠カメラを正しく表現できるようCameraSpecsEntity/画面表示のデータモデルを調査し、必要ならRoom migrationと比較UIを含む変更を設計。その後Xperia 1 VIII、nubia Z80 Ultra、arrows Alpha2等の未登録詳細仕様を補完。実機テストは引き続き保留。

## 2027-01-01 次工程準備: カメラレンズ構造の制約確認
- 0.05.74ソースのRoom DBはversion 16。CameraSpecsEntityはrearMainMp / rearUltraWideMp / rearTelephotoMp / frontMpの固定列で、望遠レンズは1本しか表現できない。CatalogExpansion.CameraTemplateもtele 1列のみ。
- PhoneDaoのPhoneDetailRow/ComparisonRow投影、MainActivityの詳細画面・比較表示もrearTelephotoMp 1列のみ。現状のままGalaxy S26 Ultraを登録すると2本ある望遠（3倍/5倍）の片方が欠落し、誤った単一値へまとめる危険がある。
- 次工程ではCameraSpecsEntityに単純な第2望遠列を足すだけでよいか、複数レンズを正規化するCameraLensEntityテーブルが必要かを検討。S26 Ultraの2望遠だけでなく、将来のマクロ/深度/ペリスコープ/可変光学ズーム等も考慮し、Room migration 16→17、DAO/Room DTO、詳細画面、比較表、CatalogExpansion import/backfill、migration/runtime testsを一体で設計する。実装前に既存の単眼/超広角/望遠データを壊さない回帰条件を定義する。
- 既存構造監査数（CatalogExpansion単体の明示ブロック）: 200 Records中、physical 22 / display 19 / camera 13 / battery 60 / connectivity 15 / software 13。SeedData等の別登録を含むRoom最終カバレッジとは別の指標であり、全体充足率として扱わない。
