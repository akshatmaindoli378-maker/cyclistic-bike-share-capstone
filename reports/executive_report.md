# Case Study 1: How Does a Bike-Share Navigate Speedy Success?

**Cyclistic 12-Month Ridership Analysis (August 2025 – July 2026)**  
*By **Akshat Maindoli**  |  Google Data Analytics Professional Certificate Capstone  |  Prepared for Lily Moreno (Director of Marketing) & the Cyclistic Executive Team*

---

## Portfolio Introduction Paragraph (Ready to Copy)

> In this capstone case study for **Cyclistic** (modeled on Chicago's Divvy bike-share network), I analyzed **6,037,978 unique bike trips** across 12 complete months (**August 1, 2025 – July 31, 2026**) following the six-step data analysis process (**Ask, Prepare, Process, Analyze, Share, Act**) to answer how annual members and casual riders use Cyclistic bikes differently. Using **Python (Pandas, PyArrow Parquet, Matplotlib)** to clean and audit a dataset 5.8× larger than Excel's row limit—and **Tableau Public** plus a standalone interactive HTML dashboard to share visual insights—I verified that **5,871,711 retained rides (97.25%)** cleanly separate two customer profiles: **annual members (64.8%)** are consistent weekday commuters (8 AM & 5 PM peaks, 8.75-min median), whereas **casual riders (35.2%)** surge **+52.2% on weekends** (11 AM–5 PM), ride **31% longer at median (11.48 min)**, expand **14.5× from winter to summer**, and choose **electric bikes on 70.6% of trips**. Based on these findings, I developed three targeted digital marketing recommendations—a **Pre-Summer Conversion Push (Apr–Jul)**, a **Weekend 2nd-Ride Upgrade Funnel**, and **Personalized In-App E-Bike Savings Receipts**—alongside an operational playbook for Divvy's planned **Classic Bike Fleet Expansion**.

---

## Executive Summary

Across 12 complete months (**August 1, 2025 – July 31, 2026**), Cyclistic recorded **6,037,978 unique rides** spanning all 365 days. Following Divvy's system-data cleaning standards, **5,871,711 rides (97.25%)** with valid durations above 60 seconds and up to 24 hours form the primary behavioral dataset, while all **166,267 excluded records (2.75%)** — short false starts (`≤60 sec`), unreturned timeouts (`>24 hrs`), and Daylight Saving Time (DST) clock artifacts — are audited transparently and preserved for interactive dashboard inspection.

The analysis reveals two starkly distinct customer segments plus a high-value operational finding:

1. **Annual Members (64.77% of retained rides | 3,802,825 trips)** behave as **consistent, year-round urban commuters**:
   - Demand peaks sharply on **weekdays** (11,164 rides/day vs. 8,549/day on weekends), with **Wednesday** as the mode day of week (610,050 rides) and pronounced **8:00 AM and 5:00 PM rush-hour spikes**.
   - Trips are short and predictable: **median 8.75 minutes** (mean 12.27 min, IQR 5.22–14.76 min; 56.9% finish under 10 minutes), shifting by less than 1 minute between weekdays (8.56 min) and weekends (9.49 min).
   - Members sustain winter ridership far better, expanding from **57.8% share in August** to **82.2% share in January**.

2. **Casual Riders (35.23% of retained rides | 2,068,886 trips)** behave as **warm-weather, weekend leisure riders with high electric-bike adoption**:
   - Daily riding pace surges **+52.2% on weekends** (7,511 rides/day vs. 4,934/day on weekdays), with **Saturday** as the mode day of week (438,666 rides; 47.6% of all Saturday trips) peaking between **11:00 AM and 5:00 PM**.
   - Trips last **31% longer at median** (**11.48 min** vs. 8.75 min) and **54% longer at mean** (**18.94 min** vs. 12.27 min), with **14.3% exceeding 30 minutes** (2.6× the member rate).
   - Casual volume exhibits a **14.5× seasonal swing** from January (23,878 rides) to July (345,551 rides). Notably, casuals choose **electric bikes at a higher rate than members (70.6% vs. 66.4%)** despite facing higher per-minute e-bike fees and unlock charges — creating a high-leverage financial conversion hook.

3. **Bonus Operational Lens — Classic Bike Fleet Expansion (1,885,891 retained rides | 32.12% of fleet)**:
   - Nearly three-quarters (**73.5%**) of annual classic bike rides occur during the 6 warm months (**May–October**), with a **6.4×** winter-to-summer volume swing.
   - Casual riders hold classic bikes for a **15.98-minute median** and **58.05-minute 90th percentile** (vs. 10.18 min median / 29.63 min p90 on electric bikes), reducing per-bike hourly turnover on weekends.
   - **100% of all 5,335 over-24-hour timeout trips** occurred on classic bikes (81.2% casual riders), underscoring the need to pair classic fleet expansion with dock-latch confirmation alerts.

---

## 1. Ask — Business Task & Key Stakeholders

### Business Task Statement
> Analyze 12 months of historical Cyclistic trip data (**August 2025 – July 2026**) to determine **how annual members and casual riders use Cyclistic bikes differently**, delivering clear, visual evidence and **top three data-backed recommendations** to support a digital marketing strategy that converts casual riders into more profitable annual members (while secondarily informing Divvy's planned classic-bike fleet expansion).

### Key Stakeholders & Business Context
| Stakeholder | Role & Decision Focus |
|---|---|
| **Lily Moreno (Director of Marketing)** | Project sponsor responsible for developing email, social media, and digital conversion campaigns; assigned core question #1 (*"How do annual members and casual riders use Cyclistic bikes differently?"*). |
| **Cyclistic Executive Team** | Detail-oriented leadership responsible for reviewing the visual evidence and approving the recommended marketing program. |
| **Cyclistic Marketing Analytics Team** | Data analytics team evaluating behavioral differences, membership value drivers, and digital channel tactics. |

- **Company Context**: Launched in 2016, Cyclistic operates 5,824+ geotracked bicycles across 692+ Chicago docking stations (including reclining bikes, hand tricycles, and cargo bikes used by ~8% of riders; ~30% of users commute daily). Finance analysts confirmed that **annual members are significantly more profitable** than single-ride or full-day pass casual riders.

---

## 2. Prepare — Data Sources, Licensing, Privacy & ROCCC Audit

### Data Provenance & Organization
- **Source**: Public Chicago & Evanston Divvy historical trip data made available by **Motivate International Inc.** under the [Divvy Data License Agreement](https://divvybikes.com/data-license-agreement) (used as the official dataset for the fictional company Cyclistic).
- **Files Ingested**: 14 monthly CSV files covering `2025-07` through `2026-08` (**7,676,721 raw rows**), stored read-only in the source directory, deduplicated on `ride_id`, and strictly bounded to **August 1, 2025 00:00:00 – July 31, 2026 23:59:59** (**6,037,978 unique rides**, 365/365 consecutive days, 13 original attributes + `source_file` lineage).
- **Privacy & Security**: All personally identifiable information (**PII**) is stripped prior to publication. Because no rider IDs, names, emails, or credit-card numbers exist in the public data, we **cannot** connect pass purchases to individual users, verify Chicago residency, or count how many single-ride passes a single casual rider bought.

### ROCCC Credibility Evaluation
| Criterion | Rating | Assessment |
|---|---|---|
| **Reliable** | High (with documented station caveats) | Automated bike/dock telemetry across 365 consecutive days; 100% complete `ride_id`, timestamps, `member_casual`, and `rideable_type`. Station nulls (21.1%–22.1% on dockless e-bikes) are audited and kept out of spatial scope. |
| **Original** | High | First-party operational trip logs published directly by Lyft / Motivate International Inc. for Divvy. |
| **Comprehensive** | High | Complete census of 6,037,978 unique rides across 12 full months (no sampling bias). |
| **Current** | High | Rolling 12-month cycle (`Aug 2025 – Jul 2026`) capturing modern electric-bike adoption (67.9% of retained rides). |
| **Cited** | High | Publicly hosted and governed under Motivate International Inc.'s official Divvy Data License Agreement. |

### Tool Selection Rationale (Why Python + Tableau Over Excel)
- **Scale Beyond Spreadsheets**: Microsoft Excel enforces a hard limit of **1,048,576 rows per worksheet**; our 12-month dataset (**6,037,978 unique rides**) is **5.8× larger** than a single Excel sheet can hold.
- **Reproducible Analytical Stack**: **Python (Pandas + PyArrow Parquet)** ingests, validates, deduplicates, and caches all 6.04M rows in under 2 seconds (`data/cyclistic_12m_classified.parquet`), exporting exact summary cubes (`outputs/tableau_data/Cyclistic_Tableau_Data.xlsx`) that power both a **3-tab Tableau Public workbook** and a zero-dependency **interactive HTML dashboard** (`dashboard/index.html`).

---

## 3. Process — Data Cleaning, Transformation & Excluded-Data Audit

### Cleaning & Feature Engineering Log
1. **Deduplication & Exact Windowing**: Removed **35 cross-month boundary `ride_id` duplicates** and verified **0 missing timestamps** and **0 zero-second durations** across all 365 days (`2025-08-01 00:00:32` to `2026-07-31 23:59:49`).
2. **Derived Attributes**: Created `ride_duration` (exact minutes, equivalent to `ride_length`), `day_of_week`, `day_type` (Weekday/Weekend), `hour_of_day`, `year_month`, `season`, `duration_status`, `duration_band`, and `is_dst_window`.
3. **Methodology Bug Fix**: Corrected an earlier draft denominator bug where `monthly_duration_status.sum(axis=1)` summed summary columns alongside status counts (halving anomaly rates). Monthly short-ride rates now reflect true values: **2.00% (Feb '26) – 2.90% (Aug '25)**; over-24h timeouts remain **0.06% – 0.14%**.

### Four-Category Duration Classification
| Duration Status | Rides | % of Raw | Electric Bike | Classic Bike | Annual Member | Casual Rider | Analytical Role |
|---|---:|---:|---:|---:|---:|---:|---|
| **Retained (`>1 min` to `≤24 hrs`)** | **5,871,711** | **97.25%** | 3,985,820 | 1,885,891 | 3,802,825 | 2,068,886 | **Primary analysis dataset** |
| Short ride (`≤60 sec`) | 160,903 | 2.67% | **160,903 (100%)** | 0 (0%) | 83,080 | 77,823 | Excluded (false starts / re-locks) |
| Over 24 hours (`>1,440 min`) | 5,335 | 0.09% | 0 (0%) | **5,335 (100%)** | 1,002 | 4,333 | Excluded from primary; audited |
| Negative duration (`<0 min`) | 29 | <0.01% | 17 | 12 | 20 | 9 | Excluded (Nov 2 DST Fall Back) |
| **Total Unique 12M Rides** | **6,037,978** | **100.00%** | **4,146,740** | **1,891,238** | **3,886,927** | **2,151,051** | Complete 365-day record |

**Key Structural Discovery — 100% Hardware Partition of Anomalies**:
- **100% of short rides (`≤60 sec`)** occur on `electric_bike` (Divvy's pipeline already suppresses `<60 sec` classic-bike dock checks, whereas onboard e-bike telemetry logs brief unlock/relock false starts).
- **100% of over-24-hour rides** occur on `classic_bike` (**81.2% casual**), reflecting improper physical docking that runs until Divvy's ~25–26h timeout (max raw ride = **1,559.95 min / 26.0 hrs**).
- **Daylight Saving Time (DST) Audit**: All 29 negative-duration rides occurred on **Sunday, November 2, 2025 (1:00–2:00 AM)** during Chicago's Fall Back shift (out of 417 hour-1 rides). Another 28 rides crossed the skipped 2:00 AM hour on **Sunday, March 8, 2026 (Spring Forward)**.

![Monthly Ride Composition](../outputs/charts/01_data_cleaning_composition.png)
![Corrected Excluded Rides Audit](../outputs/charts/02_excluded_rides_audit_fixed.png)
![November DST Cleaning Audit](../outputs/charts/03_nov_dst_audit.png)

---

## 4. Analyze — Behavioral Findings & Descriptive Statistics

### 4.1 Descriptive Benchmarks & Bike-Type Split (Retained Dataset: 5,871,711 Rides)
- **Mode Day of Week**: **Wednesday** for Annual Members (**610,050** rides); **Saturday** for Casual Riders (**438,666** rides; **47.6%** casual share).
- **Maximum Duration**: **1,440.0 min (24.0 hrs)** in the primary retained dataset; **1,559.95 min (26.0 hrs)** across raw unique records.

| Rider Category | Bike Type | Retained Rides | Share Within Rider | Median (min) | Mean (min) | p75 (min) | p90 (min) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Annual Member** | Electric Bike | 2,524,907 | 66.40% | 8.55 | 11.43 | 14.05 | 21.76 |
| **Annual Member** | Classic Bike | 1,277,918 | 33.60% | 9.23 | 13.91 | 16.48 | 27.47 |
| **Member Subtotal** | **All Bikes** | **3,802,825** | **64.77% of total** | **8.75** | **12.27** | **14.76** | **23.62** |
| **Casual Rider** | Electric Bike | 1,460,913 | **70.61%** | 10.18 | 14.74 | 17.59 | 29.63 |
| **Casual Rider** | Classic Bike | 607,973 | 29.39% | 15.98 | 29.02 | 30.32 | 58.05 |
| **Casual Subtotal** | **All Bikes** | **2,068,886** | **35.23% of total** | **11.48** | **18.94** | **20.73** | **37.44** |

- **Counterintuitive E-Bike Leverage**: Electric bikes account for **67.88%** of all retained rides (growing from **63.4% in Aug '25 to 72.1% in Jul '26**). Casual riders choose electric bikes **even more frequently than members (70.6% vs. 66.4%)** despite paying higher non-member unlock fees and per-minute e-bike rates.

![Overall Rider and Bike Split](../outputs/charts/04_overall_rider_and_bike_split.png)

### 4.2 Hourly & Weekly Usage Patterns (261 Weekdays, 104 Weekend Days)

| Day Type | Rider Category | Total Retained Rides | Avg Rides / Day | Median (min) | Mean (min) | p90 (min) |
|---|---|---:|---:|---:|---:|---:|
| **Weekday** | Annual Member | 2,913,694 | **11,164** | 8.56 | 11.89 | 22.75 |
| **Weekday** | Casual Rider | 1,287,771 | **4,934** | 10.50 | 17.22 | 33.44 |
| **Weekend** | Annual Member | 889,131 | **8,549 (−23.4%)** | 9.49 | 13.49 | 26.47 |
| **Weekend** | Casual Rider | 781,115 | **7,511 (+52.2%)** | 13.42 | 21.77 | 43.51 |

- **Bimodal Commute vs. Unimodal Leisure**: On weekdays, annual members surge at **8:00 AM and 5:00 PM** (2.26× daily casual pace), while on weekends casual daily pace jumps **+52.2%**, nearly matching member volume hour-for-hour between **11:00 AM and 5:00 PM** (**Saturday: 47.6% casual share; Sunday: 45.7%**).

![Hourly Patterns by Day Type](../outputs/charts/05_hourly_patterns_by_daytype.png)
![Weekly Day of Week Patterns](../outputs/charts/06_weekly_day_of_week_patterns.png)

### 4.3 Monthly Seasonality & Winter Behavioral Convergence
- **Extreme Casual Seasonality**: Retained casual rides fall **−92.6%** from **Aug '25 (323,533)** to **Jan '26 (23,878)** before surging **14.5×** to **Jul '26 (345,551)**, pushing casual share from **17.85% (Jan)** to **42.20% (Aug)** and **40.84% (Jul)**.
- **Resilient Member Baseline**: Annual member volume drops **−75.2%** (443,130 → 109,865), lifting member share to **82.15% in January**.
- **Winter Convergence Discovery**: In **January 2026**, casual median ride duration drops to **7.11 minutes** — virtually identical to members (**7.17 minutes**) — proving winter casuals ride for point-to-point utility rather than extended leisure (Aug '25 casual median: **13.45 min**).

![Monthly Seasonality and Rider Share](../outputs/charts/07_monthly_seasonality_rider_share.png)
![Bike Type Seasonality](../outputs/charts/08_bike_type_seasonality.png)

### 4.4 Ride Duration Comparisons & Hourly Weekend Lift
- **Duration Band Separation**: **56.9%** of member trips finish in **1–10 minutes** (only **5.5%** exceed 30 minutes), whereas **14.3%** of casual trips exceed **30 minutes** (**2.6×** the member rate), including **4.3%** lasting over 1 hour.
- **Hourly Weekend Lift**: Across all 12 months, weekend casual medians stretch **+2.5 to +4.0 minutes longer** across morning and afternoon hours compared to weekdays, whereas member medians remain tightly anchored around 8–10 minutes every hour.

![Duration Distribution and Bands](../outputs/charts/09_duration_distribution_and_bands.png)
![Hourly Duration Delta](../outputs/charts/10_hourly_duration_delta.png)

---

## 5. Share — Sensitivity Verification, Accessibility & Limitations

### 5.1 Four-Cohort Sensitivity Matrix

| Dataset Cohort | Rides | % of Raw | Member % | Member Med | Member Mean | Casual % | Casual Med | Casual Mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw (All 12M Unique) | 6,037,978 | 100.00% | 64.37% | 8.58m | 12.39m | 35.63% | 11.06m | **21.25m** |
| **Primary Retained (`>1m–24h`)** | **5,871,711** | **97.25%** | **64.77%** | **8.75m** | **12.27m** | **35.23%** | **11.48m** | **18.94m** |
| Core Valid (`>1m–3h`) | 5,861,144 | 97.07% | 64.81% | 8.74m | 11.78m | 35.19% | 11.44m | **17.57m** |
| Primary Excl. DST Hours | 5,871,312 | 97.24% | 64.77% | 8.75m | 12.27m | 35.23% | 11.48m | 18.94m |

**Sensitivity Verdict**: Rider shares shift by `<0.45 percentage points` and medians by `<0.42 minutes` across all four definitions — proving our executive conclusions are invariant to outlier cutoffs. By contrast, **Casual Mean drops −17.3%** (`21.25m → 17.57m`), validating our emphasis on **medians, IQRs, and p90**.

### 5.2 Presentation Accessibility & Design Standards
- **Colorblind-Safe Contrast**: Every chart, slide, and dashboard uses a high-contrast Okabe-Ito-inspired palette (**Deep Navy `#174578`** for Annual Members, **Warm Amber `#DD6B20`** for Casual Riders, **Teal `#2C7A7B`** for Classic Bikes, **Coral `#C53030`** for Alerts/Share overlays) paired with direct data labels, clear headlines, subtitles, and non-color visual cues.
- **Multi-Format Sharing**: Findings are delivered across a **12-slide Executive PowerPoint Deck**, a [**3-tab Tableau Public Interactive Workbook**](https://public.tableau.com/app/profile/akshat.maindoli/viz/GoogleCapstoneProjectAnalysingCyclisticData/ExecutiveDashboard) (Executive Dashboard `1400 × 900`, Classic Bike Fleet `1400 × 900`, Data Audit & Sensitivity `1300 × 800`), a [**Live Interactive HTML Dashboard**](https://akshatmaindoli378-maker.github.io/cyclistic-bike-share-capstone/dashboard/) (with live duration sliders and Excluded Data toggles), and a fully reproducible [**Kaggle Notebook**](https://www.kaggle.com/code/akshatmaindoli/cyclistic-12-month-bike-share-capstone-6-04m-ride).

### 5.3 Documented Data Limitations
1. **Station & GPS Unreliability (from prior `Carpet_Cyclistic_2025_test.ipynb` audit)**: **21.09%** of start stations and **22.14%** of end stations are missing across 12 months — driven **100% by dockless `electric_bike` trips** (`30.70%` missing start / `32.10%` missing end with ~1 km rounded 2-decimal GPS vs. `0.00%` / `0.29%` on classic bikes), alongside `Public Rack -` prefixes, `(ARCHIVE)` IDs, spelling aliases (`Jeffery` vs. `Jeffrey`), and multi-km coordinate drift (`CHI00345`). Station routing is intentionally excluded.
2. **No PII / Anonymous Records**: Public data omits user IDs, billing ZIPs, and pass receipts, preventing repeat-rider frequency counts or Chicago resident vs. tourist segmentation.
3. **No Assistive-Bike or Weather Flags**: Public CSVs classify bikes only as `electric_bike` or `classic_bike` (omitting Cyclistic's ~8% reclining/hand-tricycle/cargo assistive fleet options) and lack trip-level weather/pricing columns.

![Sensitivity and Limitations](../outputs/charts/11_sensitivity_and_limitations.png)

---

## 6. Act — Top 3 Recommendations, Next Steps & Additional Data

### Top 3 Marketing Recommendations (Converting Casual Riders → Annual Members)

1. **Launch a Pre-Summer Membership Conversion Push (April – July)**
   - **Action**: Deploy a **"Summer Starter Annual Plan"** (e.g., discounted first 2 months or 3 free e-bike unlocks upon upgrading) via geo-targeted Chicago social media, email, and lakeside digital ads starting in **April–May**.
   - **Evidence**: Casual volume expands **14.5×** from January (23,878) to July (345,551) and exceeds **40% of total trips across June–August**, making late spring the exact inflection window before riding habits peak.

2. **Deploy a Weekend Leisure-to-Annual Upgrade Funnel (Sat–Sun, 11 AM – 5 PM)**
   - **Action**: Trigger an automated in-app and email upgrade offer immediately after a casual user completes their **2nd weekend ride within 30 days**, emphasizing unlimited 45-minute classic rides and lower e-bike per-minute pricing.
   - **Evidence**: Casual daily pace surges **+52.2% on weekends** (**781,115 weekend trips**; **47.6% Saturday share**) with significantly longer ride durations (**13.42 min median**, **43.51 min p90**), where single-ride and day-pass fees stack rapidly.

3. **Roll Out Personalized In-App E-Bike Savings Receipts**
   - **Action**: Add a live savings calculator banner to post-ride digital receipts and monthly emails: *"As an Annual Member, your e-bike rides this month would have cost \$X less (zero unlock fees + reduced per-minute rate)."*
   - **Evidence**: **70.6% of all casual rides (1,460,913 trips)** are already taken on electric bikes — higher than members (**66.4%**) — demonstrating strong willingness to pay that transparent cost-savings math converts directly.

### Immediate Stakeholder Next Steps (90-Day Pilot)
- **Month 1 (Executive Approval & Instrumentation)**: Present the 12-slide deck and interactive dashboards to **Lily Moreno** and the **Cyclistic Executive Team** to approve A/B testing of the e-bike savings receipt and Summer Starter offer.
- **Month 1–2 (High-Propensity CRM Micro-Segment)**: Partner with Product/Engineering to run a parallel CRM retargeting test for **"commuter-like" casual riders** active during weekday rush hours (`7–9 AM`, `4–6 PM`) or winter months (`Nov–Feb`, where casual median duration matches members at `7.11 min`).
- **Month 2–3 (Channel Launch & KPI Tracking)**: Launch pre-May 1 digital campaigns and track **2nd-weekend-ride upgrade rate**, **in-app savings receipt CTR**, **cost per converted annual member**, and **90-day retention**, monitoring monthly casual share via Tableau Public.

### Additional Internal Data Needed to Expand Findings
1. **Anonymized / Hashed Rider IDs (CRM Join)**: Quantify repeat trip frequency per casual account to isolate riders taking **3+ trips/month** (highest conversion ROI).
2. **Pass Type & Revenue Logs**: Separate single-ride vs. full-day pass buyers and actual per-minute e-bike spend to compute exact membership break-even thresholds.
3. **Aggregated Billing ZIP Codes**: Distinguish local Chicago/Evanston residents (convertible into annual members) from out-of-town tourists.
4. **Assistive Bike & Daily Weather Telemetry**: Track demand for Cyclistic's reclining/hand-tricycle/cargo options (~8% fleet context) and join NOAA Chicago weather logs to refine seasonal forecasting.

---

## 7. Bonus Strategic Lens — Classic Bike Fleet Expansion

With Divvy planning to expand its **classic bike (`classic_bike`)** fleet, isolating the **1,885,891 retained classic rides (32.12% of total rides)** yields three operational priorities:

1. **Stage Fleet Rollouts in March – April**: **73.53%** of classic bike volume occurs in **May–October** (**6.4×** ratio: 280,334 rides in Aug '25 vs. 43,776 in Jan '26). Complete bike assembly, dock installation, and preventive maintenance before **May 1**.
2. **Schedule Dual Rebalancing Waves Around Hold-Time Peaks**: Casual classic rides tie up inventory **73% longer at median** (**15.98m** vs. 9.23m member) and **2.1× longer at p90** (**58.05m** vs. 27.47m member). Pre-stock docks before **weekday 4–6 PM commuter surges** and **Sat–Sun 11 AM–5 PM casual leisure waves**.
3. **Pair Expansion with Dock-Latch Confirmation UX**: **100% of all 5,335 over-24-hour timeout rides** occurred on classic bikes (**81.2% casual**). Adding instant push alerts / dock chimes confirming successful latching (plus a 60-minute idle nudge) will protect newly added fleet inventory from locked-out downtime and billing disputes.

![Classic Bike Fleet Expansion](../outputs/charts/12_classic_bike_fleet_expansion.png)
