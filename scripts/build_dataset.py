"""
Cyclistic 12-Month Data Ingestion, Cleaning Audit & Parquet Cache Builder
=========================================================================
Reads raw monthly Divvy trip CSVs (Aug 2025 – Jul 2026 window), deduplicates
on `ride_id`, classifies duration status and DST flags, computes a complete
12-month audit JSON, and writes an optimized Parquet file for fast iteration.
"""

from __future__ import annotations

import glob
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

# Paths (pass CSV directory as CLI arg or set DIVVY_CSV_DIR env var; defaults to data/raw_csvs)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_CSV_DIR = Path(
    sys.argv[1] if len(sys.argv) > 1 else os.environ.get("DIVVY_CSV_DIR", PROJECT_ROOT / "data" / "raw_csvs")
)
DATA_DIR = PROJECT_ROOT / "data"
PARQUET_PATH = DATA_DIR / "cyclistic_12m_classified.parquet"
AUDIT_JSON_PATH = DATA_DIR / "dataset_audit_summary.json"

START_DATE = "2025-08-01"
END_DATE = "2026-08-01"


def main() -> None:
    t0 = time.time()
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    files = sorted(glob.glob(str(RAW_CSV_DIR / "*.csv")))
    if not files:
        raise FileNotFoundError(f"No CSV files found in {RAW_CSV_DIR}")

    print(f"Found {len(files)} CSV files in {RAW_CSV_DIR}")

    # Load all CSVs
    frames = []
    raw_row_total = 0
    for f in files:
        fname = os.path.basename(f)
        chunk = pd.read_csv(
            f,
            dtype={
                "ride_id": "string",
                "rideable_type": "string",
                "started_at": "string",
                "ended_at": "string",
                "start_station_name": "string",
                "start_station_id": "string",
                "end_station_name": "string",
                "end_station_id": "string",
                "start_lat": "float64",
                "start_lng": "float64",
                "end_lat": "float64",
                "end_lng": "float64",
                "member_casual": "string",
            },
        )
        chunk["source_file"] = fname
        raw_row_total += len(chunk)
        frames.append(chunk)
        print(f"  Loaded {fname}: {len(chunk):,} rows")

    df = pd.concat(frames, ignore_index=True)
    del frames

    # Parse timestamps
    df["started_at"] = pd.to_datetime(df["started_at"], errors="coerce")
    df["ended_at"] = pd.to_datetime(df["ended_at"], errors="coerce")

    # Deduplicate on ride_id
    duplicate_ride_ids = int(df["ride_id"].duplicated().sum())
    df = df.drop_duplicates(subset="ride_id", keep="first").copy()
    dedup_total = len(df)

    # Filter to exact 12-month analysis period: Aug 2025 – Jul 2026
    mask_12m = (df["started_at"] >= START_DATE) & (df["started_at"] < END_DATE)
    df_12m = df.loc[mask_12m].copy()
    del df

    print(f"\nRaw rows loaded: {raw_row_total:,}")
    print(f"Duplicate ride_ids removed (cross-month overlaps): {duplicate_ride_ids:,}")
    print(f"Combined deduplicated rows: {dedup_total:,}")
    print(f"12-month dataset rows ({START_DATE} to <{END_DATE}): {len(df_12m):,}")

    # Compute ride duration in minutes
    df_12m["ride_duration"] = (
        df_12m["ended_at"] - df_12m["started_at"]
    ).dt.total_seconds() / 60.0

    # Duration status (4 mutually exclusive categories)
    df_12m["duration_status"] = "Retained"
    df_12m.loc[df_12m["ride_duration"] < 0, "duration_status"] = "Negative duration"
    df_12m.loc[
        (df_12m["ride_duration"] >= 0) & (df_12m["ride_duration"] <= 1.0),
        "duration_status",
    ] = "Short ride (<=60 sec)"
    df_12m.loc[df_12m["ride_duration"] > 1440.0, "duration_status"] = "Over 24 hours"

    # Coarse duration band (matching notebook Slide 5 & Slide 7)
    band_bins = [-np.inf, 0.0, 1.0, 180.0, 360.0, 540.0, 720.0, 1440.0, np.inf]
    band_labels = [
        "Negative (<0)",
        "0–60 sec",
        "1 min–3 hrs",
        "3–6 hrs",
        "6–9 hrs",
        "9–12 hrs",
        "12–24 hrs",
        "Over 24 hrs",
    ]
    df_12m["duration_band"] = pd.cut(
        df_12m["ride_duration"],
        bins=band_bins,
        labels=band_labels,
        right=True,
    ).astype("string")
    # Fix boundary: duration == 0 is in 0-60 sec, negative is strictly < 0
    df_12m.loc[df_12m["ride_duration"] < 0, "duration_band"] = "Negative (<0)"
    df_12m.loc[df_12m["ride_duration"] == 0, "duration_band"] = "0–60 sec"

    # Fine duration band for interactive dashboard sliders/filtering
    fine_bins = [
        -np.inf,
        0.0,
        1.0,
        5.0,
        10.0,
        15.0,
        20.0,
        30.0,
        45.0,
        60.0,
        120.0,
        180.0,
        360.0,
        720.0,
        1440.0,
        np.inf,
    ]
    fine_labels = [
        "Negative",
        "0–1 min",
        "1–5 min",
        "5–10 min",
        "10–15 min",
        "15–20 min",
        "20–30 min",
        "30–45 min",
        "45–60 min",
        "1–2 hrs",
        "2–3 hrs",
        "3–6 hrs",
        "6–12 hrs",
        "12–24 hrs",
        "Over 24 hrs",
    ]
    df_12m["fine_duration_band"] = pd.cut(
        df_12m["ride_duration"],
        bins=fine_bins,
        labels=fine_labels,
        right=True,
    ).astype("string")
    df_12m.loc[df_12m["ride_duration"] < 0, "fine_duration_band"] = "Negative"
    df_12m.loc[df_12m["ride_duration"] == 0, "fine_duration_band"] = "0–1 min"

    # Temporal features
    df_12m["year_month"] = df_12m["started_at"].dt.strftime("%Y-%m")
    df_12m["month_num"] = df_12m["started_at"].dt.month.astype("int8")
    df_12m["day_of_week_num"] = df_12m["started_at"].dt.dayofweek.astype("int8")  # 0=Mon
    day_map = {
        0: "Monday",
        1: "Tuesday",
        2: "Wednesday",
        3: "Thursday",
        4: "Friday",
        5: "Saturday",
        6: "Sunday",
    }
    df_12m["day_of_week"] = df_12m["day_of_week_num"].map(day_map)
    df_12m["day_type"] = np.where(df_12m["day_of_week_num"] >= 5, "Weekend", "Weekday")
    df_12m["hour_of_day"] = df_12m["started_at"].dt.hour.astype("int8")

    season_map = {
        12: "Winter",
        1: "Winter",
        2: "Winter",
        3: "Spring",
        4: "Spring",
        5: "Spring",
        6: "Summer",
        7: "Summer",
        8: "Summer",
        9: "Autumn",
        10: "Autumn",
        11: "Autumn",
    }
    df_12m["season"] = df_12m["month_num"].map(season_map)

    # DST flags (Chicago Central Time)
    # Fall Back: Sunday Nov 2, 2025 — 1:00–2:00 AM repeated
    fall_dst_mask = (
        (df_12m["started_at"] >= "2025-11-02 01:00:00")
        & (df_12m["started_at"] < "2025-11-02 02:00:00")
    ) | (
        (df_12m["started_at"] < "2025-11-02 02:00:00")
        & (df_12m["ended_at"] >= "2025-11-02 01:00:00")
        & (df_12m["started_at"] >= "2025-11-02 00:00:00")
    )
    # Specifically rides starting in the repeated 1:00–2:00 AM hour (matching user's audit)
    df_12m["is_dst_fall_hour"] = (
        (df_12m["started_at"] >= "2025-11-02 01:00:00")
        & (df_12m["started_at"] < "2025-11-02 02:00:00")
    )
    # Spring Forward: Sunday Mar 8, 2026 — 2:00 AM jumps to 3:00 AM
    # Rides starting before 02:00 and ending at/after 03:00 on Mar 8, 2026 have +60 min wall-clock inflation
    df_12m["is_dst_spring_cross"] = (
        (df_12m["started_at"] >= "2026-03-08 00:00:00")
        & (df_12m["started_at"] < "2026-03-08 02:00:00")
        & (df_12m["ended_at"] >= "2026-03-08 03:00:00")
    )
    df_12m["is_dst_window"] = df_12m["is_dst_fall_hour"] | df_12m["is_dst_spring_cross"]

    # Compute comprehensive audit summary
    retained = df_12m[df_12m["duration_status"] == "Retained"]
    core_3h = df_12m[(df_12m["ride_duration"] > 1.0) & (df_12m["ride_duration"] <= 180.0)]
    no_dst = retained[~retained["is_dst_window"]]

    def cohort_stats(sub: pd.DataFrame, label: str) -> dict:
        by_rider = {}
        for r in ["member", "casual"]:
            s = sub.loc[sub["member_casual"] == r, "ride_duration"]
            by_rider[r] = {
                "count": int(len(s)),
                "share_pct": round(len(s) / len(sub) * 100, 2) if len(sub) else 0.0,
                "mean_min": round(float(s.mean()), 2),
                "median_min": round(float(s.median()), 2),
                "p25_min": round(float(s.quantile(0.25)), 2),
                "p75_min": round(float(s.quantile(0.75)), 2),
                "p90_min": round(float(s.quantile(0.90)), 2),
            }
        return {
            "cohort": label,
            "total_rides": int(len(sub)),
            "pct_of_raw": round(len(sub) / len(df_12m) * 100, 3),
            "overall_mean_min": round(float(sub["ride_duration"].mean()), 2),
            "overall_median_min": round(float(sub["ride_duration"].median()), 2),
            "by_rider": by_rider,
        }

    # Column completeness across full 12-month dataset
    completeness = {}
    for col in [
        "ride_id",
        "rideable_type",
        "started_at",
        "ended_at",
        "start_station_name",
        "start_station_id",
        "end_station_name",
        "end_station_id",
        "start_lat",
        "start_lng",
        "end_lat",
        "end_lng",
        "member_casual",
    ]:
        missing = int(df_12m[col].isna().sum())
        completeness[col] = {
            "missing_count": missing,
            "missing_pct": round(missing / len(df_12m) * 100, 2),
            "complete_pct": round((1 - missing / len(df_12m)) * 100, 2),
        }

    audit = {
        "raw_files_count": len(files),
        "raw_rows_loaded": raw_row_total,
        "duplicate_ride_ids_removed": duplicate_ride_ids,
        "combined_dedup_rows": dedup_total,
        "analysis_window": {"start": START_DATE, "end_exclusive": END_DATE},
        "total_12m_rides": int(len(df_12m)),
        "recorded_unique_days": int(df_12m["started_at"].dt.date.nunique()),
        "first_ride": str(df_12m["started_at"].min()),
        "last_ride": str(df_12m["started_at"].max()),
        "zero_duration_rides": int((df_12m["ride_duration"] == 0).sum()),
        "missing_durations": int(df_12m["ride_duration"].isna().sum()),
        "duration_status_counts": {
            str(k): int(v) for k, v in df_12m["duration_status"].value_counts().items()
        },
        "rideable_types_raw": {
            str(k): int(v) for k, v in df_12m["rideable_type"].value_counts().items()
        },
        "rideable_types_retained": {
            str(k): int(v) for k, v in retained["rideable_type"].value_counts().items()
        },
        "dst_audit": {
            "fall_2025_11_02_hour1_total": int(df_12m["is_dst_fall_hour"].sum()),
            "fall_2025_11_02_negative": int((df_12m["ride_duration"] < 0).sum()),
            "spring_2026_03_08_crossing_2am": int(df_12m["is_dst_spring_cross"].sum()),
            "total_dst_flagged_rides": int(df_12m["is_dst_window"].sum()),
        },
        "column_completeness_12m": completeness,
        "sensitivity_cohorts": [
            cohort_stats(df_12m, "Raw (All 12M Unique)"),
            cohort_stats(retained, "Primary Retained (>1 min to <=24 hrs)"),
            cohort_stats(core_3h, "Core Valid (>1 min to <=3 hrs)"),
            cohort_stats(no_dst, "Primary Excluding DST Transition Hours"),
        ],
    }

    with open(AUDIT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)
    print(f"\nSaved audit JSON -> {AUDIT_JSON_PATH}")

    # Optimize categorical dtypes for compact, fast-loading Parquet
    cat_cols = [
        "rideable_type",
        "member_casual",
        "source_file",
        "duration_status",
        "duration_band",
        "fine_duration_band",
        "year_month",
        "day_of_week",
        "day_type",
        "season",
    ]
    for c in cat_cols:
        df_12m[c] = df_12m[c].astype("category")

    # Drop raw station string columns from the fast analytics Parquet?
    # Keep station_missing flags so we preserve completeness info while keeping Parquet tiny & blazing fast!
    df_12m["has_start_station"] = df_12m["start_station_id"].notna()
    df_12m["has_end_station"] = df_12m["end_station_id"].notna()
    df_12m["has_end_coords"] = df_12m["end_lat"].notna() & df_12m["end_lng"].notna()

    # Keep essential analytics columns (keeps file compact & loads in ~1 sec)
    keep_cols = [
        "ride_id",
        "rideable_type",
        "member_casual",
        "started_at",
        "ended_at",
        "ride_duration",
        "duration_status",
        "duration_band",
        "fine_duration_band",
        "year_month",
        "month_num",
        "day_of_week_num",
        "day_of_week",
        "day_type",
        "hour_of_day",
        "season",
        "is_dst_fall_hour",
        "is_dst_spring_cross",
        "is_dst_window",
        "has_start_station",
        "has_end_station",
        "has_end_coords",
        "source_file",
    ]
    df_out = df_12m[keep_cols]
    df_out.to_parquet(PARQUET_PATH, index=False, compression="zstd")
    size_mb = PARQUET_PATH.stat().st_size / (1024 * 1024)
    print(f"Saved Parquet cache -> {PARQUET_PATH} ({size_mb:.1f} MB) in {time.time() - t0:.1f}s")

    # Print quick sensitivity summary
    print("\n--- Sensitivity Check ---")
    for c in audit["sensitivity_cohorts"]:
        m = c["by_rider"]["member"]
        ca = c["by_rider"]["casual"]
        print(
            f"{c['cohort']:40s} | N={c['total_rides']:9,} ({c['pct_of_raw']:6.2f}%) "
            f"| Member med={m['median_min']:5.2f} mean={m['mean_min']:5.2f} ({m['share_pct']:5.2f}%) "
            f"| Casual med={ca['median_min']:5.2f} mean={ca['mean_min']:5.2f} ({ca['share_pct']:5.2f}%)"
        )


if __name__ == "__main__":
    main()
