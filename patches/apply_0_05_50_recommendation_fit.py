from pathlib import Path
import os
r=Path(os.environ["ANDROID_PROJECT_DIR"])
def patch(path,old,new):
 p=r/path; s=p.read_text(encoding="utf-8")
 if new in s:return
 if s.count(old)!=1:raise SystemExit(f"Patch target mismatch: {path} ({s.count(old)})")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
e="app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt"
p=r/e;s=p.read_text(encoding="utf-8")
s=s.replace("""data class RecommendationResult(
    val phone: PhoneListRow,
    val fitScore: Int,
    val confidence: RecommendationConfidence,
    val reasons: List<String>,
    val cautions: List<String>
)""","""data class RecommendationResult(
    val phone: PhoneListRow,
    val fitScore: Int,
    val confidence: RecommendationConfidence,
    val reasons: List<String>,
    val cautions: List<String>,
    val qualityScore: Int = 0
)""")
old="""        val filtered = candidates.filter { candidate ->
            osMatches(requirement.os, candidate.platform) &&
                !availabilityBlocksRecommendation(candidate) &&
                budgetMatches(requirement.budget, effectiveRecommendationPrice(candidate)) &&
                storageMatches(requirement.storageMinimumGb, candidate.storageGb) &&
                purchaseChannelMatches(requirement.purchaseChannel, candidate.purchaseChannels) &&
                productConditionMatches(requirement.productConditionPreference, candidate.productCondition) &&
                mustHaveMatches(requirement.mustHaveFeatures, candidate)
        }
        val scored = filtered.map { candidate ->
            RecommendationResult(candidate, score(requirement, candidate), confidence(candidate), buildReasons(requirement, candidate), buildCautions(requirement, candidate))
        }.sortedWith(compareByDescending<RecommendationResult> { it.fitScore }.thenBy { it.phone.normalPriceYen ?: Int.MAX_VALUE })"""
new="""        val filtered = candidates.filter { candidate ->
            osMatches(requirement.os, candidate.platform) &&
                !availabilityBlocksRecommendation(candidate) &&
                budgetMatches(requirement.budget, effectiveRecommendationPrice(candidate)) &&
                productConditionMatches(requirement.productConditionPreference, candidate.productCondition)
        }
        val scored = filtered.map { candidate ->
            RecommendationResult(candidate, conditionFitPercent(requirement, candidate), confidence(candidate),
                buildReasons(requirement, candidate), buildCautions(requirement, candidate), score(requirement, candidate))
        }.filter { it.fitScore >= MIN_RECOMMENDATION_FIT_PERCENT }
            .sortedWith(compareByDescending<RecommendationResult> { it.fitScore }
                .thenByDescending { it.qualityScore }
                .thenBy { it.phone.normalPriceYen ?: Int.MAX_VALUE })"""
if old in s:s=s.replace(old,new,1)
elif "conditionFitPercent(requirement, candidate)" not in s:raise SystemExit("recommend block missing")
marker="    private fun confidence(c: PhoneListRow): RecommendationConfidence {"
fit="""    private const val MIN_RECOMMENDATION_FIT_PERCENT = 45
    private fun featureStatus(c: PhoneListRow, f: MustHaveFeature): SupportStatus? = when (f) {
        MustHaveFeature.OSAIFU_KEITAI -> c.osaifuKeitai
        MustHaveFeature.WATERPROOF -> c.waterproof
        MustHaveFeature.ESIM -> c.esim
        MustHaveFeature.FINGERPRINT -> c.fingerprint
        MustHaveFeature.WIRELESS_CHARGING -> c.wirelessCharging
        MustHaveFeature.MICRO_SD -> c.microSd
        MustHaveFeature.HEADPHONE_JACK -> c.headphoneJack
    }
    private fun featureLabel(f: MustHaveFeature): String = when (f) {
        MustHaveFeature.OSAIFU_KEITAI -> "おサイフケータイ"
        MustHaveFeature.WATERPROOF -> "防水"
        MustHaveFeature.ESIM -> "eSIM"
        MustHaveFeature.FINGERPRINT -> "指紋認証"
        MustHaveFeature.WIRELESS_CHARGING -> "ワイヤレス充電"
        MustHaveFeature.MICRO_SD -> "microSD"
        MustHaveFeature.HEADPHONE_JACK -> "イヤホンジャック"
    }
    private fun conditionFitPercent(r: UserRequirement, c: PhoneListRow): Int {
        var points=0.0; var weight=0.0
        fun add(w:Double,v:Double){points+=w*v.coerceIn(0.0,100.0)/100.0;weight+=w}
        r.budget.targetPriceYen?.let { target ->
            val price=effectiveRecommendationPrice(c); val max=r.budget.maxPriceYen
            val v=when { price==null->0.0; price<=target->100.0; max!=null&&max>target->100.0-50.0*((price-target).toDouble()/(max-target)).coerceIn(0.0,1.0); else->50.0 }
            add(25.0,v)
        }
        r.storageMinimumGb?.let { min->add(20.0,if(min<=0)100.0 else (c.storageGb.toDouble()/min*100.0).coerceAtMost(100.0)) }
        r.purchaseChannel?.takeIf { it.isNotBlank()&&it!="特に決めていない" }?.let { add(15.0,if(purchaseChannelMatches(it,c.purchaseChannels))100.0 else 0.0) }
        if(r.mustHaveFeatures.isNotEmpty()){val each=40.0/r.mustHaveFeatures.size;r.mustHaveFeatures.forEach{add(each,if(featureStatus(c,it)==SupportStatus.SUPPORTED)100.0 else 0.0)}}
        return if(weight==0.0)100 else (points/weight*100.0).toInt().coerceIn(0,100)
    }

"""
if "private fun conditionFitPercent" not in s:
 if s.count(marker)!=1:raise SystemExit("confidence insertion point missing")
 s=s.replace(marker,fit+marker,1)
s=s.replace("""        val mustHaveCandidates = conditionCandidates.filter { mustHaveMatches(requirement.mustHaveFeatures, it) }
        if (conditionCandidates.isNotEmpty() && mustHaveCandidates.isEmpty() && requirement.mustHaveFeatures.isNotEmpty()) {
            reasons += "指定した必須条件をすべて満たす端末がありません"
        }
""","")
s=s.replace("""        val mustHaveFiltered = conditionFiltered.filter { mustHaveMatches(requirement.mustHaveFeatures, it) }
""","")
s=s.replace("""        if (conditionFiltered.isNotEmpty() && mustHaveFiltered.size < conditionFiltered.size) {
            add("必須条件で ${conditionFiltered.size - mustHaveFiltered.size}件を除外")
        }
""","")
oldr="""        if (r.storageMinimumGb != null && c.storageGb >= r.storageMinimumGb) {
            add("あなたが指定した${r.storageMinimumGb}GB以上のストレージ条件を満たしています")
        }
        if (r.mustHaveFeatures.isNotEmpty()) {
            add("あなたが必須にした機能をすべて確認できています")
        }"""
newr="""        if (r.storageMinimumGb != null) {
            if(c.storageGb>=r.storageMinimumGb)add("指定した${r.storageMinimumGb}GB以上のストレージ条件に適合しています")
            else add("希望容量${r.storageMinimumGb}GBに対して${c.storageGb}GBのため、容量面では妥協が必要です")
        }
        if(r.mustHaveFeatures.isNotEmpty()){
            val count=r.mustHaveFeatures.count{featureStatus(c,it)==SupportStatus.SUPPORTED}
            add("希望した機能${r.mustHaveFeatures.size}項目のうち${count}項目に対応しています")
        }"""
if oldr in s:s=s.replace(oldr,newr,1)
needle='''        if (r.purchaseChannel != null && r.purchaseChannel != "特に決めていない" && !purchaseChannelMatches(r.purchaseChannel, c.purchaseChannels)) add("指定した購入先での販売条件を確認してください")
'''
extra=needle+'''        if(r.storageMinimumGb!=null&&c.storageGb<r.storageMinimumGb)add("希望ストレージ容量に届いていません。容量不足を許容できるか確認してください")
        r.mustHaveFeatures.forEach{f->when(featureStatus(c,f)){
            SupportStatus.NOT_SUPPORTED->add("希望した${featureLabel(f)}には対応していません")
            SupportStatus.UNKNOWN,null->add("希望した${featureLabel(f)}の対応状況は未確認です")
            SupportStatus.SUPPORTED->Unit
        }}
'''
if "希望した${featureLabel(f)}には対応していません" not in s:
 if s.count(needle)!=1:raise SystemExit("caution insertion point missing")
 s=s.replace(needle,extra,1)
p.write_text(s,encoding="utf-8")

tp=r/"app/src/test/java/jp/smartphoneadvisor/app/domain/RecommendationEngineTest.kt"
t=tp.read_text(encoding="utf-8")
oldt="""    @Test fun mustHaveUnknownIsNotSupported() {
        val result = RecommendationEngine.recommend(
            UserRequirement(CandidateOs.ANDROID, BudgetRequirement(null, 200_000), PrimaryUse.GENERAL,
                mustHaveFeatures = setOf(MustHaveFeature.MICRO_SD)),
            listOf(phone(1, "Unknown", "A社"))
        )
        assertTrue(result.isEmpty())
    }
"""
newt="""    @Test fun unmetAndUnknownFeaturePreferencesRemainAsNearMatchRecommendations() {
        val c=phone(1,"NearMatch","A社",waterproof=SupportStatus.NOT_SUPPORTED).copy(fingerprint=SupportStatus.UNKNOWN,wirelessCharging=SupportStatus.NOT_SUPPORTED)
        val result=RecommendationEngine.recommend(UserRequirement(CandidateOs.ANDROID,BudgetRequirement(150_000,200_000),PrimaryUse.GENERAL,
            storageMinimumGb=256,purchaseChannel="SIMフリー",
            mustHaveFeatures=setOf(MustHaveFeature.WATERPROOF,MustHaveFeature.FINGERPRINT,MustHaveFeature.WIRELESS_CHARGING)),listOf(c))
        assertEquals(1,result.size);assertTrue(result.first().fitScore<100)
        assertTrue(result.first().cautions.any{it.contains("防水")});assertTrue(result.first().cautions.any{it.contains("未確認")})
    }
    @Test fun fitPercentRanksCloserConditionMatchesFirst() {
        val close=phone(1,"Close","A社",storage=512,channels="SIM_FREE")
        val far=phone(2,"Far","B社",storage=256,channels="DOCOMO",waterproof=SupportStatus.NOT_SUPPORTED).copy(fingerprint=SupportStatus.NOT_SUPPORTED,wirelessCharging=SupportStatus.SUPPORTED)
        val r=UserRequirement(CandidateOs.ANDROID,BudgetRequirement(150_000,200_000),PrimaryUse.GENERAL,storageMinimumGb=512,purchaseChannel="SIMフリー",
            mustHaveFeatures=setOf(MustHaveFeature.WATERPROOF,MustHaveFeature.FINGERPRINT,MustHaveFeature.WIRELESS_CHARGING))
        val result=RecommendationEngine.recommend(r,listOf(far,close))
        assertEquals("Close",result.first().phone.modelName);assertTrue(result.first().fitScore>result.last().fitScore);assertTrue(result.first().fitScore in 0..100)
    }
"""
if oldt in t:t=t.replace(oldt,newt,1)
elif "fitPercentRanksCloserConditionMatchesFirst" not in t:raise SystemExit("feature test replacement target missing")
tp.write_text(t,encoding="utf-8")

up=r/"app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt";u=up.read_text(encoding="utf-8")
oldu="""                        Spacer(Modifier.height(8.dp))
                        Text(
                            phone.normalPriceYen?.let { "通常価格データ：¥%,d".format(it) } ?: "価格データ：未確認",
"""
newu="""                        Spacer(Modifier.height(8.dp))
                        Text("希望条件への適合率：${recommendation.fitScore}%",style=MaterialTheme.typography.titleMedium)
                        LinearProgressIndicator(progress={recommendation.fitScore/100f},modifier=Modifier.fillMaxWidth())
                        Text("情報の確かさ：${recommendation.confidence.label()}",style=MaterialTheme.typography.bodySmall)
                        Spacer(Modifier.height(8.dp))
                        Text(
                            phone.normalPriceYen?.let { "通常価格データ：¥%,d".format(it) } ?: "価格データ：未確認",
"""
if oldu in u:u=u.replace(oldu,newu,1)
elif "希望条件への適合率：${recommendation.fitScore}%" not in u:raise SystemExit("result card insertion target missing")
up.write_text(u,encoding="utf-8")

# The former "must-have" label is now a scored preference, not a hard exclusion.
u=up.read_text(encoding="utf-8")
for old,new in [
    ('Text("必須条件",','Text("重視する機能",'),
    ('Text("必須条件：','Text("重視する機能：'),
    ('必須条件を勝手に変更するものではありません。','絶対条件を勝手に変更するものではありません。'),
    ('必須条件を先に確認し、そのうえで予算・用途・希望条件との相性を見ています。','絶対条件を守りつつ、重視する機能・予算・用途との相性を評価しています。'),
    ('必須条件は候補から除外、希望条件は相性に反映しています。データが未確認の項目は対応済みとは扱いません。','絶対条件は候補から除外し、重視する機能や希望条件は適合率に反映します。未確認項目は適合済みと扱いません。'),
    ('必須条件は候補から除外し、それ以外は用途との相性を中心に調整しています。','絶対条件は候補から除外し、その他は適合率と用途適性で評価します。')
]:
    u=u.replace(old,new)
u=u.replace(
    'Text("データに基づく適合度: ${result.confidence.label()}", style = MaterialTheme.typography.labelLarge)',
    'Text("希望条件への適合率：${result.fitScore}%", style = MaterialTheme.typography.titleMedium)\n            LinearProgressIndicator(progress = { result.fitScore / 100f }, modifier = Modifier.fillMaxWidth())\n            Text("情報の確かさ：${result.confidence.label()}", style = MaterialTheme.typography.bodySmall)'
)
up.write_text(u,encoding="utf-8")

(r/"tools/test_recommendation_fit_0_05_50.py").write_text('''from pathlib import Path
R=Path(__file__).resolve().parents[1]
E=(R/"app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt").read_text(encoding="utf-8")
U=(R/"app/src/main/java/jp/smartphoneadvisor/app/MainActivity.kt").read_text(encoding="utf-8")
T=(R/"app/src/test/java/jp/smartphoneadvisor/app/domain/RecommendationEngineTest.kt").read_text(encoding="utf-8")
assert "conditionFitPercent(requirement, candidate)" in E and "MIN_RECOMMENDATION_FIT_PERCENT = 45" in E
assert "mustHaveMatches(requirement.mustHaveFeatures, candidate)" not in E
assert "希望条件への適合率：${recommendation.fitScore}%" in U and "LinearProgressIndicator" in U
assert "希望条件への適合率：${result.fitScore}%" in U and "情報の確かさ：" in U
assert "unmetAndUnknownFeaturePreferencesRemainAsNearMatchRecommendations" in T and "fitPercentRanksCloserConditionMatchesFirst" in T
print("0.05.50 recommendation fit static regression: PASS")
''',encoding="utf-8")

bp=r/"app/build.gradle.kts";b=bp.read_text(encoding="utf-8")
if 'versionCode = 191' in b and 'versionName = "0.05.49"' in b:
 b=b.replace('versionCode = 191','versionCode = 192',1).replace('versionName = "0.05.49"','versionName = "0.05.50"',1)
elif not('versionCode = 192' in b and 'versionName = "0.05.50"' in b):raise SystemExit("Unexpected app version")
bp.write_text(b,encoding="utf-8")
rp=r/"README.md";b=rp.read_text(encoding="utf-8")
if b.startswith("# SmartphoneAdvisor — 0.05.49更新記録"):
 b=b.replace("# SmartphoneAdvisor — 0.05.49更新記録","# SmartphoneAdvisor — 0.05.50更新記録\n- versionName 0.05.50 / versionCode 192。OS・絶対予算上限・商品状態はハード条件として維持し、最低容量・購入先・機能希望を適合率で評価。適合率45%未満は推薦対象外。\n\n# SmartphoneAdvisor — 0.05.49更新記録",1)
rp.write_text(b,encoding="utf-8")
print("Prepared SmartphoneAdvisor 0.05.50 recommendation-fit changes.")
