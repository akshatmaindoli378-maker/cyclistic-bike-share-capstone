# Tableau Data Extracts — Data Dictionary

All CSV extracts live in `outputs/tableau_data/` and are derived directly from the deduplicated 12-month Divvy dataset (**August 1, 2025 – July 31, 2026**, **6,037,978 unique rides**, **5,871,711 retained rides**).

---

## 1. `tableau_master_cube.csv` (Primary Interactive Source)
**Grain**: Month × Season × Day Type × Day of Week × Hour × Rider Type × Bike Type × Duration Status × Fine Duration Band × DST Flag  
**Row Count**: ~73k rows covering **100% of all 6,037,978 unique rides** (both Retained and Excluded).

| Column | Type | Description & Tableau Usage |
|---|---|---|
| `month_date` | Date (`YYYY-MM-DD`) | First day of month (`2025-08-01` .. `2026-07-01`). Use as a native Tableau Date axis. |
| `year_month` | String | `2025-08` .. `2026-07` label for discrete tables. |
| `season` | String | `Summer`, `Autumn`, `Winter`, `Spring`. |
| `day_type` | String | `Weekday` (Mon–Fri) or `Weekend` (Sat–Sun). |
| `day_of_week_num` | Integer (`1–7`) | Sort key (`1 = Monday` .. `7 = Sunday`). Sort `day_of_week` by this field. |
| `day_of_week` | String | `Monday` .. `Sunday`. |
| `hour_of_day` | Integer (`0–23`) | Start hour of ride in local Chicago time. |
| `member_casual` | String | Raw value (`member` / `casual`). |
| `rider_label` | String | Presentation label (`Annual Member` / `Casual Rider`). |
| `rideable_type` | String | Raw value (`electric_bike` / `classic_bike`). |
| `bike_label` | String | Presentation label (`Electric Bike` / `Classic Bike`). |
| `is_retained` | String | `Retained` (`>1 min` to `≤24 hrs`) vs. `Excluded` (`≤60s`, `>24h`, `<0`). |
| `is_core_3h` | String | `Core (1m–3h)` vs. `Outside Core` for quick sensitivity slicing. |
| `duration_status` | String | 4-way status: `Retained`, `Short ride (<=60 sec)`, `Over 24 hours`, `Negative duration`. |
| `duration_band_sort` | Integer (`1–15`) | Sort key for `fine_duration_band`. |
| `fine_duration_band` | String | 15 granular duration bands from `Negative` → `0–1 min` → `1–5 min` → ... → `Over 24 hrs`. |
| `duration_min_bound` | Float | Lower numeric minute bound of the band (`-60` to `1440`) — powers continuous Duration Slider. |
| `duration_max_bound` | Float | Upper numeric minute bound of the band (`0` to `1560`) — powers continuous Duration Slider. |
| `is_dst_window` | Boolean | `True` for the 445 rides in Nov 2 Fall Back hour 1 or crossing Mar 8 Spring Forward 2 AM. |
| `days_in_year_for_daytype` | Integer | `261` for Weekday rows, `104` for Weekend rows — use `SUM([ride_count])/AVG([days_in_year_for_daytype])` for daily-normalized rates! |
| `ride_count` | Integer | Number of rides in this aggregated cell. Always aggregate with `SUM([ride_count])`. |
| `duration_sum_min` | Float | Sum of ride durations in minutes. Compute weighted average via `SUM([duration_sum_min]) / SUM([ride_count])`. |

---

## 2. `tableau_exact_percentiles.csv` (Exact Medians, IQR & p90)
Because pre-aggregated cubes cannot compute exact medians across arbitrary slices, this table stores exact **p25, Median, p75, p90, and Mean** computed across all **5,871,711 retained rides** at 5 ready-to-plot grains (`grain` column):
- `Rider x Bike`
- `DayType x Rider x Bike`
- `DayOfWeek x Rider`
- `Month x Rider`
- `DayType x Hour x Rider`

> **Tip in Tableau**: Always filter `grain` to a single value per worksheet so rows from different grains are never summed together!

---

## 3. `tableau_monthly_summary.csv` (12 Rows — Pre-Calculated Monthly KPIs)
Includes `month_date`, `raw_total_rides`, `retained_rides`, `short_rides_le_60s`, `over_24h_rides`, `negative_dst_rides`, **corrected** `short_pct_of_raw` (2.00%–2.90%), `over_24h_pct_of_raw`, `member_share_pct`, `casual_share_pct`, exact monthly medians, and Classic vs. Electric splits. Ideal for the **Excluded Anomaly Rate** dual-axis chart.

---

## 4. `tableau_sensitivity_audit.csv` (8 Rows — 4 Cohorts × 2 Rider Types)
Directly powers the **4-Cohort Sensitivity Check** (`Raw` vs. `Primary >1m–24h` vs. `Core >1m–3h` vs. `Primary Excl. DST`) with `cohort_sort` (`1..4`), exact shares, means, medians, and percentiles.

---

## 5. `tableau_classic_bike_hourly.csv` (96 Rows — Classic Bike Fleet Focus)
Dedicated hourly × day-type × rider-type table for **retained `classic_bike` rides only**, pre-computed with `avg_rides_per_hour_per_day`, exact `median_min`, `p75_min`, and `p90_min` to power the **Classic Bike Fleet Expansion** dashboard.
