"""Render the README illustrations from the font files in this repository.

Every specimen is set in the family it names. Construction drawings are traced
from the font outlines, and traditional Mongolian is shaped by HarfBuzz from the
font file. Needs fontTools, HarfBuzz's hb-view and hb-shape on PATH, and Chrome
or Chromium (set HOVR_CHROME if it is not in the usual macOS place).

    python illustrations/build.py            # all illustrations
    python illustrations/build.py selvedge   # one illustration
"""
import base64
import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CHROME = os.environ.get("HOVR_CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
WIDTH, SCALE = 1280, 2

# The hovr.type sheet: ink ground, paper type, one colour per family, gold only on the mark.
INK, PAPER, GREY, FILL, LEAD = "#0D0D0D", "#F2F0EA", "#8B8A86", "#1C1C1B", "#DCDAD4"
VERMILION, ULTRAMARINE, GREEN, GOLD = "#F0461E", "#2B33E5", "#00A05A", "#D6A20F"
RULE = "rgba(242,240,234,.14)"
IBEAM = ('<svg viewBox="0 0 820 1660" style="height:{h}px;display:block" aria-hidden="true"><g fill="' + GOLD + '">'
         '<path d="M0 0H820V230H535V970H820V1200H0V970H285V230H0Z"/><rect y="1430" width="820" height="230" rx="115"/></g></svg>')

PIXEL = [("Light", 300), ("Regular", 400), ("Medium", 500), ("Bold", 700), ("Heavy", 900)]
DENSE = [("Regular", 400), ("Medium", 500), ("Bold", 700), ("Black", 900)]
MONG = "ᠮᠣᠩᠭᠣᠯ ᠪᠢᠴᠢᠭ"


def _dense(weight, italic):
    if italic:
        return f"dense-display/fonts/DenseDisplay-{'Italic' if weight == 'Regular' else weight + 'Italic'}.woff2"
    return f"dense-display/fonts/DenseDisplay-{weight}.woff2"


# CSS family -> (file, weight, style) for every face a page may use
FACES = {
    "Tethera Mono": [("tethera-mono/fonts/web/TetheraMono[wght].woff2", "100 800", "normal"),
                     ("tethera-mono/fonts/web/TetheraMono-Italic[wght].woff2", "100 800", "italic")],
    "Picks Display": [("picks-display/release/Web/PicksDisplay.woff2", "400 900", "normal"),
                      ("picks-display/release/Web/PicksDisplay-Italic.woff2", "400 900", "italic")],
    "Dense Display": [(_dense(n, i), str(w), "italic" if i else "normal") for n, w in DENSE for i in (False, True)],
    "Hovr Selvedge": [(f"selvedge/fonts/HovrSelvedge-{s}.woff2", w, st) for s, w, st in
                      [("Regular", "400", "normal"), ("Italic", "400", "italic"),
                       ("Bold", "700", "normal"), ("BoldItalic", "700", "italic")]],
    **{f"Hovr {p}": [(f"pixel/proofs/fonts/Hovr{p}-{s}.ttf", str(w), "normal") for s, w in PIXEL]
       for p in ("Toos", "Togloom", "Ayan", "Khev")},
}
CMAPS = {}


def cmap(family):
    if family not in CMAPS:
        CMAPS[family] = set(TTFont(ROOT / FACES[family][0][0]).getBestCmap())
    return CMAPS[family]


def t(family, text):
    """Escape a specimen string after checking the family draws every character."""
    missing = sorted({c for c in text if not c.isspace() and ord(c) not in cmap(family)})
    if missing:
        raise SystemExit(f"{family} has no glyph for {' '.join(missing)} in {text!r}")
    return html.escape(text)


def font_faces():
    rules = []
    for family, faces in FACES.items():
        for file, weight, style in faces:
            data = base64.b64encode((ROOT / file).read_bytes()).decode()
            kind = "woff2" if file.endswith(".woff2") else "truetype"
            rules.append(f"@font-face{{font-family:'{family}';src:url(data:font/{kind};base64,{data}) format('{kind}');"
                         f"font-weight:{weight};font-style:{style};font-display:block}}")
    return "\n".join(rules)


def construction(file, char, height, *, colour=PAPER, fill=FILL):
    """Trace one glyph as a font-editor drawing: outline, points, handles and metric lines."""
    font = TTFont(ROOT / file)
    glyphs = font.getGlyphSet()
    glyph = glyphs[font.getBestCmap()[ord(char)]]
    record = RecordingPen()
    glyph.draw(record)
    outline = SVGPathPen(glyphs)
    record.replay(outline)
    on, off, handles, previous = [], [], [], None
    for op, args in record.value:
        if op in ("moveTo", "lineTo"):
            previous = args[0]
            on.append(previous)
        elif op == "curveTo":
            *controls, point = args
            off += controls
            handles += [(previous, controls[0]), (controls[1], point)]
            on.append(point)
            previous = point
        elif op == "qCurveTo":
            points = list(args)
            if points[-1] is None:  # a contour with no on-curve points
                points.pop()
                off += points
                handles += list(zip(points, points[1:] + points[:1]))
                continue
            *controls, point = points
            off += controls
            chain = [previous, *controls, point]
            handles += list(zip(chain, chain[1:]))
            on.append(point)
            previous = point
    os2 = font["OS/2"]
    xs = [p[0] for p in on + off] or [0]
    ys = [p[1] for p in on + off] or [0]
    metrics = [(0, "baseline"), (os2.sxHeight, "x-height"), (os2.sCapHeight, "cap height")]
    metrics = [(y, name) for y, name in metrics if y or name == "baseline"]
    upm = font["head"].unitsPerEm
    pad = upm * .16
    top = max([y for y, _ in metrics] + ys) + pad * 1.6
    bottom = min([0] + ys) - pad * 1.4
    k = (top - bottom) / height  # font units per screen pixel
    label = max(len(f"{name} {y}") for y, name in metrics) * 8.6 + 22  # Tethera Mono at 14px
    left = min(0, min(xs)) - label * k
    right = max(glyph.width, max(xs)) + 28 * k
    width = (right - left) / k
    parts = [f'<svg width="{width:.0f}" height="{height}" viewBox="{left:.1f} {-top:.1f} {right - left:.1f} {top - bottom:.1f}" '
             f'style="display:block;overflow:visible">']
    line = f'stroke="{RULE}" stroke-width="1" vector-effect="non-scaling-stroke"'
    for x in (0, glyph.width):
        parts.append(f'<line x1="{x}" x2="{x}" y1="{-top}" y2="{-bottom}" {line} stroke-dasharray="4 5"/>')
    for y, name in metrics:
        parts.append(f'<line x1="{left}" x2="{right}" y1="{-y}" y2="{-y}" {line}/>')
        parts.append(f'<text x="{left + 6 * k:.1f}" y="{-y - 7 * k:.1f}" font-size="{14 * k:.1f}" fill="{GREY}" '
                     f'font-family="Tethera Mono">{name} {y}</text>')
    parts.append(f'<text x="{left + 6 * k:.1f}" y="{-bottom - 10 * k:.1f}" font-size="{14 * k:.1f}" fill="{GREY}" '
                 f'font-family="Tethera Mono">advance {glyph.width} · {upm} upm</text>')
    parts.append(f'<g transform="scale(1 -1)">')
    parts.append(f'<path d="{outline.getCommands()}" fill="{fill}" stroke="{colour}" stroke-width="1.6" '
                 f'vector-effect="non-scaling-stroke"/>')
    for a, b in handles:
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{VERMILION}" stroke-width="1" '
                     f'vector-effect="non-scaling-stroke"/>')
    r, s = 3.6 * k, 8 * k
    parts += [f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{VERMILION}"/>' for x, y in off]
    parts += [f'<rect x="{x - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{INK}" '
              f'stroke="{colour}" stroke-width="1.4" vector-effect="non-scaling-stroke"/>' for x, y in on]
    parts.append("</g></svg>")
    return "".join(parts), len(on), len(off)


def mongolian(family, text, size, colour=PAPER):
    """A vertical traditional Mongolian column, shaped by HarfBuzz from the font file."""
    file = ROOT / FACES[family][1 if len(FACES[family]) > 1 else 0][0]
    shaped = subprocess.run(["hb-shape", f"--font-file={file}", "--no-glyph-names", text],
                            capture_output=True, text=True, check=True).stdout
    if re.search(r"[\[|]0=", shaped):
        raise SystemExit(f"{family} cannot shape {text!r}: {shaped}")
    svg = subprocess.run(["hb-view", f"--font-file={file}", "--output-format=svg", f"--font-size={size}",
                          "--margin=0", f"--foreground={colour.lstrip('#')}", "--background=00000000", text],
                         capture_output=True, check=True).stdout
    w, h = (float(v) for v in re.search(rb'width="([\d.]+)\w*" height="([\d.]+)', svg).groups())
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg).decode()
    # Mongolian runs top to bottom: the horizontal line turns 90 degrees clockwise.
    return (f'<div style="position:relative;width:{h:.0f}px;height:{w:.0f}px">'
            f'<img src="{uri}" alt="" style="position:absolute;left:0;top:0;width:{w:.0f}px;height:{h:.0f}px;'
            f'transform-origin:0 0;transform:translateX({h:.0f}px) rotate(90deg)"></div>')


BASE = f"""*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:{WIDTH}px;overflow:hidden}}
body{{background:{INK};color:{PAPER};font:400 20px/1.5 'Tethera Mono',monospace;position:relative;
  -webkit-font-smoothing:antialiased;font-kerning:normal;text-rendering:geometricPrecision}}
.a{{position:absolute}} .nw{{white-space:nowrap}}
.lab{{font:400 17px/1.45 'Tethera Mono';color:{GREY}}}
.caret{{display:inline-block;width:.6em;height:1.05em;background:currentColor;vertical-align:-.17em;margin-left:.08em}}
.px{{-webkit-font-smoothing:none}}
[data-fit]{{display:inline-block;white-space:nowrap}}
"""
FIT = """<script>
document.fonts.ready.then(() => {
  for (const el of document.querySelectorAll('[data-fit]')) {
    const step = +el.dataset.fit || 1, box = el.parentElement.clientWidth;
    let size = parseFloat(getComputedStyle(el).fontSize);
    while (el.offsetWidth > box && size > step) { size -= step; el.style.fontSize = size + 'px'; }
  }
});
</script>"""


def page(body, height, css=""):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{font_faces()}\n{BASE}"
            f"html,body{{height:{height}px}}\n{css}</style></head><body>{body}{FIT}</body></html>")


def banner():
    body = f"""
<div class="a" style="left:48px;top:40px;display:flex;gap:16px;align-items:center">
  {IBEAM.format(h=34)}<span style="font:500 30px/1 'Tethera Mono'">hovr.type</span>
  <span class="lab" style="font-size:21px">Mongolian type foundry</span></div>
<div class="a lab" style="right:48px;top:44px;font-size:21px">open source · SIL OFL 1.1</div>
<div class="a" style="left:-90px;width:1460px;top:128px;height:228px;background:{ULTRAMARINE};transform:rotate(-4deg)">
  <div class="nw" style="font:900 236px/228px 'Dense Display';color:{PAPER};padding-left:118px">{t('Dense Display', 'ӨГЛӨӨНИЙ ҮҮЛ')}</div></div>
<div class="a nw" style="left:436px;top:396px;font:400 28px/1 'Tethera Mono';color:{GREEN}">{t('Tethera Mono', 'fn хайх(нэр) -> Үр_дүн')}<span class="caret"></span></div>
<div class="a nw" style="left:40px;right:48px;bottom:60px;display:flex;align-items:baseline;justify-content:space-between">
  <span style="font:italic 400 148px/1 'Hovr Selvedge'">{t('Hovr Selvedge', 'Хөвөө')}</span>
  <span class="px" style="font:900 128px/1 'Hovr Toos';color:{VERMILION}">{t('Hovr Toos', 'Тоос')}</span>
  <span style="font:900 120px/1 'Picks Display';letter-spacing:-.05em">{t('Picks Display', 'picks 9.4')}</span></div>
<div class="a" style="right:44px;top:112px">{mongolian('Hovr Toos', MONG, 64)}</div>
<div class="a lab" style="left:48px;bottom:24px;font-size:21px">Latin · Mongolian Cyrillic · traditional Mongolian</div>
<div class="a lab" style="right:48px;bottom:24px;font-size:21px">eight families</div>
"""
    return page(body, 640)


ROWS = [
    ("Dense Display", "Dense Display", "8 styles · 0.700<br>Cyrillic · Latin", "900", "normal", ULTRAMARINE, "ӨГЛӨӨНИЙ ҮҮЛ", 90, 0),
    ("Hovr Selvedge", "Hovr Selvedge", "4 styles · 0.300<br>Cyrillic · Latin", "400", "italic", PAPER, "Хөвөө · Selvedge", 104, 0),
    ("Tethera Mono", "Tethera Mono", "16 styles · 1.100<br>variable · Cyrillic · Latin", "400", "normal", GREEN, "fn search(name) -> Result", 52, 0),
    ("Hovr Toos", "Toos", "5 styles · 0.700<br>Mongolian · Cyrillic · Latin", "900", "normal", VERMILION, "Нүүдэлчин 1234", 96, 32),
    ("Hovr Togloom", "Togloom", "5 styles · 0.700<br>Mongolian · Cyrillic · Latin", "900", "normal", PAPER, "PRESS START", 96, 32),
    ("Hovr Ayan", "Ayan", "5 styles · 0.700<br>Mongolian · Cyrillic · Latin", "700", "normal", PAPER, "Аян зам 09:41", 96, 32),
    ("Hovr Khev", "Khev", "5 styles · 0.700<br>Mongolian · Cyrillic · Latin", "700", "normal", PAPER, "Хэвлэх үсэг", 96, 32),
    ("Picks Display", "Picks Display", "8 styles · 1.100<br>variable · Cyrillic · Latin", "900", "normal", PAPER, "Өглөөний кофе 9.4", 100, 0),
]


def collection():
    rows = []
    for family, name, meta, weight, style, colour, sample, size, step in ROWS:
        pixel = " px" if step else ""
        caret = '<span class="caret"></span>' if family == "Tethera Mono" else ""
        rows.append(f"""<div class="row">
  <div><div class="nw{pixel}" style="font:400 {32 if step else 30}px/1.1 '{family}'">{t(family, name)}</div><div class="lab">{meta}</div></div>
  <div class="spec"><div class="{pixel}" data-fit="{step or 1}" style="font:{style} {weight} {size}px/1 '{family}';color:{colour};
    letter-spacing:{'-.03em' if family == 'Picks Display' else '0'}">{t(family, sample)}{caret}</div></div></div>""")
    css = f""".row{{display:grid;grid-template-columns:300px 1fr;align-items:center;height:118px;border-top:1px solid {RULE};padding:0 48px}}
.spec{{min-width:0}} .row:last-child{{border-bottom:1px solid {RULE}}}"""
    body = f"""<div style="padding:52px 48px 40px;display:flex;justify-content:space-between;align-items:flex-end">
  <div style="font:900 88px/.9 'Picks Display';letter-spacing:-.04em">The collection</div>
  <div class="lab" style="font-size:19px;text-align:right">every line is set in the<br>family it names</div></div>
{''.join(rows)}"""
    return page(body, 1124, css)


def poster(*, family, name, meta, ground, ink, poster_html, ladder, glyph, glyph_file, desk_extra):
    drawing, on, off = construction(glyph_file, glyph, 420)
    css = f""".sheet{{position:absolute;left:0;top:0;width:820px;height:720px;background:{ground};color:{ink};padding:40px 48px;overflow:hidden}}
.desk{{position:absolute;left:820px;top:0;width:460px;height:720px;background:{INK};padding:40px 36px;
  border-left:1px solid {RULE if ground == INK else INK}}}
.meta{{font:400 17px/1.45 'Tethera Mono';opacity:.72}}
.step{{display:flex;align-items:baseline;gap:18px;white-space:nowrap}} .step b{{font:400 15px 'Tethera Mono';width:42px;opacity:.72}}
.poster{{margin-top:34px;width:724px}}"""
    body = f"""<div class="sheet">
  <div style="display:flex;justify-content:space-between;align-items:baseline">
    <div class="nw" style="font:400 38px/1 '{family}'">{t(family, name)}</div><div class="meta">{meta}</div></div>
  {poster_html}
  <div class="a" style="left:48px;right:48px;bottom:40px">{ladder}</div></div>
<div class="desk">
  <div class="lab" style="display:flex;justify-content:space-between"><span>{html.escape(glyph)} · U+{ord(glyph):04X}</span><span>{on} on · {off} off</span></div>
  <div style="display:flex;justify-content:center;margin-top:22px">{drawing}</div>
  <div class="a" style="left:36px;right:36px;bottom:40px">{desk_extra}</div></div>"""
    return page(body, 720, css)


def ladder(family, sample, steps, size, italic_sample=None, leading=1.18):
    rows = []
    for label, weight in steps:
        italic = (f" <span style=\"font-style:italic\">{t(family, italic_sample)}</span>" if italic_sample else "")
        rows.append(f'<div class="step"><b>{label}</b><span style="font:{weight} {size}px/{leading} \'{family}\'">'
                    f'{t(family, sample)}{italic}</span></div>')
    return "".join(rows)


def charset(family, text, size, weight=400):
    return (f'<div class="lab" style="margin-bottom:8px">character set</div>'
            f'<div style="font:{weight} {size}px/1.3 \'{family}\';color:{LEAD};word-break:break-all">{t(family, text)}</div>')


CYRILLIC = "АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ"


def dense():
    return poster(
        family="Dense Display", name="Dense Display", meta="8 styles · 0.700 · OFL", ground=ULTRAMARINE, ink=PAPER,
        poster_html=f"""<div class="poster" style="margin-top:44px;font:900 156px/1.08 'Dense Display'">{t('Dense Display', 'ӨГЛӨӨНИЙ')}<br>{t('Dense Display', 'ҮҮЛ')}</div>""",
        ladder=ladder("Dense Display", "Шөнө дунд", [(str(w), w) for _, w in DENSE], 40, "Midnight", 1.3),
        glyph="Ө", glyph_file="dense-display/fonts/DenseDisplay-Regular.ttf",
        desk_extra=charset("Dense Display", CYRILLIC + " " + CYRILLIC.lower(), 25))


def selvedge():
    styles = "".join(f'<div class="step"><b>{label}</b><span style="font:{style} {weight} 46px/1.16 \'Hovr Selvedge\'">'
                     f'{t("Hovr Selvedge", "haus of hovr · Хөвөө")}</span></div>'
                     for label, weight, style in [("400", 400, "normal"), ("400i", 400, "italic"),
                                                  ("700", 700, "normal"), ("700i", 700, "italic")])
    return poster(
        family="Hovr Selvedge", name="Hovr Selvedge", meta="4 styles · 0.300 · OFL", ground=INK, ink=PAPER,
        poster_html=f"""<div class="poster"><div data-fit style="font:italic 400 268px/1 'Hovr Selvedge'">{t('Hovr Selvedge', 'Хөвөө')}</div></div>""",
        ladder=styles, glyph="Ү", glyph_file="selvedge/fonts/HovrSelvedge-Regular.otf",
        desk_extra=charset("Hovr Selvedge", CYRILLIC + " " + CYRILLIC.lower(), 22))


def tethera():
    steps = [("100", 100), ("200", 200), ("300", 300), ("400", 400), ("500", 500), ("600", 600), ("700", 700), ("800", 800)]
    return poster(
        family="Tethera Mono", name="Tethera Mono", meta="100–800 · italics · 1.100 · OFL", ground=GREEN, ink=INK,
        poster_html=f"""<div class="poster"><div data-fit style="font:800 150px/1 'Tethera Mono';letter-spacing:-.02em">{t('Tethera Mono', 'Өгөгдөл')}<span class="caret"></span></div>
          <div class="nw" style="margin-top:26px;font:500 34px/1 'Tethera Mono'">{t('Tethera Mono', 'fn хайх(нэр) -> Үр_дүн')}</div></div>""",
        ladder=ladder("Tethera Mono", "render(x) -> Өгөгдөл", steps, 30, "// ok"),
        glyph="e", glyph_file="tethera-mono/fonts/static/TetheraMono-Regular.ttf",
        desk_extra=f"""<div class="lab" style="margin-bottom:6px">l, I and 1 stay apart</div>
          <div class="nw" style="font:400 76px/1.05 'Tethera Mono';color:{LEAD}">{t('Tethera Mono', 'lI1 0O')}</div>""")


def picks():
    return poster(
        family="Picks Display", name="Picks Display", meta="400–900 · italics · 1.100 · OFL", ground=INK, ink=PAPER,
        poster_html=f"""<div class="poster"><div data-fit style="font:900 250px/1 'Picks Display';letter-spacing:-.065em">{t('Picks Display', 'picks 9.4')}</div></div>""",
        ladder=ladder("Picks Display", "Өглөөний кофе", [("400", 400), ("700", 700), ("800", 800), ("900", 900)], 50, "9.4"),
        glyph="9", glyph_file="picks-display/release/Desktop/PicksDisplay-Regular.ttf",
        desk_extra=f"""<div class="lab" style="margin-bottom:6px">score figures</div>
          <div><div data-fit style="font:900 72px/1 'Picks Display';color:{LEAD};letter-spacing:-.03em">{t('Picks Display', '0123456789')}</div></div>""")


PIXEL_CELLS = [
    ("Hovr Toos", "Toos", "Тоос", "Нүүдэлчин 1234", "ᠲᠣᠭᠣᠰᠤ", VERMILION, INK),
    ("Hovr Togloom", "Togloom", "START", "ШИНЭ ТОГЛООМ", MONG, INK, PAPER),
    ("Hovr Ayan", "Ayan", "Аян", "Аян зам 09:41", MONG, INK, PAPER),
    ("Hovr Khev", "Khev", "Хэв", "Хэвлэх үсэг", MONG, INK, PAPER),
]


def pixel():
    cells = []
    for i, (family, name, word, line, mong, ground, ink) in enumerate(PIXEL_CELLS):
        weights = "".join(f'<span style="font-weight:{w}">{t(family, "Аа")}</span>' for _, w in PIXEL)
        labels = "".join(f"<span>{w}</span>" for _, w in PIXEL)
        cells.append(f"""<div class="cell px" style="left:{(i % 2) * 640}px;top:{(i // 2) * 380}px;background:{ground};color:{ink}">
  <div style="display:flex;gap:14px;align-items:baseline"><span style="font:400 32px/1 '{family}'">{t(family, name)}</span>
    <span style="font:400 15px 'Tethera Mono';opacity:.7">5 weights · 0.700</span></div>
  <div class="word"><div data-fit="32" style="font:900 128px/1 '{family}'">{t(family, word)}</div></div>
  <div class="nw" style="margin-top:16px;font:400 32px/1 '{family}'">{t(family, line)}</div>
  <div class="a" style="left:36px;bottom:32px">
    <div class="weights" style="font:400 32px/1 '{family}'">{weights}</div>
    <div class="weights" style="font:400 13px 'Tethera Mono';opacity:.7;margin-top:8px">{labels}</div></div>
  <div class="a" style="right:34px;top:34px">{mongolian(family, mong, 64, ink)}</div></div>""")
    css = f""".cell{{position:absolute;width:640px;height:380px;padding:32px 36px;overflow:hidden;border-right:1px solid {RULE};border-bottom:1px solid {RULE}}}
.word{{margin-top:30px;width:440px}}
.weights{{display:grid;grid-template-columns:repeat(5,76px)}}"""
    return page("".join(cells), 760, css)


ILLUSTRATIONS = {"hovr-type": banner, "collection": collection, "dense-display": dense, "selvedge": selvedge,
                 "tethera-mono": tethera, "picks-display": picks, "pixel": pixel}


def shoot(name, document):
    height = int(re.search(r"html,body\{height:(\d+)px", document).group(1))
    target = HERE / f"{name}.png"
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / f"{name}.html"
        source.write_text(document, encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--no-default-browser-check", f"--user-data-dir={tmp}/profile",
                        f"--force-device-scale-factor={SCALE}", f"--window-size={WIDTH},{height}",
                        "--virtual-time-budget=8000", f"--screenshot={target}", source.as_uri()],
                       check=True, capture_output=True)
    print(target.relative_to(ROOT))


if __name__ == "__main__":
    for key in sys.argv[1:] or ILLUSTRATIONS:
        shoot(key, ILLUSTRATIONS[key]())
