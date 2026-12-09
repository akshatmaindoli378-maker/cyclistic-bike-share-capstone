# Cyclistic Bike-Share Case Study: 12-Month Ridership Analysis

![Period](https://img.shields.io/badge/Data_Window-Aug_2025_%E2%80%93_Jul_2026-174578?style=flat-square)
![Records](https://img.shields.io/badge/Unique_Rides-6,037,978-2B6CB0?style=flat-square)
![Retained](https://img.shields.io/badge/Primary_Retained-97.25%25_(5.87M)-2C7A7B?style=flat-square)
![Stack](https://img.shields.io/badge/Stack-Python_%7C_Parquet_%7C_Tableau_%7C_HTML-DD6B20?style=flat-square)

**Google Data Analytics Professional Certificate Capstone — Case Study 1 (*"How Does a Bike-Share Navigate Speedy Success?"*)**  
*By **Akshat Maindoli**  |  Prepared for **Lily Moreno (Director of Marketing)** & the **Cyclistic Executive Team***

---

## Quick Links to Deliverables

| Deliverable | Format | Link |
|---|---|---|
| **Interactive Tableau Public Workbook** (3 Dashboards) | Live Web App | 🔗 [**View Live Workbook on Tableau Public**](https://public.tableau.com/app/profile/akshat.maindoli/viz/GoogleCapstoneProjectAnalysingCyclisticData/ExecutiveDashboard) |
| **Standalone Interactive HTML Dashboard** (Live Duration Sliders & Excluded Toggle) | Live Web App (GitHub Pages) | 📊 [**Launch Interactive HTML Dashboard**](https://akshatmaindoli378-maker.github.io/cyclistic-bike-share-capstone/dashboard/) · [`source`](dashboard/index.html) |
| **12-Slide Executive Presentation** (6-Step Rubric + Bonus Lens) | PDF (Inline Preview) & `.pptx` | 📑 [**View Slides PDF**](reports/Cyclistic_12_Month_Analysis.pdf) · [Download `.pptx`](reports/Cyclistic_12_Month_Analysis.pptx) |
| **Full Executive Capstone Report** (ROCCC Audit, Charts & Portfolio Intro) | Markdown Report | 📄 [`reports/executive_report.md`](reports/executive_report.md) |
| **Reproducible Analysis Notebook** (Executed End-to-End) | Kaggle (Live) & Jupyter | 📓 [**View on Kaggle**](https://www.kaggle.com/code/akshatmaindoli/cyclistic-12-month-bike-share-capstone-6-04m-ride) · [`12_month_analysis.ipynb`](12_month_analysis.ipynb) |
| **12-Slide Speaker Script & Outline** | Markdown Outline | 🗣️ [`reports/slide_deck_outline.md`](reports/slide_deck_outline.md) |

> **Interactive Views**: Explore the live 3-tab [Tableau Public Workbook](https://public.tableau.com/app/profile/akshat.maindoli/viz/GoogleCapstoneProjectAnalysingCyclisticData/ExecutiveDashboard) (Executive Dashboard `1400 × 900`, Classic Bike Fleet `1400 × 900`, and Data Audit & Sensitivity `1300 × 800`) or launch the [Live Interactive HTML Dashboard](https://akshatmaindoli378-maker.github.io/cyclistic-bike-share-capstone/dashboard/) directly in your browser.

---

## Project Overview

In this capstone case study for **Cyclistic** (modeled on Chicago & Evanston's Divvy bike-share network), I analyzed **6,037,978 unique bike trips** across 12 complete months (**August 1, 2025 – July 31, 2026**) following the six-step data analysis process (**Ask, Prepare, Process, Analyze, Share, Act**) to answer **how annual members and casual riders use Cyclistic bikes differently**.

Using **Python (Pandas, PyArrow Parquet, Matplotlib)** to clean and audit a dataset **5.8× larger than Excel's 1.05M-row limit**—paired with **Tableau Public** and a standalone interactive HTML dashboard—I verified that **5,871,711 retained rides (97.25%)** reveal two sharply distinct customer profiles, backed by a 4-cohort sensitivity check and a dedicated operational lens for Divvy's planned **Classic Bike Fleet Expansion**.

---

## Executive Snapshot (Primary Retained Dataset: 5,871,711 Rides)

| Metric | Annual Members | Casual Riders | Key Contrast |
|---|---:|---:|---|
| **Retained Rides (`>1m` to `≤24h`)** | **3,802,825** (`64.77%`) | **2,068,886** (`35.23%`) | Members drive nearly two-thirds of volume |
| **Electric vs. Classic Split** | `66.40%` Electric / `33.60%` Classic | **`70.61%` Electric** / `29.39%` Classic | Casuals adopt e-bikes *more* than members |
| **Median / Mean / p90 Duration** | `8.75m` / `12.27m` / `23.62m` | **`11.48m`** / `18.94m` / `37.44m` | Casual trips run **+31% longer at median** |
| **Rides Exceeding 30 Minutes** | `5.5%` (`56.9%` finish in 1–10m) | **`14.3%`** (`2.6×` member rate) | Heavy casual leisure tail |
| **Weekday vs. Weekend Pace** | `11,164/day` → `8,549/day` (`−23.4%`) | `4,934/day` → **`7,511/day` (`+52.2%`)** | Opposite weekly rhythms |
| **Mode Day of Week** | **Wednesday** (`610,050` rides) | **Saturday** (`438,666` rides; `47.6%` share) | Mid-week commute vs. weekend leisure |
| **Winter-to-Summer Swing (Jan → Jul)** | `4.5×` (reaches `82.15%` share in Jan) | **`14.5×`** (`23,878` → `345,551`) | Extreme casual seasonality |

---

## Visual Highlights

### 1. Overall Rider Mix & Counterintuitive E-Bike Adoption
![Overall Rider and Bike Split](outputs/charts/04_overall_rider_and_bike_split.png)

### 2. Bimodal Weekday Commute Peaks vs. Unimodal Weekend Leisure
![Hourly Patterns by Day Type](outputs/charts/05_hourly_patterns_by_daytype.png)

### 3. Extreme Casual Seasonality & Winter Behavioral Convergence
![Monthly Seasonality and Rider Share](outputs/charts/07_monthly_seasonality_rider_share.png)

### 4. Secondary Lens — Classic Bike Fleet Expansion (1.89M Retained Rides)
![Classic Bike Fleet Expansion](outputs/charts/12_classic_bike_fleet_expansion.png)

---

## Top 3 Marketing Recommendations (Primary Goal)

1. **Launch a Pre-Summer Membership Conversion Push (April – July)**
   - Deploy a *"Summer Starter"* Annual Plan (e.g., discounted first 2 months or 3 free e-bike unlocks) across geo-targeted Chicago social media, email, and lakeside digital ads in **April–May** ahead of the **14.5×** casual surge into July (`>40%` Jun–Aug share).
2. **Deploy a Weekend Leisure-to-Annual Upgrade Funnel (Sat–Sun, 11 AM – 5 PM)**
   - Trigger an automated in-app and email upgrade offer immediately after a casual user completes their **2nd weekend ride within 30 days**, targeting **781,115 weekend trips** (`+52.2%` pace, `47.6%` Saturday share, `13.4m` median / `43.5m` p90).
3. **Roll Out Personalized In-App E-Bike Savings Receipts**
   - Display live cost-savings math on post-ride digital receipts and monthly emails (*"As an Annual Member, your e-bike rides this month would have cost \$X less"*), converting the **70.6% casual e-bike majority** (`1.46M` trips).

### Bonus Operational Playbook — Classic Bike Fleet Expansion
- **Stage rollouts in March–April** ahead of the **73.5% May–October demand window** (`6.4×` Aug vs. Jan).
- **Buffer classic docks** before weekday `4–6 PM` commuter peaks and Sat–Sun `11 AM–5 PM` casual peaks (where casual classic trips reach a **58.05-min p90 hold time**).
- **Add dock-latch confirmation alerts** to curb the **5,335 annual `>24h` timeout rides** (**100% classic bikes**, `81.2%` casual).

---

## 6-Step Data Analysis Summary

- **1. Ask**: Defined Lily Moreno's core question (*how members and casuals use Cyclistic bikes differently*) for the Cyclistic Executive Team alongside Divvy's Classic Bike Fleet Expansion lens.
- **2. Prepare**: Audited 14 public Divvy CSVs (`7,676,721` raw rows) under the **Motivate International Inc.** Divvy Data License Agreement across all 5 **ROCCC** criteria, documenting strict **no-PII** boundaries and why **Python + Parquet + Tableau** replaced Excel.
- **3. Process**: Removed `35` cross-month `ride_id` overlaps, verified `365/365` days (`0` null or 0-sec durations), audited all `166,267` excluded records (`160,903` short `≤60s` [100% e-bike], `5,335` `>24h` [100% classic], `29` Nov 2 DST Fall Back negative durations + `28` Mar 8 Spring Forward rides), and corrected an earlier draft denominator bug.
- **4. Analyze**: Computed exact descriptive benchmarks (`mean`, `median`, `max`, IQR/p90, mode day of week) and scaled weekday/weekend normalized behavioral curves across all 12 months.
- **5. Share**: Verified conclusions across **4 sensitivity cohorts** (`<0.45%` share shift, `<0.42m` median shift vs. `−17.3%` casual mean shift), documented station/GPS unreliability (`21.1%–22.1%` missing on dockless e-bikes with ~1 km rounded GPS), and applied a high-contrast, colorblind-safe Navy/Amber visual system.
- **6. Act**: Delivered the exact **Top 3 Recommendations**, a **90-day pilot roadmap** (including CRM testing on weekday/winter utilitarian casuals), and **4 internal data requests** (hashed rider IDs, pass revenue logs, aggregated billing ZIPs, assistive bike & weather telemetry).

---

## Repository Structure

```text
├── 12_month_analysis.ipynb          # Reproducible, end-to-end executed Jupyter Notebook
├── README.md                        # Portfolio overview & reproduction guide
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Excludes 193 MB Parquet cache & raw CSVs (>100 MB GitHub limit)
├── dashboard/
│   └── index.html                   # Standalone zero-dependency interactive HTML dashboard
├── data/
│   └── dataset_audit_summary.json   # Complete 12-month cleaning & sensitivity audit JSON
│   # (cyclistic_12m_classified.parquet is excluded via .gitignore; rebuilt by build_dataset.py)
├── outputs/
│   ├── analysis_results.json        # Pre-aggregated KPI & dashboard cube JSON
│   ├── charts/                      # 12 publication-ready 220-DPI PNG visualizations
│   └── tableau_data/                # Tableau-optimized CSVs & 5-sheet Cyclistic_Tableau_Data.xlsx
├── reports/
│   ├── Cyclistic_12_Month_Analysis.pdf   # 12-slide 220-DPI widescreen PDF (GitHub/LinkedIn ready)
│   ├── Cyclistic_12_Month_Analysis.pptx  # 12-slide rubric-aligned PowerPoint deck
│   ├── executive_report.md               # Full narrative capstone report & portfolio intro
│   └── slide_deck_outline.md             # Slide-by-slide speaker script
├── scripts/
│   ├── build_dataset.py             # Raw CSV ingestion, deduplication, audit & Parquet builder
│   ├── run_full_analysis.py         # Full 12M analytics engine & 12 PNG chart generator
│   ├── build_notebook.py            # Programmatic notebook builder
│   ├── build_dashboard.py           # Standalone HTML dashboard builder
│   ├── build_tableau_pack.py        # Tableau Public CSV & Excel pack builder
│   ├── build_pptx.py                # 12-slide PowerPoint generator
│   └── export_pptx_pdf.py           # High-resolution 16:9 PDF exporter
└── tableau/
    ├── Preferences.tps              # Custom colorblind-safe Tableau brand palette
    ├── DATA_DICTIONARY.md           # Tableau cube schema & metric definitions
    ├── TABLEAU_DASHBOARD_BUILD_GUIDE.md
    └── TABLEAU_WEB_BROWSER_GUIDE.md
```

---

## How to Reproduce Locally

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Download the 12-month Divvy trip CSVs** (`Aug 2025 – Jul 2026`, including boundary months if applicable) from [Divvy Trip Data](https://divvy-tripdata.s3.amazonaws.com/index.html) into `data/raw_csvs/`.
3. **Run the end-to-end pipeline**:
   ```bash
   python scripts/build_dataset.py data/raw_csvs
   python scripts/run_full_analysis.py
   python scripts/build_tableau_pack.py
   python scripts/build_dashboard.py
   python scripts/build_pptx.py
   python scripts/export_pptx_pdf.py
   python scripts/build_notebook.py
   ```
4. **Open outputs**: View `dashboard/index.html` in any browser, open `reports/Cyclistic_12_Month_Analysis.pptx`, or explore `12_month_analysis.ipynb`.

---

## Data License & Attribution

Public trip data is made available by **Motivate International Inc.** under the [Divvy Data License Agreement](https://divvybikes.com/data-license-agreement). *Cyclistic* is a fictional bike-share company created for the Google Data Analytics Professional Certificate capstone project. All personally identifiable information (PII) is excluded from the public dataset.
