# SmartphoneAdvisor — Project Handoff

最終更新: 2026-12-22 (JST)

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
