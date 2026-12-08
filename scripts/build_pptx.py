"""
Generates the polished 12-slide 16:9 executive PowerPoint presentation:
  reports/Cyclistic_12_Month_Analysis.pptx

Aligned to the official Google Data Analytics Capstone Case Study 1 rubric
(Ask, Prepare [ROCCC & Licensing], Process, Analyze, Share, Act [Top 3
Recommendations + Next Steps & Additional Data]) plus the dedicated
Classic Bike Fleet Expansion secondary lens.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
REPORTS_DIR = PROJECT_ROOT / "reports"
OUT_PPTX = REPORTS_DIR / "Cyclistic_12_Month_Analysis.pptx"

# Brand Palette (High-contrast, colorblind-safe)
C_NAVY_DARK = RGBColor(0x0F, 0x29, 0x42)
C_NAVY = RGBColor(0x17, 0x45, 0x78)
C_BLUE = RGBColor(0x2B, 0x6C, 0xB0)
C_AMBER = RGBColor(0xDD, 0x6B, 0x20)
C_AMBER_LIGHT = RGBColor(0xFE, 0xEB, 0xC8)
C_TEAL = RGBColor(0x2C, 0x7A, 0x7B)
C_CORAL = RGBColor(0xC5, 0x30, 0x30)
C_SLATE_DARK = RGBColor(0x1A, 0x20, 0x2C)
C_SLATE_MID = RGBColor(0x4A, 0x55, 0x68)
C_BG_SOFT = RGBColor(0xF4, 0xF7, 0xFA)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE0)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    """Insert PNG preserving exact aspect ratio, centered inside bounding box."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_header(slide, phase_tag: str, title: str, subtitle: str, slide_idx: int, total_slides: int, accent=C_NAVY) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    hdr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.10), SLIDE_W, Inches(1.02))
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = C_BG_SOFT
    hdr.line.fill.background()

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.42), Inches(0.24), Inches(1.52), Inches(0.36))
    pill.fill.solid()
    pill.fill.fore_color.rgb = accent
    pill.line.fill.background()
    tf = pill.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = phase_tag
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = C_WHITE

    tb = slide.shapes.add_textbox(Inches(2.08), Inches(0.16), Inches(10.8), Inches(0.52))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(20.5)
    r.font.bold = True
    r.font.color.rgb = C_SLATE_DARK

    tb2 = slide.shapes.add_textbox(Inches(2.08), Inches(0.66), Inches(10.8), Inches(0.38))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = C_SLATE_MID

    ft = slide.shapes.add_textbox(Inches(0.45), Inches(7.14), Inches(11.1), Inches(0.28))
    p_f = ft.text_frame.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Akshat Maindoli  |  Google Data Analytics Professional Certificate  |  Cyclistic Case Study (Aug 2025 – Jul 2026)  |  Motivate International Inc. Data"
    r_f.font.size = Pt(8.6)
    r_f.font.color.rgb = C_SLATE_MID

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.14), Inches(1.3), Inches(0.28))
    p_g = pg.text_frame.paragraphs[0]
    p_g.alignment = PP_ALIGN.RIGHT
    r_g = p_g.add_run()
    r_g.text = f"{slide_idx} / {total_slides}"
    r_g.font.size = Pt(9)
    r_g.font.bold = True
    r_g.font.color.rgb = C_SLATE_MID


def add_kpi_card(slide, left: float, top: float, width: float, height: float,
                 label: str, value: str, sub: str, accent=C_NAVY) -> None:
    # Crisp rectangular card matches the top accent stripe seamlessly
    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = C_WHITE
    card.line.color.rgb = C_BORDER
    card.line.width = Pt(1)

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.16), Inches(width - 0.32), Inches(height - 0.22))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = label.upper()
    r1.font.size = Pt(8.8)
    r1.font.bold = True
    r1.font.color.rgb = C_SLATE_MID

    p2 = tf.add_paragraph()
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = value
    r2.font.size = Pt(20)
    r2.font.bold = True
    r2.font.color.rgb = accent

    p3 = tf.add_paragraph()
    p3.space_before = Pt(2)
    r3 = p3.add_run()
    r3.text = sub
    r3.font.size = Pt(9.4)
    r3.font.color.rgb = C_SLATE_MID


def add_bullets_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    bullets: list[tuple[str, str]],
    accent=C_NAVY,
    font_sz: float = 10.6,
    head_sz: float = 12.6,
    space_before: float = 8.0,
    top_accent: bool = False,
) -> None:
    shape_kind = MSO_SHAPE.RECTANGLE if top_accent else MSO_SHAPE.ROUNDED_RECTANGLE
    box = slide.shapes.add_shape(shape_kind, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = C_BG_SOFT
    box.line.color.rgb = C_BORDER
    box.line.width = Pt(0.9)

    y_pad = 0.14
    if top_accent:
        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = accent
        stripe.line.fill.background()
        y_pad = 0.18

    tb = slide.shapes.add_textbox(Inches(left + 0.20), Inches(top + y_pad), Inches(width - 0.40), Inches(height - y_pad - 0.10))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = heading
    r0.font.size = Pt(head_sz)
    r0.font.bold = True
    r0.font.color.rgb = accent

    for lead, body in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(space_before)
        rb = p.add_run()
        rb.text = f"• {lead}: "
        rb.font.size = Pt(font_sz)
        rb.font.bold = True
        rb.font.color.rgb = C_SLATE_DARK
        rt = p.add_run()
        rt.text = body
        rt.font.size = Pt(font_sz)
        rt.font.color.rgb = C_SLATE_MID


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text.strip()


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 12

    # =========================================================================
    # SLIDE 1 (TITLE) — CASE STUDY 1 HERO
    # =========================================================================
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_NAVY_DARK
    bg.line.fill.background()

    acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(6.95), SLIDE_W, Inches(0.55))
    acc.fill.solid()
    acc.fill.fore_color.rgb = C_AMBER
    acc.line.fill.background()

    tag = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(0.85), Inches(5.45), Inches(0.38))
    tag.fill.solid()
    tag.fill.fore_color.rgb = C_TEAL
    tag.line.fill.background()
    p_t = tag.text_frame.paragraphs[0]
    p_t.alignment = PP_ALIGN.CENTER
    r_t = p_t.add_run()
    r_t.text = "CYCLISTIC CASE STUDY 1  •  ASK  |  PREPARE  |  PROCESS  |  ANALYZE  |  SHARE  |  ACT"
    r_t.font.size = Pt(9.5)
    r_t.font.bold = True
    r_t.font.color.rgb = C_WHITE

    tb = s.shapes.add_textbox(Inches(0.9), Inches(1.42), Inches(11.5), Inches(3.15))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = "How Does a Bike-Share Navigate Speedy Success?"
    r.font.size = Pt(38)
    r.font.bold = True
    r.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph()
    p2.space_before = Pt(10)
    r2 = p2.add_run()
    r2.text = "12-Month Behavioral Analysis of Annual Members vs. Casual Riders  |  August 2025 – July 2026"
    r2.font.size = Pt(17.5)
    r2.font.color.rgb = C_AMBER_LIGHT

    p3 = tf.add_paragraph()
    p3.space_before = Pt(16)
    r3 = p3.add_run()
    r3.text = (
        "Prepared for Lily Moreno (Director of Marketing) & the Cyclistic Executive Team\n"
        "Primary Objective: Convert casual riders into annual members   |   Secondary Lens: Classic Bike Fleet Expansion"
    )
    r3.font.size = Pt(12.2)
    r3.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE0)

    p4 = tf.add_paragraph()
    p4.space_before = Pt(16)
    r4a = p4.add_run()
    r4a.text = "By Akshat Maindoli"
    r4a.font.size = Pt(13.5)
    r4a.font.bold = True
    r4a.font.color.rgb = C_WHITE
    r4b = p4.add_run()
    r4b.text = "   |   Google Data Analytics Professional Certificate Capstone"
    r4b.font.size = Pt(13.0)
    r4b.font.color.rgb = C_AMBER_LIGHT

    hero_kpis = [
        ("6,037,978", "Unique 12-Month Rides (365 Days)"),
        ("5,871,711", "Primary Retained Dataset (97.25%)"),
        ("64.8% vs. 35.2%", "Member vs. Casual Retained Split"),
    ]
    for i, (val, lbl) in enumerate(hero_kpis):
        x = 0.9 + i * 3.95
        chip = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(4.88), Inches(3.65), Inches(1.28))
        chip.fill.solid()
        chip.fill.fore_color.rgb = C_NAVY
        chip.line.color.rgb = RGBColor(0x4E, 0x87, 0xB4)
        chip.line.width = Pt(1.2)
        ctf = chip.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.alignment = PP_ALIGN.CENTER
        cr1 = cp1.add_run()
        cr1.text = val
        cr1.font.size = Pt(24)
        cr1.font.bold = True
        cr1.font.color.rgb = C_WHITE
        cp2 = ctf.add_paragraph()
        cp2.alignment = PP_ALIGN.CENTER
        cp2.space_before = Pt(4)
        cr2 = cp2.add_run()
        cr2.text = lbl
        cr2.font.size = Pt(11)
        cr2.font.color.rgb = C_AMBER_LIGHT

    set_notes(s, "Introduce Case Study 1 following the 6-step data analysis process (Ask, Prepare, Process, Analyze, Share, Act), prepared for Lily Moreno and the Cyclistic Executive Team using 12 complete months of Divvy trip data (Aug 2025 – Jul 2026).")

    # =========================================================================
    # SLIDE 2 (ASK) — BUSINESS TASK & KEY STAKEHOLDERS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "1. ASK", "Business Task, Key Stakeholders & Project Scope",
               "Understanding behavioral differences between rider segments to maximize profitable annual memberships", 2, TOTAL, C_NAVY)

    # Prominent Business Task callout banner (clean left-aligned text inside)
    bt = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(1.28), Inches(12.43), Inches(1.18))
    bt.fill.solid()
    bt.fill.fore_color.rgb = C_NAVY
    bt.line.fill.background()
    bt_bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(1.28), Inches(0.10), Inches(1.18))
    bt_bar.fill.solid()
    bt_bar.fill.fore_color.rgb = C_AMBER
    bt_bar.line.fill.background()

    bt_tb = s.shapes.add_textbox(Inches(0.72), Inches(1.38), Inches(11.95), Inches(0.98))
    bt_tf = bt_tb.text_frame
    bt_tf.word_wrap = True
    bt_p1 = bt_tf.paragraphs[0]
    bt_p1.alignment = PP_ALIGN.LEFT
    bt_r1 = bt_p1.add_run()
    bt_r1.text = "BUSINESS TASK STATEMENT"
    bt_r1.font.size = Pt(10)
    bt_r1.font.bold = True
    bt_r1.font.color.rgb = C_AMBER_LIGHT
    bt_p2 = bt_tf.add_paragraph()
    bt_p2.alignment = PP_ALIGN.LEFT
    bt_p2.space_before = Pt(4)
    bt_r2 = bt_p2.add_run()
    bt_r2.text = (
        "Analyze 12 months of historical Cyclistic trip data (Aug 2025 – Jul 2026) to determine how annual members and casual riders "
        "use Cyclistic bikes differently — providing evidence-backed insights and top three recommendations to convert casual riders into annual members."
    )
    bt_r2.font.size = Pt(13)
    bt_r2.font.bold = True
    bt_r2.font.color.rgb = C_WHITE

    add_bullets_box(s, 0.45, 2.68, 6.10, 4.24, "Key Stakeholders & Business Context", [
        ("Lily Moreno (Director of Marketing)", "Project sponsor responsible for email, social media, and digital conversion campaigns; assigned core question #1."),
        ("Cyclistic Executive Team", "Detail-oriented leadership approving the final marketing strategy based on rigorous data insights and visuals."),
        ("Marketing Analytics Team", "Team investigating rider differences, membership value drivers, and digital media tactics."),
        ("Profitability Context", "Finance confirmed annual members are significantly more profitable than single-ride and full-day pass casual riders."),
        ("Secondary Operational Lens", "Evaluate classic-bike demand peaks and hold times to guide Divvy's planned classic-bike fleet expansion."),
    ], accent=C_NAVY, font_sz=11.0, head_sz=13.0, space_before=10.5, top_accent=True)

    add_bullets_box(s, 6.78, 2.68, 6.10, 4.24, "Deliverables Mapped to the 6-Step Process", [
        ("1. Ask", "Clear business task statement and stakeholder alignment (Slide 2)."),
        ("2. Prepare", "Data sources, Motivate International Inc. license, privacy, ROCCC audit, and tool stack (Slide 3)."),
        ("3. Process", "Cleaning rules, 35 duplicate removals, DST audit, and excluded-data transparency (Slide 4)."),
        ("4. Analyze", "Overall, bike-type, hourly, weekly, monthly, and duration comparisons (Slides 5–8)."),
        ("5. Share", "4-cohort sensitivity check, limitations, colorblind-safe visuals & interactive dashboards (Slide 9)."),
        ("6. Act", "Top 3 recommendations, 90-day next steps, additional data requests & Classic Fleet lens (Slides 10–12)."),
    ], accent=C_AMBER, font_sz=10.8, head_sz=13.0, space_before=9.0, top_accent=True)

    set_notes(s, "State the exact business task assigned by Lily Moreno: answering how annual members and casual riders differ so the Executive Team can approve a data-backed conversion campaign, while also informing Divvy's planned classic-bike fleet expansion.")

    # =========================================================================
    # SLIDE 3 (PREPARE) — DATA SOURCES, LICENSING, PRIVACY & ROCCC
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "2. PREPARE", "Data Sources, Licensing, Privacy & ROCCC Credibility Audit",
               "First-party Divvy trip records (Motivate International Inc.) audited for credibility, privacy, and scale", 3, TOTAL, C_BLUE)

    add_kpi_card(s, 0.45, 1.28, 2.95, 1.18, "Source Files", "14 CSVs", "7,676,721 raw rows ingested", C_NAVY)
    add_kpi_card(s, 3.60, 1.28, 2.95, 1.18, "Exact 12M Window", "6,037,978", "365/365 days (Aug '25 – Jul '26)", C_BLUE)
    add_kpi_card(s, 6.75, 1.28, 2.95, 1.18, "License & Privacy", "Public / No PII", "Motivate International Inc. license", C_TEAL)
    add_kpi_card(s, 9.90, 1.28, 2.98, 1.18, "Core Tool Stack", "Python + Tableau", "6M rows > Excel's 1.05M row cap", C_AMBER)

    add_bullets_box(s, 0.45, 2.66, 6.10, 4.28, "ROCCC Data Credibility Evaluation", [
        ("Reliable", "Automated bike/dock telemetry across 365 consecutive days; 100% complete timestamps, rider types, and bike types (station nulls audited & excluded)."),
        ("Original", "First-party operational trip logs published directly by Lyft / Motivate International Inc. for Chicago's Divvy network."),
        ("Comprehensive", "Captures all 6,037,978 unique trips across 12 full months (13 original attributes + source_file lineage column)."),
        ("Current", "Most recent 12-month rolling cycle (August 1, 2025 – July 31, 2026) reflecting modern e-bike adoption (68% share)."),
        ("Cited", "Publicly hosted under Motivate International Inc.'s Divvy Data License Agreement with full provenance preserved."),
    ], accent=C_BLUE, font_sz=11.0, head_sz=13.0, space_before=10.5, top_accent=True)

    add_bullets_box(s, 6.78, 2.66, 6.10, 4.28, "Privacy Constraints & Why Python + Tableau", [
        ("Strict PII Privacy", "No rider names, emails, or credit-card links are included. We cannot verify Chicago residency or count repeat single-pass purchases per person."),
        ("Why Python Over Spreadsheets", "Excel caps at 1,048,576 rows per sheet — our 6.04M-row dataset is 5.8× larger. Python (Pandas + PyArrow Parquet) processes all 12 months reproducibly in <2 seconds."),
        ("Interactive Sharing Stack", "Pre-aggregated 6.04M-ride cubes power both a zero-setup HTML dashboard and a live 3-tab Tableau Public workbook with duration sliders."),
        ("Data Organization", "Raw CSVs stored read-only; cleaned dataset cached as Parquet (cyclistic_12m_classified.parquet) with automated audit JSON."),
    ], accent=C_NAVY, font_sz=11.0, head_sz=13.0, space_before=12.0, top_accent=True)

    set_notes(s, "Address every Prepare guiding question from the Case Study Roadmap: Motivate International Inc. licensing, PII privacy boundaries, full ROCCC assessment, and why Python + Parquet + Tableau were selected over Excel for a 6.04M-row dataset.")

    # =========================================================================
    # SLIDE 4 (PROCESS) — DATA CLEANING, VALIDATION & EXCLUDED AUDIT
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "3. PROCESS", "Data Cleaning, Transformation & Excluded-Data Audit",
               "97.25% retained (>60 sec to ≤24 hrs); all 166,267 excluded records audited and toggleable in dashboards", 4, TOTAL, C_NAVY)

    add_picture_fit(s, CHARTS_DIR / "01_data_cleaning_composition.png", 0.35, 1.22, 8.62, 5.74)
    add_bullets_box(s, 9.08, 1.26, 3.84, 5.68, "Process Log & Cleaning Rules", [
        ("Deduplication", "Removed 35 cross-month boundary ride_id overlaps; verified 0 null and 0-second durations."),
        ("Feature Engineering", "Derived ride_duration (min), day_of_week, day_type, hour_of_day, season, and DST flags."),
        ("Retained (97.25%)", "5,871,711 rides (>60 sec to ≤24 hrs) form our primary behavioral dataset."),
        ("Short ≤60s (2.67%)", "160,903 rides excluded per Divvy guidance (true monthly rate: 2.00%–2.90%; 100% e-bike)."),
        ("Over 24h (0.09%)", "5,335 timeout rides (100% classic bike; 81.2% casual riders)."),
        ("Negative DST (<0.01%)", "29 rides on Nov 2, 2025 (1–2 AM Fall Back); 28 Mar 8 Spring Forward rides also flagged."),
    ], accent=C_AMBER, font_sz=10.8, head_sz=13.0, space_before=12.0, top_accent=True)

    set_notes(s, "Document every Process step: deduplication, derived columns (ride_length/duration, day_of_week), Divvy's 60-second rule, DST transition verification, and confirmation that excluded data remains inspectable in both dashboards.")

    # =========================================================================
    # SLIDE 5 (ANALYZE) — OVERALL RIDER & BIKE-TYPE COMPARISON
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "4. ANALYZE", "Overall Rider & Bike-Type Comparison (Retained Dataset)",
               "Members drive 64.8% of trips; casual riders choose electric bikes at a higher rate than members (70.6%)", 5, TOTAL, C_NAVY)

    add_picture_fit(s, CHARTS_DIR / "04_overall_rider_and_bike_split.png", 0.35, 1.20, 12.60, 4.54)
    add_bullets_box(s, 0.45, 5.82, 12.43, 1.18, "Descriptive Benchmarks (5,871,711 Retained Rides)", [
        ("Rider Split & Mode Day", "Annual Members logged 3,802,825 rides (64.77%, mode day = Wednesday) vs. 2,068,886 for Casual Riders (35.23%, mode day = Saturday)."),
        ("E-Bike Adoption Leverage", "70.6% of casual rides use electric bikes (vs. 66.4% of members) despite higher per-minute & unlock fees — a high-intent financial conversion lever."),
    ], accent=C_NAVY, font_sz=10.6, head_sz=12.4, space_before=6.5, top_accent=True)

    set_notes(s, "Share top-level descriptive stats including ride shares, mode day of week (Wednesday for members, Saturday for casuals), and the counterintuitive finding that casual riders adopt electric bikes even more heavily than members.")

    # =========================================================================
    # SLIDE 6 (ANALYZE) — HOURLY & WEEKLY USAGE PATTERNS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "4. ANALYZE", "Hourly & Weekly Usage Patterns",
               "Members commute on weekdays (8 AM / 5 PM peaks); casual daily pace jumps +52% on weekend afternoons", 6, TOTAL, C_NAVY)

    add_picture_fit(s, CHARTS_DIR / "05_hourly_patterns_by_daytype.png", 0.30, 1.18, 6.34, 4.56)
    add_picture_fit(s, CHARTS_DIR / "06_weekly_day_of_week_patterns.png", 6.68, 1.18, 6.34, 4.56)

    add_bullets_box(s, 0.45, 5.82, 12.43, 1.18, "Weekday vs. Weekend Contrast (Normalized Across 261 Weekdays & 104 Weekend Days)", [
        ("Weekday Commute Core", "Members average 11,164 rides/day on weekdays (2.26× casuals' 4,934/day), peaking mid-week on Wednesday (610k rides) at 8 AM & 5 PM."),
        ("Weekend Leisure Flip", "Casual pace surges +52.2% on weekends (7,511/day) while member pace drops −23.4% (8,549/day); Saturday reaches 47.6% casual share (439k rides)."),
    ], accent=C_NAVY, font_sz=10.6, head_sz=12.4, space_before=6.5, top_accent=True)

    set_notes(s, "Contrast the bimodal weekday member commute signature against the unimodal weekend afternoon casual leisure bell curve.")

    # =========================================================================
    # SLIDE 7 (ANALYZE) — MONTHLY & SEASONAL USAGE PATTERNS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "4. ANALYZE", "Monthly & Seasonal Usage Patterns",
               "Casual ridership drops 93% below peak in winter while member share expands to 82.2%", 7, TOTAL, C_NAVY)

    add_picture_fit(s, CHARTS_DIR / "07_monthly_seasonality_rider_share.png", 0.30, 1.18, 6.35, 4.56)
    add_picture_fit(s, CHARTS_DIR / "08_bike_type_seasonality.png", 6.70, 1.18, 6.32, 4.56)

    add_bullets_box(s, 0.45, 5.82, 12.43, 1.18, "Seasonal Dynamics & Winter Convergence", [
        ("14.5× Casual Swing", "Retained casual rides drop from 323.5k (Aug '25) to 23.9k (Jan '26) before surging to 345.6k (Jul '26); member share peaks at 82.15% in January."),
        ("Winter Convergence & E-Bike Trend", "In January, casual median duration falls to 7.11 min (matching members' 7.17 min) — utilitarian winter riders. Electric share grew from 63.4% to 72.1%."),
    ], accent=C_AMBER, font_sz=10.6, head_sz=12.4, space_before=6.5, top_accent=True)

    set_notes(s, "Highlight the April–May seasonal inflection point for launching conversion campaigns, plus the striking January duration convergence proving winter casuals behave like commuters.")

    # =========================================================================
    # SLIDE 8 (ANALYZE) — RIDE DURATION COMPARISONS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "4. ANALYZE", "Ride Duration Comparisons & Hourly Weekend Lift",
               "Casual trips last 31% longer at median (11.5 vs. 8.8 min) with 2.6× more rides exceeding 30 minutes", 8, TOTAL, C_NAVY)

    add_picture_fit(s, CHARTS_DIR / "09_duration_distribution_and_bands.png", 0.30, 1.18, 6.34, 4.56)
    add_picture_fit(s, CHARTS_DIR / "10_hourly_duration_delta.png", 6.68, 1.18, 6.34, 4.56)

    add_bullets_box(s, 0.45, 5.82, 12.43, 1.18, "Duration Distribution Insights (Max Retained = 24h; Max Raw = 26.0h)", [
        ("Consistent Member Commutes", "56.9% of member rides finish in 1–10 minutes (median 8.75m, mean 12.27m, p90 23.62m) and vary <1 min between weekdays and weekends."),
        ("Heavy Casual Leisure Tail", "14.3% of casual rides exceed 30 minutes (vs. 5.5% members; mean 18.94m), and weekend midday casual rides run +2.5 to +4.0 min longer than weekdays."),
    ], accent=C_NAVY, font_sz=10.6, head_sz=12.4, space_before=6.5, top_accent=True)

    set_notes(s, "Walk through medians, IQRs, and p90 spreads to show why casual mean (18.94m) is pulled right by weekend leisure trips while members stay tightly anchored around 8–10 minutes.")

    # =========================================================================
    # SLIDE 9 (SHARE / AUDIT) — DATA SENSITIVITY & LIMITATIONS
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "5. SHARE", "Data Sensitivity, Diagnostics & Documented Limitations",
               "Conclusions hold across 4 sensitivity cohorts; hardware, station, and PII boundaries transparently documented", 9, TOTAL, C_CORAL)

    add_picture_fit(s, CHARTS_DIR / "11_sensitivity_and_limitations.png", 0.35, 1.22, 8.15, 5.72)

    add_bullets_box(s, 8.62, 1.26, 4.28, 5.68, "Sensitivity, Accessibility & Limitations", [
        ("Rock-Solid Medians", "Across Raw (6.04M), Primary ≤24h (5.87M), Core ≤3h (5.86M), & DST-Excluded, rider shares shift <0.45% and medians <0.42m."),
        ("Tail-Sensitive Mean", "Casual mean drops −17.3% (21.25m → 17.57m) under a 3h cap, confirming medians are essential."),
        ("100% Hardware Split", "All 160,903 ≤60s rides are e-bikes; all 5,335 >24h timeouts are classic bikes."),
        ("Station & PII Limits", "21.1% start / 22.1% end stations missing (30.7%–32.1% on dockless e-bikes w/ ~1 km GPS); no PII/user IDs or assistive bike flags (~8% fleet note)."),
        ("Accessible Visual Design", "All charts & dashboards use a high-contrast, colorblind-safe Navy/Amber palette with direct data labels and clear titles."),
    ], accent=C_CORAL, font_sz=10.8, head_sz=12.8, space_before=13.5, top_accent=True)

    set_notes(s, "Reassure the detail-oriented Executive Team that our findings are invariant to outlier cutoffs, and transparently document PII limits, missing station metadata, and the absence of assistive bike tags in public Divvy files.")

    # =========================================================================
    # SLIDE 10 (ACT) — TOP 3 RECOMMENDATIONS (RUBRIC-EXACT!)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "6. ACT", "Top 3 Marketing Recommendations (Converting Casuals → Members)",
               "Focused, high-ROI digital & seasonal initiatives directly backed by 12 months of Cyclistic trip evidence", 10, TOTAL, C_AMBER)

    recs = [
        ("1", "Pre-Summer Membership Conversion Push (April – July)",
         "WHAT: Launch a 'Summer Starter' Annual Plan (e.g., discounted first 2 months or 3 free e-bike unlocks) across social media, email, and lakeside digital ads in April–May.",
         "WHY IT WORKS: Casual ridership expands 14.5× from January (23.9k) to July (345.6k) and surpasses 40% share across Jun–Aug — capturing riders right as habit frequency accelerates.",
         C_NAVY),
        ("2", "Weekend Leisure-to-Annual Upgrade Funnel (Sat–Sun, 11 AM–5 PM)",
         "WHAT: Trigger an automated in-app & email upgrade offer immediately after a casual rider completes their 2nd weekend ride within 30 days, highlighting unlimited 45-min classic rides.",
         "WHY IT WORKS: Casual daily pace jumps +52.2% on weekends (781,115 weekend rides; 47.6% Saturday share) with longer trips (13.4m median, 43.5m p90) where single-ride & day-pass fees stack quickly.",
         C_AMBER),
        ("3", "Personalized In-App E-Bike Savings Receipts",
         "WHAT: Display a live cost comparison on post-ride digital receipts & monthly emails: 'As an Annual Member, your e-bike rides this month would have cost $X less (no unlock fee + lower per-min rate).'",
         "WHY IT WORKS: 70.6% of casual rides (1.46M trips) are ALREADY on electric bikes — higher than members (66.4%) — proving strong willingness to pay that transparent savings math converts directly.",
         C_TEAL),
    ]
    for i, (num, title_r, what_txt, why_txt, col_r) in enumerate(recs):
        top_y = 1.32 + i * 1.88
        # Crisp rectangle matches left number badge seamlessly with zero corner overhang
        card = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(top_y), Inches(12.43), Inches(1.70))
        card.fill.solid()
        card.fill.fore_color.rgb = C_WHITE
        card.line.color.rgb = C_BORDER
        card.line.width = Pt(1.1)

        badge = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(top_y), Inches(0.80), Inches(1.70))
        badge.fill.solid()
        badge.fill.fore_color.rgb = col_r
        badge.line.fill.background()
        btf = badge.text_frame
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = f"#{num}"
        br.font.size = Pt(25)
        br.font.bold = True
        br.font.color.rgb = C_WHITE

        tb = s.shapes.add_textbox(Inches(1.44), Inches(top_y + 0.14), Inches(11.24), Inches(1.46))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = title_r
        r1.font.size = Pt(15)
        r1.font.bold = True
        r1.font.color.rgb = col_r

        p2 = tf.add_paragraph()
        p2.space_before = Pt(7)
        r2 = p2.add_run()
        r2.text = what_txt
        r2.font.size = Pt(11.3)
        r2.font.color.rgb = C_SLATE_DARK

        p3 = tf.add_paragraph()
        p3.space_before = Pt(6)
        r3 = p3.add_run()
        r3.text = why_txt
        r3.font.size = Pt(11.0)
        r3.font.bold = True
        r3.font.color.rgb = C_SLATE_MID

    set_notes(s, "Present the exact Top 3 data-backed recommendations requested by Lily Moreno: (1) Pre-Summer April–July campaign, (2) Weekend 2nd-ride digital upgrade trigger, and (3) Personalized in-app e-bike cost-savings receipts.")

    # =========================================================================
    # SLIDE 11 (ACT — NEXT STEPS) — IMPLEMENTATION & ADDITIONAL DATA NEEDED
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "6. ACT • NEXT", "Stakeholder Next Steps & Additional Data to Expand Findings",
               "Closing the loop for Lily Moreno & the Executive Team: pilot execution, KPIs, and internal data requests", 11, TOTAL, C_NAVY)

    add_bullets_box(s, 0.45, 1.32, 6.10, 4.78, "Immediate Stakeholder Next Steps (90-Day Pilot)", [
        ("Executive Approval & Budget (Month 1)", "Secure Executive Team sign-off on A/B testing the in-app e-bike savings receipt and Spring/Summer membership trial offer."),
        ("Micro-Segment CRM Targeting (Month 1–2)", "Partner with Engineering to target 'commuter-like' casual riders active during weekday rush hours (7–9 AM, 4–6 PM) or winter months (7.1-min median trips)."),
        ("Digital Media Channel Rollout (Month 2–3)", "Launch geo-targeted social & email campaigns across Chicago ahead of May 1; track 2nd-weekend-ride conversion rate, receipt CTR, and 90-day retention."),
        ("Interactive Self-Serve Monitoring", "Track monthly casual share, classic bike tie-up, and excluded-anomaly trends via the published Tableau Public workbook & HTML dashboard."),
    ], accent=C_NAVY, font_sz=11.6, head_sz=13.5, space_before=13.5, top_accent=True)

    add_bullets_box(s, 6.78, 1.32, 6.10, 4.78, "Additional Internal Data Needed to Deepen Insights", [
        ("Anonymized Rider IDs (CRM Join)", "Public data omits PII; internal hashed user IDs will quantify how many casual riders take 3+ trips/month (highest conversion ROI)."),
        ("Pass Type & Pricing Revenue Logs", "Separate single-ride vs. full-day pass purchases and per-minute e-bike spend to calculate exact membership break-even thresholds."),
        ("Local Resident vs. Tourist Signal", "Billing ZIP code (aggregated/anonymized) distinguishes Chicago residents who can convert into annual members from short-term visitors."),
        ("Assistive Bike & Weather Telemetry", "Internal logs for reclining/hand-tricycle/cargo bikes (~8% assistive options) plus daily Chicago weather data to refine inclusive & seasonal targeting."),
    ], accent=C_AMBER, font_sz=11.6, head_sz=13.5, space_before=13.5, top_accent=True)

    # Interactive Companion Bar across bottom of Slide 11
    foot_bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(6.28), Inches(12.43), Inches(0.66))
    foot_bar.fill.solid()
    foot_bar.fill.fore_color.rgb = C_NAVY_DARK
    foot_bar.line.fill.background()
    fb_tb = s.shapes.add_textbox(Inches(0.68), Inches(6.40), Inches(12.0), Inches(0.44))
    fb_tf = fb_tb.text_frame
    fb_tf.word_wrap = True
    fb_p = fb_tf.paragraphs[0]
    fb_r1 = fb_p.add_run()
    fb_r1.text = "LIVE INTERACTIVE COMPANION:  "
    fb_r1.font.size = Pt(10.5)
    fb_r1.font.bold = True
    fb_r1.font.color.rgb = C_AMBER_LIGHT
    fb_r2 = fb_p.add_run()
    fb_r2.text = "Tableau Public 3-Dashboard Workbook (Executive Overview • Classic Bike Fleet • Data Audit & Sensitivity)  +  Offline HTML Dashboard"
    fb_r2.font.size = Pt(10.5)
    fb_r2.font.color.rgb = C_WHITE

    set_notes(s, "Directly answer the final Act guiding questions: concrete next steps for Lily Moreno and the Executive Team, pilot KPIs, and the exact internal datasets needed to overcome public PII limitations.")

    # =========================================================================
    # SLIDE 12 (BONUS LENS) — CLASSIC BIKE FLEET EXPANSION
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, "BONUS LENS", "Classic Bike Fleet Expansion — Operational Playbook",
               "Dedicated analysis of 1,885,891 retained classic rides (32.1% of fleet) to guide Divvy's planned expansion", 12, TOTAL, C_TEAL)

    add_picture_fit(s, CHARTS_DIR / "12_classic_bike_fleet_expansion.png", 0.35, 1.22, 8.62, 5.75)
    add_bullets_box(s, 9.08, 1.26, 3.84, 5.68, "Classic Fleet Action Plan", [
        ("Stage Rollouts in Mar–Apr", "73.5% of classic rides occur May–Oct (6.4× summer-to-winter swing: 280k Aug vs. 44k Jan). Deploy new bikes ahead of May 1."),
        ("Plan for Longer Tie-Up", "Casual classic trips last 15.98m median and 58.05m p90 (2.1× member p90), lowering hourly bike turnover on weekends."),
        ("Dual Rebalancing Peaks", "Pre-stock classic docks before weekday 4–6 PM commuter rush and Sat–Sun 11 AM–5 PM casual waves."),
        ("Fix >24h Timeout Losses", "100% of 5,335 over-24h rides are classic bikes (81.2% casual). Add dock-latch confirmation chimes/push alerts as fleet scales."),
    ], accent=C_TEAL, font_sz=11.4, head_sz=13.2, space_before=16.5, top_accent=True)

    set_notes(s, "Present the secondary operational lens tailored to Divvy's upcoming classic-bike fleet expansion, linking back to the dedicated Classic Bike Fleet tab in the Tableau Public and HTML dashboards.")

    prs.save(str(OUT_PPTX))
    size_mb = OUT_PPTX.stat().st_size / (1024 * 1024)
    print(f"Generated polished 12-slide PowerPoint deck -> {OUT_PPTX} ({len(prs.slides)} slides, {size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
