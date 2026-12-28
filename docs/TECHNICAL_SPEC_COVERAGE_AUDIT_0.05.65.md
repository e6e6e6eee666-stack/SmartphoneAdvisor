# SmartphoneAdvisor 0.05.65 — catalog data coverage audit

Audit date: 2026-12-28 (JST)  
Source: validated 0.05.65 source archive produced by GitHub Actions run 52174307145, head commit `216d6b2e885bafa55bc3c59542f91049062553e1`. The selected-source artifact in the same run is the 0.05.64 input archive; the validated 0.05.65 archive was separately present in the test-reports artifact. This audit was calculated from that generated 0.05.65 archive, not inferred from the input ZIP.

## 1. Verified catalog size

| Item | 0.05.65 actual count |
|---|---:|
| Phone models | 210 |
| Storage/RAM variants | 341 |
| Sales listings | 648 |
| Price options | 335 |
| Variants with at least one price option | 160 |
| Variants with RAM not registered | 50 |
| Variants with no sales listing | 27 |

Release-year distribution in the catalog: 2026: 67 models; 2025: 68; 2024: 64; 2023: 7; 2022: 3; 2021: 1. The 11 models from 2021–2023 are outside the stated latest-three-year primary scope and need a separate current-sale/legacy eligibility review rather than silent retention or deletion.

The counts above are catalog totals, not a claim that all rows are currently sold or that every price is current. Price-option count is not equivalent to sales-listing count; 335 price options cover only 160 variants.

## 2. Technical-spec template coverage

Static count of non-null templates in the 201 `CatalogExpansion.Record` entries in the generated 0.05.65 source:

| Detail category | Records with populated template | CatalogExpansion records |
|---|---:|---:|
| Physical dimensions / weight | 21 | 201 |
| Display | 18 | 201 |
| Camera | 11 | 201 |
| Battery / charging | 59 | 201 |
| Connectivity | 14 | 201 |
| OS / software support | 13 | 201 |

These are source-template counts, not measured runtime database counts. A template may populate several variants of the same model, and some individual fields inside a populated template may still be null. Do not interpret the counts as field-level completeness or exact-variant coverage.

## 3. Compute and measured-performance data

- Compute specifications (SoC, CPU/GPU, memory type, storage type and cooling) are populated for six exact variants across three models: REDMAGIC 12 Pro (12/256, 16/512, 16/1TB), OPPO Find X10 (12/256, 12/512), and OPPO Find X10 Pro Max (12/512). One older generic MediaTek Dimensity 7050 seed also exists. The other catalog models do not gain compute coverage merely because the Room table exists.
- The generated source contains 38 explicit performance-measurement rows: 16 for REDMAGIC 12 Pro 16GB+512GB and 22 for OPPO Find X10 12GB+512GB. No other model/variant has these populated review measurements in the seed code.
- The measurements are tied to the named review unit and test conditions. They must not be copied to other storage/RAM variants. The OPPO values include separate AnTuTu versions/modes, game routes and battery drain observations; these are not interchangeable measurements.
- Performance measurements are already connected to the comparison UI: `MainActivity` loads `getPerformanceMeasurementsForDevices(comparisonIds)` when the comparison screen is active, and the comparison composable builds rows aligned by test type/name/version/score type/unit/normalized conditions. This was verified in `MainActivity.kt` around the comparison `LaunchedEffect` and performance-row builder. The limitation is coverage: only two exact variants have measurements, so other devices show `未測定` for those rows. Do not describe the measurement UI integration as missing.
- Battery runtime evidence researched in 0.05.65 is documented in `BATTERY_RUNTIME_RESEARCH_AND_SCHEMA_PLAN_0.05.65.md`, but it is not imported as a dedicated, protocol-aware runtime dataset or shown as measured gaming/video hours. Do not claim that battery-runtime comparison is implemented.


- Compute specifications remain a separate gap: `getComputeSpecs` is declared in `PhoneDao`, but no application-layer caller was found. `getComparisonItems` and `getDeviceDetail` do not join `compute_specs`; SoC/CPU/GPU/RAM-type/storage-type facts stored there are not yet exposed in the detail/comparison UI.

## 4. Current confirmed build/test state

GitHub Actions run 52174307145, commit `216d6b2e885bafa55bc3c59542f91049062553e1`:
- Python regression: 79/79 passed.
- JVM unit tests: 75/75 passed.
- Android instrumented tests: 17/17 passed, 0 failures, 0 skipped.
- Debug APK artifact uploaded successfully.
- Validated 0.05.65 source archive generated and committed successfully.
- Version metadata: versionName 0.05.65, versionCode 207. Main and debug launcher labels are both `【スマ選】スマホ選び診断`.

These checks validate the tested build and regression suite. They do not establish that all technical facts are complete, that all catalog sources remain current, or that the app has been manually exercised on the user's phone.

## 5. Source-backed facts confirmed during this audit

### REDMAGIC 12 Pro — Japan
Official Japan announcement dated 2026-12-11 confirms the Japan model and its sales schedule. The official product page lists 12GB+256GB, 16GB+512GB and 16GB+1TB variants, 8,400mAh, 80W wired/wireless charging, a 6.85-inch 2688×1216 panel with 185Hz peak refresh, Wi-Fi 7 and IP68/IP69. Source pages:
- https://jp.redmagic.gg/blogs/product-information/redmagic-12-pro
- https://jp.redmagic.gg/products/redmagic-12-pro

The current catalog's 185Hz value must be understood as the advertised peak panel refresh; game-specific rendering FPS and frame interpolation are separate evidence types.

### OPPO Find X10 — Japan
OPPO Japan's release and product pages confirm Dimensity 9600M, 12GB RAM, 256GB/512GB storage, 8,000mAh typical battery, 80W wired and 50W wireless charging, FeliCa and the camera/display specifications. The official display specification distinguishes 1–120Hz adaptive refresh from up to 144Hz in some game scenes. Store ordinary refresh ceiling and game-only peak separately in future schema work; do not present 144Hz as the normal system refresh rate.
- https://www.oppo.com/jp/newsroom/press/findx10-release/
- https://www.oppo.com/jp/smartphones/series-find-x/find-x10/specs/
- https://shop.oppojapan.com/products/find-x10

## 6. Prioritized work, not yet completed

1. **Exact-variant completeness audit:** generate a row per model/variant and field (SoC, physical RAM, virtual RAM, storage, display, dimensions, battery typical/rated capacity, charging, cameras, FeliCa, microSD, SIM/eSIM, OS/security support, official normal price, sales status). Every value must include source URL, checked date, region and variant identity.
2. **Current-sale price coverage:** reconcile every AVAILABLE sales listing with an exact manufacturer/model/capacity/channel normal-price option. Keep discounts, coupons, trade-in and return plans out of NORMAL prices. Do not guess prices.
3. **Official technical-spec backfill:** fill missing facts from Japanese manufacturer pages first; where a fact is not published, keep it explicitly unconfirmed rather than borrowing from a global or differently configured SKU.
4. **Measured evidence expansion:** collect versioned benchmark, game FPS/frame-time, thermal, touch, storage and battery tests. Preserve device variant, region, firmware, app/game version, test mode, brightness, network, ambient temperature, duration and source.
5. **Comparison UI integration:** connect measured rows to the comparison view and expose test/version/conditions/source. Compare only matching methods and versions. Add runtime tests proving that the correct rows appear for the selected variants.
6. **Background-app retention study:** define a repeatable app-set, memory-pressure sequence, dwell times, app return state and relaunch criteria. Qualitative review statements must remain qualitative.
7. **Catalog scope cleanup:** review the 11 models from 2021–2023 against current Japan availability and the agreed three-year catalog scope.

## 7. Evidence limitations

- Template counts are static source counts, not a full runtime per-field completeness report.
- Some templates are model-level and repeated across variants; exact SKU-specific distinctions may still be missing.
- Review results from India, China, North America and Japan must retain region/firmware context and must not be pooled without a justified common protocol.
- Build and automated tests passed; physical-device retest is not included in this audit.


## 8. Variant-row coverage and current-sale price gaps

A second static join was performed between all 341 `phones.json` variants and the model-level `CatalogExpansion` templates / exact `PhoneSeed` entries. A row is counted when a populated template or explicit seed exists for its model or exact variant; this does **not** guarantee every field inside that template is populated, nor that the value differs correctly by RAM/storage SKU.

| Data category | Variant rows with a template/seed | Total variants |
|---|---:|---:|
| Physical dimensions / weight | 49 | 341 |
| Display | 44 | 341 |
| Camera | 30 | 341 |
| Battery / charging | 88 | 341 |
| Connectivity | 29 | 341 |
| OS / software | 29 | 341 |
| Compute specifications | 7 | 341 |
| Source-backed measured performance | 2 | 341 |

The two measured-performance variants are REDMAGIC 12 Pro 16GB+512GB and OPPO Find X10 12GB+512GB. The seven compute rows comprise six variants across REDMAGIC 12 Pro / OPPO Find X10 / OPPO Find X10 Pro Max plus one legacy Dimensity 7050 variant. These figures expose why the app can show many unknown values even though the catalog contains 341 variants.

### Current-sale price gaps

The generated catalog has 648 sales listings, of which 551 are marked AVAILABLE. Of those AVAILABLE listings, 268 have no price option. Across all statuses, 318 listings have no price option.

AVAILABLE listings without a price option by brand:
- Apple 61
- Samsung 46
- Google 37
- SHARP 26
- Xiaomi 26
- OPPO 15
- FCNT 15
- Sony 12
- nubia 8
- Nothing 8
- KYOCERA 4
- ZTE 4
- DOOGEE 2
- Brain AI Japan 1
- 京セラ 1
- P-UP World 1
- Motorola 1

AVAILABLE listings without a price option by channel:
- SoftBank 95
- DOCOMO 41
- Rakuten Mobile 29
- au 26
- SIM-free 21
- mineo 20
- UQ mobile 15
- Y!mobile 14
- IIJmio 6
- Other 1

These are exact missing-price registrations in the current source, not proof that the seller has no public price. The next pass must verify each exact model, storage, channel and normal full-device price. Keep any unavailable or ambiguous listing unresolved rather than importing a different capacity or discounted price.
