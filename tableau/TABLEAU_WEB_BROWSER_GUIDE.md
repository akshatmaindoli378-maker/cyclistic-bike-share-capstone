# Tableau Public Browser (Web Authoring) — Step-by-Step Build Guide

This guide is tailored **specifically for the Tableau Public Web Authoring browser app** (`public.tableau.com` → **Create → Web Authoring**). It removes Desktop-only features (like `Preferences.tps` and tedious manual parameter lists) and replaces them with fast **browser-native clicks**.

---

## Key Browser-Specific Shortcuts (Read First!)

1. **Upload ONE file instead of 5**: Drag & drop **`outputs/tableau_data/Cyclistic_Tableau_Data.xlsx`** into Tableau Web Authoring — all 5 data tabs (`Master_Cube`, `Exact_Percentiles`, `Monthly_Summary`, `Sensitivity_Audit`, `Classic_Bike_Hourly`) load in a single upload! *(Note: Tableau Public Web Authoring does NOT support `Preferences.tps` — use the copy-paste Hex Color Table below instead.)*
2. **Zero-click sorting**: Use `day_of_week_sorted` (`1. Mon` .. `7. Sun`) and `duration_band_sorted` (`01. Negative` .. `15. Over 24 hrs`) — they sort automatically in the browser with no sort dialog needed.
3. **Skip 15-row manual Parameters**:
   - For **Excluded Data Inspection**: Drag `duration_status` directly onto **Filters** → **Show Filter** → checkboxes (`Retained`, `Short ride (<=60 sec)`, `Over 24 hours`, `Negative duration`)! Check `Retained` only for default view; check all 4 to inspect excluded records!
   - For the **Duration Range Slider**: Drag `duration_min_bound` (Continuous) onto **Filters** → **Range of Values** → **Show Filter**! That gives a native **2-handle drag slider** in 2 clicks.
4. **Save early & stay private while building**: Web Authoring doesn't save locally. Click **Publish** after your first sheet, then go to your Tableau Public profile and click the **Eye icon** on the viz to hide it until you're ready to share.

---

## Quick Copy-Paste Hex Colors (For Browser Color Picker)

In Tableau Web Authoring: click **Color** on the Marks card → **Edit Colors** → double-click any item → paste the hex code into the **HTML** box:

| Category | Hex Code | Where to Use |
|---|---|---|
| **Annual Member** | `#174578` | Primary Navy (bars, lines, KPIs) |
| **Casual Rider** | `#DD6B20` | Warm Amber (bars, lines, KPIs) |
| **Classic Bike** | `#2C7A7B` | Teal (fleet expansion & bike split) |
| **Electric Bike** | `#2B6CB0` | Royal Blue (bike split & e-bike anomalies) |
| **Casual Share Line / DST Alert** | `#C53030` | Coral Red (overlay % line, negative DST) |
| **Neutral Text / Axis** | `#4A5568` | Dark Slate |

---

## Step 1 — Connect Your Data in Tableau Browser (3 Minutes)

1. Sign in at `public.tableau.com` → top-left **Create** → **Web Authoring**.
2. In the *Connect to Data* modal, choose **Files → Upload from computer**.
3. Select **`Cyclistic_Tableau_Data.xlsx`** from `outputs/tableau_data/`.
4. Drag **`Master_Cube`** onto the blank canvas ("Drag tables here").
5. Check two quick column types in the preview grid at the bottom:
   - `month_date`: make sure the icon is a **Calendar (Date)** (if it says `Abc`, click `Abc` → **Date**).
   - Click the orange **Sheet 1** tab at the bottom-left to enter the workspace.
6. *(Later, when building Dashboard 2 & 3)*: To add another tab from the same Excel file **without joining**, click **Data** (top menu) → **New Data Source** → upload **`Cyclistic_Tableau_Data.xlsx`** again (or the smaller individual CSV like `tableau_exact_percentiles.csv` / `tableau_sensitivity_audit.csv` / `tableau_monthly_summary.csv` — they are only 1–12 KB each so uploading the CSVs directly takes 1 second!).

---

## Step 2 — Create 6 Essential Calculated Fields on `Master_Cube`

In the left Data Pane, click the small **down arrow (`▾`) next to the search bar** → **Create Calculated Field** for each formula:

1. **`Weighted Avg Duration (min)`**
```tableau
SUM([duration_sum_min]) / SUM([ride_count])
```
2. **`Member Rides`**
```tableau
SUM(IF [member_casual] = "member" THEN [ride_count] ELSE 0 END)
```
3. **`Casual Rides`**
```tableau
SUM(IF [member_casual] = "casual" THEN [ride_count] ELSE 0 END)
```
4. **`Casual Share %`** *(After saving, click its pill `▾` → Default Properties → Number Format → Percentage, 1 decimal — or format directly on the axis/label in Web Authoring)*
```tableau
[Casual Rides] / SUM([ride_count])
```
5. **`Member Share %`**
```tableau
[Member Rides] / SUM([ride_count])
```
6. **`Daily Normalized Rides`** *(For apples-to-apples Weekday vs. Weekend hourly comparison)*
```tableau
SUM([ride_count]) / AVG([days_in_year_for_daytype])
```

---

## Step 3 — Build Dashboard 1 Worksheets (Executive Ridership & Conversion)

> **Filter Rule**: On your VERY FIRST worksheet (`1.1 Monthly Trend`), drag these 5 fields onto the **Filters** card, configure them once, then click each pill's dropdown (`▾`) → **Apply to Worksheets → All Using This Data Source**:
> 1. `duration_status` → check **`Retained`** only *(default clean view — users can later check Short/Over-24h/Negative on the dashboard!)*
> 2. `duration_min_bound` → choose **All values** → **Range of Values** → leave full range (`-60` to `1440`) so the slider updates dynamically when users drag it!
> 3. `rider_label` → **All**
> 4. `bike_label` → **All**
> 5. `day_type` → **All**

### Sheet 1.0 — Top KPI Strip (`KPI_Banner`)
1. Double-click `ride_count`, `Member Share %`, `Casual Share %`, and `Weighted Avg Duration (min)` so **Measure Names** appears on Columns and **Measure Values** appears on Text.
2. In the **Marks** card, switch dropdown from Automatic to **Text**.
3. Click **Text** → **`...`** to open the label editor:
   - Make `<Measure Values>` bold **20pt** (`#174578`) on line 1, and `<Measure Names>` **10pt** (`#4A5568`) on line 2.
4. Fit toolbar (top bar) → switch *Standard* to **Entire View**. Hide row/column headers (right-click header → uncheck *Show Header*).

### Sheet 1.1 — Monthly Volume & Casual Share (`Monthly_Trend`)
1. **Columns**: Drag `month_date` → click pill `▾` → choose the **second `Month` (`May 2015` format)** → click pill `▾` again → **Discrete** (blue pill, so bars sit neatly side by side!).
2. **Rows**: Drag `ride_count` (green pill `SUM(ride_count)`), then drag `Casual Share %` right next to it on Rows.
3. Click the `Casual Share %` pill `▾` → **Dual Axis**.
4. In the **Marks** card, you now have separate tabs:
   - Click **`SUM(ride_count)`** tab → change Mark type to **Bar** → drag `rider_label` onto **Color** → Edit Colors (`Annual Member` = `#174578`, `Casual Rider` = `#DD6B20`).
   - Click **`AGG(Casual Share %)`** tab → change Mark type to **Line** → click **Color** → pick `#C53030` → click **Label** → check *Show mark labels* → choose **Min/Max**.
5. Right-click the right-side axis (`Casual Share %`) → **Edit Axis** → Range: **Fixed** `0` to `0.65`, format ticks as Percentage (`0%`).

### Sheet 1.2 — 24-Hour Demand Curve (`Hourly_Patterns`)
1. **Columns**: Drag `day_type` (blue pill), then drag `hour_of_day` next to it (make sure `hour_of_day` is **Continuous** green pill: click `▾` → **Continuous**).
2. **Rows**: Drag `Daily Normalized Rides`.
3. **Marks**: Mark type = **Line** → drag `rider_label` onto **Color** (`#174578` / `#DD6B20`).
4. Right-click the bottom `hour_of_day` axis → **Edit Axis** → Fixed `0` to `23` → Tick Marks tab → Fixed every `2`.
5. Notice the instant story: sharp **8 AM & 5 PM** Member commute peaks on the Weekday pane vs. the smooth **11 AM–5 PM** Casual leisure curve on the Weekend pane!

### Sheet 1.3 — Day-of-Week Volume & Casual Share (`Weekly_Patterns`)
1. **Columns**: Drag `day_of_week_sorted` (auto-sorts `1. Mon` → `7. Sun`!).
2. **Rows**: Drag `ride_count`, then `Casual Share %` → click `Casual Share %` pill `▾` → **Dual Axis**.
3. `SUM(ride_count)` tab: **Bar**, Color = `rider_label`.
4. `AGG(Casual Share %)` tab: **Line**, Color = `#C53030`, Label = **All** (shows Saturday peaking at **47.6%**!).

### Sheet 1.4 — Duration Band Distribution (`Duration_Bands`)
1. **Columns**: Drag `duration_band_sorted` (auto-sorts `01. Negative` → `15. Over 24 hrs`!), then drag `rider_label` right next to it on Columns.
2. **Rows**: Drag `ride_count` → click pill `▾` → **Quick Table Calculation → Percent of Total** → click pill `▾` again → **Compute Using → Pane (Across)**? Wait — we want each rider's bars across all bands to total 100%, so choose **Compute Using → Table (Across)** ONLY if `rider_label` is on Rows, OR even cleaner:
   - Put **`rider_label` on Rows** and **`duration_band_sorted` on Columns**, then `SUM(ride_count)` on **Rows** → Quick Table Calc → **Percent of Total** → **Compute Using → Table (Across)**!
   - Now Top Row = Member % distribution (56.9% under 10 min!), Bottom Row = Casual % distribution (heavy 15m–3h leisure tail!). Color = `rider_label`.

---

## Step 4 — Assemble Dashboard 1 in Tableau Browser

1. Click the **New Dashboard** icon (grid with `+`) at the bottom bar → rename tab to **`Executive Dashboard`**.
2. Left panel → **Size** → switch to **Fixed Size → Custom (`1400 × 900`)**.
3. Drag a **Text** object to the top for your title bar:
   - `"Cyclistic Bike-Share 12-Month Analysis (Aug 2025 – Jul 2026)"` (18pt Bold `#174578`).
4. Drag **`KPI_Banner`** directly below the title (set height ~85 px).
5. Drag **`Monthly_Trend`** (top-left), **`Hourly_Patterns`** (top-right), **`Weekly_Patterns`** (bottom-left), and **`Duration_Bands`** (bottom-right) into a 2×2 grid.
6. **Add Your Interactive Controls Sidebar** (drag a **Vertical** container to the left edge, ~220 px wide):
   - Click `Monthly_Trend` → click its top-right `▾` menu → **Filters** → show:
     - `duration_status` *(Switch display style `▾` → **Multiple Values (list)** — lets users toggle Excluded data on/off!)*
     - `duration_min_bound` *(Already a **2-handle Range Slider**! Rename filter title to `"Ride Duration Slider (min)"`)*
     - `rider_label` *(Multiple Values dropdown)*
     - `bike_label` *(Multiple Values dropdown — lets users isolate `Classic Bike` anytime!)*
     - `day_type` *(Multiple Values dropdown)*
7. **Enable Cross-Filtering**: Click the little **Funnel icon ("Use as Filter")** on the top-right border of `Monthly_Trend` and `Weekly_Patterns`.

---

## Step 5 — Build Dashboard 2 (Classic Bike Fleet) & Dashboard 3 (Excluded & Sensitivity Audit)

### Dashboard 2 — Classic Bike Fleet Expansion
- **Sheet 2.1 (`Classic_Monthly`)**: Duplicate `Monthly_Trend`, add `bike_label = Classic Bike` to Filters, color `Casual Rider` in Teal (`#2C7A7B`).
- **Sheet 2.2 (`Classic_Hourly`)**: Upload `tableau_classic_bike_hourly.csv` as a New Data Source → Columns: `hour_of_day` (Continuous) → Rows: `SUM(avg_rides_per_hour_per_day)` → Color: `day_type` (`Weekday` `#174578`, `Weekend` `#2C7A7B`).
- **Sheet 2.3 (`Fleet_TieUp`)**: Upload `tableau_exact_percentiles.csv` → Filter `grain = "Rider x Bike"` → Columns: `member_casual`, `rideable_type`, `Measure Names` → Rows: `Measure Values` (`AVG(median_min)`, `AVG(p90_min)`) → Marks: Bar, Label = Show mark labels (`16.0m / 58.1m` Casual Classic vs. `9.2m / 27.5m` Member Classic!).
- Combine on a `1400 × 900` Dashboard named **`Classic Bike Fleet`** + add a Text callout with the 3 operational recommendations.

### Dashboard 3 — Sensitivity & Excluded Data Audit
- **Sheet 3.1 (`Excluded_Monthly_Rate`)**: Upload `tableau_monthly_summary.csv` → Columns: `month_date` (Discrete Month) → Rows: `SUM(short_rides_le_60s)` (Bar) + `AVG(short_pct_of_raw)` (Dual-Axis Line, `#0F2942`, labels showing `2.00%`–`2.90%`).
- **Sheet 3.2 (`Hardware_Anomaly_Split`)**: On `Master_Cube`, create a NEW sheet (remove `duration_status = Retained` filter from this sheet ONLY, set `is_retained = Excluded`) → Rows: `duration_status` → Columns: `SUM(ride_count)` (Quick Table Calc → **Percent of Total**, Compute Using **Table (Across)**) → Color: `bike_label` (`#2B6CB0` Electric / `#2C7A7B` Classic) → Label: `% of Total` + `SUM(ride_count)`.
- **Sheet 3.3 (`Sensitivity_Cohorts`)**: Upload `tableau_sensitivity_audit.csv` → Columns: `cohort` (sort by `cohort_sort`) → Rows: `Measure Values` (`AVG(median_min)`, `AVG(mean_min)`) → Color: `rider_label` + `Measure Names` → Line + Circle with labels (`21.25 → 18.94 → 17.57` Casual Mean vs. steady `11.06 → 11.48 → 11.44` Median).
- Combine on a `1300 × 800` Dashboard named **`Data Audit & Sensitivity`** + add a Text callout summarizing the **Nov 2 DST (29 negative)**, **Mar 8 DST (28 crossing)**, and **Carpet station limitations (21%–22% null on e-bikes)**.

---

## Step 6 — Link All 3 Dashboards & Publish

1. On each Dashboard's top-right header, drag 3 **Navigation** objects from the left Objects pane:
   - Button 1 → Target: `Executive Dashboard`
   - Button 2 → Target: `Classic Bike Fleet`
   - Button 3 → Target: `Data Audit & Sensitivity`
2. Click each button's `▾` → **Edit Button** → Background `#174578` (active tab) or `#EDF2F7` (inactive tab).
3. Click **Publish** (top right)!

---

### Common Tableau Browser Troubleshooting
- **"My Dual Axis bars & line look weird!"** → Make sure the **left** pill on Rows has its Marks tab set to **Bar** and the **right** pill set to **Line**, and do **NOT** click *Synchronize Axis* when mixing ride counts with percentages.
- **"When I filter `duration_status` on Dashboard 3, it messes up Dashboard 1!"** → On `Hardware_Anomaly_Split`, click `duration_status` on the Filters card → `▾` → **Apply to Worksheets → Only This Worksheet** so it stays locked to Excluded records independently.
- **"The Upload timed out or felt slow"** → Upload `Cyclistic_Tableau_Data.xlsx` (~6 MB compressed) rather than the raw 12 MB CSV, and make sure no other browser tabs are hogging RAM.
