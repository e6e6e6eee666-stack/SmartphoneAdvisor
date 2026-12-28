#!/usr/bin/env python3
from pathlib import Path
import re
import sys
R=Path(sys.argv[1])
def rep(path, old, new):
    p=R/path; s=p.read_text(encoding='utf-8'); n=s.count(old)
    if n!=1: raise SystemExit(f'{path}: expected one anchor, got {n}: {old[:80]!r}')
    p.write_text(s.replace(old,new,1),encoding='utf-8')
def replace_between(path, start_anchor, end_anchor, new):
    p=R/path; s=p.read_text(encoding='utf-8')
    if s.count(start_anchor)!=1: raise SystemExit(f'{path}: start anchor count {s.count(start_anchor)}')
    start=s.index(start_anchor)
    if end_anchor == "REGEX_MUST_HAVE_FEATURES":
        match=re.search(r"\\n\\s*if\\s*\\(\\s*r\\.mustHaveFeatures\\.isNotEmpty\\(\\)\\s*\\)\\s*\\{",s[start:])
        if not match: raise SystemExit(f'{path}: mustHaveFeatures block not found')
        end=start+match.start()
    else:
        end=s.index(end_anchor,start)
    p.write_text(s[:start]+new+s[end:],encoding='utf-8')

rep(Path('app/src/main/java/jp/smartphoneadvisor/app/domain/SinglePhoneDiagnosticEngine.kt'),
'''        if (r.mustHaveOsaifuKeitai) reasons += "おサイフケータイ対応を必須条件にしました"''',
'''        c.computeSocName?.takeIf { it.isNotBlank() }?.let { reasons += "搭載SoC：$it（機種バリエーションに紐づく確認済み情報）" }
        if (r.primaryUse == PrimaryUse.GAMING) {
            c.computeCpuCoreConfiguration?.takeIf { it.isNotBlank() }?.let { reasons += "CPU構成：$it" }
            c.computeCpuMaxClockMhz?.let { reasons += "CPU最大クロック：" + String.format(Locale.US, "%.2f", it / 1000.0) + "GHz" }
            c.computeGpuName?.takeIf { it.isNotBlank() }?.let { reasons += "GPU：$it" }
            c.computeRamType?.takeIf { it.isNotBlank() }?.let { reasons += "物理RAM規格：$it" }
            c.computeStorageType?.takeIf { it.isNotBlank() }?.let { reasons += "ストレージ規格：$it" }
            c.computeCoolingSystem?.takeIf { it.isNotBlank() }?.let { reasons += "冷却機構：$it" }
            if (c.computeSocName.isNullOrBlank() || c.computeGpuName.isNullOrBlank()) {
                cautions += "SoCまたはGPUの詳細が未確認のため、処理性能の比較には追加確認が必要です"
            }
        }
        if (r.mustHaveOsaifuKeitai) reasons += "おサイフケータイ対応を必須条件にしました"''')

replace_between(Path('app/src/main/java/jp/smartphoneadvisor/app/domain/RecommendationEngine.kt'),
'''        c.computeSocName?.takeIf { it.isNotBlank() }''',
"REGEX_MUST_HAVE_FEATURES",
'''        c.computeSocName?.takeIf { it.isNotBlank() }?.let { add("搭載SoC：" + it + "（機種バリエーションに紐づく確認済み情報）") }
        if (r.primaryUse == PrimaryUse.GAMING) {
            val computeDetails = buildList {
                c.computeCpuCoreConfiguration?.takeIf { it.isNotBlank() }?.let { add("CPU構成：" + it) }
                c.computeCpuMaxClockMhz?.let { add("CPU最大クロック：" + String.format("%.2f", it / 1000.0) + "GHz") }
                c.computeGpuName?.takeIf { it.isNotBlank() }?.let { add("GPU：" + it) }
                c.computeRamType?.takeIf { it.isNotBlank() }?.let { add("物理RAM規格：" + it) }
                c.computeStorageType?.takeIf { it.isNotBlank() }?.let { add("ストレージ規格：" + it) }
                c.computeCoolingSystem?.takeIf { it.isNotBlank() }?.let { add("冷却機構：" + it) }
            }.joinToString(" / ")
            if (computeDetails.isNotBlank()) add("ゲーム向け処理性能の構成：" + computeDetails)
        }
''')

rep(Path('app/src/test/java/jp/smartphoneadvisor/app/domain/SinglePhoneDiagnosticEngineTest.kt'),
'''    @Test
    fun absoluteBudgetExcludesOverLimit() {''',
'''    @Test
    fun gamingSinglePhoneDiagnosisShowsConfirmedComputeFacts() {
        val candidate = row().copy(
            computeSocName = "Snapdragon Example", computeCpuCoreConfiguration = "1+3+4 cores",
            computeCpuMaxClockMhz = 4200, computeGpuName = "Adreno Example", computeRamType = "LPDDR5X",
            computeStorageType = "UFS 4.1", computeCoolingSystem = "Vapor chamber"
        )
        val result = SinglePhoneDiagnosticEngine.recommend(
            SinglePhoneDiagnosticEngine.Requirement(
                os = CandidateOs.ANDROID, targetBudgetYen = 150_000, absoluteMaxYen = 200_000,
                primaryUse = jp.smartphoneadvisor.app.data.PrimaryUse.GAMING,
                mustHaveOsaifuKeitai = false, mustHaveMicroSd = false
            ), listOf(candidate)
        )
        val actual = result ?: error("Expected an eligible gaming recommendation")
        org.junit.Assert.assertTrue(actual.reasons.any { it.contains("Snapdragon Example") })
        org.junit.Assert.assertTrue(actual.reasons.any { it.contains("Adreno Example") })
        org.junit.Assert.assertTrue(actual.reasons.any { it.contains("LPDDR5X") })
    }

    @Test
    fun missingComputeFactsWarnWithoutRejectingAnOtherwiseEligibleSinglePhone() {
        val result = SinglePhoneDiagnosticEngine.recommend(
            SinglePhoneDiagnosticEngine.Requirement(
                os = CandidateOs.ANDROID, targetBudgetYen = 150_000, absoluteMaxYen = 200_000,
                primaryUse = jp.smartphoneadvisor.app.data.PrimaryUse.GAMING,
                mustHaveOsaifuKeitai = false, mustHaveMicroSd = false
            ), listOf(row())
        )
        assertNotNull(result)
        org.junit.Assert.assertTrue(result!!.cautions.any { it.contains("SoCまたはGPU") })
    }

    @Test
    fun absoluteBudgetExcludesOverLimit() {''')

rep(Path('app/src/androidTest/java/jp/smartphoneadvisor/app/data/DiagnosticScenarioRuntimeTest.kt'),
'''            val candidates = database.phoneDao().searchJapanOfficialDevices("ANDROID", "", "SIM_FREE")
            val targetRows = candidates.filter''',
'''            val candidates = database.phoneDao().searchJapanOfficialDevices("ANDROID", "", "SIM_FREE")
            val pixelCompute = candidates.single { it.modelName == "Pixel 11" && it.storageGb == 512 }
            assertTrue("Candidate DAO must project exact-variant SoC", pixelCompute.computeSocName == "Google Tensor G6")
            assertTrue("Candidate DAO must project exact-variant storage type", pixelCompute.computeStorageType == "Zoned UFS")
            val nubiaCompute = candidates.single { it.modelName == "nubia Z80 Ultra" && it.storageGb == 512 }
            assertTrue("Candidate DAO must project exact-variant RAM type", nubiaCompute.computeRamType == "LPDDR5X")
            assertTrue("Candidate DAO must project exact-variant cooling", nubiaCompute.computeCoolingSystem?.contains("大型3D VC") == true)
            val targetRows = candidates.filter''')

rep(Path('app/build.gradle.kts'),'versionCode = 210','versionCode = 211')
rep(Path('app/build.gradle.kts'),'versionName = "0.05.68"','versionName = "0.05.69"')
(R/'WORK_LOG_0.05.69.md').write_text('''# SmartphoneAdvisor 0.05.69

## Purpose
Connect exact-variant compute facts to both quick one-phone and detailed multi-phone diagnosis.

## Changes
- Quick one-phone diagnosis displays confirmed SoC facts; gaming results also display CPU configuration/clock, GPU, physical RAM, storage type and cooling system.
- Missing SoC/GPU facts produce a caution but do not reject an otherwise eligible phone or imply low performance.
- Detailed multi-phone gaming recommendations group processor facts into one concise reason so the result card's five-reason limit does not hide storage/cooling details.
- Added unit tests for one-phone diagnosis fact display and missing-data behavior.
- Added Android runtime assertions that the candidate DAO projects exact-variant Pixel 11 and nubia Z80 Ultra facts.

## Verification
- Pending GitHub Actions Python/JVM/Android tests and APK build.
- Physical-device validation pending.
''',encoding='utf-8')
print('0.05.69 patch prepared')
