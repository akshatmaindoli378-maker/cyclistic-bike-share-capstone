"""
Builds the upgraded, fully reproducible `12_month_analysis.ipynb` inside the
`cyclistic AG` workspace using nbformat.
"""

from pathlib import Path
import nbformat as nbf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
NB_PATH = PROJECT_ROOT / "12_month_analysis.ipynb"


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "display_name": "Python [conda env:base]",
        "language": "python",
        "name": "python3",
    }

    cells = [
        md("""
# Case Study 1: How Does a Bike-Share Navigate Speedy Success?
**Cyclistic 12-Month Bike-Share Analysis (August 2025 – July 2026)**  
*By **Akshat Maindoli**  |  Google Data Analytics Professional Certificate Capstone*  
*Prepared for Lily Moreno (Director of Marketing) & the Cyclistic Executive Team*

> **Live Companion Deliverables**:  
> • 📊 **[Interactive 3-Dashboard Tableau Public Workbook](https://public.tableau.com/app/profile/akshat.maindoli/viz/GoogleCapstoneProjectAnalysingCyclisticData/ExecutiveDashboard)**  
> • 🌐 **[Live Interactive HTML Dashboard (GitHub Pages)](https://akshatmaindoli378-maker.github.io/cyclistic-bike-share-capstone/dashboard/)**  
> • 📑 **[12-Slide Executive Presentation (PDF)](https://github.com/akshatmaindoli378-maker/cyclistic-bike-share-capstone/blob/main/reports/Cyclistic_12_Month_Analysis.pdf)**  
> • 💻 **[Full Code & Report on GitHub](https://github.com/akshatmaindoli378-maker/cyclistic-bike-share-capstone)**

### 1. Ask — Business Task & Key Stakeholders
- **Business Task**: Analyze 12 full months of Chicago & Evanston Divvy/Cyclistic trip data (`Aug 2025 – Jul 2026`) to answer **how annual members and casual riders use Cyclistic bikes differently**, delivering clear visual evidence and **top three data-backed recommendations** to support a digital marketing campaign converting casual riders into more profitable annual members.
- **Key Stakeholders**: **Lily Moreno** (Director of Marketing — email, social media, and digital channels), **Cyclistic Marketing Analytics Team**, and the **Cyclistic Executive Team** (detail-oriented final approvers).
- **Secondary Strategic Lens**: Evaluate **classic bike (`classic_bike`)** demand seasonality, peak-hour dock capacity, and fleet tie-up duration to guide Divvy's planned classic-bike fleet expansion.

### 6-Step Case Study Roadmap
1. **Ask & Prepare** — Business task, stakeholders, **Motivate International Inc.** data license, PII privacy boundaries, **ROCCC** credibility audit, and why Python + Parquet + Tableau replace Excel (`6.04M` rows vs. Excel's `1.05M` cap).
2. **Process** — Deduplication (`35` overlaps removed), feature engineering (`ride_duration`, `day_of_week`, `day_type`, `hour_of_day`, DST flags), duration classification, and excluded-data audit (`97.25%` retained).
3. **Analyze** — Descriptive benchmarks (`mean`, `median`, `max`, **mode day of week**), rider & bike-type comparison, hourly/weekly demand, 12-month seasonality, and duration distributions on the **5,871,711 retained rides**.
4. **Share** — 4-cohort sensitivity verification, colorblind-safe visual accessibility, and documented station/GPS/PII limitations.
5. **Bonus Lens** — Classic Bike fleet expansion capacity, seasonality, and turnaround analysis.
6. **Act** — Exact **Top 3 Marketing Recommendations**, 90-day pilot next steps, additional internal data requests, and Classic Bike operational playbook.
"""),

        md("""
## 1. Prepare — Data Sources, ROCCC Credibility & Fast Dataset Loading

- **Source & License**: Public Chicago & Evanston Divvy historical trip data provided by **Motivate International Inc.** under the Divvy Data License Agreement (14 monthly CSV files totaling `7,676,721` raw rows → `35` cross-month duplicate `ride_id`s removed → **`6,037,978` unique rides** across all `365` days from `2025-08-01` to `2026-07-31`).
- **Privacy (No PII)**: All personally identifiable information is excluded prior to publication; we cannot connect pass purchases to individual credit cards, verify Chicago residency, or count repeat single-ride purchases per rider.
- **ROCCC Summary**: **R**eliable (100% complete timestamps, rider types, and bike types; station nulls audited & excluded), **O**riginal (first-party Lyft/Motivate operational logs), **C**omprehensive (complete 12-month census), **C**urrent (`Aug 2025 – Jul 2026`), and **C**ited (Divvy Data License Agreement).
- **Tool Rationale**: At `6,037,978` rows (**5.8× Excel's 1,048,576-row limit**), Python + PyArrow Parquet (`data/cyclistic_12m_classified.parquet`, built by `scripts/build_dataset.py`) provides fast (<2s), fully reproducible processing and feeds our Tableau Public and HTML dashboards.
"""),

        code("""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.colors import LogNorm, PowerNorm
from matplotlib.patches import Patch

# Visual palette (consistent across notebook, exported PNGs, slides & dashboard)
NAVY, BLUE, SKY = '#174578', '#2B6CB0', '#4E87B4'
AMBER, ORANGE_LIGHT, CORAL = '#DD6B20', '#F6AD55', '#C53030'
TEAL, PURPLE, SLATE_DARK, SLATE_MID = '#2C7A7B', '#805AD5', '#1A202C', '#4A5568'

plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'axes.edgecolor': '#A0AEC0',
})

MONTH_ORDER = [
    '2025-08', '2025-09', '2025-10', '2025-11', '2025-12', '2026-01',
    '2026-02', '2026-03', '2026-04', '2026-05', '2026-06', '2026-07'
]
MONTH_LABELS = [
    "Aug '25", "Sep '25", "Oct '25", "Nov '25", "Dec '25", "Jan '26",
    "Feb '26", "Mar '26", "Apr '26", "May '26", "Jun '26", "Jul '26"
]
DAY_ORDER = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
DAY_SHORT = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

def resolve_data_file(filename: str) -> Path:
    # Locate data files automatically both locally (data/) and on Kaggle (/kaggle/input/)
    local_path = Path('data') / filename
    if local_path.exists():
        return local_path
    kaggle_root = Path('/kaggle/input')
    if kaggle_root.exists():
        matches = list(kaggle_root.rglob(filename))
        if matches:
            return matches[0]
    raise FileNotFoundError(
        f"Could not locate '{filename}'. Locally, run scripts/build_dataset.py; "
        f"on Kaggle, attach the Cyclistic 12M dataset containing '{filename}'."
    )

PARQUET_PATH = resolve_data_file('cyclistic_12m_classified.parquet')
AUDIT_PATH = resolve_data_file('dataset_audit_summary.json')
print(f"Loaded Parquet from         : {PARQUET_PATH}")

df_12months = pd.read_parquet(PARQUET_PATH)
with open(AUDIT_PATH, 'r', encoding='utf-8') as f:
    audit = json.load(f)

df_12months['year_month'] = pd.Categorical(df_12months['year_month'], categories=MONTH_ORDER, ordered=True)
df_12months['day_of_week'] = pd.Categorical(df_12months['day_of_week'], categories=DAY_ORDER, ordered=True)

# Primary retained dataset: >60 sec and <=24 hrs
df_retained = df_12months[df_12months['duration_status'] == 'Retained'].copy()

print(f"Total 12-month unique rides : {len(df_12months):,}")
print(f"Recorded unique dates       : {df_12months['started_at'].dt.date.nunique()} days")
print(f"First ride                  : {df_12months['started_at'].min()}")
print(f"Last ride                   : {df_12months['started_at'].max()}")
print(f"Primary retained dataset    : {len(df_retained):,} ({len(df_retained)/len(df_12months)*100:.2f}%)")
"""),

        md("""
## 2. Data Preparation, Validation & Excluded-Data Audit

Following Divvy's system-data documentation and our duration audit, all **6,037,978** unique rides are classified into four mutually exclusive groups:
- **Retained (`> 1 min` to `≤ 24 hrs`)**: Primary behavioral dataset (**5,871,711 rides / 97.25%**).
- **Short rides (`≤ 60 sec`)**: Excluded per Divvy guidance (potential false starts / re-dock attempts).
- **Over 24 hours (`> 1,440 min`)**: Excluded from primary averages (unreturned / system-timeout rides) but preserved for supporting inspection.
- **Negative durations (`< 0 min`)**: **29 rides**, all occurring on **Sunday, Nov 2, 2025 (1:00–2:00 AM)** during Chicago's Fall Back Daylight Saving Time (DST) clock adjustment. We also audited **Sunday, Mar 8, 2026 (Spring Forward)** and flagged 28 rides crossing the skipped 2:00 AM hour.

> **Methodology Fix Note**: Earlier drafts computed the Slide 6 excluded-ride percentage using `monthly_duration_status.sum(axis=1)` *after* summary columns (`Total rides`, `Excluded rides`, etc.) had been appended, roughly doubling the denominator. Below, we sum strictly across the 4 mutually exclusive status columns so all monthly anomaly rates reflect true percentages (~2.6%–2.9% short rides, ~0.08%–0.09% over-24h).
"""),

        code("""
status_cols = ['Retained', 'Short ride (<=60 sec)', 'Over 24 hours', 'Negative duration']

monthly_status = (
    df_12months
    .groupby(['year_month', 'duration_status'], observed=False)
    .size()
    .unstack(fill_value=0)
    .reindex(index=MONTH_ORDER, columns=status_cols, fill_value=0)
)
# True denominator: strictly the 4 mutually exclusive status columns
monthly_totals = monthly_status[status_cols].sum(axis=1)

audit_table = monthly_status.copy()
audit_table['Total rides'] = monthly_totals
audit_table['Short %'] = (audit_table['Short ride (<=60 sec)'] / monthly_totals * 100).round(2)
audit_table['Over 24h %'] = (audit_table['Over 24 hours'] / monthly_totals * 100).round(3)
audit_table['Retained %'] = (audit_table['Retained'] / monthly_totals * 100).round(2)
display(audit_table)

print("\\nExcluded categories cross-tabulated by bike type:")
display(pd.crosstab(df_12months['duration_status'], df_12months['rideable_type'], margins=True))
"""),

        code("""
# Visual 1: Monthly Ride Composition & Filtering Summary (Log Heatmap + 4 Trendlines)
chart_data = monthly_status[status_cols].T.values
safe_data = np.where(chart_data == 0, 1, chart_data)

mosaic = [['H', str(i)] for i in range(len(status_cols))]
fig, axes = plt.subplot_mosaic(
    mosaic, figsize=(15, 6.4), width_ratios=[1.35, 1],
    gridspec_kw={'wspace': 0.22, 'hspace': 0.40}
)
ax_h = axes['H']
norm = LogNorm(vmin=safe_data.min(), vmax=safe_data.max())
im = ax_h.imshow(safe_data, aspect='auto', cmap='Blues', norm=norm)
threshold = np.sqrt(safe_data.min() * safe_data.max())
for (i, j), val in np.ndenumerate(chart_data):
    color = 'white' if safe_data[i, j] > threshold else '#123B63'
    label = f"{val/1000:.1f}k" if val >= 1000 else f"{val:,}"
    ax_h.text(j, i, label, ha='center', va='center', color=color, fontsize=8.5, fontweight='bold')

ax_h.set_xticks(range(len(MONTH_LABELS)))
ax_h.set_xticklabels(MONTH_LABELS, rotation=45, ha='right')
ax_h.set_yticks(range(len(status_cols)))
ax_h.set_yticklabels(status_cols, fontweight='bold')
ax_h.set_title('Record Volume by Status (Log Gradient)', fontweight='bold', pad=10)
fig.colorbar(im, ax=ax_h, orientation='horizontal', fraction=0.046, pad=0.16, label='Number of Rides (Log Scale)')

for i, (status, l_color) in enumerate(zip(status_cols, [NAVY, AMBER, CORAL, PURPLE])):
    ax_l = axes[str(i)]
    counts = monthly_status[status].values
    tag = ' (Kept)' if status == 'Retained' else ' (Excluded)'
    ax_l.plot(MONTH_LABELS, counts, marker='o', markersize=4.5, color=l_color, linewidth=2)
    ax_l.fill_between(MONTH_LABELS, counts, color=l_color, alpha=0.14)
    ax_l.set_title(f'{status}{tag}', loc='left', fontsize=9.5, fontweight='bold', color=l_color, pad=3)
    ax_l.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
    ax_l.grid(axis='y', linestyle='--', alpha=0.35)
    ax_l.spines[['top', 'right']].set_visible(False)
    if i < len(status_cols) - 1:
        ax_l.tick_params(axis='x', labelbottom=False, bottom=False)
    else:
        ax_l.set_xticks(range(len(MONTH_LABELS)))
        ax_l.set_xticklabels(MONTH_LABELS, rotation=45, ha='right')

fig.suptitle(
    f"Monthly Ride Composition & Data Filtering Summary ({len(df_retained)/len(df_12months)*100:.2f}% Retained of {len(df_12months):,} Total Rides)",
    fontsize=13, fontweight='bold', y=0.99
)
plt.show()
"""),

        code("""
# Visual 2 (Restored): Retained Duration Bands Concentration Heatmap & Trendlines
retained_bands = ['1 min–3 hrs', '3–6 hrs', '6–9 hrs', '9–12 hrs', '12–24 hrs']
viz1_summary = (
    df_retained
    .groupby(['year_month', 'duration_band'], observed=False)
    .size()
    .unstack(fill_value=0)
    .reindex(index=MONTH_ORDER, columns=retained_bands, fill_value=0)
)

chart_data = viz1_summary.T.values
safe_data = np.where(chart_data == 0, 1, chart_data)
mosaic = [['H', str(i)] for i in range(len(retained_bands))]
fig, axes = plt.subplot_mosaic(
    mosaic, figsize=(15, 7.2), width_ratios=[1.35, 1],
    gridspec_kw={'wspace': 0.22, 'hspace': 0.38}
)
ax_h = axes['H']
norm = LogNorm(vmin=safe_data.min(), vmax=safe_data.max())
im = ax_h.imshow(safe_data, aspect='auto', cmap='Blues', norm=norm)
threshold = np.sqrt(safe_data.min() * safe_data.max())
for (i, j), val in np.ndenumerate(chart_data):
    color = 'white' if safe_data[i, j] > threshold else '#123B63'
    label = f"{val/1000:.1f}k" if val >= 1000 else f"{val:,}"
    ax_h.text(j, i, label, ha='center', va='center', color=color, fontsize=8.5, fontweight='bold')
ax_h.set_xticks(range(len(MONTH_LABELS)))
ax_h.set_xticklabels(MONTH_LABELS, rotation=45, ha='right')
ax_h.set_yticks(range(len(retained_bands)))
ax_h.set_yticklabels(retained_bands, fontweight='bold')
ax_h.set_title('Retained Volume Concentration (Log Scale)', fontweight='bold', pad=10)
fig.colorbar(im, ax=ax_h, orientation='horizontal', fraction=0.046, pad=0.14, label='Number of Rides')

for i, band in enumerate(retained_bands):
    ax_l = axes[str(i)]
    counts = viz1_summary[band].values
    ax_l.plot(MONTH_LABELS, counts, marker='o', markersize=4.5, color='#1F5A8A', linewidth=2)
    ax_l.fill_between(MONTH_LABELS, counts, color=SKY, alpha=0.15)
    ax_l.set_title(band, loc='left', fontsize=9.5, fontweight='bold', color='#123B63', pad=3)
    ax_l.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
    ax_l.grid(axis='y', linestyle='--', alpha=0.35)
    ax_l.spines[['top', 'right']].set_visible(False)
    if i < len(retained_bands) - 1:
        ax_l.tick_params(axis='x', labelbottom=False, bottom=False)
    else:
        ax_l.set_xticks(range(len(MONTH_LABELS)))
        ax_l.set_xticklabels(MONTH_LABELS, rotation=45, ha='right')

fig.suptitle('Retained Data: Monthly Concentration & Seasonal Trends by Duration Band', fontsize=13.5, fontweight='bold', y=0.98)
plt.show()
"""),

        code("""
# Visual 3 (Bug-Fixed): Monthly Excluded Rides Volume vs. TRUE Anomaly Rate %
fig, axes = plt.subplots(2, 1, figsize=(14, 7.4), sharex=True)
configs = [
    ('Short ride (<=60 sec)', 'Blues', '#0F2942', 0.5),
    ('Over 24 hours', 'Oranges', '#7B341E', 0.5)
]
for ax, (category, cmap_name, line_color, gamma) in zip(axes, configs):
    counts = monthly_status[category].values
    pct_share = (counts / monthly_totals.values) * 100.0
    pnorm = PowerNorm(gamma=gamma, vmin=0, vmax=counts.max())
    cmap = plt.get_cmap(cmap_name)
    bars = ax.bar(MONTH_LABELS, counts, color=[cmap(pnorm(v)) for v in counts],
                  edgecolor='#CBD5E0', linewidth=0.6, width=0.62, zorder=2)
    ax.set_title(category, loc='left', fontweight='bold', fontsize=12, pad=10)
    ax.set_ylabel('Excluded Ride Count', fontweight='bold')
    ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
    ax.set_ylim(0, counts.max() * 1.24)
    ax.grid(axis='y', linestyle='--', alpha=0.4, zorder=1)
    ax.spines['top'].set_visible(False)
    for bar, val in zip(bars, counts):
        tc = 'white' if pnorm(val) > 0.55 else SLATE_DARK
        yp = val * 0.48 if val > counts.max() * 0.2 else val + counts.max() * 0.025
        va = 'center' if val > counts.max() * 0.2 else 'bottom'
        ax.text(bar.get_x() + bar.get_width()/2, yp, f'{int(val):,}',
                ha='center', va=va, fontsize=8.5, fontweight='bold',
                color=SLATE_DARK if va == 'bottom' else tc, zorder=3)
    ax2 = ax.twinx()
    ax2.plot(MONTH_LABELS, pct_share, color=line_color, marker='o', markersize=6, linewidth=2.4, zorder=4)
    ax2.set_ylabel('Share of All Monthly Rides (%)', fontweight='bold', color=line_color)
    ax2.yaxis.set_major_formatter(ticker.PercentFormatter(decimals=2))
    ax2.set_ylim(0, pct_share.max() * 1.32)
    ax2.spines['top'].set_visible(False)
    for idx, pct in enumerate(pct_share):
        ax2.annotate(f'{pct:.2f}%', (idx, pct), textcoords='offset points', xytext=(0, 8),
                     ha='center', fontsize=8.5, fontweight='bold', color=line_color,
                     bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.8))

axes[-1].set_xlabel('Month', fontweight='bold', labelpad=8)
plt.xticks(rotation=35, ha='right')
fig.suptitle('Monthly Excluded Rides: Volume vs. Corrected Anomaly Rate (% of All Monthly Rides)',
             fontweight='bold', fontsize=13.5, y=1.01)
plt.tight_layout()
plt.show()
"""),

        code("""
# Visual 4 (Restored): November 2025 DST & Data Cleaning Audit
november_data = df_12months[df_12months['year_month'] == '2025-11']
nov_bands = ['0–60 sec', '1 min–3 hrs', '3–6 hrs', '6–9 hrs', '9–12 hrs', '12–24 hrs', 'Over 24 hrs']
viz3_summary = november_data[november_data['ride_duration'] >= 0]['duration_band'].value_counts().reindex(nov_bands, fill_value=0)
viz4_summary = november_data[november_data['duration_status'] != 'Retained']['duration_status'].value_counts().reindex(
    ['Short ride (<=60 sec)', 'Over 24 hours', 'Negative duration'], fill_value=0
)

total_november = len(november_data)
total_excluded = int(viz4_summary.sum())

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 7.0), sharex=True, layout='constrained',
                               gridspec_kw={'height_ratios': [2.1, 1], 'hspace': 0.08})
shared_xmin, shared_xmax = 10, viz3_summary.max() * 5.8
status_colors = [AMBER, NAVY, SKY, SKY, SKY, SKY, AMBER]
bars = ax1.barh(range(len(viz3_summary)), viz3_summary.values, color=status_colors, height=0.62, zorder=2)
ax1.set_xscale('log')
ax1.set_xlim(shared_xmin, shared_xmax)
ax1.set_yticks(range(len(viz3_summary)))
ax1.set_yticklabels(viz3_summary.index, fontweight='bold')
ax1.invert_yaxis()
ax1.grid(axis='x', linestyle='--', alpha=0.35, zorder=1)
ax1.spines[['top', 'right']].set_visible(False)
ax1.tick_params(axis='x', which='both', bottom=False)
for bar, count in zip(bars, viz3_summary.values):
    ax1.text(count * 1.22, bar.get_y() + bar.get_height()/2,
             f'{count:,}  ({count/total_november*100:.2f}%)', va='center', ha='left', fontsize=9, fontweight='bold')
ax1.legend(handles=[
    Patch(facecolor=NAVY, label='Core Valid Rides (1 min–3 hrs)'),
    Patch(facecolor=SKY, label='Extended Valid Rides (3–24 hrs)'),
    Patch(facecolor=AMBER, label='Excluded Duration Thresholds'),
], loc='lower right', frameon=True, facecolor='white', fontsize=8.5)
ax1.set_title('A. Overall Ride Distribution by Duration Band (Non-Negative Rides)', loc='left', fontweight='bold', pad=8)

excl_colors = [AMBER, '#D97706', CORAL]
y2 = range(len(viz4_summary))
ax2.hlines(y=y2, xmin=shared_xmin, xmax=viz4_summary.values, color=excl_colors, linewidth=3, zorder=2)
ax2.scatter(viz4_summary.values, y2, color=excl_colors, s=95, zorder=3)
ax2.set_yticks(y2)
ax2.set_yticklabels(viz4_summary.index, fontweight='bold')
ax2.set_ylim(-0.6, len(viz4_summary) - 0.4)
ax2.invert_yaxis()
ax2.xaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
ax2.grid(axis='x', linestyle='--', alpha=0.35, zorder=1)
ax2.spines[['top', 'right']].set_visible(False)
for idx, count in enumerate(viz4_summary.values):
    ax2.text(count * 1.25, idx,
             f'{count:,}  ({count/total_excluded*100:.1f}% of excluded | {count/total_november*100:.2f}% of Nov)',
             va='center', ha='left', fontsize=8.5, fontweight='bold')
ax2.set_title(f'B. Excluded Records Detail — Including 29 Nov 2 DST Negative Durations ({total_excluded:,} Total Excluded)',
              loc='left', fontweight='bold', color='#9C4221', pad=8)
ax2.set_xlabel('Number of Rides (Shared Log Scale)', fontweight='bold')
fig.suptitle(f'November 2025 — Ride Duration Distribution & Data Cleaning Audit ({total_november:,} Total Records)',
             fontsize=13.5, fontweight='bold')
plt.show()
"""),

        md("## 3. Analyze — Overall Rider & Bike-Type Comparison (Retained Dataset)\nWe now shift all behavioral metrics consistently onto the **5,871,711 retained rides** (`>1 min` to `≤24 hrs`), computing the core descriptive statistics (`mean`, `median`, `max`, IQR/p90, and **mode of `day_of_week`**) required by the Case Study 1 Analyze checklist."),

        code("""
overall_rider = (
    df_retained.groupby('member_casual', observed=False)['ride_duration']
    .agg(
        ride_count='size',
        mean_min='mean',
        median_min='median',
        max_min='max',
        p25_min=lambda x: x.quantile(0.25),
        p75_min=lambda x: x.quantile(0.75),
        p90_min=lambda x: x.quantile(0.90),
    )
    .reindex(['member', 'casual'])
)
overall_rider['share_pct'] = overall_rider['ride_count'] / len(df_retained) * 100
overall_rider['mode_day_of_week'] = [
    df_retained.loc[df_retained['member_casual'] == r, 'day_of_week'].mode().iloc[0]
    for r in ['member', 'casual']
]
display(overall_rider.round(2))
print(f"Max raw unique ride duration (incl. >24h timeouts): {df_12months['ride_duration'].max():.2f} min ({df_12months['ride_duration'].max()/60:.2f} hrs)")

rider_bike = (
    df_retained.groupby(['member_casual', 'rideable_type'], observed=False)['ride_duration']
    .agg(ride_count='size', mean_min='mean', median_min='median', p90_min=lambda x: x.quantile(0.90))
    .reset_index()
)
rider_bike['pct_within_rider'] = (
    rider_bike['ride_count'] / rider_bike.groupby('member_casual', observed=False)['ride_count'].transform('sum') * 100
)
display(rider_bike.round(2))
"""),

        md("## 4. Hourly & Weekly Usage Patterns\nScaling the August 2025 behavioral template across all 365 days (261 weekdays, 104 weekend days) using daily-normalized hourly rates so weekday and weekend volumes are directly comparable."),

        code("""
date_daytypes = df_retained.groupby(df_retained['started_at'].dt.date)['day_type'].first().value_counts()
n_weekdays, n_weekends = int(date_daytypes['Weekday']), int(date_daytypes['Weekend'])

daytype_summary = (
    df_retained.groupby(['day_type', 'member_casual'], observed=False)['ride_duration']
    .agg(
        ride_count='size', mean_min='mean', median_min='median',
        p25_min=lambda x: x.quantile(0.25), p75_min=lambda x: x.quantile(0.75), p90_min=lambda x: x.quantile(0.90)
    )
    .reset_index()
)
daytype_summary['avg_rides_per_day'] = (
    daytype_summary['ride_count'] / daytype_summary['day_type'].astype(str).map({'Weekday': n_weekdays, 'Weekend': n_weekends}).astype(float)
)
display(daytype_summary.round(2))

hourly_dt = (
    df_retained.groupby(['day_type', 'hour_of_day', 'member_casual'], observed=False)['ride_duration']
    .agg(ride_count='size', mean_min='mean', median_min='median', p75_min=lambda x: x.quantile(0.75), p90_min=lambda x: x.quantile(0.90))
    .reset_index()
)
hourly_dt['avg_rides_per_day_hour'] = (
    hourly_dt['ride_count'] / hourly_dt['day_type'].astype(str).map({'Weekday': n_weekdays, 'Weekend': n_weekends}).astype(float)
)

fig, axes = plt.subplots(1, 2, figsize=(15, 5.2), sharey=True, gridspec_kw={'wspace': 0.12})
for ax, dt_name in zip(axes, ['Weekday', 'Weekend']):
    sub = hourly_dt[hourly_dt['day_type'] == dt_name]
    for r_type, color, lbl in [('member', NAVY, 'Annual Members'), ('casual', AMBER, 'Casual Riders')]:
        rs = sub[sub['member_casual'] == r_type].sort_values('hour_of_day')
        ax.plot(rs['hour_of_day'], rs['avg_rides_per_day_hour'], marker='o', markersize=4.5, linewidth=2.5, color=color, label=lbl)
        ax.fill_between(rs['hour_of_day'], rs['avg_rides_per_day_hour'], color=color, alpha=0.10)
    ax.set_title(f'{dt_name}s (Daily-Normalized Rides/Hour)', fontweight='bold')
    ax.set_xlabel('Hour of Day (0–23)', fontweight='bold')
    ax.set_xticks(range(0, 24, 2))
    ax.grid(True, linestyle='--', alpha=0.35)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=True, facecolor='white')
axes[0].set_ylabel('Average Rides per Hour per Day', fontweight='bold')
fig.suptitle('Hourly Demand Curves: Twin-Peak Member Commuting vs. Weekend Casual Leisure', fontsize=13.5, fontweight='bold', y=1.02)
plt.show()
"""),

        md("## 5. Monthly Seasonality & Bike-Type Trends (Retained Dataset)"),

        code("""
monthly_ret = (
    df_retained.groupby(['year_month', 'member_casual'], observed=False)['ride_duration']
    .agg(ride_count='size', mean_min='mean', median_min='median')
    .unstack('member_casual')
    .reindex(MONTH_ORDER)
)
m_mem = monthly_ret[('ride_count', 'member')].values
m_cas = monthly_ret[('ride_count', 'casual')].values
m_tot = m_mem + m_cas

monthly_table = pd.DataFrame({
    'Month': MONTH_LABELS,
    'Retained Total': m_tot,
    'Member Rides': m_mem,
    'Casual Rides': m_cas,
    'Member %': np.round(m_mem / m_tot * 100, 2),
    'Casual %': np.round(m_cas / m_tot * 100, 2),
    'Member Med (m)': monthly_ret[('median_min', 'member')].round(2).values,
    'Casual Med (m)': monthly_ret[('median_min', 'casual')].round(2).values,
})
display(monthly_table)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 7.2), sharex=True, gridspec_kw={'height_ratios': [1.3, 1], 'hspace': 0.18})
x = np.arange(len(MONTH_LABELS))
ax1.bar(x, m_mem / 1000, color=NAVY, width=0.62, label='Annual Members')
ax1.bar(x, m_cas / 1000, bottom=m_mem / 1000, color=AMBER, width=0.62, label='Casual Riders')
ax1.set_ylabel('Retained Rides (Thousands)', fontweight='bold')
ax1.grid(axis='y', linestyle='--', alpha=0.35)
ax1.spines[['top', 'right']].set_visible(False)
ax1.legend(ncol=2, loc='upper center')
ax1.set_title('A. Monthly Retained Volume by Rider Type', loc='left', fontweight='bold')

ax2.bar(x, m_cas / m_tot * 100, color=AMBER, width=0.62, label='Casual %')
ax2.bar(x, m_mem / m_tot * 100, bottom=m_cas / m_tot * 100, color=NAVY, width=0.62, label='Member %')
for idx, (cp, mp) in enumerate(zip(m_cas / m_tot * 100, m_mem / m_tot * 100)):
    ax2.text(idx, cp/2, f'{cp:.1f}%', ha='center', va='center', fontsize=8.5, fontweight='bold', color='white')
    ax2.text(idx, cp + mp/2, f'{mp:.1f}%', ha='center', va='center', fontsize=8.5, fontweight='bold', color='white')
ax2.set_ylabel('Share (%)', fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(MONTH_LABELS, rotation=30, ha='right', fontweight='bold')
ax2.spines[['top', 'right']].set_visible(False)
ax2.set_title('B. Monthly Rider Share Shift', loc='left', fontweight='bold')
plt.show()
"""),

        md("## 6. Ride Duration Comparisons & Hourly Weekend Lift"),

        code("""
bins = [1.0, 5.0, 10.0, 15.0, 30.0, 60.0, 180.0, 1440.0]
labels = ['1–5m', '5–10m', '10–15m', '15–30m', '30–60m', '1–3h', '3–24h']
df_retained['analyt_band'] = pd.cut(df_retained['ride_duration'], bins=bins, labels=labels, right=True)

band_pct = (
    df_retained.groupby(['member_casual', 'analyt_band'], observed=False).size()
    .unstack('analyt_band', fill_value=0)
    .reindex(['member', 'casual'])
)
band_pct = band_pct.div(band_pct.sum(axis=1), axis=0) * 100
display(band_pct.round(2))

# Hourly median duration & weekend-minus-weekday lift
piv_hmed = hourly_dt.pivot(index='hour_of_day', columns=['day_type', 'member_casual'], values='median_min').reindex(range(24))
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5.0), gridspec_kw={'wspace': 0.22})
ax1.plot(range(24), piv_hmed[('Weekend', 'casual')], marker='o', linewidth=2.4, color=AMBER, label='Casual — Weekend')
ax1.plot(range(24), piv_hmed[('Weekday', 'casual')], marker='o', linewidth=1.8, linestyle='--', color=ORANGE_LIGHT, label='Casual — Weekday')
ax1.plot(range(24), piv_hmed[('Weekend', 'member')], marker='s', linewidth=2.4, color=NAVY, label='Member — Weekend')
ax1.plot(range(24), piv_hmed[('Weekday', 'member')], marker='s', linewidth=1.8, linestyle='--', color=SKY, label='Member — Weekday')
ax1.set_title('A. Hourly Median Duration (Minutes)', fontweight='bold')
ax1.set_xlabel('Hour of Day'); ax1.set_ylabel('Median Duration (min)')
ax1.set_xticks(range(0, 24, 2)); ax1.grid(True, linestyle='--', alpha=0.35); ax1.spines[['top', 'right']].set_visible(False); ax1.legend()

ax2.bar(np.arange(24)-0.2, (piv_hmed[('Weekend', 'casual')] - piv_hmed[('Weekday', 'casual')]).values, width=0.4, color=AMBER, label='Casual Δ')
ax2.bar(np.arange(24)+0.2, (piv_hmed[('Weekend', 'member')] - piv_hmed[('Weekday', 'member')]).values, width=0.4, color=NAVY, label='Member Δ')
ax2.axhline(0, color=SLATE_DARK, linewidth=0.9)
ax2.set_title('B. Weekend Lift Over Weekdays (Minutes)', fontweight='bold')
ax2.set_xlabel('Hour of Day'); ax2.set_ylabel('Δ Median Minutes')
ax2.set_xticks(range(0, 24, 2)); ax2.grid(axis='y', linestyle='--', alpha=0.35); ax2.spines[['top', 'right']].set_visible(False); ax2.legend()
plt.show()
"""),

        md("""
## 7. Share — Data Sensitivity, Accessibility & Documented Limitations

1. **4-Cohort Sensitivity Check**: Comparing Raw (`6.04M`), Primary Retained (`1 min–24 hrs`), Core Valid (`1 min–3 hrs`), and DST-Excluded confirms that **rider shares and medians barely move (<0.45% / <0.42 min)**, while **casual mean drops by −17.3%** (`21.25 → 17.57 min`) once long-tail rides are capped.
2. **Station & GPS Limitations (from prior `Carpet_Cyclistic_2025_test.ipynb` audit)**: Across all 12 months, **21.09% of start stations** and **22.14% of end stations** are missing (driven **100% by dockless `electric_bike` trips** at `30.7%–32.1%` missing with ~1 km 2-decimal rounded GPS vs. `0.0%–0.29%` on classic bikes). Named stations also include `Public Rack -` prefixes, `(ARCHIVE)` IDs, spelling aliases, and occasional multi-km coordinate drift — therefore station-level and displacement analyses are deliberately excluded.
3. **Privacy & Fleet Metadata Boundaries**: Public Divvy CSVs omit PII/user IDs (preventing repeat-rider counts or local vs. tourist segmentation) and do not tag assistive bikes (~8% fleet context for reclining/hand-tricycle/cargo bikes).
4. **Accessible Visual Design**: All notebook figures, PowerPoint slides, Tableau Public views, and HTML dashboard charts use a high-contrast, colorblind-safe Navy (`#174578`) vs. Amber (`#DD6B20`) palette with direct data labels and clear descriptive titles.
"""),

        code("""
sens_rows = []
for c in audit['sensitivity_cohorts']:
    sens_rows.append({
        'Cohort': c['cohort'],
        'Rides': c['total_rides'],
        '% of Raw': c['pct_of_raw'],
        'Member %': c['by_rider']['member']['share_pct'],
        'Member Med': c['by_rider']['member']['median_min'],
        'Member Mean': c['by_rider']['member']['mean_min'],
        'Casual %': c['by_rider']['casual']['share_pct'],
        'Casual Med': c['by_rider']['casual']['median_min'],
        'Casual Mean': c['by_rider']['casual']['mean_min'],
    })
display(pd.DataFrame(sens_rows))

print("\\nStation missingness by bike type (full 12 months):")
display(df_12months.groupby('rideable_type', observed=False).agg(
    total_rides=('ride_id', 'size'),
    missing_start_station_pct=('has_start_station', lambda s: round((1 - s.mean())*100, 2)),
    missing_end_station_pct=('has_end_station', lambda s: round((1 - s.mean())*100, 2)),
))
"""),

        md("""
## 8. Secondary Strategic Lens: Classic Bike Fleet Expansion Analysis

Because Divvy plans to expand its **classic bike (`classic_bike`)** fleet, we isolate the **1,885,891 retained classic rides (32.1% of fleet volume)** to quantify peak seasonal demand, dock rebalancing hours, and fleet tie-up time compared to electric bikes.
"""),

        code("""
classic = df_retained[df_retained['rideable_type'] == 'classic_bike']
electric = df_retained[df_retained['rideable_type'] == 'electric_bike']

classic_summary = (
    df_retained.groupby(['rideable_type', 'member_casual'], observed=False)['ride_duration']
    .agg(ride_count='size', mean_min='mean', median_min='median', p75_min=lambda x: x.quantile(0.75), p90_min=lambda x: x.quantile(0.90))
    .round(2)
)
display(classic_summary)

classic_monthly = (
    classic.groupby(['year_month', 'member_casual'], observed=False).size()
    .unstack('member_casual', fill_value=0).reindex(MONTH_ORDER)
)
classic_monthly['total'] = classic_monthly.sum(axis=1)
classic_monthly['casual_share_%'] = (classic_monthly['casual'] / classic_monthly['total'] * 100).round(2)
display(classic_monthly)
"""),

        md("""
## 9. Act — Top 3 Recommendations, Next Steps & Additional Data

### Top 3 Marketing Recommendations (Converting Casual Riders → Annual Members)
1. **Launch a Pre-Summer Membership Conversion Push (April – July)**: Casual ridership expands **14.5×** from January (`23,878`) to July (`345,551`) and exceeds **40% share across June–August**. Launch a **"Summer Starter" Annual Plan** (e.g., discounted first 2 months or 3 free e-bike unlocks) across geo-targeted Chicago social media, email, and lakeside digital ads in **April–May** right as riding frequency accelerates.
2. **Deploy a Weekend Leisure-to-Annual Upgrade Funnel (Sat–Sun, 11 AM – 5 PM)**: Casual daily pace surges **+52.2% on weekends** (`781,115` weekend trips; `47.6%` Saturday share) with longer durations (`13.4m` median, `43.5m` p90). Trigger an automated in-app and email upgrade prompt immediately after a casual rider completes their **2nd weekend ride within 30 days**, highlighting unlimited 45-min classic rides.
3. **Roll Out Personalized In-App E-Bike Savings Receipts**: **70.6% of casual rides (`1,460,913` trips)** are already on electric bikes — higher than members (`66.4%`). Display a live post-ride digital receipt & monthly email banner: *"As an Annual Member, your e-bike rides this month would have cost $X less (no unlock fee + reduced per-minute rate)."*

### Immediate Stakeholder Next Steps (90-Day Pilot) & Additional Data Needed
- **90-Day Pilot Plan**: Secure Executive Team sign-off to A/B test the e-bike savings receipt and Summer Starter offer ahead of May 1; run a parallel CRM micro-segment test on **"commuter-like" casual riders** active during weekday rush hours (`7–9 AM`, `4–6 PM`) or winter months (`7.1m` median matching members); monitor monthly casual share in Tableau Public & HTML dashboards.
- **Additional Internal Data Requested**: (1) **Anonymized/hashed Rider IDs** (identify 3+ trips/month repeat casuals); (2) **Pass type & pricing revenue logs** (single-ride vs. full-day pass break-even math); (3) **Aggregated billing ZIP codes** (Chicago residents vs. tourists); (4) **Assistive bike (~8% fleet) & daily weather telemetry**.

### Secondary Goal — Optimizing Divvy's Classic Bike Fleet Expansion
1. **Stage Fleet Rollouts in March – April**: **73.5%** of classic bike rides happen May–Oct (`6.4×` summer-to-winter swing: `280k` Aug vs. `44k` Jan). Complete new bike assembly, dock installation, and maintenance ahead of May 1.
2. **Schedule Dual Rebalancing Waves Around Hold-Time Peaks**: Casual classic trips tie up bikes **73% longer at median** (`15.98m` vs. `9.23m`) and **2.1× longer at p90** (`58.05m` vs. `27.47m`), lowering hourly turnover. Buffer docks before **weekday 4–6 PM commuter peaks** and **Sat–Sun 11 AM–5 PM casual leisure waves**.
3. **Add Dock-Latch Confirmation Alerts to Eliminate `>24h` Timeouts**: **100% of all `5,335` over-24-hour timeout rides** occurred on classic bikes (`81.2%` casual). Pair fleet expansion with instant push confirmation chimes and 60-minute idle nudges to reduce locked-out inventory and billing disputes.
"""),
    ]

    nb["cells"] = cells
    with open(NB_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote upgraded reproducible notebook -> {NB_PATH} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
