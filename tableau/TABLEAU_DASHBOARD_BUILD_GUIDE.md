# Cyclistic 12-Month Analysis — Step-by-Step Tableau Dashboard Build Guide

Build a portfolio-grade, **3-Dashboard Interactive Tableau Workbook** (compatible with both **Tableau Public** and **Tableau Desktop**) powered by your pre-aggregated 6.04M-ride CSV extracts in `outputs/tableau_data/`.

---

## Architecture Overview

| Dashboard Tab | Canvas Size | Data Source(s) | Core Purpose |
|---|---|---|---|
| **1. Executive Ridership & Conversion** | `1400 × 900` | `tableau_master_cube.csv` | Interactive Member vs. Casual exploration with live **Duration Range Sliders**, **Excluded-Data Toggle**, seasonality, hourly curves & weekly patterns |
| **2. Classic Bike Fleet Expansion** | `1400 × 900` | `tableau_master_cube.csv`, `tableau_exact_percentiles.csv`, `tableau_classic_bike_hourly.csv` | Secondary strategic lens isolating Divvy's 1.89M retained `classic_bike` rides: May–Oct surge, dock rebalancing peaks, and 58-min casual tie-up time |
| **3. Data Sensitivity & Excluded Audit** | `1300 × 800` | `tableau_master_cube.csv`, `tableau_monthly_summary.csv`, `tableau_sensitivity_audit.csv` | Full transparency on the 166,267 excluded rides (`≤60s`, `>24h`, Nov 2 DST), 100% hardware split, 4-cohort sensitivity stability, and Carpet station limitations |

---

## Phase 1 — One-Time Setup (5 Minutes)

### 1.1 Install Your Brand Color Palette
1. Copy `tableau/Preferences.tps` into your Tableau Repository folder:
   - **Windows**: `C:\Users\<YourUsername>\Documents\My Tableau Repository\Preferences.tps`
   - **macOS**: `~/Documents/My Tableau Repository/Preferences.tps`
2. Restart Tableau Public / Desktop.
3. Assign these exact colors consistently across all worksheets:
   - **Annual Member**: `#174578` (Deep Navy)
   - **Casual Rider**: `#DD6B20` (Warm Amber)
   - **Classic Bike**: `#2C7A7B` (Teal)
   - **Electric Bike**: `#2B6CB0` (Royal Blue)
   - **Alert / Negative DST / Casual Share Line**: `#C53030` (Coral Red)

### 1.2 Connect the Data Sources (Keep Separate — No Joins Needed!)
Open Tableau and connect **4 separate Text File data sources** from `outputs/tableau_data/`:
1. **`tableau_master_cube.csv`** *(Primary source for Dashboard 1 & Excluded Audit)*
2. **`tableau_exact_percentiles.csv`** *(Exact medians, IQR, p90 for Dashboard 2)*
3. **`tableau_monthly_summary.csv`** *(Corrected monthly anomaly rates for Dashboard 3)*
4. **`tableau_sensitivity_audit.csv`** *(4-cohort sensitivity comparison for Dashboard 3)*

> **Why separate sources instead of joins?** Each CSV is pre-aggregated at its exact analytical grain. Keeping them independent prevents accidental row multiplication and guarantees zero performance lag on Tableau Public!

### 1.3 Fix Default Sorts & Data Types on `tableau_master_cube.csv`
1. Verify `month_date` has a **Date** icon (calendar). If it loaded as String, click `Abc` → **Date**.
2. Right-click **`day_of_week`** → **Default Properties → Sort** → **Sort by Field** → Ascending → Field: `day_of_week_num` (Min). *(Forces Monday → Sunday instead of alphabetical!)*
3. Right-click **`fine_duration_band`** → **Default Properties → Sort** → **Sort by Field** → Ascending → Field: `duration_band_sort` (Min). *(Forces Negative → 0–1 min → ... → Over 24 hrs!)*
4. Drag `hour_of_day` from Measures up to **Dimensions** (or leave numeric and use as Continuous on Columns for smooth 0–23 curves).

---

## Phase 2 — Create Parameters & Calculated Fields (`tableau_master_cube.csv`)

### 2.1 Create 3 Interactive Parameters
Right-click in the Data Pane → **Create Parameter**:

1. **`p_Data_Scope`**
   - Data type: `String` | Allowable values: `List`
   - Values:
     - `Primary Retained (>1m–24h)` *(Default)*
     - `All Records (Incl. Excluded)`
     - `Excluded Only (<=60s, >24h, DST)`
2. **`p_Min_Duration_Band`** *(Powers Lower Slider Handle)*
   - Data type: `Integer` | Allowable values: `List`
   - Add values `1` through `15` with Display As labels matching `fine_duration_band` (`1 = Negative`, `2 = 0–1 min`, `3 = 1–5 min`, ..., `14 = 12–24 hrs`, `15 = Over 24 hrs`).
   - Current value: `3` (`1–5 min`).
3. **`p_Max_Duration_Band`** *(Powers Upper Slider Handle)*
   - Data type: `Integer` | Allowable values: `List` (same `1`–`15` list as above).
   - Current value: `14` (`12–24 hrs`).

> **Pro Tip**: Alternatively, if you prefer a **single native dual-handle slider** instead of two parameter dropdowns, simply drag `duration_band_sort` (Continuous) onto the **Filters** shelf, choose **All Values**, click **Show Filter**, and set display style to **Slider** (`3` to `14` = Primary Retained; slide to `1` or `15` to include Excluded rides!). Both work seamlessly — using the **native continuous slider on `duration_min_bound`** gives a true dual-thumb slider in one control!

### 2.2 Copy-Paste Calculated Fields
Right-click in the Data Pane → **Create Calculated Field** for each formula below:

**1. `Filter - Active Scope & Duration`** *(Boolean — place on Filters shelf = `True`, Apply to All Worksheets Using This Data Source)*
```tableau
(
  ([p_Data_Scope] = "Primary Retained (>1m–24h)" AND [is_retained] = "Retained")
  OR
  ([p_Data_Scope] = "All Records (Incl. Excluded)")
  OR
  ([p_Data_Scope] = "Excluded Only (<=60s, >24h, DST)" AND [is_retained] = "Excluded")
)
AND [duration_band_sort] >= [p_Min_Duration_Band]
AND [duration_band_sort] <= [p_Max_Duration_Band]
```

**2. `Total Rides`**
```tableau
SUM([ride_count])
```

**3. `Share of 12M Raw (%)`** *(Format as Percentage, 2 decimals)*
```tableau
SUM([ride_count]) / 6037978
```

**4. `Weighted Avg Duration (min)`** *(Format as Number, 1 decimal, suffix ` min`)*
```tableau
SUM([duration_sum_min]) / SUM([ride_count])
```

**5. `Member Rides` & `Casual Rides`**
```tableau
// Member Rides
SUM(IF [member_casual] = "member" THEN [ride_count] ELSE 0 END)

// Casual Rides
SUM(IF [member_casual] = "casual" THEN [ride_count] ELSE 0 END)
```

**6. `Member Share (%)` & `Casual Share (%)`** *(Format as Percentage, 1 decimal)*
```tableau
// Member Share (%)
[Member Rides] / [Total Rides]

// Casual Share (%)
[Casual Rides] / [Total Rides]
```

**7. `Classic Bike Share (%)` & `Electric Bike Share (%)`** *(Format as Percentage, 1 decimal)*
```tableau
// Classic Bike Share (%)
SUM(IF [rideable_type] = "classic_bike" THEN [ride_count] ELSE 0 END) / [Total Rides]

// Electric Bike Share (%)
SUM(IF [rideable_type] = "electric_bike" THEN [ride_count] ELSE 0 END) / [Total Rides]
```

**8. `Daily Normalized Rides`** *(Makes 261 Weekdays vs. 104 Weekend Days directly comparable!)*
```tableau
// Use ONLY on worksheets broken down by day_type (e.g., Hourly by Weekday/Weekend)
SUM([ride_count]) / AVG([days_in_year_for_daytype])
```

---

## Phase 3 — Build Dashboard 1: Executive Ridership & Conversion Story

*Data Source: `tableau_master_cube.csv`. Apply `Filter - Active Scope & Duration = True` + Filters `rider_label`, `bike_label`, `day_type` across **All Worksheets Using This Data Source**.*

### Worksheet 1.0 — KPI Banner (`W1_KPI_Cards`)
Build 5 lightweight BAN (Big-Ass Number) sheets (or 1 horizontal Measure Names sheet) placed across the top of Dashboard 1:
- **KPI 1**: `[Total Rides]` (Format `#,##0`) + subtitle `[Share of 12M Raw (%)]` `"of 6.04M unique rides"`
- **KPI 2**: `[Member Share (%)]` (Navy `#174578`) + subtitle `[Member Rides]`
- **KPI 3**: `[Casual Share (%)]` (Amber `#DD6B20`) + subtitle `[Casual Rides]`
- **KPI 4**: `[Weighted Avg Duration (min)]` (Blue `#2B6CB0`) + subtitle `"Weighted mean (active slice)"`
- **KPI 5**: `[Classic Bike Share (%)]` (Teal `#2C7A7B`) + subtitle `"vs. " + [Electric Bike Share (%)] + " Electric"`

### Worksheet 1.1 — Monthly Volume & Rider Share (`W1_Monthly_Seasonality`)
- **Columns**: `MONTH(month_date)` (Discrete, formatted as `mmm 'yy`)
- **Rows**: `[Total Rides]` *(Primary)* AND `[Casual Share (%)]` *(Secondary → Right-click → **Dual Axis**)*
- **Marks (`Total Rides`)**: Bar | Color: `rider_label` (`#174578` / `#DD6B20`) | Label: `SUM([ride_count])` on total via Reference Line per Cell (Sum, Value)
- **Marks (`Casual Share (%)`)**: Line + Circle | Color: `#C53030` | Label: Show Min/Max (`17.9%` Jan '26, `42.2%` Aug '25)
- **Tooltip**: Month, Total Rides, Member Rides & %, Casual Rides & %, Weighted Avg Duration.

### Worksheet 1.2 — 24-Hour Demand Curve (`W1_Hourly_By_DayType`)
- **Columns**: `day_type` (Discrete) + `hour_of_day` (Continuous, tick every 2 hours, `0`–`23`)
- **Rows**: `[Daily Normalized Rides]`
- **Marks**: Line (thick 2.5pt) | Color: `rider_label` (`#174578` / `#DD6B20`)
- **Reference Bands (Optional Polish)**: Add light shaded band `7`–`9` & `16`–`18` on Weekday pane ("Commute Rush") and `11`–`17` on Weekend pane ("Leisure Peak").
- **Title**: *"Hourly Demand: Twin-Peak Member Commuting vs. Weekend Casual Leisure"*

### Worksheet 1.3 — Day-of-Week Volume & Casual Share (`W1_DayOfWeek_Combo`)
- **Columns**: `day_of_week` (sorted Mon–Sun via `day_of_week_num`)
- **Rows**: `[Total Rides]` + `[Casual Share (%)]` (Dual Axis)
- **Marks (`Total Rides`)**: Bar (side-by-side by placing `rider_label` next to `day_of_week` on Columns, OR stacked bar colored by `rider_label`)
- **Marks (`Casual Share (%)`)**: Line + Diamond Marker | Color: `#C53030` | Label: All points (`30.8%` .. `47.6%` Sat)

### Worksheet 1.4 — Duration Band Distribution (`W1_Duration_Bands`)
- **Columns**: `fine_duration_band` (sorted via `duration_band_sort`)
- **Rows**: `[Total Rides]` → Quick Table Calculation → **Percent of Total** → Compute Using **Table (Across)** *(so each rider group sums to 100%, showing the heavy casual long-tail!)*
- **Marks**: Bar | Color: `rider_label` (`#174578` / `#DD6B20`) | Side-by-side by adding `rider_label` to Columns after `fine_duration_band`.

### Dashboard 1 Layout (`1400 × 900`)
```text
+---------------------------------------------------------------------------------+
| [HEADER] Cyclistic 12-Month Ridership Dashboard  |  [Nav: Exec | Classic | Audit]|
+---------------------------------------------------------------------------------+
| [KPI 1: Rides] | [KPI 2: Member %] | [KPI 3: Casual %] | [KPI 4: Avg Dur] | [KPI 5: Bike] |
+--------------------+---------------------------------+--------------------------+
| FILTERS SIDEBAR    |                                 |                          |
| • Data Scope Param |  W1_Monthly_Seasonality         |  W1_Hourly_By_DayType    |
| • Min Dur Slider   |  (Monthly Stacked Bar + Share)  |  (Weekday vs. Weekend)   |
| • Max Dur Slider   |                                 |                          |
| • Rider Category   +---------------------------------+--------------------------+
| • Bike Type        |                                 |                          |
| • Day Type         |  W1_DayOfWeek_Combo             |  W1_Duration_Bands       |
| • [Reset Filters]  |  (Mon–Sun Volume & Casual %)    |  (15 Granular Bands)     |
+--------------------+---------------------------------+--------------------------+
```
- Enable **Use as Filter** on `W1_Monthly_Seasonality` and `W1_DayOfWeek_Combo` so clicking any month (e.g., `Jan '26` or `Jul '26`) or day (`Saturday`) dynamically cross-filters the hourly curve and duration bands!

---

## Phase 4 — Build Dashboard 2: Classic Bike Fleet Expansion (Secondary Goal)

*Dedicated operational view for Divvy's planned `classic_bike` fleet expansion.*

### Worksheet 2.1 — Classic Monthly Surge (`W2_Classic_Monthly`)
- **Source**: `tableau_master_cube.csv`
- **Filters**: `is_retained = "Retained"` AND `rideable_type = "classic_bike"`
- **Columns**: `MONTH(month_date)` | **Rows**: `[Total Rides]`
- **Marks**: Stacked Bar | Color: `rider_label` (`#174578` Member, `#2C7A7B` Casual Classic)
- **Annotation**: Highlight May–Oct band: *"73.5% of annual classic demand (6.4× summer-to-winter ratio)"*.

### Worksheet 2.2 — Classic Hourly Rebalancing Peaks (`W2_Classic_Hourly`)
- **Source**: `tableau_classic_bike_hourly.csv`
- **Columns**: `hour_of_day` (Continuous, `0`–`23`)
- **Rows**: `SUM([avg_rides_per_hour_per_day])`
- **Marks**: Line | Color: `day_type` (`#174578` Weekday, `#2C7A7B` Weekend)
- **Reference Band**: `15`–`19` shaded light blue ("Peak Dock Rebalancing Window: 3–7 PM").

### Worksheet 2.3 — Fleet Tie-Up Time: Classic vs. Electric (`W2_Fleet_TieUp_Percentiles`)
- **Source**: `tableau_exact_percentiles.csv`
- **Filters**: `grain = "Rider x Bike"`
- **Columns**: `member_casual`, `rideable_type`
- **Rows**: `Measure Values` (`AVG([median_min])` and `AVG([p90_min])`)
- **Marks**: Bar (side-by-side using `Measure Names` on Columns & Color: `#2C7A7B` Median, `#DD6B20` p90) | Label: Show Mark Labels (`9.2m / 27.5m` Member Classic vs. `16.0m / 58.1m` Casual Classic).

### Worksheet 2.4 — Classic Day-of-Week Casual Flip (`W2_Classic_DOW`)
- **Source**: `tableau_master_cube.csv`
- **Filters**: `is_retained = "Retained"` AND `rideable_type = "classic_bike"`
- **Columns**: `day_of_week` | **Rows**: `[Total Rides]` + `[Casual Share (%)]` (Dual Axis)
- **Insight Callout Text Object**: Add a clean bottom banner summarizing the 3 fleet actions: (1) Stage rollouts in **March–April**; (2) Size weekend afternoon dock buffers for **58-min casual p90 hold times**; (3) Add dock-latch confirmation chimes to stop the **5,335 annual >24h classic timeouts**.

---

## Phase 5 — Build Dashboard 3: Data Sensitivity & Excluded Data Audit

*Directly fulfills your requirement to document excluded records (`≤60s`, `>24h`, DST) and let stakeholders inspect them.*

### Worksheet 3.1 — Monthly Excluded Rides & Corrected Anomaly Rate (`W3_Excluded_Monthly`)
- **Source**: `tableau_monthly_summary.csv`
- **Columns**: `MONTH(month_date)`
- **Rows**: `SUM([short_rides_le_60s])` (Bar, Navy Sequential) + `AVG([short_pct_of_raw])` (Line, Dual Axis, `#0F2942`, fixed axis `0`–`3.5%`, labels `2.00%`–`2.90%`).
- *(Duplicate this sheet for `over_24h_rides` + `over_24h_pct_of_raw` in Amber `#DD6B20` for an exact Tableau recreation of your Slide 6 audit chart!)*

### Worksheet 3.2 — Hardware Split of Excluded Anomalies (`W3_Hardware_Anomaly_Split`)
- **Source**: `tableau_master_cube.csv`
- **Filters**: `is_retained = "Excluded"`
- **Columns**: `SUM([ride_count])` → Quick Table Calc → **Percent of Total** (Compute Using: `bike_label`)
- **Rows**: `duration_status`
- **Marks**: Horizontal Bar | Color: `bike_label` (`#2B6CB0` Electric Bike, `#2C7A7B` Classic Bike) | Label: `% of Total` + `SUM([ride_count])`
- **Story Visualized Instantly**: `100.0%` of Short Rides (`160,903`) are Electric; `100.0%` of Over-24h Rides (`5,335`) are Classic; Negative DST (`29`) splits `58.6%` Electric / `41.4%` Classic.

### Worksheet 3.3 — 4-Cohort Sensitivity Stability (`W3_Sensitivity_Check`)
- **Source**: `tableau_sensitivity_audit.csv`
- **Columns**: `cohort` (sorted by `cohort_sort` `1..4`)
- **Rows**: `Measure Values` → `AVG([median_min])` and `AVG([mean_min])`
- **Marks**: Line + Circle | Color: `rider_label` + `Measure Names` (Solid for Median, Dashed/Lighter for Mean)
- **Label**: Show all point values (`21.25 → 18.94 → 17.57 → 18.94` for Casual Mean vs. flat `11.06 → 11.48 → 11.44 → 11.48` for Casual Median).

### Worksheet 3.4 — DST & Station Limitations Summary Card
Add a styled **Text Object** on the bottom-right of Dashboard 3 containing:
- **DST Audit**: All 29 negative rides occurred on **Nov 2, 2025 (1–2 AM Fall Back)**; 28 rides crossed **Mar 8, 2026 (Spring Forward 2 AM)**; excluding DST hours changes medians by **0.00 min**.
- **Station & GPS Limitations (`Carpet` Audit)**: 21.1% start / 22.1% end stations missing across 12 months (**30.7%–32.1% on dockless e-bikes** with ~1 km rounded coords vs. **0.0%–0.3% on classic bikes**), plus `Public Rack`/`(ARCHIVE)` aliases and multi-km coordinate drift — justifying exclusion of station routing.

---

## Phase 6 — Final Polish & Tableau Public Publishing Checklist

1. **Add Navigation Buttons**: Place 3 styled Tableau **Navigation** objects in the top-right header of every dashboard (`Executive Overview` | `Classic Bike Fleet` | `Sensitivity & Audit`) so viewers glide seamlessly between tabs.
2. **Clean Tooltips**: Turn off "Include command buttons" in every worksheet tooltip and format numbers cleanly (`#,##0`, `0.0%`, `0.0 "min"`).
3. **Hide Raw Worksheets**: Right-click each dashboard tab → **Hide All Sheets** before publishing so only the 3 clean dashboards appear on Tableau Public.
4. **Verify Default View**: Before saving/publishing, set `p_Data_Scope = "Primary Retained (>1m–24h)"`, `p_Min_Duration_Band = 3 (1–5 min)`, and `p_Max_Duration_Band = 14 (12–24 hrs)` so visitors land on the exact **5,871,711 retained rides** matching your PowerPoint deck and Executive Report.
5. **Publish**: **File → Save to Tableau Public As...** → title *"Cyclistic Bike-Share 12-Month Analysis (Aug 2025 – Jul 2026)"* and include a link to your GitHub/report in the Tableau Public description.
