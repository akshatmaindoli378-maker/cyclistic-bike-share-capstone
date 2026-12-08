"""
Cyclistic 12-Month Full Behavioral Analysis, Chart Exporter & Tableau Data Builder
===================================================================================
Loads `data/cyclistic_12m_classified.parquet` (Aug 2025 – Jul 2026) and generates:
  1. outputs/analysis_results.json   — single source of truth for reports & dashboard
  2. outputs/tableau_data/*.csv      — clean Tableau-ready extracts (incl. excluded data)
  3. outputs/charts/01..12_*.png     — high-res (220 DPI) presentation charts
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.colors import LogNorm, PowerNorm
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths & Styling Constants (matching notebook navy/amber aesthetic)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARQUET_PATH = PROJECT_ROOT / "data" / "cyclistic_12m_classified.parquet"
AUDIT_JSON_PATH = PROJECT_ROOT / "data" / "dataset_audit_summary.json"
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
TABLEAU_DIR = PROJECT_ROOT / "outputs" / "tableau_data"
RESULTS_JSON_PATH = PROJECT_ROOT / "outputs" / "analysis_results.json"

NAVY = "#174578"
BLUE = "#2B6CB0"
SKY = "#4E87B4"
LIGHT_BLUE = "#90CDF4"
AMBER = "#DD6B20"
ORANGE_LIGHT = "#F6AD55"
CORAL = "#C53030"
PURPLE = "#805AD5"
TEAL = "#2C7A7B"
SLATE_DARK = "#1A202C"
SLATE_MID = "#4A5568"
SLATE_LIGHT = "#CBD5E0"
BG_SOFT = "#F7FAFC"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#A0AEC0",
    "axes.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.dpi": 220,
})

MONTH_ORDER = [
    "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", "2026-01",
    "2026-02", "2026-03", "2026-04", "2026-05", "2026-06", "2026-07",
]
MONTH_LABELS = [
    "Aug '25", "Sep '25", "Oct '25", "Nov '25", "Dec '25", "Jan '26",
    "Feb '26", "Mar '26", "Apr '26", "May '26", "Jun '26", "Jul '26",
]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
FINE_BAND_ORDER = [
    "Negative", "0–1 min", "1–5 min", "5–10 min", "10–15 min", "15–20 min",
    "20–30 min", "30–45 min", "45–60 min", "1–2 hrs", "2–3 hrs", "3–6 hrs",
    "6–12 hrs", "12–24 hrs", "Over 24 hrs",
]
RETAINED_BAND_ORDER = ["1 min–3 hrs", "3–6 hrs", "6–9 hrs", "9–12 hrs", "12–24 hrs"]
ANALYTICAL_BAND_BINS = [1.0, 5.0, 10.0, 15.0, 30.0, 60.0, 180.0, 1440.0]
ANALYTICAL_BAND_LABELS = ["1–5m", "5–10m", "10–15m", "15–30m", "30–60m", "1–3h", "3–24h"]


def save_fig(fig: plt.Figure, filename: str) -> None:
    out = CHARTS_DIR / filename
    fig.savefig(out, dpi=220, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)
    print(f"  Saved chart -> {out.name}")


def main() -> None:
    t0 = time.time()
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    TABLEAU_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading Parquet cache...")
    df = pd.read_parquet(PARQUET_PATH)
    with open(AUDIT_JSON_PATH, "r", encoding="utf-8") as f:
        audit = json.load(f)

    # Ensure clean string/ordering where helpful
    df["year_month"] = pd.Categorical(df["year_month"], categories=MONTH_ORDER, ordered=True)
    df["day_of_week"] = pd.Categorical(df["day_of_week"], categories=DAY_ORDER, ordered=True)
    df["fine_duration_band"] = pd.Categorical(
        df["fine_duration_band"], categories=FINE_BAND_ORDER, ordered=True
    )

    ret = df[df["duration_status"] == "Retained"].copy()
    print(f"Loaded {len(df):,} total rides | {len(ret):,} retained rides in {time.time()-t0:.1f}s")

    # =========================================================================
    # 1. COMPUTE CORE TABLES & INSIGHTS
    # =========================================================================

    # 1A. Duration status by month (bug-fixed!)
    status_cols = ["Retained", "Short ride (<=60 sec)", "Over 24 hours", "Negative duration"]
    monthly_status = (
        df.groupby(["year_month", "duration_status"], observed=False)
        .size()
        .unstack(fill_value=0)
        .reindex(index=MONTH_ORDER, columns=status_cols, fill_value=0)
    )
    monthly_totals = monthly_status[status_cols].sum(axis=1)

    # 1B. Duration status by bike type & rider type (key discovery!)
    status_by_bike = (
        df.groupby(["duration_status", "rideable_type"], observed=False)
        .size()
        .unstack(fill_value=0)
    )
    status_by_rider = (
        df.groupby(["duration_status", "member_casual"], observed=False)
        .size()
        .unstack(fill_value=0)
    )

    # 1C. Overall rider & bike-type comparison (Retained)
    overall_rider = (
        ret.groupby("member_casual", observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p25_min=lambda x: x.quantile(0.25),
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reindex(["member", "casual"])
    )
    overall_rider["share_pct"] = overall_rider["ride_count"] / len(ret) * 100

    rider_bike = (
        ret.groupby(["member_casual", "rideable_type"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    rider_bike["pct_within_rider"] = (
        rider_bike["ride_count"]
        / rider_bike.groupby("member_casual", observed=False)["ride_count"].transform("sum")
        * 100
    )
    rider_bike["pct_of_all_retained"] = rider_bike["ride_count"] / len(ret) * 100

    # 1D. Monthly retained summary (rider & bike splits + duration)
    monthly_ret = (
        ret.groupby(["year_month", "member_casual"], observed=False)["ride_duration"]
        .agg(ride_count="size", mean_min="mean", median_min="median")
        .unstack("member_casual")
        .reindex(MONTH_ORDER)
    )
    monthly_bike = (
        ret.groupby(["year_month", "rideable_type"], observed=False)["ride_duration"]
        .agg(ride_count="size", median_min="median")
        .unstack("rideable_type")
        .reindex(MONTH_ORDER)
    )
    monthly_rider_bike = (
        ret.groupby(["year_month", "member_casual", "rideable_type"], observed=False)
        .size()
        .unstack(["member_casual", "rideable_type"], fill_value=0)
        .reindex(MONTH_ORDER)
    )

    # 1E. Day-of-week & Weekday vs Weekend (Retained)
    dow_summary = (
        ret.groupby(["day_of_week", "member_casual"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p25_min=lambda x: x.quantile(0.25),
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    daytype_summary = (
        ret.groupby(["day_type", "member_casual"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p25_min=lambda x: x.quantile(0.25),
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    # Daily average rides per weekday (261 weekdays) vs weekend day (104 weekend days)
    date_daytypes = (
        ret.groupby(ret["started_at"].dt.date)["day_type"].first().value_counts().to_dict()
    )
    n_weekdays = int(date_daytypes.get("Weekday", 261))
    n_weekends = int(date_daytypes.get("Weekend", 104))
    daytype_summary["days_in_year"] = (
        daytype_summary["day_type"].astype(str).map({"Weekday": n_weekdays, "Weekend": n_weekends}).astype(float)
    )
    daytype_summary["avg_rides_per_day"] = (
        daytype_summary["ride_count"] / daytype_summary["days_in_year"]
    )

    # 1F. Hourly by Day-Type & Rider Type (Retained)
    hourly_dt = (
        ret.groupby(["day_type", "hour_of_day", "member_casual"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    hourly_dt["share_within_group_pct"] = (
        hourly_dt["ride_count"]
        / hourly_dt.groupby(["day_type", "member_casual"], observed=False)["ride_count"].transform("sum")
        * 100
    )
    hourly_dt["avg_rides_per_day_hour"] = hourly_dt["ride_count"] / hourly_dt["day_type"].astype(str).map(
        {"Weekday": n_weekdays, "Weekend": n_weekends}
    ).astype(float)

    # 1G. Analytical duration bands (1–5m .. 3–24h)
    ret["analyt_band"] = pd.cut(
        ret["ride_duration"],
        bins=ANALYTICAL_BAND_BINS,
        labels=ANALYTICAL_BAND_LABELS,
        right=True,
    )
    band_by_rider = (
        ret.groupby(["member_casual", "analyt_band"], observed=False)
        .size()
        .unstack("analyt_band", fill_value=0)
        .reindex(["member", "casual"])
    )
    band_by_rider_pct = band_by_rider.div(band_by_rider.sum(axis=1), axis=0) * 100

    # 1H. Classic Bike Fleet Expansion Dedicated Analysis (Secondary Goal)
    classic = ret[ret["rideable_type"] == "classic_bike"]
    electric = ret[ret["rideable_type"] == "electric_bike"]

    classic_monthly = (
        classic.groupby(["year_month", "member_casual"], observed=False)["ride_duration"]
        .agg(ride_count="size", mean_min="mean", median_min="median")
        .unstack("member_casual")
        .reindex(MONTH_ORDER)
    )
    classic_hourly_dt = (
        classic.groupby(["day_type", "hour_of_day", "member_casual"], observed=False)
        .size()
        .unstack(["day_type", "member_casual"], fill_value=0)
        .reindex(range(24), fill_value=0)
    )
    classic_dow = (
        classic.groupby(["day_of_week", "member_casual"], observed=False)["ride_duration"]
        .agg(ride_count="size", median_min="median")
        .unstack("member_casual")
        .reindex(DAY_ORDER)
    )

    # Station completeness by bike type (explains missingness cleanly!)
    station_by_bike = (
        df.groupby("rideable_type", observed=False)
        .agg(
            total_rides=("ride_id", "size"),
            missing_start_pct=("has_start_station", lambda s: round((1 - s.mean()) * 100, 2)),
            missing_end_pct=("has_end_station", lambda s: round((1 - s.mean()) * 100, 2)),
            missing_end_coords_pct=("has_end_coords", lambda s: round((1 - s.mean()) * 100, 2)),
        )
    )

    # =========================================================================
    # 2. GENERATE ALL 12 HIGH-RES PRESENTATION CHARTS
    # =========================================================================
    print("\nGenerating presentation charts...")

    # --- CHART 01: Monthly Ride Composition & Data Filtering Summary ---
    chart_data = monthly_status[status_cols].T.values
    safe_data = np.where(chart_data == 0, 1, chart_data)
    mosaic = [["H", str(i)] for i in range(len(status_cols))]
    fig, axes = plt.subplot_mosaic(
        mosaic,
        figsize=(16, 6.8),
        width_ratios=[1.35, 1],
        gridspec_kw={"wspace": 0.22, "hspace": 0.40},
    )
    ax_h = axes["H"]
    norm = LogNorm(vmin=safe_data.min(), vmax=safe_data.max())
    im = ax_h.imshow(safe_data, aspect="auto", cmap="Blues", norm=norm)
    threshold = np.sqrt(safe_data.min() * safe_data.max())
    for (i, j), val in np.ndenumerate(chart_data):
        color = "white" if safe_data[i, j] > threshold else "#123B63"
        label = f"{val/1000:.1f}k" if val >= 1000 else f"{val:,}"
        ax_h.text(j, i, label, ha="center", va="center", color=color, fontsize=8.5, fontweight="bold")
    ax_h.set_xticks(range(len(MONTH_LABELS)))
    ax_h.set_xticklabels(MONTH_LABELS, rotation=45, ha="right", fontsize=9)
    ax_h.set_yticks(range(len(status_cols)))
    ax_h.set_yticklabels(status_cols, fontweight="bold", fontsize=9.5)
    ax_h.set_title("Record Volume by Status (Log Gradient)", fontweight="bold", pad=10, color=SLATE_DARK)
    fig.colorbar(im, ax=ax_h, orientation="horizontal", fraction=0.046, pad=0.16, label="Number of Rides (Log Scale)")

    line_colors = [NAVY, AMBER, CORAL, PURPLE]
    for i, (status, l_color) in enumerate(zip(status_cols, line_colors)):
        ax_l = axes[str(i)]
        counts = monthly_status[status].values
        tag = " (Kept)" if status == "Retained" else " (Excluded)"
        ax_l.plot(MONTH_LABELS, counts, marker="o", markersize=4.5, color=l_color, linewidth=2)
        ax_l.fill_between(MONTH_LABELS, counts, color=l_color, alpha=0.14)
        ax_l.set_title(f"{status}{tag}", loc="left", fontsize=9.5, fontweight="bold", color=l_color, pad=3)
        ax_l.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
        ax_l.tick_params(axis="y", labelsize=8)
        ax_l.grid(axis="y", linestyle="--", alpha=0.35)
        ax_l.spines[["top", "right"]].set_visible(False)
        if i < len(status_cols) - 1:
            ax_l.tick_params(axis="x", labelbottom=False, bottom=False)
        else:
            ax_l.set_xticks(range(len(MONTH_LABELS)))
            ax_l.set_xticklabels(MONTH_LABELS, rotation=45, ha="right", fontsize=9)

    retained_pct = len(ret) / len(df) * 100
    fig.suptitle(
        f"Monthly Ride Composition & Data Filtering Summary ({retained_pct:.2f}% Retained of {len(df):,} Unique Rides)",
        fontsize=13.5,
        fontweight="bold",
        color=SLATE_DARK,
        y=0.99,
    )
    save_fig(fig, "01_data_cleaning_composition.png")

    # --- CHART 02: BUG-FIXED Monthly Excluded Rides (Gradient Bars vs TRUE %) ---
    fig, axes = plt.subplots(2, 1, figsize=(14, 7.6), sharex=True)
    configs = [
        ("Short ride (<=60 sec)", "Blues", "#0F2942", 0.5),
        ("Over 24 hours", "Oranges", "#7B341E", 0.5),
    ]
    for ax, (category, cmap_name, line_color, gamma) in zip(axes, configs):
        counts = monthly_status[category].values
        # BUG-FIXED denominator: sum ONLY the 4 mutually exclusive status columns!
        pct_share = (counts / monthly_totals.values) * 100.0
        pnorm = PowerNorm(gamma=gamma, vmin=0, vmax=counts.max())
        cmap = plt.get_cmap(cmap_name)
        bar_colors = [cmap(pnorm(v)) for v in counts]
        bars = ax.bar(MONTH_LABELS, counts, color=bar_colors, edgecolor=SLATE_LIGHT, linewidth=0.6, width=0.62, zorder=2)
        ax.set_title(category, loc="left", fontweight="bold", fontsize=12, color=SLATE_DARK, pad=10)
        ax.set_ylabel("Excluded Ride Count", fontweight="bold", color=SLATE_MID)
        ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
        ax.set_ylim(0, counts.max() * 1.24)
        ax.grid(axis="y", linestyle="--", alpha=0.4, zorder=1)
        ax.spines["top"].set_visible(False)
        for bar, val in zip(bars, counts):
            text_color = "white" if pnorm(val) > 0.55 else SLATE_DARK
            y_pos = val * 0.45 if val > counts.max() * 0.20 else val + (counts.max() * 0.025)
            va = "center" if val > counts.max() * 0.20 else "bottom"
            if va == "bottom":
                text_color = SLATE_DARK
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                y_pos,
                f"{int(val):,}",
                ha="center",
                va=va,
                fontsize=8.5,
                fontweight="bold",
                color=text_color,
                zorder=3,
            )
        ax2 = ax.twinx()
        ax2.plot(MONTH_LABELS, pct_share, color=line_color, marker="o", markersize=6, linewidth=2.4, zorder=4)
        ax2.set_ylabel("Share of All Monthly Rides (%)", fontweight="bold", color=line_color)
        ax2.yaxis.set_major_formatter(ticker.PercentFormatter(decimals=2))
        ax2.set_ylim(0, pct_share.max() * 1.32)
        ax2.spines["top"].set_visible(False)
        for idx, pct in enumerate(pct_share):
            ax2.annotate(
                f"{pct:.2f}%",
                (idx, pct),
                textcoords="offset points",
                xytext=(0, 8),
                ha="center",
                fontsize=8.5,
                fontweight="bold",
                color=line_color,
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.82),
            )
    axes[-1].set_xlabel("Month (Aug 2025 – Jul 2026)", fontweight="bold", labelpad=8)
    plt.xticks(rotation=35, ha="right")
    fig.suptitle(
        "Monthly Excluded Rides: Volume (Gradient Bars) vs. True Anomaly Rate (% of All Monthly Rides)",
        fontweight="bold",
        fontsize=13.5,
        color=SLATE_DARK,
        y=1.01,
    )
    plt.tight_layout()
    save_fig(fig, "02_excluded_rides_audit_fixed.png")

    # --- CHART 03: November 2025 DST & Cleaning Audit (Restored & Fixed) ---
    nov_df = df[df["year_month"] == "2025-11"]
    nov_non_neg_bands = ["0–60 sec", "1 min–3 hrs", "3–6 hrs", "6–9 hrs", "9–12 hrs", "12–24 hrs", "Over 24 hrs"]
    viz3_summary = (
        nov_df[nov_df["ride_duration"] >= 0]["duration_band"]
        .value_counts()
        .reindex(nov_non_neg_bands, fill_value=0)
    )
    viz4_summary = (
        nov_df[nov_df["duration_status"] != "Retained"]["duration_status"]
        .value_counts()
        .reindex(["Short ride (<=60 sec)", "Over 24 hours", "Negative duration"], fill_value=0)
    )
    total_nov = len(nov_df)
    total_excl_nov = int(viz4_summary.sum())

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(13, 7.2), sharex=True, layout="constrained",
        gridspec_kw={"height_ratios": [2.1, 1], "hspace": 0.08},
    )
    shared_xmin, shared_xmax = 10, viz3_summary.max() * 5.8
    bar_colors_nov = [AMBER, NAVY, SKY, SKY, SKY, SKY, AMBER]
    y1 = range(len(viz3_summary))
    bars = ax1.barh(y1, viz3_summary.values, color=bar_colors_nov, height=0.62, zorder=2)
    ax1.set_xscale("log")
    ax1.set_xlim(shared_xmin, shared_xmax)
    ax1.set_yticks(y1)
    ax1.set_yticklabels(viz3_summary.index, fontweight="bold", fontsize=9.5)
    ax1.invert_yaxis()
    ax1.grid(axis="x", linestyle="--", alpha=0.35, zorder=1)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.tick_params(axis="x", which="both", bottom=False)
    for bar, count in zip(bars, viz3_summary.values):
        pct_all = count / total_nov * 100
        ax1.text(count * 1.22, bar.get_y() + bar.get_height() / 2, f"{count:,}  ({pct_all:.2f}%)",
                 va="center", ha="left", fontsize=9, fontweight="bold", color=SLATE_DARK)
    ax1.legend(
        handles=[
            Patch(facecolor=NAVY, label="Core Valid Rides (1 min–3 hrs)"),
            Patch(facecolor=SKY, label="Extended Valid Rides (3–24 hrs)"),
            Patch(facecolor=AMBER, label="Excluded Duration Thresholds"),
        ],
        loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=8.5,
    )
    ax1.set_title("A. Overall Ride Distribution by Duration Band (Non-Negative Rides)", loc="left", fontweight="bold", fontsize=11, pad=8)

    excl_colors = [AMBER, "#D97706", CORAL]
    y2 = range(len(viz4_summary))
    ax2.hlines(y=y2, xmin=shared_xmin, xmax=viz4_summary.values, color=excl_colors, linewidth=3, alpha=0.88, zorder=2)
    ax2.scatter(viz4_summary.values, y2, color=excl_colors, s=95, zorder=3)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(viz4_summary.index, fontweight="bold", fontsize=9.5)
    ax2.set_ylim(-0.6, len(viz4_summary) - 0.4)
    ax2.invert_yaxis()
    ax2.xaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
    ax2.grid(axis="x", linestyle="--", alpha=0.35, zorder=1)
    ax2.spines[["top", "right"]].set_visible(False)
    for idx, count in enumerate(viz4_summary.values):
        pct_excl = count / total_excl_nov * 100
        pct_all = count / total_nov * 100
        ax2.text(count * 1.25, idx, f"{count:,}  ({pct_excl:.1f}% of excluded | {pct_all:.2f}% of Nov)",
                 va="center", ha="left", fontsize=8.5, fontweight="bold", color=SLATE_DARK)
    ax2.set_title(
        f"B. Excluded Records Detail — All 29 Negative Durations Occurred on Nov 2 DST Fall Back ({total_excl_nov:,} Excluded)",
        loc="left", fontweight="bold", fontsize=11, color="#9C4221", pad=8,
    )
    ax2.set_xlabel("Number of Rides (Shared Log Scale)", fontweight="bold", labelpad=8)
    fig.suptitle(f"November 2025 — Ride Duration Distribution & DST Cleaning Audit ({total_nov:,} Total Records)",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK)
    save_fig(fig, "03_nov_dst_audit.png")

    # --- CHART 04: Overall Rider & Bike-Type Comparison (Slide 3) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.6), gridspec_kw={"width_ratios": [1, 1.35], "wspace": 0.28})

    # Left: Donut chart of overall rider share
    counts_r = overall_rider["ride_count"].values
    labels_r = ["Annual Members", "Casual Riders"]
    wedges, _ = ax1.pie(
        counts_r,
        colors=[NAVY, AMBER],
        startangle=90,
        counterclock=False,
        wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2.5),
    )
    ax1.text(0, 0.08, f"{len(ret)/1e6:.2f}M", ha="center", va="center", fontsize=22, fontweight="bold", color=SLATE_DARK)
    ax1.text(0, -0.14, "Retained Rides\n(Aug '25 – Jul '26)", ha="center", va="center", fontsize=9.5, color=SLATE_MID)
    for w, lbl, cnt, pct in zip(wedges, labels_r, counts_r, overall_rider["share_pct"].values):
        ang = (w.theta2 - w.theta1) / 2.0 + w.theta1
        rad = np.deg2rad(ang)
        ha_align = "left" if np.cos(rad) >= 0 else "right"
        x = np.cos(rad) * 1.18 + (0.10 if ha_align == "left" else -0.10)
        y = np.sin(rad) * 1.16
        ax1.annotate(
            f"{lbl}\n{cnt/1e6:.2f}M ({pct:.1f}%)",
            xy=(np.cos(rad) * 0.96, np.sin(rad) * 0.96),
            xytext=(x, y),
            ha=ha_align,
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color=NAVY if "Member" in lbl else "#9C4221",
            arrowprops=dict(arrowstyle="-", color=SLATE_MID, lw=1.0),
        )
    ax1.set_xlim(-1.65, 1.75)
    ax1.set_ylim(-1.35, 1.35)
    ax1.set_title("A. Total Retained Ride Share by Rider Type", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=14)

    # Right: Grouped bar of Rider Type x Bike Type with within-rider % labels
    piv_rb = rider_bike.pivot(index="member_casual", columns="rideable_type", values="ride_count").reindex(["member", "casual"])
    piv_rb_pct = rider_bike.pivot(index="member_casual", columns="rideable_type", values="pct_within_rider").reindex(["member", "casual"])
    x = np.arange(2)
    w = 0.34
    b1 = ax2.bar(x - w / 2, piv_rb["electric_bike"].values / 1e6, width=w, color=BLUE, label="Electric Bike (67.9% overall)", zorder=3)
    b2 = ax2.bar(x + w / 2, piv_rb["classic_bike"].values / 1e6, width=w, color=TEAL, label="Classic Bike (32.1% overall)", zorder=3)
    for bars_grp, col in [(b1, "electric_bike"), (b2, "classic_bike")]:
        for idx, bar in enumerate(bars_grp):
            val_m = bar.get_height()
            pct_in = piv_rb_pct[col].iloc[idx]
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                val_m + 0.06,
                f"{val_m:.2f}M\n({pct_in:.1f}%)",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color=SLATE_DARK,
            )
    ax2.set_xticks(x)
    ax2.set_xticklabels(["Annual Members", "Casual Riders"], fontweight="bold", fontsize=10.5)
    ax2.set_ylabel("Retained Rides (Millions)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylim(0, piv_rb.values.max() / 1e6 * 1.25)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=9.5, loc="upper right")
    ax2.set_title("B. Bike-Type Preference by Rider Category", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=14)

    fig.suptitle("Overall Rider & Bike-Type Composition (5,871,711 Retained Rides)", fontsize=14, fontweight="bold", color=SLATE_DARK, y=1.02)
    save_fig(fig, "04_overall_rider_and_bike_split.png")

    # --- CHART 05: Hourly Usage Patterns Split by Weekday vs. Weekend (Slide 4) ---
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.6), sharey=True, gridspec_kw={"wspace": 0.12})
    for ax, dt_name in zip(axes, ["Weekday", "Weekend"]):
        sub = hourly_dt[hourly_dt["day_type"] == dt_name]
        for r_type, color, lbl in [("member", NAVY, "Annual Members"), ("casual", AMBER, "Casual Riders")]:
            rs = sub[sub["member_casual"] == r_type].sort_values("hour_of_day")
            ax.plot(rs["hour_of_day"], rs["avg_rides_per_day_hour"], marker="o", markersize=4.5, linewidth=2.5, color=color, label=lbl)
            ax.fill_between(rs["hour_of_day"], rs["avg_rides_per_day_hour"], color=color, alpha=0.10)
        if dt_name == "Weekday":
            ax.axvspan(7, 9, color=NAVY, alpha=0.07, label="Commute Rush (7–9 AM, 4–6 PM)")
            ax.axvspan(16, 18, color=NAVY, alpha=0.07)
            # Annotate peak commute
            m_wd = sub[sub["member_casual"] == "member"].set_index("hour_of_day")["avg_rides_per_day_hour"]
            ax.annotate(f"AM Peak: {m_wd.loc[8]:,.0f}/hr", xy=(8, m_wd.loc[8]), xytext=(2.2, m_wd.loc[8] * 1.12),
                        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2), fontsize=8.5, fontweight="bold", color=NAVY)
            ax.annotate(f"PM Peak: {m_wd.loc[17]:,.0f}/hr", xy=(17, m_wd.loc[17]), xytext=(11.3, m_wd.loc[17] * 0.96),
                        arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.2), fontsize=8.5, fontweight="bold", color=NAVY)
        else:
            ax.axvspan(11, 17, color=AMBER, alpha=0.08, label="Leisure Window (11 AM–5 PM)")
            c_we = sub[sub["member_casual"] == "casual"].set_index("hour_of_day")["avg_rides_per_day_hour"]
            pk_h = int(c_we.idxmax())
            ax.annotate(f"Casual Peak ({pk_h}:00): {c_we.loc[pk_h]:,.0f}/hr", xy=(pk_h, c_we.loc[pk_h]),
                        xytext=(pk_h - 6.5, c_we.loc[pk_h] * 1.12),
                        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2), fontsize=8.5, fontweight="bold", color="#9C4221")
        ax.set_title(f"{dt_name}s (Avg Rides per Hour per Day)", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)
        ax.set_xlabel("Hour of Day (0–23)", fontweight="bold", color=SLATE_MID)
        ax.set_xticks(range(0, 24, 2))
        ax.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
        ax.grid(True, linestyle="--", alpha=0.32)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper left")
    axes[0].set_ylabel("Average Rides per Hour (Daily Normalized)", fontweight="bold", color=SLATE_MID)
    fig.suptitle("Hourly Usage Profiles: Members Commute on Weekdays vs. Casuals Peak on Weekend Afternoons",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "05_hourly_patterns_by_daytype.png")

    # --- CHART 06: Day-of-Week Volume, Casual Share & Median Duration (Slide 4) ---
    piv_dow_cnt = dow_summary.pivot(index="day_of_week", columns="member_casual", values="ride_count").reindex(DAY_ORDER)
    piv_dow_med = dow_summary.pivot(index="day_of_week", columns="member_casual", values="median_min").reindex(DAY_ORDER)
    casual_dow_pct = piv_dow_cnt["casual"] / (piv_dow_cnt["member"] + piv_dow_cnt["casual"]) * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={"wspace": 0.28})
    x = np.arange(7)
    w = 0.36
    ax1.bar(x - w / 2, piv_dow_cnt["member"].values / 1000, width=w, color=NAVY, label="Annual Members", zorder=3)
    ax1.bar(x + w / 2, piv_dow_cnt["casual"].values / 1000, width=w, color=AMBER, label="Casual Riders", zorder=3)
    ax1.set_xticks(x)
    ax1.set_xticklabels(DAY_SHORT, fontweight="bold")
    ax1.set_ylabel("Total Annual Rides (Thousands)", fontweight="bold", color=SLATE_MID)
    ax1.set_ylim(0, piv_dow_cnt.values.max() / 1000 * 1.24)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax1.spines["top"].set_visible(False)
    ax1_t = ax1.twinx()
    ax1_t.plot(x, casual_dow_pct.values, color=CORAL, marker="D", markersize=5.5, linewidth=2.2, label="Casual Share (%)", zorder=4)
    ax1_t.set_ylabel("Casual Rider Share (%)", fontweight="bold", color=CORAL)
    ax1_t.set_ylim(0, 62)
    ax1_t.spines["top"].set_visible(False)
    for idx, pct in enumerate(casual_dow_pct.values):
        ax1_t.annotate(f"{pct:.1f}%", (idx, pct), textcoords="offset points", xytext=(0, 9),
                       ha="center", fontsize=8.3, fontweight="bold", color=CORAL,
                       bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.88))
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax1_t.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="white", fontsize=8.5)
    ax1.set_title("A. Ride Volume & Casual Share by Day of Week", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    # Right: Median Duration by Day of Week
    ax2.plot(DAY_SHORT, piv_dow_med["casual"].values, marker="o", markersize=7, linewidth=2.6, color=AMBER, label="Casual Riders (Median)")
    ax2.plot(DAY_SHORT, piv_dow_med["member"].values, marker="s", markersize=6.5, linewidth=2.6, color=NAVY, label="Annual Members (Median)")
    ax2.fill_between(DAY_SHORT, piv_dow_med["member"].values, piv_dow_med["casual"].values, color=AMBER, alpha=0.10)
    for idx, (cm, mm) in enumerate(zip(piv_dow_med["casual"].values, piv_dow_med["member"].values)):
        ax2.annotate(f"{cm:.1f}m", (idx, cm), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, fontweight="bold", color="#9C4221")
        ax2.annotate(f"{mm:.1f}m", (idx, mm), textcoords="offset points", xytext=(0, -15), ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax2.axvspan(4.6, 6.4, color=AMBER, alpha=0.07, label="Weekend Leisure Surge")
    ax2.set_ylabel("Median Ride Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylim(5, piv_dow_med["casual"].max() * 1.22)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper left")
    ax2.set_title("B. Median Ride Duration Across the Week", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    fig.suptitle("Weekly Behavior: Casual Daily Pace Surges +52% on Weekends with Longer Leisure Trips",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "06_weekly_day_of_week_patterns.png")

    # --- CHART 07: Monthly Seasonality & Rider Share Shift (Slide 5 — Retained Dataset) ---
    m_mem = monthly_ret[("ride_count", "member")].values
    m_cas = monthly_ret[("ride_count", "casual")].values
    m_tot = m_mem + m_cas
    m_mem_pct = m_mem / m_tot * 100
    m_cas_pct = m_cas / m_tot * 100

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.6), sharex=True, gridspec_kw={"height_ratios": [1.35, 1], "hspace": 0.18})
    x = np.arange(len(MONTH_LABELS))
    ax1.bar(x, m_mem / 1000, color=NAVY, width=0.62, label="Annual Members", zorder=3)
    ax1.bar(x, m_cas / 1000, bottom=m_mem / 1000, color=AMBER, width=0.62, label="Casual Riders", zorder=3)
    for idx, tot in enumerate(m_tot):
        ax1.text(idx, tot / 1000 + 16, f"{tot/1000:.0f}k", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=SLATE_DARK)
    ax1.set_ylabel("Retained Rides (Thousands)", fontweight="bold", color=SLATE_MID)
    ax1.set_ylim(0, m_tot.max() / 1000 * 1.18)
    ax1.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", fontsize=9.5, loc="upper center", ncol=2)
    ax1.set_title("A. Monthly Retained Ride Volume by Rider Type (Peak Jul '26 vs. Winter Trough Jan '26)",
                  loc="left", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=8)

    # Bottom: 100% stacked bar
    ax2.bar(x, m_cas_pct, color=AMBER, width=0.62, label="Casual Share (%)", zorder=3)
    ax2.bar(x, m_mem_pct, bottom=m_cas_pct, color=NAVY, width=0.62, label="Member Share (%)", zorder=3)
    for idx, (cp, mp) in enumerate(zip(m_cas_pct, m_mem_pct)):
        ax2.text(idx, cp / 2, f"{cp:.1f}%", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")
        ax2.text(idx, cp + mp / 2, f"{mp:.1f}%", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")
    ax2.set_ylabel("Share of Monthly Rides (%)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylim(0, 106)
    ax2.set_xticks(x)
    ax2.set_xticklabels(MONTH_LABELS, rotation=30, ha="right", fontweight="bold")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.set_title("B. Monthly Rider Composition Shift (Member Share Peaks at 82.2% in Winter)",
                  loc="left", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=8)

    fig.suptitle("12-Month Seasonality (Retained Dataset): Casual Rides Drop 93% Below Peak in Winter vs. 78% for Members",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=0.99)
    save_fig(fig, "07_monthly_seasonality_rider_share.png")

    # --- CHART 08: Electric vs. Classic Bike Monthly Trends & Share (Slide 5) ---
    b_elec = monthly_bike[("ride_count", "electric_bike")].values
    b_clas = monthly_bike[("ride_count", "classic_bike")].values
    b_tot = b_elec + b_clas
    elec_pct = b_elec / b_tot * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={"wspace": 0.25})
    ax1.plot(MONTH_LABELS, b_elec / 1000, marker="o", linewidth=2.6, color=BLUE, label="Electric Bike")
    ax1.plot(MONTH_LABELS, b_clas / 1000, marker="s", linewidth=2.6, color=TEAL, label="Classic Bike")
    ax1.fill_between(MONTH_LABELS, b_elec / 1000, color=BLUE, alpha=0.10)
    ax1.fill_between(MONTH_LABELS, b_clas / 1000, color=TEAL, alpha=0.12)
    ax1.set_ylabel("Monthly Retained Rides (Thousands)", fontweight="bold", color=SLATE_MID)
    ax1.set_xticks(range(len(MONTH_LABELS)))
    ax1.set_xticklabels(MONTH_LABELS, rotation=40, ha="right", fontsize=9)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", fontsize=9.5, loc="upper center")
    ax1.set_title("A. Monthly Volume: Electric vs. Classic Bikes", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    # Right: Electric share % by rider type across months
    mem_e = monthly_rider_bike[("member", "electric_bike")].values
    mem_c = monthly_rider_bike[("member", "classic_bike")].values
    cas_e = monthly_rider_bike[("casual", "electric_bike")].values
    cas_c = monthly_rider_bike[("casual", "classic_bike")].values
    mem_epct = mem_e / (mem_e + mem_c) * 100
    cas_epct = cas_e / (cas_e + cas_c) * 100

    ax2.plot(MONTH_LABELS, mem_epct, marker="o", linewidth=2.5, color=NAVY, label="Members — Electric Share (%)")
    ax2.plot(MONTH_LABELS, cas_epct, marker="s", linewidth=2.5, color=AMBER, label="Casuals — Electric Share (%)")
    ax2.plot(MONTH_LABELS, elec_pct, linestyle="--", linewidth=1.8, color=SLATE_MID, label="Overall Electric Share (%)")
    for idx in [0, 5, 11]:
        ax2.annotate(f"{cas_epct[idx]:.1f}%", (idx, cas_epct[idx]), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8.5, fontweight="bold", color="#9C4221")
        ax2.annotate(f"{mem_epct[idx]:.1f}%", (idx, mem_epct[idx]), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Electric Bike Share of Rides (%)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylim(50, 85)
    ax2.set_xticks(range(len(MONTH_LABELS)))
    ax2.set_xticklabels(MONTH_LABELS, rotation=40, ha="right", fontsize=9)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=8.5, loc="lower left")
    ax2.set_title("B. Electric Bike Preference Rises in Cold Months", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    fig.suptitle("Bike-Type Seasonality: Electric Bikes Dominate Year-Round (68%), Classic Bikes Surge in Summer",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "08_bike_type_seasonality.png")

    # --- CHART 09: Ride Duration Comparisons & Duration Bands (Slide 6) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.8), gridspec_kw={"width_ratios": [1.15, 1.25], "wspace": 0.25})

    # Left: Percentile dumbbell/bar plot (p25, Median, p75, Mean, p90) across Member/Casual x Weekday/Weekend
    groups = [
        ("Member\nWeekday", "Weekday", "member", NAVY),
        ("Member\nWeekend", "Weekend", "member", BLUE),
        ("Casual\nWeekday", "Weekday", "casual", ORANGE_LIGHT),
        ("Casual\nWeekend", "Weekend", "casual", AMBER),
    ]
    dt_idx = daytype_summary.set_index(["day_type", "member_casual"])
    y_pos = np.arange(len(groups))
    for i, (lbl, dt_k, r_k, col) in enumerate(groups):
        row = dt_idx.loc[(dt_k, r_k)]
        # IQR thick bar (p25 to p75)
        ax1.hlines(i, row["p25_min"], row["p75_min"], color=col, linewidth=12, alpha=0.85, zorder=2)
        # Whisker to p90
        ax1.hlines(i, row["p75_min"], row["p90_min"], color=col, linewidth=2.2, linestyle="--", alpha=0.75, zorder=1)
        # Median marker
        ax1.scatter(row["median_min"], i, color="white", edgecolor=SLATE_DARK, s=75, linewidth=2, zorder=4)
        # Mean diamond
        ax1.scatter(row["mean_min"], i, color=CORAL, marker="D", s=60, zorder=5)
        # p90 dot
        ax1.scatter(row["p90_min"], i, color=col, s=35, zorder=3)
        ax1.text(row["median_min"], i - 0.28, f"Med: {row['median_min']:.1f}m", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=SLATE_DARK)
        ax1.text(row["p90_min"] + 0.9, i, f"p90: {row['p90_min']:.1f}m", ha="left", va="center", fontsize=8.5, fontweight="bold", color=SLATE_MID)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([g[0] for g in groups], fontweight="bold", fontsize=9.5)
    ax1.set_ylim(3.55, -0.72)
    ax1.set_xlim(0, 56)
    ax1.set_xlabel("Ride Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(
        handles=[
            Patch(facecolor=NAVY, alpha=0.85, label="IQR (25th–75th Percentile)"),
            plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=SLATE_DARK, markeredgewidth=2, markersize=8, label="Median (50th)"),
            plt.Line2D([0], [0], marker="D", color="w", markerfacecolor=CORAL, markersize=7, label="Mean (Pulled Right by Tail)"),
            plt.Line2D([0], [0], color=SLATE_MID, linestyle="--", linewidth=2, label="Tail to 90th Percentile"),
        ],
        loc="upper right", frameon=True, facecolor="white", fontsize=8,
    )
    ax1.set_title("A. Duration Spread (IQR, Median, Mean & p90)", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    # Right: Duration Band Distribution (% of each rider type)
    xb = np.arange(len(ANALYTICAL_BAND_LABELS))
    wb = 0.38
    m_bpct = band_by_rider_pct.loc["member"].values
    c_bpct = band_by_rider_pct.loc["casual"].values
    ax2.bar(xb - wb / 2, m_bpct, width=wb, color=NAVY, label="Annual Members", zorder=3)
    ax2.bar(xb + wb / 2, c_bpct, width=wb, color=AMBER, label="Casual Riders", zorder=3)
    for idx, (mv, cv) in enumerate(zip(m_bpct, c_bpct)):
        ax2.text(idx - wb / 2 - 0.04, mv + 0.6, f"{mv:.1f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=NAVY)
        ax2.text(idx + wb / 2 + 0.04, cv + 0.6, f"{cv:.1f}%", ha="center", va="bottom", fontsize=7.2, fontweight="bold", color="#9C4221")
    ax2.set_xticks(xb)
    ax2.set_xticklabels(ANALYTICAL_BAND_LABELS, fontweight="bold", fontsize=9)
    ax2.set_ylabel("Share of Rider Group (%)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylim(0, max(m_bpct.max(), c_bpct.max()) * 1.18)
    ax2.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=9, loc="upper right")
    ax2.set_title("B. Share of Rides by Duration Band", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    fig.suptitle("Ride Duration Comparisons: Casual Trips Are 31% Longer at Median (11.5 vs. 8.8 min) with Heavy Long-Tail",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "09_duration_distribution_and_bands.png")

    # --- CHART 10: Hourly Median Duration & Weekend Lift (Scaling User's Aug Prototype to 12M) ---
    piv_hmed = hourly_dt.pivot(index="hour_of_day", columns=["day_type", "member_casual"], values="median_min").reindex(range(24))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.5), gridspec_kw={"wspace": 0.22})

    ax1.plot(range(24), piv_hmed[("Weekend", "casual")], marker="o", markersize=4.5, linewidth=2.5, color=AMBER, label="Casual — Weekend")
    ax1.plot(range(24), piv_hmed[("Weekday", "casual")], marker="o", markersize=4, linewidth=2.0, linestyle="--", color=ORANGE_LIGHT, label="Casual — Weekday")
    ax1.plot(range(24), piv_hmed[("Weekend", "member")], marker="s", markersize=4.5, linewidth=2.5, color=NAVY, label="Member — Weekend")
    ax1.plot(range(24), piv_hmed[("Weekday", "member")], marker="s", markersize=4, linewidth=2.0, linestyle="--", color=SKY, label="Member — Weekday")
    ax1.set_title("A. Hourly Median Duration: Weekday vs. Weekend", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)
    ax1.set_xlabel("Hour of Day (0–23)", fontweight="bold", color=SLATE_MID)
    ax1.set_ylabel("Median Ride Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax1.set_xticks(range(0, 24, 2))
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper left")

    # Right: Weekend minus Weekday median delta (minutes)
    cas_delta = piv_hmed[("Weekend", "casual")] - piv_hmed[("Weekday", "casual")]
    mem_delta = piv_hmed[("Weekend", "member")] - piv_hmed[("Weekday", "member")]
    xh = np.arange(24)
    ax2.bar(xh - 0.2, cas_delta.values, width=0.4, color=AMBER, label="Casual (Weekend − Weekday)", zorder=3)
    ax2.bar(xh + 0.2, mem_delta.values, width=0.4, color=NAVY, label="Member (Weekend − Weekday)", zorder=3)
    ax2.axhline(0, color=SLATE_DARK, linewidth=0.9)
    ax2.set_title("B. Weekend Duration Lift Over Weekdays (Minutes)", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)
    ax2.set_xlabel("Hour of Day (0–23)", fontweight="bold", color=SLATE_MID)
    ax2.set_ylabel("Δ Median Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax2.set_xticks(range(0, 24, 2))
    ax2.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper right")

    fig.suptitle("12-Month Hourly Duration Dynamics: Casual Leisure Rides Stretch Midday & Weekends While Members Stay Consistent",
                 fontsize=13.2, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "10_hourly_duration_delta.png")

    # --- CHART 11: Sensitivity Analysis (4 Cohorts) + Excluded Rides by Bike Type (Slide 7) ---
    cohorts = audit["sensitivity_cohorts"]
    c_labels = ["Raw\n(6.04M)", "Primary\n1m–24h\n(5.87M)", "Core\n1m–3h\n(5.86M)", "No DST\nHours\n(5.87M)"]
    m_means = [c["by_rider"]["member"]["mean_min"] for c in cohorts]
    m_meds = [c["by_rider"]["member"]["median_min"] for c in cohorts]
    ca_means = [c["by_rider"]["casual"]["mean_min"] for c in cohorts]
    ca_meds = [c["by_rider"]["casual"]["median_min"] for c in cohorts]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.6), gridspec_kw={"width_ratios": [1.3, 1], "wspace": 0.28})
    xc = np.arange(len(c_labels))
    ax1.plot(xc, ca_means, marker="D", markersize=7, linewidth=2.4, linestyle="--", color=CORAL, label="Casual Mean (Tail-Sensitive: −17.3%)")
    ax1.plot(xc, ca_meds, marker="o", markersize=7, linewidth=2.6, color=AMBER, label="Casual Median (Stable: 11.1–11.5m)")
    ax1.plot(xc, m_means, marker="D", markersize=6.5, linewidth=2.2, linestyle="--", color=SKY, label="Member Mean (11.8–12.4m)")
    ax1.plot(xc, m_meds, marker="s", markersize=7, linewidth=2.6, color=NAVY, label="Member Median (Stable: 8.6–8.8m)")
    for idx in range(len(c_labels)):
        ax1.annotate(f"{ca_means[idx]:.2f}", (idx, ca_means[idx]), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, fontweight="bold", color=CORAL)
        ax1.annotate(f"{ca_meds[idx]:.2f}", (idx, ca_meds[idx]), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8.5, fontweight="bold", color="#9C4221")
        ax1.annotate(f"{m_meds[idx]:.2f}", (idx, m_meds[idx]), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax1.set_xticks(xc)
    ax1.set_xticklabels(c_labels, fontweight="bold", fontsize=9)
    ax1.set_ylabel("Ride Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax1.set_ylim(5, 25.5)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", fontsize=8.2, loc="upper right")
    ax1.set_title("A. 4-Cohort Sensitivity: Medians Hold Steady, Means Shift", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    # Right: Excluded categories split by Bike Type (huge structural insight!)
    excl_cats = ["Short ride (<=60 sec)", "Over 24 hours", "Negative duration"]
    e_elec = [int(status_by_bike.loc[k, "electric_bike"]) for k in excl_cats]
    e_clas = [int(status_by_bike.loc[k, "classic_bike"]) for k in excl_cats]
    e_tot = [a + b for a, b in zip(e_elec, e_clas)]
    e_elec_pct = [a / t * 100 if t else 0 for a, t in zip(e_elec, e_tot)]
    e_clas_pct = [b / t * 100 if t else 0 for b, t in zip(e_clas, e_tot)]

    ye = np.arange(len(excl_cats))
    ax2.barh(ye, e_elec_pct, color=BLUE, height=0.52, label="Electric Bike")
    ax2.barh(ye, e_clas_pct, left=e_elec_pct, color=TEAL, height=0.52, label="Classic Bike")
    for idx, (ep, cp, ee, cc) in enumerate(zip(e_elec_pct, e_clas_pct, e_elec, e_clas)):
        if ep >= 12:
            ax2.text(ep / 2, idx, f"{ep:.1f}%\n({ee:,})", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")
        if cp >= 12:
            ax2.text(ep + cp / 2, idx, f"{cp:.1f}%\n({cc:,})", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")
    ax2.set_yticks(ye)
    ax2.set_yticklabels(["Short Rides\n(≤60 sec)\nN=160,903", "Over 24 hrs\n(>1,440m)\nN=5,335", "Negative\n(Nov 2 DST)\nN=29"], fontweight="bold", fontsize=9)
    ax2.set_ylim(2.85, -0.55)
    ax2.set_xlabel("Share of Excluded Category (%)", fontweight="bold", color=SLATE_MID)
    ax2.set_xlim(0, 102)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", fontsize=9, loc="lower right", ncol=2)
    ax2.set_title("B. Excluded Anomalies Split by Bike Type", fontweight="bold", fontsize=11.5, color=SLATE_DARK, pad=10)

    fig.suptitle("Data Sensitivity & Structural Diagnostics: Why Medians Matter & Where Anomalies Originate",
                 fontsize=13.5, fontweight="bold", color=SLATE_DARK, y=1.01)
    save_fig(fig, "11_sensitivity_and_limitations.png")

    # --- CHART 12: Secondary Goal — Classic Bike Fleet Expansion Insights ---
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 9.2), gridspec_kw={"wspace": 0.24, "hspace": 0.34})

    # Panel A: Classic Bike Monthly Demand by Rider Type
    ax = axes[0, 0]
    cm_mem = classic_monthly[("ride_count", "member")].values / 1000
    cm_cas = classic_monthly[("ride_count", "casual")].values / 1000
    ax.bar(MONTH_LABELS, cm_mem, color=NAVY, width=0.62, label="Member Classic Rides", zorder=3)
    ax.bar(MONTH_LABELS, cm_cas, bottom=cm_mem, color=TEAL, width=0.62, label="Casual Classic Rides", zorder=3)
    for idx, tot in enumerate(cm_mem + cm_cas):
        ax.text(idx, tot + 5, f"{tot:.0f}k", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=SLATE_DARK)
    ax.set_ylabel("Classic Rides (Thousands)", fontweight="bold", color=SLATE_MID)
    ax.set_ylim(0, (cm_mem + cm_cas).max() * 1.18)
    ax.set_xticks(range(len(MONTH_LABELS)))
    ax.set_xticklabels(MONTH_LABELS, rotation=40, ha="right", fontsize=8.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=True, facecolor="white", fontsize=8.5)
    ax.set_title("A. Classic Bike Monthly Demand (Strong May–Oct Surge)", fontweight="bold", fontsize=11, color=SLATE_DARK, pad=8)

    # Panel B: Classic Bike Daily-Normalized Hourly Demand (Weekday vs Weekend)
    ax = axes[0, 1]
    c_wd_m = classic_hourly_dt[("Weekday", "member")].values / n_weekdays
    c_wd_c = classic_hourly_dt[("Weekday", "casual")].values / n_weekdays
    c_we_m = classic_hourly_dt[("Weekend", "member")].values / n_weekends
    c_we_c = classic_hourly_dt[("Weekend", "casual")].values / n_weekends
    ax.plot(range(24), c_wd_m + c_wd_c, marker="o", markersize=4, linewidth=2.5, color=NAVY, label="Weekday Total Classic/hr")
    ax.plot(range(24), c_we_m + c_we_c, marker="s", markersize=4, linewidth=2.5, color=TEAL, label="Weekend Total Classic/hr")
    ax.plot(range(24), c_we_c, linestyle="--", linewidth=1.8, color=AMBER, label="Weekend Casual Classic/hr")
    ax.axvspan(15, 19, color=NAVY, alpha=0.07, label="Peak Dock Rebalancing (3–7 PM)")
    ax.set_xlabel("Hour of Day (0–23)", fontweight="bold", color=SLATE_MID)
    ax.set_ylabel("Avg Classic Rides per Hour", fontweight="bold", color=SLATE_MID)
    ax.set_xticks(range(0, 24, 2))
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=True, facecolor="white", fontsize=8, loc="upper left")
    ax.set_title("B. Classic Bike Hourly Capacity Peaks (Weekday vs. Weekend)", fontweight="bold", fontsize=11, color=SLATE_DARK, pad=8)

    # Panel C: Classic vs. Electric Bike Median Duration by Rider Type (Fleet Turnaround Time!)
    ax = axes[1, 0]
    rb_idx = rider_bike.set_index(["member_casual", "rideable_type"])
    cats_c = ["Member\nClassic", "Member\nElectric", "Casual\nClassic", "Casual\nElectric"]
    meds_c = [
        rb_idx.loc[("member", "classic_bike"), "median_min"],
        rb_idx.loc[("member", "electric_bike"), "median_min"],
        rb_idx.loc[("casual", "classic_bike"), "median_min"],
        rb_idx.loc[("casual", "electric_bike"), "median_min"],
    ]
    p90s_c = [
        rb_idx.loc[("member", "classic_bike"), "p90_min"],
        rb_idx.loc[("member", "electric_bike"), "p90_min"],
        rb_idx.loc[("casual", "classic_bike"), "p90_min"],
        rb_idx.loc[("casual", "electric_bike"), "p90_min"],
    ]
    xc3 = np.arange(4)
    w3 = 0.36
    ax.bar(xc3 - w3 / 2, meds_c, width=w3, color=[TEAL, BLUE, TEAL, BLUE], label="Median Duration (min)", zorder=3)
    ax.bar(xc3 + w3 / 2, p90s_c, width=w3, color=[NAVY, SKY, AMBER, ORANGE_LIGHT], alpha=0.85, label="90th Percentile (min)", zorder=3)
    for idx, (m_v, p_v) in enumerate(zip(meds_c, p90s_c)):
        ax.text(idx - w3 / 2, m_v + 0.9, f"{m_v:.1f}m", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=SLATE_DARK)
        ax.text(idx + w3 / 2, p_v + 0.9, f"{p_v:.1f}m", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=SLATE_DARK)
    ax.set_xticks(xc3)
    ax.set_xticklabels(cats_c, fontweight="bold", fontsize=9)
    ax.set_ylabel("Duration (Minutes)", fontweight="bold", color=SLATE_MID)
    ax.set_ylim(0, max(p90s_c) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=True, facecolor="white", fontsize=8.5, loc="upper left")
    ax.set_title("C. Fleet Tie-Up Time: Classic Bikes Held Significantly Longer", fontweight="bold", fontsize=11, color=SLATE_DARK, pad=8)

    # Panel D: Classic Bike Day-of-Week Share & Volume
    ax = axes[1, 1]
    cd_m = classic_dow[("ride_count", "member")].values / 1000
    cd_c = classic_dow[("ride_count", "casual")].values / 1000
    cd_cpct = cd_c / (cd_m + cd_c) * 100
    xd = np.arange(7)
    ax.bar(xd - 0.18, cd_m, width=0.36, color=NAVY, label="Member Classic Rides", zorder=3)
    ax.bar(xd + 0.18, cd_c, width=0.36, color=TEAL, label="Casual Classic Rides", zorder=3)
    ax.set_xticks(xd)
    ax.set_xticklabels(DAY_SHORT, fontweight="bold")
    ax.set_ylabel("Annual Classic Rides (Thousands)", fontweight="bold", color=SLATE_MID)
    ax.set_ylim(0, max(cd_m.max(), cd_c.max()) * 1.38)
    ax.grid(axis="y", linestyle="--", alpha=0.35, zorder=1)
    ax.spines["top"].set_visible(False)
    ax_d2 = ax.twinx()
    ax_d2.plot(xd, cd_cpct, color=AMBER, marker="D", markersize=5.5, linewidth=2.2, label="Casual Share of Classic (%)", zorder=4)
    ax_d2.set_ylabel("Casual Share (%)", fontweight="bold", color="#9C4221")
    ax_d2.set_ylim(0, 68)
    ax_d2.spines["top"].set_visible(False)
    for idx, pct in enumerate(cd_cpct):
        ax_d2.annotate(f"{pct:.1f}%", (idx, pct), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=8, fontweight="bold", color="#9C4221",
                       bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.88))
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax_d2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="white", fontsize=8)
    ax.set_title("D. Classic Bike Demand by Day of Week (Weekend Casual Flip)", fontweight="bold", fontsize=11, color=SLATE_DARK, pad=8)

    fig.suptitle("Secondary Lens — Classic Bike Fleet Expansion Analysis (1,885,891 Retained Classic Rides | 32.1% of Fleet)",
                 fontsize=14, fontweight="bold", color=SLATE_DARK, y=0.98)
    save_fig(fig, "12_classic_bike_fleet_expansion.png")

    # =========================================================================
    # 3. EXPORT TABLEAU-READY CSV EXTRACTS
    # =========================================================================
    print("\nExporting Tableau-ready CSV extracts...")

    # 3A. Master Multi-Dimensional Cube (includes ALL 6.04M rides + excluded flag!)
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
    cube["duration_sum_min"] = cube["duration_sum_min"].round(2)
    cube.to_csv(TABLEAU_DIR / "tableau_master_cube.csv", index=False)
    print(f"  Saved tableau_master_cube.csv ({len(cube):,} rows — covers all {int(cube['ride_count'].sum()):,} rides)")

    # 3B. Monthly summary CSV (retained + excluded)
    m_rows = []
    for ym, lbl in zip(MONTH_ORDER, MONTH_LABELS):
        ret_m = int(monthly_ret.loc[ym, ("ride_count", "member")])
        ret_c = int(monthly_ret.loc[ym, ("ride_count", "casual")])
        ret_t = ret_m + ret_c
        raw_t = int(monthly_totals.loc[ym])
        m_rows.append({
            "year_month": ym,
            "month_label": lbl,
            "raw_total_rides": raw_t,
            "retained_rides": ret_t,
            "short_rides_le_60s": int(monthly_status.loc[ym, "Short ride (<=60 sec)"]),
            "over_24h_rides": int(monthly_status.loc[ym, "Over 24 hours"]),
            "negative_dst_rides": int(monthly_status.loc[ym, "Negative duration"]),
            "short_pct_of_raw": round(monthly_status.loc[ym, "Short ride (<=60 sec)"] / raw_t * 100, 2),
            "over_24h_pct_of_raw": round(monthly_status.loc[ym, "Over 24 hours"] / raw_t * 100, 3),
            "retained_member_rides": ret_m,
            "retained_casual_rides": ret_c,
            "member_share_pct": round(ret_m / ret_t * 100, 2),
            "casual_share_pct": round(ret_c / ret_t * 100, 2),
            "member_median_min": round(float(monthly_ret.loc[ym, ("median_min", "member")]), 2),
            "casual_median_min": round(float(monthly_ret.loc[ym, ("median_min", "casual")]), 2),
            "member_mean_min": round(float(monthly_ret.loc[ym, ("mean_min", "member")]), 2),
            "casual_mean_min": round(float(monthly_ret.loc[ym, ("mean_min", "casual")]), 2),
            "electric_bike_rides": int(monthly_bike.loc[ym, ("ride_count", "electric_bike")]),
            "classic_bike_rides": int(monthly_bike.loc[ym, ("ride_count", "classic_bike")]),
            "electric_share_pct": round(monthly_bike.loc[ym, ("ride_count", "electric_bike")] / ret_t * 100, 2),
            "classic_member_rides": int(monthly_rider_bike.loc[ym, ("member", "classic_bike")]),
            "classic_casual_rides": int(monthly_rider_bike.loc[ym, ("casual", "classic_bike")]),
            "electric_member_rides": int(monthly_rider_bike.loc[ym, ("member", "electric_bike")]),
            "electric_casual_rides": int(monthly_rider_bike.loc[ym, ("casual", "electric_bike")]),
        })
    pd.DataFrame(m_rows).to_csv(TABLEAU_DIR / "tableau_monthly_summary.csv", index=False)

    # 3C. Hourly x DayType x Rider x Bike CSV (Retained)
    hourly_full = (
        ret.groupby(["day_type", "hour_of_day", "member_casual", "rideable_type"], observed=False)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    hourly_full["avg_rides_per_day_hour"] = (
        hourly_full["ride_count"]
        / hourly_full["day_type"].astype(str).map({"Weekday": n_weekdays, "Weekend": n_weekends}).astype(float)
    ).round(2)
    for c in ["mean_min", "median_min", "p75_min", "p90_min"]:
        hourly_full[c] = hourly_full[c].round(2)
    hourly_full.to_csv(TABLEAU_DIR / "tableau_hourly_daytype.csv", index=False)

    # 3D. Day-of-week x Rider x Bike CSV (Retained)
    dow_full = (
        ret.groupby(["day_of_week", "day_type", "member_casual", "rideable_type"], observed=True)["ride_duration"]
        .agg(
            ride_count="size",
            mean_min="mean",
            median_min="median",
            p75_min=lambda x: x.quantile(0.75),
            p90_min=lambda x: x.quantile(0.90),
        )
        .reset_index()
    )
    for c in ["mean_min", "median_min", "p75_min", "p90_min"]:
        dow_full[c] = dow_full[c].round(2)
    dow_full.to_csv(TABLEAU_DIR / "tableau_dayofweek_summary.csv", index=False)

    # 3E. Sensitivity cohort comparison CSV
    sens_rows = []
    for c in audit["sensitivity_cohorts"]:
        for r in ["member", "casual"]:
            br = c["by_rider"][r]
            sens_rows.append({
                "cohort": c["cohort"],
                "total_cohort_rides": c["total_rides"],
                "pct_of_raw": c["pct_of_raw"],
                "member_casual": r,
                "rider_rides": br["count"],
                "rider_share_pct": br["share_pct"],
                "mean_min": br["mean_min"],
                "median_min": br["median_min"],
                "p25_min": br["p25_min"],
                "p75_min": br["p75_min"],
                "p90_min": br["p90_min"],
            })
    pd.DataFrame(sens_rows).to_csv(TABLEAU_DIR / "tableau_sensitivity_audit.csv", index=False)

    # 3F. Classic Bike Fleet dedicated CSV
    classic_export = hourly_full[hourly_full["rideable_type"] == "classic_bike"].copy()
    classic_export.to_csv(TABLEAU_DIR / "tableau_classic_bike_hourly.csv", index=False)
    print(f"  Saved 6 Tableau CSV files to {TABLEAU_DIR}")

    # =========================================================================
    # 4. SAVE CONSOLIDATED INSIGHTS & DASHBOARD DATA JSON
    # =========================================================================
    # Compact dashboard cube: (month, day_type, hour_bucket? No — keep 2 compact cubes for instant JS filtering!)
    # Cube 1: year_month x day_type x member_casual x rideable_type x duration_status x fine_duration_band
    dash_cube_time = (
        df.groupby(
            ["year_month", "day_type", "member_casual", "rideable_type", "duration_status", "fine_duration_band"],
            observed=True,
        )
        .agg(n=("ride_id", "size"), dur_sum=("ride_duration", "sum"))
        .reset_index()
    )
    # Cube 2: day_type x hour_of_day x member_casual x rideable_type x fine_duration_band
    dash_cube_hour = (
        df.groupby(
            ["day_type", "hour_of_day", "member_casual", "rideable_type", "duration_status", "fine_duration_band"],
            observed=True,
        )
        .agg(n=("ride_id", "size"), dur_sum=("ride_duration", "sum"))
        .reset_index()
    )
    # Cube 3: day_of_week x member_casual x rideable_type x duration_status x fine_duration_band
    dash_cube_dow = (
        df.groupby(
            ["day_of_week", "member_casual", "rideable_type", "duration_status", "fine_duration_band"],
            observed=True,
        )
        .agg(n=("ride_id", "size"), dur_sum=("ride_duration", "sum"))
        .reset_index()
    )

    results = {
        "audit": audit,
        "calendar_days": {"weekdays": n_weekdays, "weekends": n_weekends, "total": n_weekdays + n_weekends},
        "overall_retained": {
            r: {k: round(float(v), 2) if k != "ride_count" else int(v) for k, v in overall_rider.loc[r].items()}
            for r in ["member", "casual"]
        },
        "rider_x_bike_retained": rider_bike.round(2).to_dict(orient="records"),
        "status_x_bike": {
            st: {bt: int(status_by_bike.loc[st, bt]) for bt in status_by_bike.columns}
            for st in status_by_bike.index
        },
        "status_x_rider": {
            st: {rt: int(status_by_rider.loc[st, rt]) for rt in status_by_rider.columns}
            for st in status_by_rider.index
        },
        "station_completeness_by_bike": station_by_bike.reset_index().to_dict(orient="records"),
        "monthly_summary": m_rows,
        "daytype_summary": daytype_summary.round(2).to_dict(orient="records"),
        "dayofweek_summary": dow_summary.round(2).to_dict(orient="records"),
        "hourly_daytype_summary": hourly_dt.round(2).to_dict(orient="records"),
        "duration_bands_pct": {
            r: {b: round(float(band_by_rider_pct.loc[r, b]), 2) for b in ANALYTICAL_BAND_LABELS}
            for r in ["member", "casual"]
        },
        "classic_bike_highlights": {
            "total_retained_classic": int(len(classic)),
            "share_of_all_retained_pct": round(len(classic) / len(ret) * 100, 2),
            "member_count": int((classic["member_casual"] == "member").sum()),
            "casual_count": int((classic["member_casual"] == "casual").sum()),
            "member_share_pct": round((classic["member_casual"] == "member").mean() * 100, 2),
            "casual_share_pct": round((classic["member_casual"] == "casual").mean() * 100, 2),
            "member_median_min": round(float(classic.loc[classic["member_casual"] == "member", "ride_duration"].median()), 2),
            "casual_median_min": round(float(classic.loc[classic["member_casual"] == "casual", "ride_duration"].median()), 2),
            "member_p90_min": round(float(classic.loc[classic["member_casual"] == "member", "ride_duration"].quantile(0.90)), 2),
            "casual_p90_min": round(float(classic.loc[classic["member_casual"] == "casual", "ride_duration"].quantile(0.90)), 2),
            "electric_member_median_min": round(float(electric.loc[electric["member_casual"] == "member", "ride_duration"].median()), 2),
            "electric_casual_median_min": round(float(electric.loc[electric["member_casual"] == "casual", "ride_duration"].median()), 2),
            "peak_month": str(classic.groupby("year_month", observed=False).size().idxmax()),
            "peak_month_rides": int(classic.groupby("year_month", observed=False).size().max()),
            "trough_month": str(classic.groupby("year_month", observed=False).size().idxmin()),
            "trough_month_rides": int(classic.groupby("year_month", observed=False).size().min()),
            "summer_may_oct_share_pct": round(
                classic["year_month"].isin(["2025-08", "2025-09", "2025-10", "2026-05", "2026-06", "2026-07"]).mean() * 100, 2
            ),
        },
        "dashboard_cubes": {
            "months": MONTH_ORDER,
            "month_labels": MONTH_LABELS,
            "days": DAY_ORDER,
            "fine_bands": FINE_BAND_ORDER,
            "time_cube": [
                [
                    MONTH_ORDER.index(str(r.year_month)),
                    0 if r.day_type == "Weekday" else 1,
                    0 if r.member_casual == "member" else 1,
                    0 if r.rideable_type == "electric_bike" else 1,
                    status_cols.index(str(r.duration_status)),
                    FINE_BAND_ORDER.index(str(r.fine_duration_band)),
                    int(r.n),
                    round(float(r.dur_sum), 1),
                ]
                for r in dash_cube_time.itertuples(index=False)
            ],
            "hour_cube": [
                [
                    0 if r.day_type == "Weekday" else 1,
                    int(r.hour_of_day),
                    0 if r.member_casual == "member" else 1,
                    0 if r.rideable_type == "electric_bike" else 1,
                    status_cols.index(str(r.duration_status)),
                    FINE_BAND_ORDER.index(str(r.fine_duration_band)),
                    int(r.n),
                    round(float(r.dur_sum), 1),
                ]
                for r in dash_cube_hour.itertuples(index=False)
            ],
            "dow_cube": [
                [
                    DAY_ORDER.index(str(r.day_of_week)),
                    0 if r.member_casual == "member" else 1,
                    0 if r.rideable_type == "electric_bike" else 1,
                    status_cols.index(str(r.duration_status)),
                    FINE_BAND_ORDER.index(str(r.fine_duration_band)),
                    int(r.n),
                    round(float(r.dur_sum), 1),
                ]
                for r in dash_cube_dow.itertuples(index=False)
            ],
        },
    }

    with open(RESULTS_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f)
    size_kb = RESULTS_JSON_PATH.stat().st_size / 1024
    print(f"\nSaved consolidated results JSON -> {RESULTS_JSON_PATH} ({size_kb:.1f} KB)")
    print(f"Completed full analysis + 12 charts + Tableau extracts in {time.time()-t0:.1f}s")

    # Print key headline findings to stdout for verification
    print("\n=== KEY HEADLINE FINDINGS ===")
    print("Status x Bike Type:")
    print(status_by_bike)
    print("\nStatus x Rider Type:")
    print(status_by_rider)
    print("\nStation Completeness by Bike Type:")
    print(station_by_bike)
    print("\nRider x Bike Type (Retained):")
    print(rider_bike.round(2).to_string(index=False))
    print("\nDay Type Summary (Retained):")
    print(daytype_summary.round(2).to_string(index=False))
    print("\nClassic Bike Highlights:")
    print(json.dumps(results["classic_bike_highlights"], indent=2))


if __name__ == "__main__":
    main()
