# Cyclistic Case Study 1 — 12-Slide Presentation Script & Outline

**Deck Title**: *How Does a Bike-Share Navigate Speedy Success? (August 2025 – July 2026)*  
**Audience**: Lily Moreno (Director of Marketing) & the Cyclistic Executive Team  
**Format**: 12-Slide 16:9 Widescreen Executive Deck (`reports/Cyclistic_12_Month_Analysis.pptx`) aligned to the official 6-step Google Data Analytics Case Study 1 rubric (`Ask`, `Prepare`, `Process`, `Analyze`, `Share`, `Act`) + Bonus Classic Bike Fleet Expansion Lens.  
**Visual Theme (Colorblind-Safe)**: Deep Navy (`#174578`) for Annual Members, Warm Amber (`#DD6B20`) for Casual Riders, Teal (`#2C7A7B`) for Classic Bikes, Coral (`#C53030`) for Alerts/Anomalies.

---

### Slide 1 (TITLE) — How Does a Bike-Share Navigate Speedy Success?
- **Subtitle**: 12-Month Behavioral Analysis of Annual Members vs. Casual Riders | August 2025 – July 2026
- **Visual**: Dark-navy hero slide with 6-step roadmap pill (`ASK | PREPARE | PROCESS | ANALYZE | SHARE | ACT`) and 3 KPI chips (`6,037,978 Unique Rides`, `5,871,711 Primary Retained (97.25%)`, `64.8% vs. 35.2% Member vs. Casual Split`).
- **Speaker Notes**: Introduce Case Study 1 prepared for Lily Moreno and the Cyclistic Executive Team using 12 complete months of Chicago & Evanston Divvy public trip data, covering both the primary membership conversion goal and the secondary Classic Bike Fleet Expansion lens.

---

### Slide 2 (`1. ASK`) — Business Task, Key Stakeholders & Project Scope
- **Core Message**: Clear alignment on Lily Moreno's assigned question #1 (*How do annual members and casual riders use Cyclistic bikes differently?*) to inform a profitable membership conversion strategy.
- **Key Points**:
  - **Business Task Banner**: Analyze 12 months of Cyclistic trip data (`Aug 2025 – Jul 2026`) to uncover behavioral differences and deliver **top three data-backed recommendations** converting casual riders into annual members.
  - **Key Stakeholders**: Lily Moreno (Director of Marketing — email, social media & digital campaigns), Cyclistic Executive Team (detail-oriented final approvers), and Marketing Analytics Team.
  - **Profitability & Secondary Lens**: Finance confirmed annual members are much more profitable than single-ride/full-day pass riders; secondary lens evaluates classic bike capacity peaks ahead of Divvy's planned fleet expansion.
  - **6-Step Deliverable Map**: Maps Slides 2–12 directly to `1. Ask`, `2. Prepare`, `3. Process`, `4. Analyze`, `5. Share`, and `6. Act`.
- **Speaker Notes**: Anchor executives immediately on the business task, stakeholders, and clear narrative structure before diving into data provenance.

---

### Slide 3 (`2. PREPARE`) — Data Sources, Licensing, Privacy & ROCCC Credibility Audit
- **Core Message**: First-party Divvy trip records from Motivate International Inc. pass all 5 ROCCC credibility checks and require Python + Tableau due to 6.04M-row scale.
- **Key Points**:
  - **4 KPI Cards**: `14 CSVs` (7,676,721 raw rows), `6,037,978` exact 12M unique rides (365/365 days), `Public / No PII` (Motivate International Inc. license), `Python + Tableau` (5.8× larger than Excel's 1.05M row limit).
  - **ROCCC Audit**: **R**eliable (100% complete core fields; station nulls audited), **O**riginal (first-party Lyft/Motivate logs), **C**omprehensive (full 12M census), **C**urrent (`Aug 2025 – Jul 2026`, 68% e-bike adoption), **C**ited (Divvy Data License Agreement).
  - **Strict PII Privacy**: No names, emails, or credit-card links — cannot verify residency or count repeat single-pass buyers per person.
  - **Data Architecture**: Read-only raw CSVs → Parquet cache (`cyclistic_12m_classified.parquet`, <2s load) → pre-aggregated Tableau Public workbook & HTML dashboard.
- **Speaker Notes**: Explicitly answer every Prepare guiding question from the Case Study Roadmap, especially Motivate International Inc. licensing, PII limits, ROCCC, and why Python + Parquet + Tableau replaced Excel.

---

### Slide 4 (`3. PROCESS`) — Data Cleaning, Transformation & Excluded-Data Audit
- **Chart**: `outputs/charts/01_data_cleaning_composition.png` (referencing `02_excluded_rides_audit_fixed.png` and `03_nov_dst_audit.png`).
- **Core Message**: 97.25% of rides (5,871,711) form our clean primary dataset (`>60 sec` to `≤24 hrs`); all 166,267 excluded records are audited and toggleable in dashboards.
- **Key Points**:
  - **Deduplication**: Removed 35 cross-month boundary `ride_id` duplicates; verified 0 null timestamps and 0 zero-second durations.
  - **Feature Engineering**: Derived `ride_duration` (min), `day_of_week`, `day_type`, `hour_of_day`, `season`, and DST flags.
  - **Retained (97.25%)**: `5,871,711` rides (`>60 sec` to `≤24 hrs`) used consistently across all primary behavioral charts.
  - **Short `≤60s` (2.67%)**: `160,903` rides excluded per Divvy guidance (true monthly rate: `2.00%–2.90%`; **100% `electric_bike`**).
  - **Over 24h (0.09%)**: `5,335` timeout rides (**100% `classic_bike`**; **81.2% casual**).
  - **Negative DST (<0.01%)**: `29` rides on **Nov 2, 2025 (1–2 AM Fall Back)**; 28 Mar 8 Spring Forward rides also audited.
- **Speaker Notes**: Walk detail-oriented executives through the cleaning log, emphasizing complete transparency (excluded data remains inspectable via dashboard toggles).

---

### Slide 5 (`4. ANALYZE`) — Overall Rider & Bike-Type Comparison (Retained Dataset)
- **Chart**: `outputs/charts/04_overall_rider_and_bike_split.png`
- **Core Message**: Members drive 64.8% of trips; casual riders choose electric bikes at a higher rate than members (70.6%).
- **Key Points**:
  - **Rider Split & Mode Day**: Annual Members logged **3,802,825 rides (64.77%, mode day = Wednesday)** vs. **2,068,886 for Casual Riders (35.23%, mode day = Saturday)**.
  - **E-Bike Adoption Leverage**: **70.6%** of casual rides use electric bikes (vs. **66.4%** of members) despite higher per-minute and unlock fees — a high-intent financial conversion lever.
- **Speaker Notes**: Highlight descriptive benchmarks (ride share, mode day of week) and the counterintuitive e-bike finding that underpins Recommendation #3.

---

### Slide 6 (`4. ANALYZE`) — Hourly & Weekly Usage Patterns
- **Charts**: `outputs/charts/05_hourly_patterns_by_daytype.png` & `outputs/charts/06_weekly_day_of_week_patterns.png`
- **Core Message**: Members commute on weekdays (8 AM / 5 PM peaks); casual daily pace jumps +52% on weekend afternoons.
- **Key Points**:
  - **Weekday Commute Core**: Members average **11,164 rides/day** (2.26× casuals' 4,934/day), peaking mid-week on **Wednesday (610k rides)** at **8 AM & 5 PM**.
  - **Weekend Leisure Flip**: Casual daily pace surges **+52.2%** on weekends (7,511/day) while member pace drops **−23.4%** (8,549/day); **Saturday reaches 47.6% casual share** (439k rides) peaking **11 AM–5 PM**.
- **Speaker Notes**: Emphasize apples-to-apples daily normalization across 261 weekdays and 104 weekend days.

---

### Slide 7 (`4. ANALYZE`) — Monthly & Seasonal Usage Patterns
- **Charts**: `outputs/charts/07_monthly_seasonality_rider_share.png` & `outputs/charts/08_bike_type_seasonality.png`
- **Core Message**: Casual ridership drops 93% below peak in winter while member share expands to 82.2%.
- **Key Points**:
  - **14.5× Casual Swing**: Retained casual rides drop from **323.5k (Aug '25)** to **23.9k (Jan '26)** before surging to **345.6k (Jul '26)**; member share peaks at **82.15% in January**.
  - **Winter Convergence & E-Bike Trend**: In January, casual median duration falls to **7.11 min** (matching members' **7.17 min**), proving winter casuals are utilitarian commuters. Electric bike share grew from **63.4% to 72.1%** over the year.
- **Speaker Notes**: Point to April–May as the exact marketing launch window before casual ridership surges into summer.

---

### Slide 8 (`4. ANALYZE`) — Ride Duration Comparisons & Hourly Weekend Lift
- **Charts**: `outputs/charts/09_duration_distribution_and_bands.png` & `outputs/charts/10_hourly_duration_delta.png`
- **Core Message**: Casual trips last 31% longer at median (11.5 vs. 8.8 min) with 2.6× more rides exceeding 30 minutes.
- **Key Points**:
  - **Consistent Member Commutes**: **56.9%** of member rides finish in **1–10 minutes** (median 8.75m, mean 12.27m, p90 23.62m) and vary `<1 min` between weekdays and weekends.
  - **Heavy Casual Leisure Tail**: **14.3%** of casual rides exceed **30 minutes** (vs. 5.5% members; mean 18.94m, p90 37.44m; max retained 24h / max raw 26.0h), and weekend midday casual rides run **+2.5 to +4.0 min longer** than weekdays.
- **Speaker Notes**: Explain right-skew clearly: the wide gap between casual mean (18.94m) and median (11.48m) proves a heavy weekend leisure tail.

---

### Slide 9 (`5. SHARE`) — Data Sensitivity, Diagnostics & Documented Limitations
- **Chart**: `outputs/charts/11_sensitivity_and_limitations.png`
- **Core Message**: Conclusions hold across 4 sensitivity cohorts; hardware, station, PII, and accessibility standards are transparently documented.
- **Key Points**:
  - **Rock-Solid Medians**: Across Raw (`6.04M`), Primary `≤24h` (`5.87M`), Core `≤3h` (`5.86M`), and DST-Excluded (`5.87M`), rider shares shift `<0.45%` and medians `<0.42m`.
  - **Tail-Sensitive Mean**: Casual mean drops **−17.3%** (`21.25m → 17.57m`) under a 3h cap, validating reliance on medians.
  - **100% Hardware Split**: All `160,903` short rides (`≤60s`) are e-bikes; all `5,335` over-24h timeouts are classic bikes.
  - **Station & PII Limits**: `21.1%` start / `22.1%` end stations missing (`30.7%–32.1%` on dockless e-bikes w/ ~1 km GPS); no PII/user IDs or assistive bike flags (`~8%` fleet note).
  - **Accessible Visual Design**: High-contrast, colorblind-safe Navy/Amber palette with direct data labels and clear titles across slides, Tableau Public, and HTML dashboard.
- **Speaker Notes**: Reassure the detail-oriented Executive Team that findings do not depend on arbitrary cleaning thresholds and that accessibility and data limitations were carefully addressed.

---

### Slide 10 (`6. ACT`) — Top 3 Marketing Recommendations (Converting Casuals → Members)
- **Visual**: 3 clean numbered strategy cards (`#1`, `#2`, `#3`) pairing concrete digital tactics (`WHAT`) with exact data proof (`WHY IT WORKS`).
- **Top 3 Recommendations**:
  1. **Pre-Summer Membership Conversion Push (April – July)**: Launch a *"Summer Starter"* Annual Plan (discounted first 2 months or 3 free e-bike unlocks) across social media, email, and lakeside digital ads in Apr–May ahead of the **14.5×** summer casual surge (>40% Jun–Aug share).
  2. **Weekend Leisure-to-Annual Upgrade Funnel (Sat–Sun, 11 AM–5 PM)**: Trigger an automated in-app & email upgrade offer after a casual rider's **2nd weekend ride in 30 days**, targeting **781,115 weekend trips** (`+52.2%` pace, `47.6%` Saturday share, `13.4m` median / `43.5m` p90).
  3. **Personalized In-App E-Bike Savings Receipts**: Show live cost comparisons on post-ride digital receipts (*"As an Annual Member, your e-bike rides would have cost \$X less"*), converting the **70.6% casual e-bike majority** (1.46M rides).
- **Speaker Notes**: Deliver the exact Top 3 data-backed recommendations requested by Lily Moreno, tied directly to digital channels (in-app, email, social media) and proven behavioral levers.

---

### Slide 11 (`6. ACT • NEXT`) — Stakeholder Next Steps & Additional Data to Expand Findings
- **Core Message**: Actionable 90-day pilot roadmap for Lily Moreno & the Executive Team plus the exact internal datasets required to close public-data gaps.
- **Key Points**:
  - **Immediate 90-Day Pilot**: (1) Executive sign-off on A/B testing e-bike savings receipts & Summer Starter offer; (2) CRM micro-segment test on weekday rush-hour & winter utilitarian casuals (`7.1m` median); (3) Pre-May 1 geo-targeted social/email rollout with clear KPIs (2nd-weekend-ride conversion rate, receipt CTR, 90-day retention); (4) Self-serve monitoring via Tableau Public & HTML dashboards.
  - **Additional Internal Data Needed**: (1) Anonymized/hashed Rider IDs (measure 3+ trips/month repeat casuals); (2) Pass type & pricing revenue logs (single-ride vs. full-day pass break-even math); (3) Aggregated billing ZIP codes (local residents vs. tourists); (4) Assistive bike (~8% fleet) & daily Chicago weather telemetry.
- **Speaker Notes**: Directly address the final Act guiding questions—showing proactive executive thinking on execution KPIs and internal data enrichment.

---

### Slide 12 (`BONUS LENS`) — Classic Bike Fleet Expansion — Operational Playbook
- **Chart**: `outputs/charts/12_classic_bike_fleet_expansion.png`
- **Core Message**: Dedicated analysis of 1,885,891 retained classic rides (32.1% of fleet) to guide Divvy's planned classic-bike expansion.
- **Key Points**:
  - **Stage Rollouts in Mar–Apr**: **73.5%** of classic rides occur May–Oct (**6.4×** summer swing: `280k` Aug vs. `44k` Jan) — deploy ahead of May 1.
  - **Plan for Longer Tie-Up**: Casual classic trips last **15.98m median** and **58.05m p90** (**2.1×** member p90), lowering hourly bike turnover on weekends.
  - **Dual Rebalancing Peaks**: Pre-stock docks ahead of **weekday 4–6 PM** commuter rush and **Sat–Sun 11 AM–5 PM** casual leisure waves.
  - **Fix `>24h` Timeout Losses**: **100% of 5,335 over-24h rides** are classic bikes (**81.2% casual**). Pair expansion with dock-latch confirmation chimes/push alerts.
- **Speaker Notes**: Close with the dedicated Classic Bike Fleet lens and point executives to the live Classic Bike Fleet tab in the Tableau Public and HTML dashboards.
