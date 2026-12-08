"""
Builds the standalone, zero-dependency interactive HTML dashboard:
  dashboard/index.html

Embeds the pre-aggregated 6.04M-ride multi-dimensional cubes from
`outputs/analysis_results.json` so users can interactively filter by:
  - Data Scope (Primary Retained / All Incl. Excluded / Excluded Only)
  - Dual-handle Duration Band Slider (Negative -> Over 24 hrs)
  - Rider Type (All / Member / Casual)
  - Bike Type (All / Electric / Classic)
  - Day Type (All / Weekday / Weekend)
with dedicated views for Executive Overview, Hourly & Weekly Behavior,
Classic Bike Fleet Expansion, and Data Sensitivity / Excluded Audit.
"""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_JSON_PATH = PROJECT_ROOT / "outputs" / "analysis_results.json"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
OUT_HTML = DASHBOARD_DIR / "index.html"


def main() -> None:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Trim payload to exactly what the dashboard needs
    payload = {
        "audit": data["audit"],
        "calendar_days": data["calendar_days"],
        "overall_retained": data["overall_retained"],
        "rider_x_bike_retained": data["rider_x_bike_retained"],
        "status_x_bike": data["status_x_bike"],
        "status_x_rider": data["status_x_rider"],
        "station_completeness_by_bike": data["station_completeness_by_bike"],
        "monthly_summary": data["monthly_summary"],
        "daytype_summary": data["daytype_summary"],
        "classic_bike_highlights": data["classic_bike_highlights"],
        "cubes": data["dashboard_cubes"],
    }
    embedded_json = json.dumps(payload, separators=(",", ":"))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Cyclistic 12-Month Interactive Analytics Dashboard (Aug 2025 – Jul 2026)</title>
<style>
  :root {{
    --navy: #174578;
    --navy-dark: #0F2942;
    --blue: #2B6CB0;
    --sky: #4E87B4;
    --amber: #DD6B20;
    --amber-dark: #9C4221;
    --amber-soft: #F6AD55;
    --teal: #2C7A7B;
    --coral: #C53030;
    --purple: #805AD5;
    --slate-900: #1A202C;
    --slate-700: #2D3748;
    --slate-500: #4A5568;
    --slate-300: #CBD5E0;
    --slate-100: #EDF2F7;
    --bg: #F4F7FA;
    --card: #FFFFFF;
    --shadow: 0 2px 10px rgba(15, 41, 66, 0.06);
    --radius: 12px;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--slate-900);
    line-height: 1.45;
  }}
  header {{
    background: linear-gradient(135deg, var(--navy-dark) 0%, var(--navy) 65%, #1E5693 100%);
    color: white;
    padding: 20px 28px 18px;
    box-shadow: 0 3px 14px rgba(15, 41, 66, 0.18);
  }}
  .header-top {{
    max-width: 1420px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }}
  .brand h1 {{
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: -0.02em;
  }}
  .brand p {{
    font-size: 0.88rem;
    color: #CBD5E0;
    margin-top: 2px;
  }}
  .badge-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .badge {{
    background: rgba(255,255,255,0.13);
    border: 1px solid rgba(255,255,255,0.22);
    padding: 5px 11px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    color: #F7FAFC;
  }}
  .badge.accent {{
    background: rgba(221, 107, 32, 0.28);
    border-color: rgba(246, 173, 85, 0.65);
    color: #FEEBC8;
  }}

  .container {{
    max-width: 1420px;
    margin: 18px auto 40px;
    padding: 0 22px;
  }}

  /* Control Panel */
  .controls-card {{
    background: var(--card);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    border: 1px solid #E2E8F0;
    padding: 16px 20px;
    margin-bottom: 18px;
  }}
  .presets-bar {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    padding-bottom: 12px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--slate-100);
  }}
  .presets-label {{
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--slate-500);
    margin-right: 4px;
  }}
  .preset-btn {{
    border: 1px solid var(--slate-300);
    background: #F8FAFC;
    color: var(--slate-700);
    padding: 5px 11px;
    border-radius: 7px;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  .preset-btn:hover {{
    border-color: var(--navy);
    color: var(--navy);
    background: #EBF4FF;
  }}
  .preset-btn.active {{
    background: var(--navy);
    color: white;
    border-color: var(--navy);
  }}
  .preset-btn.warn.active {{
    background: var(--amber);
    border-color: var(--amber);
    color: white;
  }}
  .preset-btn.teal.active {{
    background: var(--teal);
    border-color: var(--teal);
    color: white;
  }}

  .filters-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(160px, 1fr)) minmax(280px, 1.8fr);
    gap: 14px;
    align-items: end;
  }}
  @media (max-width: 1120px) {{
    .filters-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .slider-group {{ grid-column: span 2; }}
  }}
  .filter-group label {{
    display: block;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--slate-500);
    margin-bottom: 5px;
  }}
  .filter-group select {{
    width: 100%;
    padding: 8px 10px;
    border-radius: 8px;
    border: 1px solid var(--slate-300);
    background: white;
    font-size: 0.86rem;
    font-weight: 600;
    color: var(--slate-900);
    cursor: pointer;
  }}
  .filter-group select:focus {{
    outline: 2px solid rgba(23, 69, 120, 0.25);
    border-color: var(--navy);
  }}

  /* Dual range slider */
  .slider-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 5px;
  }}
  .slider-readout {{
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--navy);
    background: #EBF4FF;
    padding: 2px 9px;
    border-radius: 999px;
  }}
  .dual-slider-wrap {{
    position: relative;
    height: 36px;
    display: flex;
    align-items: center;
  }}
  .slider-track {{
    position: absolute;
    left: 0; right: 0;
    height: 6px;
    background: #E2E8F0;
    border-radius: 999px;
  }}
  .slider-fill {{
    position: absolute;
    height: 6px;
    background: linear-gradient(90deg, var(--navy), var(--amber));
    border-radius: 999px;
  }}
  .dual-slider-wrap input[type="range"] {{
    position: absolute;
    width: 100%;
    pointer-events: none;
    -webkit-appearance: none;
    appearance: none;
    background: transparent;
    height: 6px;
  }}
  .dual-slider-wrap input[type="range"]::-webkit-slider-thumb {{
    -webkit-appearance: none;
    pointer-events: auto;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: white;
    border: 3px solid var(--navy);
    box-shadow: 0 1px 4px rgba(0,0,0,0.25);
    cursor: grab;
  }}
  .dual-slider-wrap input[type="range"]#durMax::-webkit-slider-thumb {{
    border-color: var(--amber);
  }}
  .slider-ticks {{
    display: flex;
    justify-content: space-between;
    font-size: 0.69rem;
    color: var(--slate-500);
    margin-top: -2px;
  }}

  /* Navigation Tabs */
  .tabs {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 18px;
  }}
  .tab-btn {{
    padding: 10px 18px;
    border-radius: 10px;
    border: 1px solid #D8E1EB;
    background: white;
    color: var(--slate-700);
    font-size: 0.88rem;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
  }}
  .tab-btn:hover {{ background: #F0F6FC; border-color: var(--sky); }}
  .tab-btn.active {{
    background: var(--navy);
    color: white;
    border-color: var(--navy);
    box-shadow: 0 3px 8px rgba(23, 69, 120, 0.25);
  }}
  .tab-panel {{ display: none; }}
  .tab-panel.active {{ display: block; }}

  /* KPI Grid */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-bottom: 18px;
  }}
  @media (max-width: 1100px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  .kpi-card {{
    background: var(--card);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow);
    border: 1px solid #E2E8F0;
    border-top: 4px solid var(--navy);
  }}
  .kpi-card.amber {{ border-top-color: var(--amber); }}
  .kpi-card.teal {{ border-top-color: var(--teal); }}
  .kpi-card.coral {{ border-top-color: var(--coral); }}
  .kpi-card.blue {{ border-top-color: var(--blue); }}
  .kpi-label {{
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--slate-500);
  }}
  .kpi-value {{
    font-size: 1.6rem;
    font-weight: 800;
    color: var(--slate-900);
    margin: 4px 0 2px;
    letter-spacing: -0.02em;
  }}
  .kpi-sub {{
    font-size: 0.78rem;
    color: var(--slate-500);
  }}

  /* Chart Cards */
  .chart-grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
    margin-bottom: 18px;
  }}
  .chart-grid.full {{ grid-template-columns: 1fr; }}
  @media (max-width: 980px) {{ .chart-grid {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: var(--card);
    border-radius: var(--radius);
    padding: 18px 20px;
    box-shadow: var(--shadow);
    border: 1px solid #E2E8F0;
  }}
  .card-head {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    margin-bottom: 12px;
  }}
  .card-title {{
    font-size: 1.02rem;
    font-weight: 800;
    color: var(--slate-900);
  }}
  .card-sub {{
    font-size: 0.8rem;
    color: var(--slate-500);
    margin-top: 2px;
  }}
  .legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    font-size: 0.78rem;
    font-weight: 600;
    color: var(--slate-700);
  }}
  .legend-item {{ display: flex; align-items: center; gap: 6px; }}
  .dot {{ width: 11px; height: 11px; border-radius: 3px; display: inline-block; }}
  .svg-wrap {{
    width: 100%;
    overflow-x: auto;
    position: relative;
  }}
  svg {{ display: block; width: 100%; height: auto; }}

  /* Data Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.84rem;
  }}
  th {{
    text-align: left;
    padding: 10px 12px;
    background: #F1F5F9;
    color: var(--slate-700);
    font-weight: 700;
    border-bottom: 2px solid var(--slate-300);
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  td {{
    padding: 9px 12px;
    border-bottom: 1px solid var(--slate-100);
    color: var(--slate-900);
  }}
  tr:hover td {{ background: #F8FAFC; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }}
  .pill {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
  }}
  .pill-navy {{ background: #EBF4FF; color: var(--navy); }}
  .pill-amber {{ background: #FEEBC8; color: var(--amber-dark); }}
  .pill-teal {{ background: #E6FFFA; color: var(--teal); }}
  .pill-coral {{ background: #FED7D7; color: var(--coral); }}

  .callout {{
    background: #F0F6FC;
    border-left: 4px solid var(--navy);
    padding: 13px 16px;
    border-radius: 8px;
    font-size: 0.85rem;
    color: var(--slate-700);
    margin-top: 12px;
  }}
  .callout.amber {{ background: #FFF8F1; border-left-color: var(--amber); }}
  .callout.teal {{ background: #F0FDFA; border-left-color: var(--teal); }}
  .callout strong {{ color: var(--slate-900); }}

  /* Floating Tooltip */
  #tooltip {{
    position: fixed;
    pointer-events: none;
    background: rgba(15, 41, 66, 0.95);
    color: white;
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 0.78rem;
    box-shadow: 0 6px 20px rgba(0,0,0,0.24);
    z-index: 9999;
    opacity: 0;
    transition: opacity 0.1s ease;
    max-width: 280px;
  }}
  #tooltip .tt-title {{ font-weight: 700; margin-bottom: 4px; color: #F6AD55; }}
  #tooltip .tt-row {{ display: flex; justify-content: space-between; gap: 14px; margin: 2px 0; }}
  footer {{
    text-align: center;
    padding: 20px;
    font-size: 0.78rem;
    color: var(--slate-500);
  }}
</style>
</head>
<body>

<header>
  <div class="header-top">
    <div class="brand">
      <h1>Cyclistic Bike-Share 12-Month Interactive Dashboard</h1>
      <p>Case Study 1 (Prepared for Lily Moreno &amp; Executive Team) &bull; Motivate International Inc. Divvy Public Data &bull; Aug 2025 – Jul 2026 (365 Days)</p>
    </div>
    <div class="badge-row">
      <span class="badge">6,037,978 Unique Rides Audited</span>
      <span class="badge">5,871,711 Retained (97.25%)</span>
      <span class="badge accent">Includes Excluded Data &amp; Classic Fleet Lens</span>
    </div>
  </div>
</header>

<div class="container">
  <!-- GLOBAL INTERACTIVE CONTROLS -->
  <section class="controls-card">
    <div class="presets-bar">
      <span class="presets-label">Quick Presets:</span>
      <button class="preset-btn active" id="presetPrimary" onclick="applyPreset('primary')">Primary Retained (&gt;1m – 24h)</button>
      <button class="preset-btn" id="presetCore" onclick="applyPreset('core')">Core Valid (1m – 3h)</button>
      <button class="preset-btn warn" id="presetExcluded" onclick="applyPreset('excluded')">Inspect Excluded Data (&le;60s, &gt;24h, DST)</button>
      <button class="preset-btn" id="presetAll" onclick="applyPreset('all')">All 6.04M Records</button>
      <button class="preset-btn teal" id="presetClassic" onclick="applyPreset('classic')">Classic Bike Fleet Focus</button>
      <button class="preset-btn" id="presetWeekend" onclick="applyPreset('weekend')">Weekend Casual Leisure</button>
    </div>

    <div class="filters-grid">
      <div class="filter-group">
        <label for="scopeFilter">Data Quality Scope</label>
        <select id="scopeFilter" onchange="onFilterChange()">
          <option value="retained">Primary Retained (&gt;1m – 24h)</option>
          <option value="all">All Records (Incl. Excluded)</option>
          <option value="excluded">Excluded Only (&le;60s, &gt;24h, Neg)</option>
        </select>
      </div>
      <div class="filter-group">
        <label for="riderFilter">Rider Category</label>
        <select id="riderFilter" onchange="onFilterChange()">
          <option value="all">All Riders (Member + Casual)</option>
          <option value="member">Annual Members Only</option>
          <option value="casual">Casual Riders Only</option>
        </select>
      </div>
      <div class="filter-group">
        <label for="bikeFilter">Bike Type</label>
        <select id="bikeFilter" onchange="onFilterChange()">
          <option value="all">All Bikes (Electric + Classic)</option>
          <option value="electric">Electric Bikes Only</option>
          <option value="classic">Classic Bikes Only</option>
        </select>
      </div>
      <div class="filter-group">
        <label for="dayTypeFilter">Day Type</label>
        <select id="dayTypeFilter" onchange="onFilterChange()">
          <option value="all">All Days (Mon – Sun)</option>
          <option value="weekday">Weekdays (Mon – Fri)</option>
          <option value="weekend">Weekends (Sat – Sun)</option>
        </select>
      </div>
      <div class="filter-group slider-group">
        <div class="slider-header">
          <label style="margin:0;">Ride Duration Range Slider</label>
          <span class="slider-readout" id="sliderReadout">1–5 min &rarr; 12–24 hrs</span>
        </div>
        <div class="dual-slider-wrap">
          <div class="slider-track"></div>
          <div class="slider-fill" id="sliderFill"></div>
          <input type="range" id="durMin" min="0" max="14" value="2" oninput="onSliderInput('min')" />
          <input type="range" id="durMax" min="0" max="14" value="13" oninput="onSliderInput('max')" />
        </div>
        <div class="slider-ticks">
          <span>Neg</span><span>1m</span><span>10m</span><span>30m</span><span>1h</span><span>3h</span><span>&gt;24h</span>
        </div>
      </div>
    </div>
  </section>

  <!-- TABS -->
  <nav class="tabs">
    <button class="tab-btn active" onclick="switchTab('overview', this)">1. Executive Overview &amp; Seasonality</button>
    <button class="tab-btn" onclick="switchTab('temporal', this)">2. Hourly &amp; Weekly Patterns</button>
    <button class="tab-btn" onclick="switchTab('classic', this)">3. Classic Bike Fleet Expansion</button>
    <button class="tab-btn" onclick="switchTab('audit', this)">4. Sensitivity &amp; Excluded Data Audit</button>
  </nav>

  <!-- LIVE KPI STRIP -->
  <section class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Filtered Rides</div>
      <div class="kpi-value" id="kpiTotal">—</div>
      <div class="kpi-sub" id="kpiTotalSub">—</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Annual Member Share</div>
      <div class="kpi-value" id="kpiMemberPct">—</div>
      <div class="kpi-sub" id="kpiMemberSub">—</div>
    </div>
    <div class="kpi-card amber">
      <div class="kpi-label">Casual Rider Share</div>
      <div class="kpi-value" id="kpiCasualPct">—</div>
      <div class="kpi-sub" id="kpiCasualSub">—</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-label">Avg Ride Duration</div>
      <div class="kpi-value" id="kpiAvgDur">—</div>
      <div class="kpi-sub" id="kpiAvgDurSub">—</div>
    </div>
    <div class="kpi-card teal">
      <div class="kpi-label">Classic vs. Electric</div>
      <div class="kpi-value" id="kpiClassicPct">—</div>
      <div class="kpi-sub" id="kpiClassicSub">—</div>
    </div>
  </section>

  <!-- TAB 1: EXECUTIVE OVERVIEW & SEASONALITY -->
  <section id="tab-overview" class="tab-panel active">
    <div class="chart-grid">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Monthly Ride Volume by Rider Category</div>
            <div class="card-sub">Responds live to all filters &amp; duration slider (Aug 2025 – Jul 2026)</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member</span>
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Casual</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartMonthly"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Ride Distribution Across Duration Bands</div>
            <div class="card-sub">Compare how short-trip commuters vs. long-tail leisure riders cluster</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member</span>
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Casual</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartBands"></div>
      </div>
    </div>

    <div class="chart-grid full">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Monthly Rider Share Shift &amp; Mean Duration</div>
            <div class="card-sub">Casual share drops sharply in winter (17.9% in Jan retained) and rebounds above 40% in Jun–Aug</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member Share %</span>
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Casual Share %</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartShareShift"></div>
        <div class="callout">
          <strong>Marketing Takeaway:</strong> Retained casual volume swings <strong>14.5&times;</strong> from winter trough (Jan '26: 23,878) to summer peak (Jul '26: 345,551), vs. <strong>4.5&times;</strong> for members. Launching annual membership promotions in <strong>April–May</strong> captures casual riders right as riding frequency accelerates.
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 2: HOURLY & WEEKLY PATTERNS -->
  <section id="tab-temporal" class="tab-panel">
    <div class="chart-grid">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">24-Hour Demand Curve (Filtered Slice)</div>
            <div class="card-sub">Toggle Day Type above to contrast Weekday twin commute peaks vs. Weekend leisure bell</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member</span>
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Casual</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartHourly"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Day-of-Week Ride Volume &amp; Casual Share</div>
            <div class="card-sub">Casual daily pace jumps +52% on weekends while member pace drops &minus;23%</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member</span>
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Casual</span>
            <span class="legend-item"><span class="dot" style="background:var(--coral)"></span>Casual %</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartDow"></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">Weekday vs. Weekend Retained Benchmarks (Full 12 Months)</div>
          <div class="card-sub">Daily-normalized across 261 weekdays and 104 weekend days</div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Day Type</th>
            <th>Rider Category</th>
            <th class="num">Total Retained Rides</th>
            <th class="num">Avg Rides / Day</th>
            <th class="num">Median (min)</th>
            <th class="num">Mean (min)</th>
            <th class="num">p75 (min)</th>
            <th class="num">p90 (min)</th>
          </tr>
        </thead>
        <tbody id="tableDayType"></tbody>
      </table>
    </div>
  </section>

  <!-- TAB 3: CLASSIC BIKE FLEET EXPANSION -->
  <section id="tab-classic" class="tab-panel">
    <div class="kpi-grid" style="grid-template-columns: repeat(4, 1fr);">
      <div class="kpi-card teal">
        <div class="kpi-label">Retained Classic Rides</div>
        <div class="kpi-value">1,885,891</div>
        <div class="kpi-sub">32.1% of retained fleet volume</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">May–Oct Concentration</div>
        <div class="kpi-value">73.5%</div>
        <div class="kpi-sub">6.4&times; peak-to-trough swing (Aug vs Jan)</div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-label">Casual Classic Tie-Up</div>
        <div class="kpi-value">15.98 min</div>
        <div class="kpi-sub">p90 = 58.05 min (2.1&times; member p90)</div>
      </div>
      <div class="kpi-card coral">
        <div class="kpi-label">Over-24h Timeouts</div>
        <div class="kpi-value">100% Classic</div>
        <div class="kpi-sub">5,335 of 5,335 (81.2% casual riders)</div>
      </div>
    </div>

    <div class="chart-grid">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Classic Bike Monthly Demand by Rider Type</div>
            <div class="card-sub">Strong warm-weather ramp indicates March–April pre-season deployment window</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Member Classic</span>
            <span class="legend-item"><span class="dot" style="background:var(--teal)"></span>Casual Classic</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartClassicMonthly"></div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Classic Bike Hourly Demand: Weekday vs. Weekend</div>
            <div class="card-sub">Daily-normalized rides/hour showing afternoon dock rebalancing bottlenecks</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--navy)"></span>Weekday Classic</span>
            <span class="legend-item"><span class="dot" style="background:var(--teal)"></span>Weekend Classic</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartClassicHourly"></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">Fleet Turnaround Comparison: Classic vs. Electric Bikes</div>
          <div class="card-sub">Classic bikes are held significantly longer per trip, reducing bikes-per-hour turnover</div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Rider Category</th>
            <th>Bike Type</th>
            <th class="num">Retained Rides</th>
            <th class="num">Share Within Rider</th>
            <th class="num">Median (min)</th>
            <th class="num">Mean (min)</th>
            <th class="num">p75 (min)</th>
            <th class="num">p90 (min)</th>
          </tr>
        </thead>
        <tbody id="tableRiderBike"></tbody>
      </table>
      <div class="callout teal">
        <strong>Classic Fleet Expansion Recommendations:</strong>
        (1) Stage new classic bikes ahead of the <strong>May–Oct surge</strong> (73.5% of annual demand);
        (2) Allocate extra dock capacity for <strong>Sat–Sun 11 AM–5 PM</strong> when casual classic rides stretch to a 58-minute p90;
        (3) Pair classic fleet growth with clearer <strong>dock-latch confirmation alerts</strong> to eliminate the 5,335 &gt;24h timeout trips (100% classic bikes).
      </div>
    </div>
  </section>

  <!-- TAB 4: DATA SENSITIVITY & EXCLUDED AUDIT -->
  <section id="tab-audit" class="tab-panel">
    <div class="chart-grid">
      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Excluded Records Breakdown (166,267 Rides | 2.75% of Raw)</div>
            <div class="card-sub">100% of short rides (&le;60s) occur on e-bikes; 100% of &gt;24h timeouts occur on classic bikes</div>
          </div>
        </div>
        <table>
          <thead>
            <tr>
              <th>Duration Status</th>
              <th class="num">Total Rides</th>
              <th class="num">% of Raw</th>
              <th class="num">Electric Bike</th>
              <th class="num">Classic Bike</th>
              <th class="num">Member</th>
              <th class="num">Casual</th>
            </tr>
          </thead>
          <tbody id="tableExcluded"></tbody>
        </table>
        <div class="callout amber">
          <strong>Daylight Saving Time (DST) Audit:</strong> All <strong>29 negative-duration rides</strong> occurred on <strong>Nov 2, 2025 (1:00–2:00 AM Fall Back)</strong> among 417 rides starting in that repeated hour. Another <strong>28 rides</strong> crossed the skipped 2:00 AM hour on <strong>Mar 8, 2026 (Spring Forward)</strong>. Excluding all DST transition hours changes medians and shares by <strong>0.00</strong>.
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <div>
            <div class="card-title">Corrected Monthly Short-Ride Anomaly Rate (% of All Rides)</div>
            <div class="card-sub">True monthly short-ride share stays consistently between 2.00% and 2.90%</div>
          </div>
          <div class="legend">
            <span class="legend-item"><span class="dot" style="background:var(--amber)"></span>Short Rides &le;60s (%)</span>
          </div>
        </div>
        <div class="svg-wrap" id="chartAnomalyRate"></div>
      </div>
    </div>

    <div class="card" style="margin-bottom: 18px;">
      <div class="card-head">
        <div>
          <div class="card-title">4-Cohort Duration Sensitivity Analysis</div>
          <div class="card-sub">Medians and rider shares are virtually invariant across definitions, whereas Casual Mean drops &minus;17.3% when long tails are capped</div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Dataset Cohort</th>
            <th class="num">Rides</th>
            <th class="num">% Raw</th>
            <th class="num">Member %</th>
            <th class="num">Member Med</th>
            <th class="num">Member Mean</th>
            <th class="num">Casual %</th>
            <th class="num">Casual Med</th>
            <th class="num">Casual Mean</th>
          </tr>
        </thead>
        <tbody id="tableSensitivity"></tbody>
      </table>
    </div>

    <div class="card">
      <div class="card-head">
        <div>
          <div class="card-title">Documented Data Limitations (Station &amp; GPS Scope Decision)</div>
          <div class="card-sub">Verified across all 6,037,978 unique 12-month records (extending the prior Carpet checkpoint audit)</div>
        </div>
      </div>
      <table>
        <thead>
          <tr>
            <th>Bike Type</th>
            <th class="num">Total 12M Rides</th>
            <th class="num">Missing Start Station</th>
            <th class="num">Missing End Station</th>
            <th class="num">Missing End Coords</th>
          </tr>
        </thead>
        <tbody id="tableStations"></tbody>
      </table>
      <div class="callout">
        <strong>Why Station &amp; Distance Analysis Are Excluded:</strong> Across all 12 months, <strong>21.09%</strong> of start stations and <strong>22.14%</strong> of end stations are null (concentrated in dockless e-bike rides whose GPS coordinates are rounded to 2 decimal places / ~1 km precision). Named station metadata also exhibits <code>Public Rack -</code> prefixes, <code>(ARCHIVE)</code> IDs, spelling aliases, and multi-kilometer coordinate shifts — making temporal, duration, and bike-type analyses (all <strong>100% complete</strong>) far more reliable.
      </div>
    </div>
  </section>
</div>

<div id="tooltip"></div>
<footer>
  Cyclistic 12-Month Analysis &bull; Built from 6,037,978 deduplicated Divvy records (Aug 2025 – Jul 2026) &bull; Zero-dependency interactive dashboard
</footer>

<script>
const DATA = {embedded_json};
const MONTHS = DATA.cubes.month_labels;
const DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
const BANDS = DATA.cubes.fine_bands;
const N_WEEKDAYS = DATA.calendar_days.weekdays;
const N_WEEKENDS = DATA.calendar_days.weekends;
const TOTAL_RAW = DATA.audit.total_12m_rides;

const state = {{
  scope: 'retained', // retained | all | excluded
  rider: 'all',      // all | member | casual
  bike: 'all',       // all | electric | classic
  dayType: 'all',    // all | weekday | weekend
  minBand: 2,        // 1–5 min
  maxBand: 13        // 12–24 hrs
}};

const fmtNum = n => Math.round(n).toLocaleString('en-US');
const fmtK = n => n >= 1e6 ? (n/1e6).toFixed(2)+'M' : (n >= 1000 ? (n/1000).toFixed(1)+'k' : String(Math.round(n)));
const fmtPct = p => p.toFixed(1) + '%';

const tt = document.getElementById('tooltip');
function showTT(evt, title, rows) {{
  let html = `<div class="tt-title">${{title}}</div>`;
  for (const [k, v] of rows) {{
    html += `<div class="tt-row"><span>${{k}}</span><strong>${{v}}</strong></div>`;
  }}
  tt.innerHTML = html;
  tt.style.opacity = '1';
  const x = Math.min(window.innerWidth - 290, evt.clientX + 14);
  const y = Math.min(window.innerHeight - 150, evt.clientY + 14);
  tt.style.left = x + 'px';
  tt.style.top = y + 'px';
}}
function hideTT() {{ tt.style.opacity = '0'; }}

function rowMatches(statusIdx, riderIdx, bikeIdx, dayTypeIdx, bandIdx) {{
  if (state.scope === 'retained' && statusIdx !== 0) return false;
  if (state.scope === 'excluded' && statusIdx === 0) return false;
  if (state.rider === 'member' && riderIdx !== 0) return false;
  if (state.rider === 'casual' && riderIdx !== 1) return false;
  if (state.bike === 'electric' && bikeIdx !== 0) return false;
  if (state.bike === 'classic' && bikeIdx !== 1) return false;
  if (dayTypeIdx !== null) {{
    if (state.dayType === 'weekday' && dayTypeIdx !== 0) return false;
    if (state.dayType === 'weekend' && dayTypeIdx !== 1) return false;
  }}
  if (bandIdx < state.minBand || bandIdx > state.maxBand) return false;
  return true;
}}

function syncControlsUI() {{
  document.getElementById('scopeFilter').value = state.scope;
  document.getElementById('riderFilter').value = state.rider;
  document.getElementById('bikeFilter').value = state.bike;
  document.getElementById('dayTypeFilter').value = state.dayType;
  document.getElementById('durMin').value = state.minBand;
  document.getElementById('durMax').value = state.maxBand;

  const pct1 = (state.minBand / 14) * 100;
  const pct2 = (state.maxBand / 14) * 100;
  const fill = document.getElementById('sliderFill');
  fill.style.left = pct1 + '%';
  fill.style.width = Math.max(2, pct2 - pct1) + '%';
  document.getElementById('sliderReadout').textContent =
    state.minBand === state.maxBand
      ? BANDS[state.minBand]
      : `${{BANDS[state.minBand]}} → ${{BANDS[state.maxBand]}}`;
}}

function clearActivePresets() {{
  document.querySelectorAll('.preset-btn').forEach(b => b.classList.remove('active'));
}}

function applyPreset(name) {{
  clearActivePresets();
  if (name === 'primary') {{
    Object.assign(state, {{ scope:'retained', rider:'all', bike:'all', dayType:'all', minBand:2, maxBand:13 }});
    document.getElementById('presetPrimary').classList.add('active');
  }} else if (name === 'core') {{
    Object.assign(state, {{ scope:'retained', rider:'all', bike:'all', dayType:'all', minBand:2, maxBand:10 }});
    document.getElementById('presetCore').classList.add('active');
  }} else if (name === 'excluded') {{
    Object.assign(state, {{ scope:'excluded', rider:'all', bike:'all', dayType:'all', minBand:0, maxBand:14 }});
    document.getElementById('presetExcluded').classList.add('active');
  }} else if (name === 'all') {{
    Object.assign(state, {{ scope:'all', rider:'all', bike:'all', dayType:'all', minBand:0, maxBand:14 }});
    document.getElementById('presetAll').classList.add('active');
  }} else if (name === 'classic') {{
    Object.assign(state, {{ scope:'retained', rider:'all', bike:'classic', dayType:'all', minBand:2, maxBand:13 }});
    document.getElementById('presetClassic').classList.add('active');
  }} else if (name === 'weekend') {{
    Object.assign(state, {{ scope:'retained', rider:'casual', bike:'all', dayType:'weekend', minBand:2, maxBand:13 }});
    document.getElementById('presetWeekend').classList.add('active');
  }}
  syncControlsUI();
  renderAllDynamic();
}}

function onFilterChange() {{
  clearActivePresets();
  state.scope = document.getElementById('scopeFilter').value;
  state.rider = document.getElementById('riderFilter').value;
  state.bike = document.getElementById('bikeFilter').value;
  state.dayType = document.getElementById('dayTypeFilter').value;
  // Auto-expand slider bounds if user selects excluded/all and slider currently hides excluded bands
  if (state.scope === 'excluded' && state.minBand >= 2 && state.maxBand <= 13) {{
    state.minBand = 0; state.maxBand = 14;
  }} else if (state.scope === 'retained' && (state.minBand < 2 || state.maxBand > 13)) {{
    state.minBand = Math.max(2, state.minBand);
    state.maxBand = Math.min(13, state.maxBand);
  }}
  syncControlsUI();
  renderAllDynamic();
}}

function onSliderInput(which) {{
  clearActivePresets();
  let mn = parseInt(document.getElementById('durMin').value, 10);
  let mx = parseInt(document.getElementById('durMax').value, 10);
  if (mn > mx) {{
    if (which === 'min') mx = mn; else mn = mx;
  }}
  state.minBand = mn;
  state.maxBand = mx;
  // If user slides into excluded bands (0,1,14) while on retained, automatically switch scope to 'all'
  if ((mn < 2 || mx > 13) && state.scope === 'retained') {{
    state.scope = 'all';
  }}
  syncControlsUI();
  renderAllDynamic();
}}

function switchTab(id, btn) {{
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('tab-' + id).classList.add('active');
  btn.classList.add('active');
}}

// =====================================================================
// SVG CHART RENDERERS (Pure Vanilla JS — Crisp, Responsive, Interactive)
// =====================================================================
function renderMonthlyChart(mMem, mCas) {{
  const W = 640, H = 300, pad = {{ t: 22, r: 16, b: 48, l: 54 }};
  const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
  const totals = mMem.map((v, i) => v + mCas[i]);
  const maxVal = Math.max(10, ...totals) * 1.14;
  const barW = (cw / 12) * 0.64;

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let g = 0; g <= 4; g++) {{
    const y = pad.t + ch - (ch * g / 4);
    const val = maxVal * g / 4;
    svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
    svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{fmtK(val)}}</text>`;
  }}
  for (let i = 0; i < 12; i++) {{
    const cx = pad.l + (i + 0.5) * (cw / 12);
    const x = cx - barW / 2;
    const hM = (mMem[i] / maxVal) * ch;
    const hC = (mCas[i] / maxVal) * ch;
    const yM = pad.t + ch - hM;
    const yC = yM - hC;
    const tot = totals[i];
    const mPct = tot ? (mMem[i]/tot*100).toFixed(1)+'%' : '0%';
    const cPct = tot ? (mCas[i]/tot*100).toFixed(1)+'%' : '0%';
    svg += `<g class="bar-grp" style="cursor:pointer"
      onmousemove="showTT(event, '${{MONTHS[i]}}', [['Total Rides','${{fmtNum(tot)}}'],['Members','${{fmtNum(mMem[i])}} (${{mPct}})'],['Casuals','${{fmtNum(mCas[i])}} (${{cPct}})']])"
      onmouseleave="hideTT()">`;
    svg += `<rect x="${{x}}" y="${{yM}}" width="${{barW}}" height="${{hM}}" fill="#174578" rx="2"/>`;
    svg += `<rect x="${{x}}" y="${{yC}}" width="${{barW}}" height="${{hC}}" fill="#DD6B20" rx="2"/>`;
    if (tot > 0) {{
      svg += `<text x="${{cx}}" y="${{yC-5}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1A202C">${{fmtK(tot)}}</text>`;
    }}
    svg += `<text x="${{cx}}" y="${{H-18}}" text-anchor="middle" font-size="10" font-weight="600" fill="#2D3748" transform="rotate(-28 ${{cx}} ${{H-18}})">${{MONTHS[i]}}</text>`;
    svg += `</g>`;
  }}
  svg += `</svg>`;
  document.getElementById('chartMonthly').innerHTML = svg;
}}

function renderBandChart(bMem, bCas) {{
  const activeIdxs = [];
  for (let i = state.minBand; i <= state.maxBand; i++) activeIdxs.push(i);
  const W = 640, H = 300, pad = {{ t: 22, r: 16, b: 56, l: 54 }};
  const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
  const maxVal = Math.max(10, ...activeIdxs.map(i => Math.max(bMem[i], bCas[i]))) * 1.15;
  const slot = cw / Math.max(1, activeIdxs.length);
  const bw = Math.min(26, slot * 0.38);

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let g = 0; g <= 4; g++) {{
    const y = pad.t + ch - (ch * g / 4);
    svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
    svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{fmtK(maxVal * g / 4)}}</text>`;
  }}
  activeIdxs.forEach((bIdx, pos) => {{
    const cx = pad.l + (pos + 0.5) * slot;
    const hM = (bMem[bIdx] / maxVal) * ch;
    const hC = (bCas[bIdx] / maxVal) * ch;
    const tot = bMem[bIdx] + bCas[bIdx];
    svg += `<g style="cursor:pointer"
      onmousemove="showTT(event, 'Band: ${{BANDS[bIdx]}}', [['Total Rides','${{fmtNum(tot)}}'],['Members','${{fmtNum(bMem[bIdx])}}'],['Casuals','${{fmtNum(bCas[bIdx])}}']])"
      onmouseleave="hideTT()">`;
    svg += `<rect x="${{cx - bw - 1}}" y="${{pad.t + ch - hM}}" width="${{bw}}" height="${{hM}}" fill="#174578" rx="2"/>`;
    svg += `<rect x="${{cx + 1}}" y="${{pad.t + ch - hC}}" width="${{bw}}" height="${{hC}}" fill="#DD6B20" rx="2"/>`;
    svg += `<text x="${{cx}}" y="${{H - 16}}" text-anchor="end" font-size="9.5" font-weight="600" fill="#2D3748" transform="rotate(-35 ${{cx}} ${{H-16}})">${{BANDS[bIdx]}}</text>`;
    svg += `</g>`;
  }});
  svg += `</svg>`;
  document.getElementById('chartBands').innerHTML = svg;
}}

function renderShareShiftChart(mMem, mCas) {{
  const W = 1280, H = 225, pad = {{ t: 18, r: 24, b: 36, l: 48 }};
  const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
  const barW = (cw / 12) * 0.58;
  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let g = 0; g <= 4; g++) {{
    const y = pad.t + ch - (ch * g / 4);
    svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
    svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="11" fill="#4A5568">${{g*25}}%</text>`;
  }}
  for (let i = 0; i < 12; i++) {{
    const tot = mMem[i] + mCas[i];
    const cPct = tot ? (mCas[i] / tot) * 100 : 0;
    const mPct = tot ? (mMem[i] / tot) * 100 : 0;
    const cx = pad.l + (i + 0.5) * (cw / 12);
    const x = cx - barW / 2;
    const hC = (cPct / 100) * ch;
    const hM = (mPct / 100) * ch;
    svg += `<g style="cursor:pointer"
      onmousemove="showTT(event, '${{MONTHS[i]}} Composition', [['Member Share','${{mPct.toFixed(1)}}% (${{fmtNum(mMem[i])}})'],['Casual Share','${{cPct.toFixed(1)}}% (${{fmtNum(mCas[i])}})']])"
      onmouseleave="hideTT()">`;
    svg += `<rect x="${{x}}" y="${{pad.t + ch - hC}}" width="${{barW}}" height="${{hC}}" fill="#DD6B20" rx="2"/>`;
    svg += `<rect x="${{x}}" y="${{pad.t + ch - hC - hM}}" width="${{barW}}" height="${{hM}}" fill="#174578" rx="2"/>`;
    if (cPct >= 12) svg += `<text x="${{cx}}" y="${{pad.t + ch - hC/2 + 4}}" text-anchor="middle" font-size="11" font-weight="700" fill="white">${{cPct.toFixed(1)}}%</text>`;
    if (mPct >= 12) svg += `<text x="${{cx}}" y="${{pad.t + ch - hC - hM/2 + 4}}" text-anchor="middle" font-size="11" font-weight="700" fill="white">${{mPct.toFixed(1)}}%</text>`;
    svg += `<text x="${{cx}}" y="${{H-12}}" text-anchor="middle" font-size="11" font-weight="700" fill="#2D3748">${{MONTHS[i]}}</text>`;
    svg += `</g>`;
  }}
  svg += `</svg>`;
  document.getElementById('chartShareShift').innerHTML = svg;
}}

function renderHourlyChart(hMem, hCas) {{
  const W = 640, H = 300, pad = {{ t: 20, r: 18, b: 40, l: 54 }};
  const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
  const maxVal = Math.max(10, ...hMem, ...hCas) * 1.14;
  const xAt = h => pad.l + (h / 23) * cw;
  const yAt = v => pad.t + ch - (v / maxVal) * ch;

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let g = 0; g <= 4; g++) {{
    const y = pad.t + ch - (ch * g / 4);
    svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
    svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{fmtK(maxVal * g / 4)}}</text>`;
  }}
  const buildPath = arr => arr.map((v, i) => `${{i===0?'M':'L'}}${{xAt(i).toFixed(1)}},${{yAt(v).toFixed(1)}}`).join(' ');
  const buildArea = arr => buildPath(arr) + ` L${{xAt(23).toFixed(1)}},${{(pad.t+ch).toFixed(1)}} L${{xAt(0).toFixed(1)}},${{(pad.t+ch).toFixed(1)}} Z`;
  svg += `<path d="${{buildArea(hMem)}}" fill="#174578" opacity="0.10"/>`;
  svg += `<path d="${{buildArea(hCas)}}" fill="#DD6B20" opacity="0.12"/>`;
  svg += `<path d="${{buildPath(hMem)}}" fill="none" stroke="#174578" stroke-width="2.6"/>`;
  svg += `<path d="${{buildPath(hCas)}}" fill="none" stroke="#DD6B20" stroke-width="2.6"/>`;
  for (let h = 0; h < 24; h++) {{
    const x = xAt(h);
    if (h % 2 === 0) svg += `<text x="${{x}}" y="${{H-14}}" text-anchor="middle" font-size="10" font-weight="600" fill="#2D3748">${{h}}:00</text>`;
    svg += `<circle cx="${{x}}" cy="${{yAt(hMem[h])}}" r="3.4" fill="#174578"/>`;
    svg += `<circle cx="${{x}}" cy="${{yAt(hCas[h])}}" r="3.4" fill="#DD6B20"/>`;
    svg += `<rect x="${{x - cw/46}}" y="${{pad.t}}" width="${{cw/23}}" height="${{ch}}" fill="transparent" style="cursor:pointer"
      onmousemove="showTT(event, 'Hour ${{h}}:00 – ${{h}}:59', [['Members','${{fmtNum(hMem[h])}}'],['Casuals','${{fmtNum(hCas[h])}}'],['Total','${{fmtNum(hMem[h]+hCas[h])}}']])"
      onmouseleave="hideTT()"/>`;
  }}
  svg += `</svg>`;
  document.getElementById('chartHourly').innerHTML = svg;
}}

function renderDowChart(dMem, dCas) {{
  const W = 640, H = 300, pad = {{ t: 22, r: 42, b: 36, l: 52 }};
  const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
  const maxVal = Math.max(10, ...dMem, ...dCas) * 1.18;
  const slot = cw / 7, bw = slot * 0.34;
  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let g = 0; g <= 4; g++) {{
    const y = pad.t + ch - (ch * g / 4);
    svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
    svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{fmtK(maxVal * g / 4)}}</text>`;
  }}
  const pctPts = [];
  for (let d = 0; d < 7; d++) {{
    const cx = pad.l + (d + 0.5) * slot;
    const hM = (dMem[d] / maxVal) * ch;
    const hC = (dCas[d] / maxVal) * ch;
    const tot = dMem[d] + dCas[d];
    const cPct = tot ? (dCas[d] / tot) * 100 : 0;
    const yPct = pad.t + ch - (Math.min(65, cPct) / 65) * ch;
    pctPts.push([cx, yPct, cPct]);
    svg += `<g style="cursor:pointer"
      onmousemove="showTT(event, '${{DATA.cubes.days[d]}}', [['Members','${{fmtNum(dMem[d])}}'],['Casuals','${{fmtNum(dCas[d])}}'],['Casual Share','${{cPct.toFixed(1)}}%']])"
      onmouseleave="hideTT()">`;
    svg += `<rect x="${{cx - bw - 1}}" y="${{pad.t + ch - hM}}" width="${{bw}}" height="${{hM}}" fill="#174578" rx="2"/>`;
    svg += `<rect x="${{cx + 1}}" y="${{pad.t + ch - hC}}" width="${{bw}}" height="${{hC}}" fill="#DD6B20" rx="2"/>`;
    svg += `<text x="${{cx}}" y="${{H-12}}" text-anchor="middle" font-size="11" font-weight="700" fill="#2D3748">${{DAYS[d]}}</text>`;
    svg += `</g>`;
  }}
  const line = pctPts.map((p,i) => `${{i===0?'M':'L'}}${{p[0].toFixed(1)}},${{p[1].toFixed(1)}}`).join(' ');
  svg += `<path d="${{line}}" fill="none" stroke="#C53030" stroke-width="2.2"/>`;
  pctPts.forEach(([x,y,p]) => {{
    svg += `<circle cx="${{x}}" cy="${{y}}" r="4" fill="#C53030"/>`;
    svg += `<text x="${{x}}" y="${{y-8}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#C53030">${{p.toFixed(0)}}%</text>`;
  }});
  svg += `</svg>`;
  document.getElementById('chartDow').innerHTML = svg;
}}

// =====================================================================
// DYNAMIC AGGREGATION & RENDER LOOP
// =====================================================================
function renderAllDynamic() {{
  const mMem = new Array(12).fill(0), mCas = new Array(12).fill(0);
  const bMem = new Array(15).fill(0), bCas = new Array(15).fill(0);
  let totN = 0, memN = 0, casN = 0, elecN = 0, clasN = 0, durSum = 0;

  for (const r of DATA.cubes.time_cube) {{
    const [m, dt, rid, bik, st, band, n, dsum] = r;
    if (!rowMatches(st, rid, bik, dt, band)) continue;
    totN += n; durSum += dsum;
    if (rid === 0) {{ memN += n; mMem[m] += n; bMem[band] += n; }}
    else {{ casN += n; mCas[m] += n; bCas[band] += n; }}
    if (bik === 0) elecN += n; else clasN += n;
  }}

  // KPIs
  document.getElementById('kpiTotal').textContent = fmtNum(totN);
  document.getElementById('kpiTotalSub').textContent = `${{(totN / TOTAL_RAW * 100).toFixed(2)}}% of 6,037,978 unique 12M rides`;
  document.getElementById('kpiMemberPct').textContent = totN ? fmtPct(memN / totN * 100) : '0.0%';
  document.getElementById('kpiMemberSub').textContent = `${{fmtNum(memN)}} member rides`;
  document.getElementById('kpiCasualPct').textContent = totN ? fmtPct(casN / totN * 100) : '0.0%';
  document.getElementById('kpiCasualSub').textContent = `${{fmtNum(casN)}} casual rides`;
  document.getElementById('kpiAvgDur').textContent = totN ? (durSum / totN).toFixed(1) + ' min' : '—';
  document.getElementById('kpiAvgDurSub').textContent = `Weighted mean across active duration filter`;
  document.getElementById('kpiClassicPct').textContent = totN ? fmtPct(clasN / totN * 100) : '0.0%';
  document.getElementById('kpiClassicSub').textContent = `Classic (${{fmtK(clasN)}}) vs. Electric (${{fmtK(elecN)}})`;

  renderMonthlyChart(mMem, mCas);
  renderBandChart(bMem, bCas);
  renderShareShiftChart(mMem, mCas);

  // Hourly cube
  const hMem = new Array(24).fill(0), hCas = new Array(24).fill(0);
  for (const r of DATA.cubes.hour_cube) {{
    const [dt, hr, rid, bik, st, band, n] = r;
    if (!rowMatches(st, rid, bik, dt, band)) continue;
    if (rid === 0) hMem[hr] += n; else hCas[hr] += n;
  }}
  renderHourlyChart(hMem, hCas);

  // Day-of-week cube
  const dMem = new Array(7).fill(0), dCas = new Array(7).fill(0);
  for (const r of DATA.cubes.dow_cube) {{
    const [dw, rid, bik, st, band, n] = r;
    const dt = dw >= 5 ? 1 : 0;
    if (!rowMatches(st, rid, bik, dt, band)) continue;
    if (rid === 0) dMem[dw] += n; else dCas[dw] += n;
  }}
  renderDowChart(dMem, dCas);
}}

// =====================================================================
// STATIC SPECIALIST TABS (Classic Bike Fleet & Sensitivity/Audit)
// =====================================================================
function renderStaticSections() {{
  // DayType table
  document.getElementById('tableDayType').innerHTML = DATA.daytype_summary.map(r => `
    <tr>
      <td><strong>${{r.day_type}}</strong></td>
      <td><span class="pill ${{r.member_casual==='member'?'pill-navy':'pill-amber'}}">${{r.member_casual}}</span></td>
      <td class="num">${{fmtNum(r.ride_count)}}</td>
      <td class="num">${{fmtNum(r.avg_rides_per_day)}}</td>
      <td class="num">${{r.median_min.toFixed(2)}}</td>
      <td class="num">${{r.mean_min.toFixed(2)}}</td>
      <td class="num">${{r.p75_min.toFixed(2)}}</td>
      <td class="num">${{r.p90_min.toFixed(2)}}</td>
    </tr>
  `).join('');

  // Rider x Bike table
  document.getElementById('tableRiderBike').innerHTML = DATA.rider_x_bike_retained.map(r => `
    <tr>
      <td><span class="pill ${{r.member_casual==='member'?'pill-navy':'pill-amber'}}">${{r.member_casual}}</span></td>
      <td><span class="pill ${{r.rideable_type==='classic_bike'?'pill-teal':'pill-navy'}}">${{r.rideable_type.replace('_',' ')}}</span></td>
      <td class="num">${{fmtNum(r.ride_count)}}</td>
      <td class="num">${{r.pct_within_rider.toFixed(1)}}%</td>
      <td class="num">${{r.median_min.toFixed(2)}}</td>
      <td class="num">${{r.mean_min.toFixed(2)}}</td>
      <td class="num">${{r.p75_min.toFixed(2)}}</td>
      <td class="num">${{r.p90_min.toFixed(2)}}</td>
    </tr>
  `).join('');

  // Classic Monthly Chart
  const cmM = DATA.monthly_summary.map(m => m.classic_member_rides);
  const cmC = DATA.monthly_summary.map(m => m.classic_casual_rides);
  {{
    const W = 640, H = 285, pad = {{ t: 22, r: 16, b: 46, l: 50 }};
    const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
    const tots = cmM.map((v,i) => v + cmC[i]);
    const maxV = Math.max(...tots) * 1.15;
    const bw = (cw / 12) * 0.62;
    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    for (let g = 0; g <= 4; g++) {{
      const y = pad.t + ch - ch*g/4;
      svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
      svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{fmtK(maxV*g/4)}}</text>`;
    }}
    for (let i = 0; i < 12; i++) {{
      const cx = pad.l + (i+0.5)*(cw/12), x = cx - bw/2;
      const hM = (cmM[i]/maxV)*ch, hC = (cmC[i]/maxV)*ch;
      svg += `<g style="cursor:pointer"
        onmousemove="showTT(event, 'Classic Bikes: ${{MONTHS[i]}}', [['Total Classic','${{fmtNum(tots[i])}}'],['Member Classic','${{fmtNum(cmM[i])}}'],['Casual Classic','${{fmtNum(cmC[i])}}']])"
        onmouseleave="hideTT()">`;
      svg += `<rect x="${{x}}" y="${{pad.t+ch-hM}}" width="${{bw}}" height="${{hM}}" fill="#174578" rx="2"/>`;
      svg += `<rect x="${{x}}" y="${{pad.t+ch-hM-hC}}" width="${{bw}}" height="${{hC}}" fill="#2C7A7B" rx="2"/>`;
      svg += `<text x="${{cx}}" y="${{pad.t+ch-hM-hC-5}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#1A202C">${{fmtK(tots[i])}}</text>`;
      svg += `<text x="${{cx}}" y="${{H-16}}" text-anchor="middle" font-size="10" font-weight="600" fill="#2D3748" transform="rotate(-28 ${{cx}} ${{H-16}})">${{MONTHS[i]}}</text>`;
      svg += `</g>`;
    }}
    svg += `</svg>`;
    document.getElementById('chartClassicMonthly').innerHTML = svg;
  }}

  // Classic Hourly (Weekday vs Weekend daily-normalized)
  const cwH = new Array(24).fill(0), ceH = new Array(24).fill(0);
  for (const r of DATA.cubes.hour_cube) {{
    const [dt, hr, rid, bik, st, band, n] = r;
    if (st === 0 && bik === 1) {{
      if (dt === 0) cwH[hr] += n / N_WEEKDAYS;
      else ceH[hr] += n / N_WEEKENDS;
    }}
  }}
  {{
    const W = 640, H = 285, pad = {{ t: 20, r: 18, b: 38, l: 48 }};
    const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
    const maxV = Math.max(...cwH, ...ceH) * 1.15;
    const xAt = h => pad.l + (h/23)*cw, yAt = v => pad.t + ch - (v/maxV)*ch;
    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    for (let g = 0; g <= 4; g++) {{
      const y = pad.t + ch - ch*g/4;
      svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
      svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{Math.round(maxV*g/4)}}</text>`;
    }}
    const pW = cwH.map((v,i)=>`${{i===0?'M':'L'}}${{xAt(i).toFixed(1)}},${{yAt(v).toFixed(1)}}`).join(' ');
    const pE = ceH.map((v,i)=>`${{i===0?'M':'L'}}${{xAt(i).toFixed(1)}},${{yAt(v).toFixed(1)}}`).join(' ');
    svg += `<path d="${{pW}}" fill="none" stroke="#174578" stroke-width="2.6"/>`;
    svg += `<path d="${{pE}}" fill="none" stroke="#2C7A7B" stroke-width="2.6"/>`;
    for (let h = 0; h < 24; h++) {{
      if (h % 2 === 0) svg += `<text x="${{xAt(h)}}" y="${{H-12}}" text-anchor="middle" font-size="10" font-weight="600" fill="#2D3748">${{h}}:00</text>`;
      svg += `<circle cx="${{xAt(h)}}" cy="${{yAt(cwH[h])}}" r="3.2" fill="#174578"/>`;
      svg += `<circle cx="${{xAt(h)}}" cy="${{yAt(ceH[h])}}" r="3.2" fill="#2C7A7B"/>`;
      svg += `<rect x="${{xAt(h)-cw/46}}" y="${{pad.t}}" width="${{cw/23}}" height="${{ch}}" fill="transparent" style="cursor:pointer"
        onmousemove="showTT(event, 'Classic Demand at ${{h}}:00', [['Weekday avg/hr','${{Math.round(cwH[h])}}'],['Weekend avg/hr','${{Math.round(ceH[h])}}']])"
        onmouseleave="hideTT()"/>`;
    }}
    svg += `</svg>`;
    document.getElementById('chartClassicHourly').innerHTML = svg;
  }}

  // Excluded breakdown table
  const statuses = ["Retained", "Short ride (<=60 sec)", "Over 24 hours", "Negative duration"];
  document.getElementById('tableExcluded').innerHTML = statuses.map(st => {{
    const sb = DATA.status_x_bike[st] || {{}};
    const sr = DATA.status_x_rider[st] || {{}};
    const tot = (sb.electric_bike || 0) + (sb.classic_bike || 0);
    const pill = st === 'Retained' ? 'pill-navy' : (st === 'Negative duration' ? 'pill-coral' : 'pill-amber');
    return `<tr>
      <td><span class="pill ${{pill}}">${{st}}</span></td>
      <td class="num">${{fmtNum(tot)}}</td>
      <td class="num">${{(tot / TOTAL_RAW * 100).toFixed(2)}}%</td>
      <td class="num">${{fmtNum(sb.electric_bike || 0)}}</td>
      <td class="num">${{fmtNum(sb.classic_bike || 0)}}</td>
      <td class="num">${{fmtNum(sr.member || 0)}}</td>
      <td class="num">${{fmtNum(sr.casual || 0)}}</td>
    </tr>`;
  }}).join('');

  // Anomaly rate chart (bug-fixed true %)
  {{
    const rates = DATA.monthly_summary.map(m => m.short_pct_of_raw);
    const W = 640, H = 265, pad = {{ t: 24, r: 18, b: 44, l: 48 }};
    const cw = W - pad.l - pad.r, ch = H - pad.t - pad.b;
    const maxR = 3.5;
    const xAt = i => pad.l + (i+0.5)*(cw/12), yAt = v => pad.t + ch - (v/maxR)*ch;
    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    for (let g = 0; g <= 7; g++) {{
      const val = g * 0.5, y = yAt(val);
      svg += `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W-pad.r}}" y2="${{y}}" stroke="#E2E8F0" stroke-dasharray="4 3"/>`;
      if (g % 2 === 0) svg += `<text x="${{pad.l-8}}" y="${{y+4}}" text-anchor="end" font-size="10.5" fill="#4A5568">${{val.toFixed(1)}}%</text>`;
    }}
    const lp = rates.map((v,i)=>`${{i===0?'M':'L'}}${{xAt(i).toFixed(1)}},${{yAt(v).toFixed(1)}}`).join(' ');
    svg += `<path d="${{lp}}" fill="none" stroke="#DD6B20" stroke-width="2.6"/>`;
    rates.forEach((v,i) => {{
      const m = DATA.monthly_summary[i];
      svg += `<circle cx="${{xAt(i)}}" cy="${{yAt(v)}}" r="4.5" fill="#DD6B20" style="cursor:pointer"
        onmousemove="showTT(event, '${{MONTHS[i]}} Excluded Audit', [['Short <=60s','${{fmtNum(m.short_rides_le_60s)}} (${{v.toFixed(2)}}%)'],['Over 24 hrs','${{fmtNum(m.over_24h_rides)}} (${{m.over_24h_pct_of_raw.toFixed(2)}}%)'],['Neg DST','${{m.negative_dst_rides}}']])"
        onmouseleave="hideTT()"/>`;
      svg += `<text x="${{xAt(i)}}" y="${{yAt(v)-9}}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#9C4221">${{v.toFixed(2)}}%</text>`;
      svg += `<text x="${{xAt(i)}}" y="${{H-16}}" text-anchor="middle" font-size="10" font-weight="600" fill="#2D3748" transform="rotate(-28 ${{xAt(i)}} ${{H-16}})">${{MONTHS[i]}}</text>`;
    }});
    svg += `</svg>`;
    document.getElementById('chartAnomalyRate').innerHTML = svg;
  }}

  // 4-Cohort sensitivity table
  document.getElementById('tableSensitivity').innerHTML = DATA.audit.sensitivity_cohorts.map(c => `
    <tr>
      <td><strong>${{c.cohort}}</strong></td>
      <td class="num">${{fmtNum(c.total_rides)}}</td>
      <td class="num">${{c.pct_of_raw.toFixed(2)}}%</td>
      <td class="num">${{c.by_rider.member.share_pct.toFixed(2)}}%</td>
      <td class="num">${{c.by_rider.member.median_min.toFixed(2)}}m</td>
      <td class="num">${{c.by_rider.member.mean_min.toFixed(2)}}m</td>
      <td class="num">${{c.by_rider.casual.share_pct.toFixed(2)}}%</td>
      <td class="num">${{c.by_rider.casual.median_min.toFixed(2)}}m</td>
      <td class="num">${{c.by_rider.casual.mean_min.toFixed(2)}}m</td>
    </tr>
  `).join('');

  // Station completeness by bike type
  document.getElementById('tableStations').innerHTML = DATA.station_completeness_by_bike.map(r => `
    <tr>
      <td><strong>${{r.rideable_type.replace('_',' ')}}</strong></td>
      <td class="num">${{fmtNum(r.total_rides)}}</td>
      <td class="num">${{r.missing_start_pct.toFixed(2)}}%</td>
      <td class="num">${{r.missing_end_pct.toFixed(2)}}%</td>
      <td class="num">${{r.missing_end_coords_pct.toFixed(2)}}%</td>
    </tr>
  `).join('');
}}

// Init
syncControlsUI();
renderStaticSections();
renderAllDynamic();
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    size_kb = OUT_HTML.stat().st_size / 1024
    print(f"Built standalone interactive HTML dashboard -> {OUT_HTML} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
