#!/usr/bin/env python3
from pathlib import Path
import sys
R=Path(sys.argv[1])
def rep(path, old, new):
 p=R/path; s=p.read_text(encoding="utf-8"); n=s.count(old)
 if n!=1: raise SystemExit(f"{path}: expected one anchor, got {n}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"),"""               sw.updateSupportYears AS updateSupportYears,
               d.condition AS productCondition,""","""               sw.updateSupportYears AS updateSupportYears,
               comp.socName AS computeSocName,
               comp.cpuCoreConfiguration AS computeCpuCoreConfiguration,
               comp.cpuMaxClockMhz AS computeCpuMaxClockMhz,
               comp.gpuName AS computeGpuName,
               comp.ramType AS computeRamType,
               comp.storageType AS computeStorageType,
               comp.coolingSystem AS computeCoolingSystem,
               comp.checkedAt AS computeCheckedAt,
               d.condition AS productCondition,""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"),"""        LEFT JOIN software_specs sw ON sw.deviceVariantId = d.id
        WHERE d.isActive = 1 AND m.isActive = 1 AND m.isJapanOfficial = 1""","""        LEFT JOIN software_specs sw ON sw.deviceVariantId = d.id
        LEFT JOIN compute_specs comp ON comp.deviceVariantId = d.id
        WHERE d.isActive = 1 AND m.isActive = 1 AND m.isJapanOfficial = 1""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/PhoneDao.kt"),"""    val priceSourceType: SourceType? = null,
    val priceSourceName: String? = null
)""","""    val priceSourceType: SourceType? = null,
    val priceSourceName: String? = null,
    val computeSocName: String? = null,
    val computeCpuCoreConfiguration: String? = null,
    val computeCpuMaxClockMhz: Int? = null,
    val computeGpuName: String? = null,
    val computeRamType: String? = null,
    val computeStorageType: String? = null,
    val computeCoolingSystem: String? = null,
    val computeCheckedAt: Long? = null
)""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt"),"""        if (r.intendedUseYears != null && c.updateSupportYears != null && c.updateSupportYears >= r.intendedUseYears) {""","""        c.computeSocName?.takeIf { it.isNotBlank() }?.let { add("搭載SoC：" + it + "（機種バリエーションに紐づく確認済み情報）") }
        if (r.primaryUse == PrimaryUse.GAMING) {
            c.computeCpuCoreConfiguration?.takeIf { it.isNotBlank() }?.let { add("CPU構成：" + it) }
            c.computeCpuMaxClockMhz?.let { add("CPU最大クロック：" + String.format("%.2f", it / 1000.0) + "GHz") }
            c.computeGpuName?.takeIf { it.isNotBlank() }?.let { add("GPU：" + it) }
            c.computeRamType?.takeIf { it.isNotBlank() }?.let { add("物理RAM規格：" + it) }
            c.computeStorageType?.takeIf { it.isNotBlank() }?.let { add("ストレージ規格：" + it) }
            c.computeCoolingSystem?.takeIf { it.isNotBlank() }?.let { add("冷却機構：" + it) }
        }
        if (r.intendedUseYears != null && c.updateSupportYears != null && c.updateSupportYears >= r.intendedUseYears) {""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt"),"""            PrimaryUse.GAMING -> if (r.gameType != null && r.gameType != "よく分からない" && (c.gamingLevel == null || c.gamingLevel == AttributeLevel.UNKNOWN)) add("選択したゲーム用途に関する性能データが未確認です")""","""            PrimaryUse.GAMING -> {
                if (r.gameType != null && r.gameType != "よく分からない" && (c.gamingLevel == null || c.gamingLevel == AttributeLevel.UNKNOWN)) add("選択したゲーム用途に関する性能データが未確認です")
                if (c.computeSocName.isNullOrBlank() || c.computeGpuName.isNullOrBlank()) add("SoCまたはGPUの詳細が未確認のため、処理性能の比較には追加確認が必要です")
            }""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"),"""          seed.computeSpecs?.let { db.phoneDao().replaceComputeSpecs(listOf(it.copy(deviceVariantId = existingVariantId, id = 0))) }""","""          seed.computeSpecs?.let { incoming ->
              val existing = db.phoneDao().getComputeSpecs(existingVariantId)
              db.phoneDao().replaceComputeSpecs(listOf(mergeComputeSpecs(existing, incoming.copy(deviceVariantId = existingVariantId, id = 0))))
          }""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"),"""        val storageGb: Int, val ramGb: Int, val socName: String,
        val cpuCoreConfiguration: String? = null, val cpuMaxClockMhz: Int? = null,
        val storageType: String? = null, val sourceUrl: String
    )""","""        val storageGb: Int, val ramGb: Int, val socName: String,
        val cpuCoreConfiguration: String? = null, val cpuMaxClockMhz: Int? = null,
        val gpuName: String? = null, val ramType: String? = null,
        val storageType: String? = null, val coolingSystem: String? = null,
        val sourceUrl: String
    )""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"),"""VerifiedComputeFact("nubia", "nubia Z80 Ultra", 2026, 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5", sourceUrl = "https://jp.nubia.com/products/nubia-z80-ultra")""","""VerifiedComputeFact("nubia", "nubia Z80 Ultra", 2026, 512, 16, "Qualcomm Snapdragon 8 Elite Gen 5", ramType = "LPDDR5X", storageType = "UFS 4.1", coolingSystem = "複合液体金属 + 大型3D VC", sourceUrl = "https://jp.nubia.com/products/nubia-z80-ultra")""")
rep(Path("app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"),"""            db.phoneDao().replaceComputeSpecs(listOf(ComputeSpecsEntity(
                deviceVariantId = variantId, socName = fact.socName,
                cpuCoreConfiguration = fact.cpuCoreConfiguration, cpuMaxClockMhz = fact.cpuMaxClockMhz,
                storageType = fact.storageType, sourceUrl = fact.sourceUrl, checkedAt = checkedAt
            )))""","""            val existing = db.phoneDao().getComputeSpecs(variantId)
            val incoming = ComputeSpecsEntity(
                deviceVariantId = variantId, socName = fact.socName,
                cpuCoreConfiguration = fact.cpuCoreConfiguration, cpuMaxClockMhz = fact.cpuMaxClockMhz,
                gpuName = fact.gpuName, ramType = fact.ramType,
                storageType = fact.storageType, coolingSystem = fact.coolingSystem,
                sourceUrl = fact.sourceUrl, checkedAt = checkedAt
            )
            db.phoneDao().replaceComputeSpecs(listOf(mergeComputeSpecs(existing, incoming)))""")
seed=R/"app/src/main/java/jp/smartphoneadvisor/app/data/SeedData.kt"; s=seed.read_text(encoding="utf-8"); marker="\n}\n"; i=s.rfind(marker)
if i<0 or "internal fun mergeComputeSpecs(" in s: raise SystemExit("SeedData merge helper anchor mismatch")
helper="""

internal fun mergeComputeSpecs(existing: ComputeSpecsEntity?, incoming: ComputeSpecsEntity): ComputeSpecsEntity {
    if (existing == null) return incoming
    require(existing.deviceVariantId == incoming.deviceVariantId) { "compute_specs variant identity mismatch" }
    return existing.copy(
        socName = incoming.socName ?: existing.socName,
        fabricationProcessNm = incoming.fabricationProcessNm ?: existing.fabricationProcessNm,
        cpuCoreConfiguration = incoming.cpuCoreConfiguration ?: existing.cpuCoreConfiguration,
        cpuMaxClockMhz = incoming.cpuMaxClockMhz ?: existing.cpuMaxClockMhz,
        gpuName = incoming.gpuName ?: existing.gpuName,
        ramType = incoming.ramType ?: existing.ramType,
        storageType = incoming.storageType ?: existing.storageType,
        coolingSystem = incoming.coolingSystem ?: existing.coolingSystem,
        sourceUrl = incoming.sourceUrl ?: existing.sourceUrl,
        checkedAt = incoming.checkedAt ?: existing.checkedAt
    )
}
"""
seed.write_text(s[:i+3]+helper+s[i+3:],encoding="utf-8")
rep(Path("app/src/test/java/jp/smartphoneadvisor/app/domain/RecommendationEngineTest.kt"),"""    @Test fun absoluteBudgetExcludesOverLimit() {""","""
    @Test fun exactVariantComputeFactsAppearInGamingRecommendationReasons() {
        val candidate = phone(77, "ComputePhone", "Example").copy(computeSocName = "Snapdragon Example", computeGpuName = "Adreno Example", computeRamType = "LPDDR5X", computeStorageType = "UFS 4.1")
        val result = RecommendationEngine.recommend(UserRequirement(CandidateOs.ANDROID, BudgetRequirement(150_000, 180_000), PrimaryUse.GAMING, gameType = "重い3Dゲーム"), listOf(candidate)).single()
        assertTrue(result.reasons.any { it.contains("Snapdragon Example") })
        assertTrue(result.reasons.any { it.contains("Adreno Example") })
        assertTrue(result.reasons.any { it.contains("LPDDR5X") })
    }

    @Test fun missingComputeFactsAreNotTreatedAsLowPerformance() {
        val candidate = phone(78, "NoComputeFacts", "Example").copy(computeSocName = null, computeGpuName = null)
        val result = RecommendationEngine.recommend(UserRequirement(CandidateOs.ANDROID, BudgetRequirement(150_000, 180_000), PrimaryUse.GAMING, gameType = "重い3Dゲーム"), listOf(candidate)).single()
        assertTrue(result.cautions.any { it.contains("SoCまたはGPU") })
    }

    @Test fun absoluteBudgetExcludesOverLimit() {""")
merge=R/"app/src/test/java/jp/smartphoneadvisor/app/data/ComputeSpecsMergeTest.kt"; merge.parent.mkdir(parents=True,exist_ok=True)
merge.write_text("""package jp.smartphoneadvisor.app.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class ComputeSpecsMergeTest {
    @Test fun nullIncomingFieldsDoNotErasePreviouslyVerifiedFacts() {
        val old = ComputeSpecsEntity(deviceVariantId=101, socName="Existing SoC", gpuName="Existing GPU", ramType="LPDDR5X", storageType="UFS 4.1", sourceUrl="https://example.com/old", checkedAt=100)
        val next = ComputeSpecsEntity(deviceVariantId=101, socName="Updated SoC", sourceUrl="https://example.com/new", checkedAt=200)
        val merged = mergeComputeSpecs(old, next)
        assertEquals("Updated SoC", merged.socName); assertEquals("Existing GPU", merged.gpuName)
        assertEquals("LPDDR5X", merged.ramType); assertEquals("UFS 4.1", merged.storageType)
        assertEquals("https://example.com/new", merged.sourceUrl); assertEquals(200L, merged.checkedAt)
    }
    @Test fun mergeRejectsDifferentVariantIdentity() {
        assertThrows(IllegalArgumentException::class.java) { mergeComputeSpecs(ComputeSpecsEntity(deviceVariantId=101), ComputeSpecsEntity(deviceVariantId=102)) }
    }
}
""",encoding="utf-8")
rep(Path("tools/test_performance_data_schema_0_05_52.py"),"""assert 'versionCode = 209' in gradle and 'versionName = "0.05.67"' in gradle""","""# Historical schema test: version is validated by the current-version guard, not pinned here.""")
rep(Path("tools/test_xiaomi_doogee_catalog_0_05_53.py"),"""assert 'versionCode = 209' in build and 'versionName = "0.05.67"' in build""","""# Historical catalog regression: intentionally independent of the current app version.""")
rep(Path("tools/test_comparison_performance_measurements_0_05_62.py"),"""assert 'versionName = "0.05.67"' in gradle and "versionCode = 209" in gradle""","""# Historical comparison regression: intentionally independent of the current app version.""")
rep(Path("tools/test_oppo_find_x10_measurements_and_amazon_0_05_63.py"),"""assert 'versionName = "0.05.67"' in gradle and "versionCode = 209" in gradle""","""# Historical OPPO regression: intentionally independent of the current app version.""")
rep(Path("app/build.gradle.kts"),"versionCode = 209","versionCode = 210")
rep(Path("app/build.gradle.kts"),'versionName = "0.05.67"','versionName = "0.05.68"')
(R/"WORK_LOG_0.05.68.md").write_text("""# SmartphoneAdvisor 0.05.68

## Changes
- Candidate DAO now reads exact-variant SoC, CPU configuration/clock, GPU, physical RAM type, storage type and cooling system.
- Diagnosis explanations display confirmed processor facts; gaming results show additional hardware details.
- Missing SoC/GPU data is reported as unverified, never as low performance; no unsupported benchmark score is generated.
- Existing compute facts are merged non-destructively during both seed reconciliation and verified-fact import.
- Added tests for diagnostic fact display and merge safety.
- Added official-source-backed nubia Z80 Ultra LPDDR5X, UFS 4.1 and cooling details.

## Verification
- Patch script applies to an untouched 0.05.67 source archive.
- Maintained Python regression suite timed out locally before completion; GitHub CI required.
- JVM/Android build and emulator tests pending CI; physical-device test pending.
- Compute-spec coverage remains incomplete across 341 variants.
""",encoding="utf-8")
