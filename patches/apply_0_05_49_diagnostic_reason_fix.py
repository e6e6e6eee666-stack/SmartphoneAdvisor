from pathlib import Path
import os
root = Path(os.environ["ANDROID_PROJECT_DIR"])
engine_path = root / "app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt"
engine = engine_path.read_text(encoding="utf-8")
old_explain = '''        val osCandidates = candidates.filter { osMatches(requirement.os, it.platform) }
        if (osCandidates.isEmpty()) reasons += "選択したOSに一致する日本公式端末データがありません"

        val budgetCandidates = osCandidates.filter { budgetMatches(requirement.budget, it.normalPriceYen) }
        if (osCandidates.isNotEmpty() && budgetCandidates.isEmpty()) {
            if (osCandidates.any { it.normalPriceYen == null }) {
                reasons += "価格データが未確認の端末があるため、上限条件を満たすと確認できません"
            } else {
                reasons += "設定した絶対上限以内の端末がありません"
            }
        }
'''
new_explain = '''        val osCandidates = candidates.filter { osMatches(requirement.os, it.platform) }
        if (osCandidates.isEmpty()) reasons += "選択したOSに一致する日本公式端末データがありません"

        val availableCandidates = osCandidates.filterNot(::availabilityBlocksRecommendation)
        if (osCandidates.isNotEmpty() && availableCandidates.isEmpty()) {
            reasons += "販売終了・在庫切れの端末を除くと候補がありません"
        }

        // Keep the explanation identical to recommend(): stale prices cannot pass a budget cap.
        val budgetCandidates = availableCandidates.filter {
            budgetMatches(requirement.budget, effectiveRecommendationPrice(it))
        }
        if (availableCandidates.isNotEmpty() && budgetCandidates.isEmpty()) {
            val stalePriceCount = availableCandidates.count {
                it.normalPriceYen != null && dataFreshnessStatus(it.priceCheckedAt, PRICE_FRESH_DAYS) in setOf(DataFreshnessStatus.AGING, DataFreshnessStatus.STALE)
            }
            if (stalePriceCount > 0) {
                reasons += "価格確認から14日を超えた端末が\${stalePriceCount}件あり、予算適合を確認できません"
            }
            if (availableCandidates.any { it.normalPriceYen == null }) {
                reasons += "価格データが未確認の端末があるため、上限条件を満たすと確認できません"
            } else if (stalePriceCount == 0) {
                reasons += "設定した絶対上限以内の端末がありません"
            }
        }
'''
if old_explain in engine:
    engine = engine.replace(old_explain, new_explain, 1)
elif new_explain not in engine:
    raise SystemExit("Could not locate no-candidate explanation block")
old_summary = '''        val osFiltered = candidates.filter { osMatches(requirement.os, it.platform) }
        val budgetFiltered = osFiltered.filter { budgetMatches(requirement.budget, it.normalPriceYen) }
        val storageFiltered = budgetFiltered.filter { storageMatches(requirement.storageMinimumGb, it.storageGb) }
'''
new_summary = '''        val osFiltered = candidates.filter { osMatches(requirement.os, it.platform) }
        val availableFiltered = osFiltered.filterNot(::availabilityBlocksRecommendation)
        val budgetFiltered = availableFiltered.filter {
            budgetMatches(requirement.budget, effectiveRecommendationPrice(it))
        }
        val storageFiltered = budgetFiltered.filter { storageMatches(requirement.storageMinimumGb, it.storageGb) }
'''
if old_summary in engine:
    engine = engine.replace(old_summary, new_summary, 1)
elif new_summary not in engine:
    raise SystemExit("Could not locate exclusion summary filtering block")
old_counts = '''        if (candidates.isNotEmpty() && osFiltered.size < candidates.size) {
            add("OS条件で \${candidates.size - osFiltered.size}件を除外")
        }
        if (osFiltered.isNotEmpty() && budgetFiltered.size < osFiltered.size) {
            add("予算上限で \${osFiltered.size - budgetFiltered.size}件を除外")
        }
'''
new_counts = '''        if (candidates.isNotEmpty() && osFiltered.size < candidates.size) {
            add("OS条件で \${candidates.size - osFiltered.size}件を除外")
        }
        if (osFiltered.isNotEmpty() && availableFiltered.size < osFiltered.size) {
            add("販売終了・在庫切れで \${osFiltered.size - availableFiltered.size}件を除外")
        }
        if (availableFiltered.isNotEmpty() && budgetFiltered.size < availableFiltered.size) {
            add("予算上限・価格確認期限で \${availableFiltered.size - budgetFiltered.size}件を除外")
            val stalePriceCount = availableFiltered.count {
                it.normalPriceYen != null && dataFreshnessStatus(it.priceCheckedAt, PRICE_FRESH_DAYS) in setOf(DataFreshnessStatus.AGING, DataFreshnessStatus.STALE)
            }
            if (stalePriceCount > 0) add("うち価格確認から14日を超えた端末：\${stalePriceCount}件")
        }
'''
if old_counts in engine:
    engine = engine.replace(old_counts, new_counts, 1)
elif new_counts not in engine:
    raise SystemExit("Could not locate exclusion summary count block")
engine_path.write_text(engine, encoding="utf-8")

test_path = root / "app/src/test/java/jp/smartphoneadvisor/app/domain/RecommendationEngineTest.kt"
tests = test_path.read_text(encoding="utf-8")
test = '''
    @Test fun stalePriceIsExplainedAsBudgetExclusionNotMustHaveFailure() {
        val old = System.currentTimeMillis() - 30L * 24L * 60L * 60L * 1000L
        val candidate = phone(1, "OldPrice", "A社", 80_000, storage = 512).copy(
            priceCheckedAt = old,
            waterproof = SupportStatus.NOT_SUPPORTED,
            fingerprint = SupportStatus.NOT_SUPPORTED,
            wirelessCharging = SupportStatus.NOT_SUPPORTED
        )
        val requirement = UserRequirement(
            CandidateOs.ANDROID,
            BudgetRequirement(150_000, 200_000),
            PrimaryUse.GENERAL,
            storageMinimumGb = 512,
            purchaseChannel = "SIMフリー",
            productConditionPreference = "新品のみ",
            mustHaveFeatures = setOf(
                MustHaveFeature.WATERPROOF,
                MustHaveFeature.FINGERPRINT,
                MustHaveFeature.WIRELESS_CHARGING
            )
        )
        val explanation = RecommendationEngine.explainNoCandidates(requirement, listOf(candidate))
        val exclusions = RecommendationEngine.exclusionReasonSummary(requirement, listOf(candidate))
        assertTrue(explanation.reasons.any { it.contains("価格確認から14日を超えた") })
        assertTrue(exclusions.any { it.contains("価格確認期限") })
        assertFalse(exclusions.any { it.contains("必須条件で 1件を除外") })
    }
'''
if "stalePriceIsExplainedAsBudgetExclusionNotMustHaveFailure" not in tests:
    marker = "    @Test fun noCandidateExplainsHardConstraint() {"
    if tests.count(marker) != 1:
        raise SystemExit("Could not locate RecommendationEngineTest insertion point")
    tests = tests.replace(marker, test + "\n" + marker, 1)
    test_path.write_text(tests, encoding="utf-8")

gradle_path = root / "app/build.gradle.kts"
gradle = gradle_path.read_text(encoding="utf-8")
if 'versionCode = 190' in gradle and 'versionName = "0.05.48"' in gradle:
    gradle = gradle.replace('versionCode = 190', 'versionCode = 191', 1)
    gradle = gradle.replace('versionName = "0.05.48"', 'versionName = "0.05.49"', 1)
elif not ('versionCode = 191' in gradle and 'versionName = "0.05.49"' in gradle):
    raise SystemExit("Unexpected app version metadata; refusing unsafe version bump")
gradle_path.write_text(gradle, encoding="utf-8")

readme_path = root / "README.md"
readme = readme_path.read_text(encoding="utf-8")
header = "# SmartphoneAdvisor — 0.05.47更新記録"
if readme.startswith(header):
    replacement = (
        "# SmartphoneAdvisor — 0.05.49更新記録\n"
        "- versionName 0.05.49 / versionCode 191。診断結果の除外理由を推薦処理と同じ価格鮮度・販売状態条件で計算するよう修正し、期限切れ価格を必須機能不足と誤表示しない回帰テストを追加。\n\n"
        "# 0.05.47更新記録"
    )
    readme = readme.replace(header, replacement, 1)
elif not readme.startswith("# SmartphoneAdvisor — 0.05.49更新記録"):
    raise SystemExit("Unexpected README header; refusing to rewrite release notes")
readme_path.write_text(readme, encoding="utf-8")
print("Prepared SmartphoneAdvisor 0.05.49 diagnostic explanation fix.")
