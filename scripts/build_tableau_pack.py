"""
Builds Tableau-optimized CSV extracts in `outputs/tableau_data/` designed
specifically for Tableau Desktop & Tableau Public:
  - True YYYY-MM-01 date fields for native continuous Date axes
  - Numeric sort keys for Day of Week (1-7) and Duration Bands (1-15)
  - Numeric lower/upper duration bounds for continuous Duration Slider filters & Parameters
  - Explicit Excluded-Data flags & DST flags for one-click Excluded Audit views
  - Dedicated Classic Bike Fleet & 4-Cohort Sensitivity tables
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARQUET_PATH = PROJECT_ROOT / "data" / "cyclistic_12m_classified.parquet"
AUDIT_JSON_PATH = PROJECT_ROOT / "data" / "dataset_audit_summary.json"
TABLEAU_DIR = PROJECT_ROOT / "outputs" / "tableau_data"

FINE_BAND_META = [
    ("Negative",     1,  -60.0,    0.0, "Excluded"),
    ("0–1 min",      2,    0.0,    1.0, "Excluded"),
    ("1–5 min",      3,    1.0,    5.0, "Retained"),
    ("5–10 min",     4,    5.0,   10.0, "Retained"),
    ("10–15 min",    5,   10.0,   15.0, "Retained"),
    ("15–20 min",    6,   15.0,   20.0, "Retained"),
    ("20–30 min",    7,   20.0,   30.0, "Retained"),
    ("30–45 min",    8,   30.0,   45.0, "Retained"),
    ("45–60 min",    9,   45.0,   60.0, "Retained"),
    ("1–2 hrs",     10,   60.0,  120.0, "Retained"),
    ("2–3 hrs",     11,  120.0,  180.0, "Retained"),
    ("3–6 hrs",     12,  180.0,  360.0, "Retained"),
    ("6–12 hrs",    13,  360.0,  720.0, "Retained"),
    ("12–24 hrs",   14,  720.0, 1440.0, "Retained"),
    ("Over 24 hrs", 15, 1440.0, 1560.0, "Excluded"),
]
BAND_SORT_MAP = {b: s for b, s, _, _, _ in FINE_BAND_META}
BAND_MIN_MAP = {b: lo for b, _, lo, _, _ in FINE_BAND_META}
BAND_MAX_MAP = {b: hi for b, _, _, hi, _ in FINE_BAND_META}

MONTH_ORDER = [
    "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", "2026-01",
    "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07",
]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_NUM_MAP = {d: i + 1 for i, d in enumerate(DAY_ORDER)}  # 1=Mon .. 7=Sun


def main() -> None:
    t0 = time.time()
    TABLEAU_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(PARQUET_PATH)
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)

    # Calendar normalization counts
    date_daytypes = df.groupby(df["started_at"].dt.date)["day_type"].first().value_counts().to_dict()
    n_weekdays = int(date_daytypes.get("Weekday", 261))
    n_weekends = int(date_daytypes.get("Weekend", 104))

    # -------------------------------------------------------------------------
    # 1. MASTER INTERACTIVE CUBE (Powers Main Dashboard + Sliders + Excluded Audit)
    # -------------------------------------------------------------------------
    cube = (
        df.groupby(
            [
                "year_month",
                "season",
                "day_type",
                "day_of_week",
                "hour_of_day",
                "member_casual",
                "rideable_type",
                "duration_status",
                "fine_duration_band",
                "is_dst_window",
            ],
            observed=True,
        )
        .agg(
            ride_count=("ride_id", "size"),
            duration_sum_min=("ride_duration", "sum"),
        )
        .reset_index()
    )

    cube["month_date"] = cube["year_month"].astype(str) + "-01"
    cube["day_of_week_num"] = cube["day_of_week"].astype(str).map(DAY_NUM_MAP).astype(int)
    cube["duration_band_sort"] = cube["fine_duration_band"].astype(str).map(BAND_SORT_MAP).astype(int)
    cube["duration_min_bound"] = cube["fine_duration_band"].astype(str).map(BAND_MIN_MAP).astype(float)
    cube["duration_max_bound"] = cube["fine_duration_band"].astype(str).map(BAND_MAX_MAP).astype(float)
    cube["is_retained"] = np.where(cube["duration_status"].astype(str) == "Retained", "Retained", "Excluded")
    cube["is_core_3h"] = np.where(
        (cube["duration_band_sort"] >= 3) & (cube["duration_band_sort"] <= 11),
        "Core (1m–3h)",
        "Outside Core",
    )
    cube["rider_label"] = cube["member_casual"].astype(str).map({"member": "Annual Member", "casual": "Casual Rider"})
    cube["bike_label"] = cube["rideable_type"].astype(str).map(
        {"electric_bike": "Electric Bike", "classic_bike": "Classic Bike"}
    )
    cube["days_in_year_for_daytype"] = cube["day_type"].astype(str).map({"Weekday": n_weekdays, "Weekend": n_weekends}).astype(int)
    cube["duration_sum_min"] = cube["duration_sum_min"].round(2)

    col_order = [
        "month_date",
        "year_month",
        "season",
        "day_type",
        "day_of_week_num",
        "day_of_week",
        "hour_of_day",
        "member_casual",
        "rider_label",
        "rideable_type",
        "bike_label",
        "is_retained",
        "is_core_3h",
        "duration_status",
        "duration_band_sort",
        "fine_duration_band",
        "duration_min_bound",
        "duration_max_bound",
        "is_dst_window",
        "days_in_year_for_daytype",
        "ride_count",
        "duration_sum_min",
    ]
    cube = cube[col_order].sort_values(["month_date", "day_of_week_num", "hour_of_day", "duration_band_sort"])
    cube.to_csv(TABLEAU_DIR / "tableau_master_cube.csv", index=False)
    print(f"1. tableau_master_cube.csv -> {len(cube):,} rows | total rides={int(cube['ride_count'].sum()):,}")

    # -------------------------------------------------------------------------
    # 2. EXACT DURATION PERCENTILES TABLE (Since pre-aggregated cubes can't compute exact medians)
    # -------------------------------------------------------------------------
    ret = df[df["duration_status"] == "Retained"].copy()

    def build_pct_rows(group_cols: list[str], grain: str) -> pd.DataFrame:
        g = (
            ret.groupby(group_cols, observed=True)["ride_duration"]
            .agg(
                ride_count="size",
                mean_min="mean",
                p25_min=lambda s: s.quantile(0.25),
                median_min="median",
                p75_min=lambda s: s.quantile(0.75),
                p90_min=lambda s: s.quantile(0.90),
            )
            .reset_index()
        )
        g.insert(0, "grain", grain)
        for c in ["mean_min", "p25_min", "median_min", "p75_min", "p90_min"]:
            g[c] = g[c].round(2)
        return g

    p_overall = build_pct_rows(["member_casual", "rideable_type"], "Rider x Bike")
    p_daytype = build_pct_rows(["day_type", "member_casual", "rideable_type"], "DayType x Rider x Bike")
    p_dow = build_pct_rows(["day_of_week", "member_casual"], "DayOfWeek x Rider")
    p_month = build_pct_rows(["year_month", "member_casual"], "Month x Rider")
    p_hour = build_pct_rows(["day_type", "hour_of_day", "member_casual"], "DayType x Hour x Rider")

    pct_all = pd.concat([p_overall, p_daytype, p_dow, p_month, p_hour], ignore_index=True)
    pct_all["month_date"] = np.where(pct_all["year_month"].notna(), pct_all["year_month"].astype(str) + "-01", "")
    pct_all["day_of_week_num"] = pct_all["day_of_week"].astype(str).map(DAY_NUM_MAP)
    pct_all.to_csv(TABLEAU_DIR / "tableau_exact_percentiles.csv", index=False)
    print(f"2. tableau_exact_percentiles.csv -> {len(pct_all):,} rows (exact medians/IQR/p90 across 5 grains)")

    # -------------------------------------------------------------------------
    # 3. MONTHLY SUMMARY WITH TRUE DATE & CORRECTED ANOMALY RATES
    # -------------------------------------------------------------------------
    status_cols = ["Retained", "Short ride (<=60 sec)", "Over 24 hours", "Negative duration"]
    m_stat = (
        df.groupby(["year_month", "duration_status"], observed=False)
        .size()
        .unstack(fill_value=0)
        .reindex(index=MONTH_ORDER, columns=status_cols, fill_value=0)
    )
    m_tot = m_stat[status_cols].sum(axis=1)
    m_ret = (
        ret.groupby(["year_month", "member_casual"], observed=False)["ride_duration"]
        .agg(ride_count="size", mean_min="mean", median_min="median")
        .unstack("member_casual")
        .reindex(MONTH_ORDER)
    )
    m_rb = (
        ret.groupby(["year_month", "member_casual", "rideable_type"], observed=False)
        .size()
        .unstack(["member_casual", "rideable_type"], fill_value=0)
        .reindex(MONTH_ORDER)
    )

    m_rows = []
    for ym in MONTH_ORDER:
        raw_t = int(m_tot.loc[ym])
        rm = int(m_ret.loc[ym, ("ride_count", "member")])
        rc = int(m_ret.loc[ym, ("ride_count", "casual")])
        rt = rm + rc
        cm = int(m_rb.loc[ym, ("member", "classic_bike")])
        cc = int(m_rb.loc[ym, ("casual", "classic_bike")])
        em = int(m_rb.loc[ym, ("member", "electric_bike")])
        ec = int(m_rb.loc[ym, ("casual", "electric_bike")])
        m_rows.append({
            "month_date": f"{ym}-01",
            "year_month": ym,
            "raw_total_rides": raw_t,
            "retained_rides": rt,
            "short_rides_le_60s": int(m_stat.loc[ym, "Short ride (<=60 sec)"]),
            "over_24h_rides": int(m_stat.loc[ym, "Over 24 hours"]),
            "negative_dst_rides": int(m_stat.loc[ym, "Negative duration"]),
            "short_pct_of_raw": round(m_stat.loc[ym, "Short ride (<=60 sec)"] / raw_t * 100, 2),
            "over_24h_pct_of_raw": round(m_stat.loc[ym, "Over 24 hours"] / raw_t * 100, 3),
            "retained_pct_of_raw": round(rt / raw_t * 100, 2),
            "retained_member_rides": rm,
            "retained_casual_rides": rc,
            "member_share_pct": round(rm / rt * 100, 2),
            "casual_share_pct": round(rc / rt * 100, 2),
            "member_median_min": round(float(m_ret.loc[ym, ("median_min", "member")]), 2),
            "casual_median_min": round(float(m_ret.loc[ym, ("median_min", "casual")]), 2),
            "classic_total_rides": cm + cc,
            "electric_total_rides": em + ec,
            "classic_member_rides": cm,
            "classic_casual_rides": cc,
            "electric_member_rides": em,
            "electric_casual_rides": ec,
            "classic_share_pct": round((cm + cc) / rt * 100, 2),
            "electric_share_pct": round((em + ec) / rt * 100, 2),
        })
    pd.DataFrame(m_rows).to_csv(TABLEAU_DIR / "tableau_monthly_summary.csv", index=False)
    print("3. tableau_monthly_summary.csv -> 12 rows (with true month_date & corrected rates)")

    # -------------------------------------------------------------------------
    # 4. SENSITIVITY & STATION AUDIT TABLE
    # -------------------------------------------------------------------------
    sens_rows = []
    for idx, c in enumerate(audit["sensitivity_cohorts"], start=1):
        for r in ["member", "casual"]:
            br = c["by_rider"][r]
            sens_rows.append({
                "cohort_sort": idx,
                "cohort": c["cohort"],
                "total_cohort_rides": c["total_rides"],
                "pct_of_raw": c["pct_of_raw"],
                "member_casual": r,
                "rider_label": "Annual Member" if r == "member" else "Casual Rider",
                "rider_rides": br["count"],
                "rider_share_pct": br["share_pct"],
                "mean_min": br["mean_min"],
                "median_min": br["median_min"],
                "p25_min": br["p25_min"],
                "p75_min": br["p75_min"],
                "p90_min": br["p90_min"],
            })
    pd.DataFrame(sens_rows).to_csv(TABLEAU_DIR / "tableau_sensitivity_audit.csv", index=False)
    print("4. tableau_sensitivity_audit.csv -> 8 rows (4 cohorts x 2 rider types)")

    # -------------------------------------------------------------------------
    # 5. CLASSIC BIKE FLEET DEDICATED EXTRACT (Monthly + Hourly + DayOfWeek)
    # -------------------------------------------------------------------------
    classic_ret = ret[ret["rideable_type"] == "classic_bike"]
    ch = (
        classic_ret.groupby(["day_type", "hour_of_day", "member_casual"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p75_min=lambda s: s.quantile(0.75),
            p90_min=lambda s: s.quantile(0.90),
        )
        .reset_index()
    )
    ch["days_in_year"] = ch["day_type"].astype(str).map({"Weekday": n_weekdays, "Weekend": n_weekends}).astype(int)
    ch["avg_rides_per_hour_per_day"] = (ch["ride_count"] / ch["days_in_year"]).round(2)
    ch["rider_label"] = ch["member_casual"].astype(str).map({"member": "Annual Member", "casual": "Casual Rider"})
    for col in ["mean_min", "median_min", "p75_min", "p90_min"]:
        ch[col] = ch[col].round(2)
    ch.to_csv(TABLEAU_DIR / "tableau_classic_bike_hourly.csv", index=False)
    print(f"5. tableau_classic_bike_hourly.csv -> {len(ch):,} rows")

    print(f"\nAll Tableau extracts upgraded in {time.time()-t0:.1f}s -> {TABLEAU_DIR}")


if __name__ == "__main__":
    main()
