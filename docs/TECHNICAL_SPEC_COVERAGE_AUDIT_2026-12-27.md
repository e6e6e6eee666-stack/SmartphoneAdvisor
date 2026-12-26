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
