"""
Exports reports/Cyclistic_12_Month_Analysis.pptx to a crisp 16:9 widescreen PDF:
  reports/Cyclistic_12_Month_Analysis.pdf

Renders each slide directly from the PPTX XML shapes and embedded high-DPI charts
at 220 DPI (2933 x 1650 px per slide -> exact 13.333 x 7.5 in 16:9 geometry) so
GitHub inline PDF preview and LinkedIn document carousels look sharp at any zoom.
"""

from __future__ import annotations

import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PPTX_PATH = PROJECT_ROOT / "reports" / "Cyclistic_12_Month_Analysis.pptx"
OUT_PDF = PROJECT_ROOT / "reports" / "Cyclistic_12_Month_Analysis.pdf"

DPI = 220.0  # Exact 13.333 in x 7.5 in @ 220 DPI = 2933 x 1650 px
EMU_PER_INCH = 914400.0
PT_PER_INCH = 72.0

FONT_CANDIDATES_REG = [
    Path(r"C:\Windows\Fonts\calibri.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
]
FONT_CANDIDATES_BOLD = [
    Path(r"C:\Windows\Fonts\calibrib.ttf"),
    Path(r"C:\Windows\Fonts\segoeuib.ttf"),
    Path(r"C:\Windows\Fonts\arialbd.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
]

FONT_REG = next((p for p in FONT_CANDIDATES_REG if p.exists()), None)
FONT_BOLD = next((p for p in FONT_CANDIDATES_BOLD if p.exists()), None)

_font_cache: dict[tuple[bool, int], ImageFont.FreeTypeFont] = {}


def get_font(bold: bool, pt: float) -> ImageFont.FreeTypeFont:
    px = max(10, int(round(pt * DPI / PT_PER_INCH)))
    key = (bold, px)
    if key not in _font_cache:
        fpath = FONT_BOLD if (bold and FONT_BOLD) else FONT_REG
        if fpath is not None:
            _font_cache[key] = ImageFont.truetype(str(fpath), px)
        else:
            _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]


def emu_to_px(emu: int | None) -> float:
    return (emu or 0) / EMU_PER_INCH * DPI


def get_rgb(color_obj, default=(0, 0, 0)):
    try:
        if color_obj and color_obj.rgb:
            r = color_obj.rgb
            return (r[0], r[1], r[2])
    except Exception:
        pass
    return default


def measure_run(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> float:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def draw_text_frame(draw: ImageDraw.ImageDraw, shape, x: float, y: float, w: float, h: float) -> None:
    tf = shape.text_frame
    ml = emu_to_px(tf.margin_left) if tf.margin_left is not None else 0.10 * DPI
    mr = emu_to_px(tf.margin_right) if tf.margin_right is not None else 0.10 * DPI
    mt = emu_to_px(tf.margin_top) if tf.margin_top is not None else 0.05 * DPI
    mb = emu_to_px(tf.margin_bottom) if tf.margin_bottom is not None else 0.05 * DPI

    inner_x = x + ml
    inner_w = max(10.0, w - ml - mr)
    inner_h = max(10.0, h - mt - mb)

    para_blocks = []
    total_h = 0.0
    for p_idx, p in enumerate(tf.paragraphs):
        sp_before = (p.space_before.pt * DPI / PT_PER_INCH) if p.space_before else 0.0
        if p_idx > 0:
            total_h += sp_before

        tokens: list[tuple[str, bool, float, tuple[int, int, int]]] = []
        for run in p.runs:
            txt = run.text or ""
            if not txt:
                continue
            bold = bool(run.font.bold)
            pt = run.font.size.pt if run.font.size else 11.0
            col = get_rgb(run.font.color, (26, 32, 44))
            parts = txt.split("\n")
            for k, part in enumerate(parts):
                if k > 0:
                    tokens.append(("\n", bold, pt, col))
                words = part.split(" ")
                for wi, word in enumerate(words):
                    piece = word + (" " if wi < len(words) - 1 else "")
                    if piece:
                        tokens.append((piece, bold, pt, col))

        if not tokens:
            continue

        lines = []
        cur_line = []
        cur_w = 0.0
        for piece, bold, pt, col in tokens:
            if piece == "\n":
                lines.append(cur_line)
                cur_line = []
                cur_w = 0.0
                continue
            font = get_font(bold, pt)
            pw = measure_run(draw, piece, font)
            if cur_line and (cur_w + pw > inner_w + 2.0) and tf.word_wrap is not False:
                lines.append(cur_line)
                cur_line = [(piece, font, col, pt)]
                cur_w = pw
            else:
                cur_line.append((piece, font, col, pt))
                cur_w += pw
        if cur_line:
            lines.append(cur_line)

        line_heights = []
        for ln in lines:
            lpt = max((item[3] for item in ln), default=10.0)
            lh = lpt * DPI / PT_PER_INCH * 1.22
            line_heights.append(lh)
            total_h += lh

        para_blocks.append((p, sp_before, lines, line_heights))

    is_textbox = shape.shape_type == MSO_SHAPE_TYPE.TEXT_BOX
    cur_y = (y + mt) if is_textbox else (y + mt + max(0.0, (inner_h - total_h) / 2.0))

    for p_idx, (p, sp_before, lines, line_heights) in enumerate(para_blocks):
        if p_idx > 0:
            cur_y += sp_before
        for ln, lh in zip(lines, line_heights):
            line_w = sum(measure_run(draw, item[0], item[1]) for item in ln)
            if p.alignment == PP_ALIGN.CENTER:
                lx = inner_x + (inner_w - line_w) / 2.0
            elif p.alignment == PP_ALIGN.RIGHT:
                lx = inner_x + (inner_w - line_w)
            else:
                lx = inner_x
            for piece, font, col, _ in ln:
                draw.text((lx, cur_y), piece, font=font, fill=col)
                lx += measure_run(draw, piece, font)
            cur_y += lh


def main() -> None:
    prs = Presentation(str(PPTX_PATH))
    sw = int(round(emu_to_px(prs.slide_width)))
    sh = int(round(emu_to_px(prs.slide_height)))
    pages: list[Image.Image] = []

    for slide in prs.slides:
        img = Image.new("RGB", (sw, sh), (255, 255, 255))
        draw = ImageDraw.Draw(img)

        for shape in slide.shapes:
            x = emu_to_px(shape.left)
            y = emu_to_px(shape.top)
            w = emu_to_px(shape.width)
            h = emu_to_px(shape.height)

            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                pic = Image.open(io.BytesIO(shape.image.blob)).convert("RGBA")
                pic_resized = pic.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS)
                img.paste(pic_resized, (int(round(x)), int(round(y))), pic_resized)
                continue

            fill_rgb = None
            try:
                if shape.fill.type is not None and str(shape.fill.type).startswith("SOLID"):
                    fill_rgb = get_rgb(shape.fill.fore_color, None)
            except Exception:
                pass

            line_rgb = None
            line_w = 1
            try:
                if shape.line.fill.type is not None and str(shape.line.fill.type).startswith("SOLID"):
                    line_rgb = get_rgb(shape.line.color, None)
                    if shape.line.width:
                        line_w = max(1, int(round(emu_to_px(shape.line.width))))
            except Exception:
                pass

            if fill_rgb is not None or line_rgb is not None:
                is_rounded = False
                try:
                    is_rounded = "ROUNDED" in str(shape.auto_shape_type)
                except Exception:
                    pass
                bbox = [x, y, x + w, y + h]
                if is_rounded:
                    rad = min(24, int(min(w, h) * 0.18))
                    draw.rounded_rectangle(bbox, radius=rad, fill=fill_rgb, outline=line_rgb, width=line_w)
                else:
                    draw.rectangle(bbox, fill=fill_rgb, outline=line_rgb, width=line_w)

            if shape.has_text_frame and shape.text_frame.text.strip():
                draw_text_frame(draw, shape, x, y, w, h)

        pages.append(img)

    # Save crisp multi-page 16:9 PDF (high-quality JPEG compression keeps file ~3-4 MB for fast GitHub/LinkedIn loading)
    pages[0].save(
        str(OUT_PDF),
        "PDF",
        resolution=DPI,
        save_all=True,
        append_images=pages[1:],
        quality=95,
        optimize=True,
    )
    size_mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"Exported 12-slide widescreen PDF -> {OUT_PDF} ({len(pages)} pages, {sw}x{sh} @ {int(DPI)} DPI, {size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
