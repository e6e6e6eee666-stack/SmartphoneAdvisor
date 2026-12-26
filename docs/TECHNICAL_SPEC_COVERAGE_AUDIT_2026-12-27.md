# SmartphoneAdvisor technical specification coverage audit — 2026-12-27

## Scope and evidence
- Source inspected: selected source artifact from GitHub Actions Run #185, containing `SmartphoneAdvisor_0.05.59_source.zip` (1,605,172 bytes).
- This is a static audit of the extracted 0.05.59 source. It is not an Android runtime or 0.05.60 validation.
- The 0.05.60 workflow patch adds compute-spec data for REDMAGIC 12 Pro, OPPO Find X10 and OPPO Find X10 Pro Max (six variants), but CI has not yet confirmed that patch.

## Catalog counts (0.05.59 source)
| Item | Count |
|---|---:|
| Phone models | 210 |
| Variants | 341 |
| Sales listings | 648 |
| Price options | 335 |
| Audit findings | 120 |
| Sales listings without a price option | 318 |
| Of those, AVAILABLE | 268 |

The 0.05.59 workflow subsequently adds six OPPO carrier/Free Style sales listings without price options, making the expected totals 654 listings and 324 price gaps unless price data is separately added. These are expected pipeline counts, not a confirmed 0.05.60 artifact.

## Technical data coverage in the 0.05.59 source
Static counts in `CatalogExpansion.kt`:
| Detail field | Records with a populated template | Total CatalogExpansion records |
|---|---:|---:|
| Physical dimensions/weight | 20 | 201 |
| Display | 18 | 201 |
| Camera | 11 | 201 |
| Battery | 59 | 201 |
| Connectivity | 14 | 201 |
| OS/software | 13 | 201 |
| SoC/CPU/GPU/RAM/storage/cooling compute details | 0 | 201 |

Static counts in `SeedData.kt`:
- 15 PhoneSeed constructor occurrences (including nested/other code paths; not a unique model count).
- 5 explicit physical, 5 display, 5 camera and 5 battery specification initializers.
- 1 explicit compute-spec initializer (MediaTek Dimensity 7050).
- Other variants receive empty placeholder rows, not measured technical facts.

The 0.05.60 workflow is designed to add ComputeSpecsEntity data to six variants across three new models and replace existing empty placeholders for those variants. It does not fill compute data for the other 207 CatalogExpansion records.

## Existing performance data model and missing measurements

The source already has a separate `PerformanceMeasurementEntity` / `performance_measurement` table (introduced in the 0.05.52 schema line), so the earlier shorthand that performance measurements were wholly unrepresented would be inaccurate. Its fields already support:
- Benchmark score, score type/unit and test version (e.g. AnTuTu / Geekbench)
- Average, minimum and maximum FPS
- Stability percentage
- Average and maximum temperature
- Average power, test duration, device mode, test conditions and sample count
- Source URL and checked timestamp

However, the 0.05.59 source contains no `PerformanceMeasurementEntity(...)` data initializers in the application source. The table and DAO insert/read methods exist, but the catalog currently has no populated, source-backed measurement rows and the DAO data is not consumed by the user-facing comparison UI. Schema capability is not data coverage.

Still missing as dedicated comparable fields:
- Frame-time distribution / 1% low and 0.1% low FPS
- Touch latency and touch response consistency
- Cold app launch, warm launch, app-switch and return-to-app timings
- Background process retention: number of apps retained, time until eviction, relaunch rate and whether the same screen/state is restored
- Memory pressure evidence: physical RAM versus virtual expansion, free memory, and app reload behavior under a fixed workload
- Battery drain per standardized workload (percentage or mAh per hour), with screen brightness, refresh, network and temperature conditions
- Thermal throttling onset/time series and sustained performance degradation

These should not be inferred from SoC model or RAM capacity. Each result must be tied to exact device variant, firmware, OS, app/game version, test duration, ambient temperature, settings, sample count and source. Manufacturer claims, reviewer measurements and user reports must be labeled separately.

## Initial third-party measured evidence collected (not yet imported into the app database)

These are review observations and measurements, not manufacturer specifications. Keep each source, test version, device variant, region and conditions attached; do not average results from different reviewers or modes.

### OPPO Find X10 — exact 12GB+512GB review unit
Japanese reviewer ちびめがね identifies the tested unit as 512GB and reports 12GB physical RAM:
- Geekbench 7: CPU single 1,396; multi 5,737; GPU 18,372.
- 3DMark Wild Life Stress Test: best loop 13,109; lowest loop 13,060; stability 99.6%.
- AnTuTu v12.0.3 in high-performance mode: 3,629,698. Four consecutive runs were 3,679,167 → 3,451,320 → 3,273,980 → 3,136,548, with battery temperature rising to 42.7°C; reviewer reports about 15% decline from first to fourth.
- Genshin Impact, highest graphics / 60fps target, approximately 15 minutes in Sumeru: average 52.3fps, peak 61fps, low 28fps; at least 45fps for about 90% of the run. A second approximately 15-minute Snezhnaya route averaged 57.9fps, at least 45fps for about 95%.
- Rear surface temperature was 41.7°C after approximately one hour of Genshin at default settings.
- PCMark battery test: 28h50m from 100% to 20%, brightness fixed at 50%, resolution and refresh rate left on automatic. Reviewer notes this is not a perfect apples-to-apples comparison with the predecessor.
- Separate hourly drain observations: Amazon Music streaming 2%, YouTube 1080p/60fps 6%, Genshin default graphics 10%; 24-hour idle drain 4%.

Source: https://chibimegane.jp/oppo-find-x10-review/ (published 2026-12-10; sections on benchmarks, gaming, heat and battery).

### OPPO Find X10 — multitasking observations, variant not sufficiently identified
- Smartprix reports approximately 7–8 apps retained in memory, including one or two heavy apps, but says the heaviest app (mostly a game) was sometimes killed. The article specifies 12GB RAM and lists 256GB/512GB retail configurations, but the exact storage variant used for this retention observation is not explicit. Keep it as model-level qualitative evidence, not a variant-specific numeric result.
- TechRadar reports that many apps could be left open without slowdown during daily use and Call of Duty: Mobile testing, but gives no retained-app count or exact app set. Do not convert this into a numeric retention score.

Sources:
- https://www.smartprix.com/bytes/oppo-find-x10-review-excellent-cameras-exceptional-battery-life-and-an-ambitious-price-tag/ (updated 2026-10-28)
- https://www.techradar.com/phones/oppo-phones/oppo-find-x10-review

### OPPO Find X10 Pro Max — 12GB+512GB India review unit
Smartprix states the review unit was supplied by OPPO, used as the primary phone for over a week on Jio in India, and sold in a single 12GB+512GB configuration in that market:
- AnTuTu v12: 3,860,760.
- Storage: score 113,004; sequential read 4,127MB/s; write 4,086MB/s.
- Geekbench 7 CPU: single 2,558; multi 9,176. GPU: OpenCL 18,771; Vulkan 19,099.
- 3DMark Wild Life Extreme: score 6,232; average 37.32fps. Stress test: best loop 5,060; lowest 4,179; stability 82.6%.
- BGMI: reviewer reports 120fps; Genshin Impact: reviewer reports 60fps in extended play. No full frame-time series or precise game duration is supplied, so these remain review observations, not controlled comparable FPS runs.
- Multiple apps open, app launches and switching were described as smooth/quick, but no retained-app count or fixed workload was disclosed.

Source: https://www.smartprix.com/bytes/oppo-find-x10-pro-max-review-with-pros-and-cons/ (updated 2026-10-23; testing method and performance sections). This is an India-region review unit; firmware/region differences from the Japan SKU must remain visible in the evidence record.

### REDMAGIC 12 Pro — exact 16GB+512GB North America review unit
Notebookcheck identifies a 16GB RAM / 512GB storage review unit and uses GameBench for game measurements:
- PUBG Mobile Smooth: average 111.6fps; 1% low 91.3fps.
- PUBG Mobile HD: average 89.2fps.
- PUBG Mobile Ultra: average 40.6fps; 1% low 28.2fps.
- Genshin Impact: approximately 60fps in both low and high settings; Notebookcheck's recorded runs show averages around 60.2fps.
- Call of Duty Mobile: average 59.4fps.
- The review cautions that the games did not use the panel's full 185Hz; frame interpolation is not equivalent to native frame rate for responsiveness.

Source: https://www.notebookcheck.net/RedMagic-12-Pro-gaming-test-How-much-of-a-difference-does-185-Hz-make.1470852.0.html (published 2026-12-15); device variant corroborated by https://www.notebookcheck.net/185-Hz-8-400-mAh-and-liquid-cooling-RedMagic-12-Pro-review.1474287.0.html .

### REDMAGIC 12 Pro — model-level sustained-use observation, exact variant not stated
9to5Google reports Monster Hunter Outlanders held 60fps for over an hour with about 10% battery consumed; the reviewer also reports a 3DMark Solar Bay Extreme score falling from 2,065 to 1,169 over 20 minutes (43% decline) and a temperature peak around 50°C. The exact RAM/storage variant and full test settings are not stated in the cited passage. Keep this separate from Notebookcheck's 16GB+512GB/GameBench measurements.

Source: https://9to5google.com/2026/11/03/redmagic-12-pro-review/ (published 2026-11-03).

### Import decision
- The exact-variant measurements above are candidates for `PerformanceMeasurementEntity` records, each stored as its own source/test row.
- The app-retention reports are currently qualitative/model-level and should not be turned into a fabricated precise score. The schema still lacks dedicated app-retention count, dwell-time, app-set, relaunch-rate and restored-state fields.
- Do not merge India, North America and Japan test results without retaining region/firmware context. Do not compare AnTuTu v11 with v12, or different game settings/versions, as if they were the same test.

## Price-gap prioritization snapshot
Largest brand counts among the 318 gaps:
- Samsung 70
- Apple 68
- Google 43
- SHARP 31
- Xiaomi 26
- OPPO 18
- FCNT 15
- Sony 12
- nubia 8
- Nothing 8

Largest retailer/channel counts:
- SoftBank 94
- au 57
- NTT DOCOMO 48
- Rakuten Mobile 29
- mineo 20
- UQ mobile 17
- Y!mobile 13
- IIJmio 8

The gap count includes discontinued and out-of-stock listings; price collection should prioritize currently available listings first and preserve unverified prices as missing.

## Verified corrections and caveats identified during this audit
1. REDMAGIC 12 Pro's official launch notice states regular sales began 2026-12-25 at noon. The 0.05.59 base still marked its three variants PREORDER. The 0.05.60 workflow was updated to set JSON and SimFreeCatalogSeed statuses to AVAILABLE and add a regression assertion. This awaits CI execution.
2. OPPO Find X10 and Find X10 Pro Max official specifications state 1–120Hz adaptive refresh, with 144Hz only in some game scenes. The 0.05.60 generation patch now stores 120Hz in the single `refreshRateHz` field and records the game-only 144Hz caveat in the measurement note; a future schema should still separate the two values structurally.
3. OPPO Find X10 Pro Max official Japan release/spec pages do not list Osaifu-Keitai. Keep this as UNKNOWN unless an explicit official confirmation is found; absence from a page is not proof of unsupported.
4. Display panel width/height values currently derived from diagonal size and resolution ratio are estimates, not manufacturer-measured active-area dimensions. Preserve their derivation note and do not compare them as manufacturer-measured values.\n5. OPPO Find X10 / Pro Max battery pages specify typical 8,000mAh and rated 7,790mAh; the 0.05.60 patch records both in the manufacturer note. Charging is up to 80W wired and 50W wireless (Pro Max also lists 55W PPS). Do not display 8,000mAh as rated capacity.

## Recommended next tasks
1. Run and inspect 0.05.60 CI end-to-end (Python, Android build, JVM, Room/emulator) before treating the generated source as validated.
2. Extend the display/battery schema carefully: separate ordinary refresh from game-only peak refresh; typical from rated battery capacity; wired from wireless charging power. Add migration and backward-compatibility tests before using new fields.
3. Expand technical specs from official Japan manufacturer sources for the highest-priority current models and every supported storage/RAM variant.
4. Build a source-backed performance evidence model for measured benchmarks, FPS/frame pacing, touch latency, thermal behavior, battery runtime, app switching and background retention.
5. Work through current AVAILABLE price gaps by brand/channel; never fill a missing price from an unrelated model, capacity, carrier or discount offer.


## Additional Japanese-market review evidence checked on 2026-12-27

### REDMAGIC 12 Pro — 16GB+512GB Japan review unit (AndroPlus)
- The reviewer explicitly states the tested unit was 16GB+512GB.
- Touch sampling movement rate: average 482Hz using Touch Sample Rate Tester.
- Touch latency using WALT Latency Timer: 24.4ms at 185Hz; 33.9ms at 120Hz.
- Full-screen white brightness measurement: 1,524nit using LX-1336B.
- Weight measured 231.5g versus 223g nominal.
- In Honkai: Star Rail, highest settings / 60fps target, 30-minute Golden Hour run: 60.4fps average with liquid cooling off; 60.3fps with liquid cooling on. Battery temperature maxima 45°C and 46°C respectively. In this specific test, liquid cooling did not improve temperature or power efficiency.
- The review includes separate 30-minute game measurements for Genshin and Star Rail, and reports that fan/liquid cooling and frame interpolation settings materially affect power draw. Preserve test mode and do not merge results across different game routes.
- Source: https://androplus.jp/entry/redmagic-12-pro-review/ (2026-12-25; exact variant, touch, brightness, thermal and game sections).

### REDMAGIC 12 Pro — Japanese review by Mobile-com
- Review device was supplied by the manufacturer and tested for about two weeks; storage/RAM configuration is not explicitly identified in the article, so results are model-level only.
- AnTuTu v12: maximum 4,210,771; three consecutive runs described as showing little decline; device temperature up to approximately 43°C.
- Genshin highest graphics / 60fps target in Nod-Krai: reviewer reports smooth play; frame interpolation can display up to 185fps, which must not be mistaken for native rendered FPS.
- Wuthering Waves highest settings: reviewer reports 60fps target smooth; frame interpolation up to 185fps, but not sustained native 185fps. After 30 minutes, body temperature approximately 47°C; Genshin 30-minute run approximately 44°C.
- Source: https://mobile-com.ne.jp/review/redmagic-12-pro/ (2026-12-26; specifications, benchmarks and gaming sections).

### OPPO Find X10 — BIC SIM / Bic Camera review
- BIC SIM reports AnTuTu v12.0.4 total 3,613,748 (CPU 1,040,028; GPU 1,247,222; MEM 583,542; UX 742,956). Treat as a separate review run; do not average with ちびめがね's v12.0.3 score.
- The article confirms 8,000mAh nominal battery, 80W wired and 50W wireless charging, and says 144Hz applies only in some game scenes. This is consistent with recording the ordinary adaptive display ceiling as 120Hz and game-only peak as a separate qualifier, not a generic 144Hz everyday refresh rate.
- Source: https://bicsim.com/column/service/261210100500.html (2026-12-22).

### App retention evidence remains qualitative
- The existing Smartprix Find X10 review's approximately 7–8 retained apps observation is not tied to an explicitly identified storage variant. It must not become a variant-specific numeric performance row.
- None of the additional Japanese reviews above provides a controlled app-retention test with a fixed app set, wait duration, memory pressure, relaunch rate and state-restoration checks. This remains a measurement gap; do not infer background app retention from AnTuTu or RAM size.

### OPPO Find X10 Pro Max — Japan FeliCa status and additional multitasking reviews
- K-tai Watch's Japan review explicitly states that Find X10 Pro Max does not support Osaifu-Keitai/FeliCa. This supersedes the earlier conservative UNKNOWN state in the 0.05.60 seed plan; the 0.05.60 generator and Room test were corrected to `NOT_SUPPORTED` in commit `5e280d5a91e34dca900d73e20e37e226549b5442`.
- K-tai Watch identifies the Japan review unit as 12GB RAM / 512GB storage and says demanding games were generally comfortable, with occasional heavy-scene sluggishness and moderate heat. No controlled background app count is given.
- ChinaMobileMag explicitly tested a China-import 16GB+512GB unit for about one week. It reports many open apps and simultaneous app use without slowdown, but notes power-management settings may need adjustment to keep apps running in the background. This is not the Japan 12GB SKU and must not be transferred as a direct numeric score.
- Beebom's India review reports apps remained in memory longer and multitasking was smooth, but does not publish a fixed app list, retained-app count, wait time or reload rate. Treat as qualitative only.
- Sources: https://k-tai.watch.impress.co.jp/docs/review/2165313.html (2026-12-17); https://www.chinamobilemag.de/test/oppo-find-x10-pro-max.html (2026-10-16; China 16GB+512GB); https://gadgets.beebom.com/reviews/oppo-find-x10-pro-max-review (2026-10-30; India review).
