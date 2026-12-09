"""Compose vector specimens from actual HarfBuzz output and TrueType outlines."""
import json
import subprocess
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from build import DIRECTIONS, ROOT, UNITS

PROOFS = ROOT / "proofs"
MONGOL = "ᠮᠣᠩᠭᠣᠯ"
BICHIG = "ᠪᠢᠴᠢᠭ"
HUDUM = "ᠬᠤᠳᠤᠮ"
JOIN = "ᠪᠤ"
W, H = 720, 900

class Typesetter:
    def __init__(self, direction, weight):
        name = DIRECTIONS[direction][0].replace(" ", "")
        self.file = PROOFS / "fonts" / f"Hovr{name}Proof-{weight}.ttf"
        self.font = TTFont(self.file)
        self.glyphs = self.font.getGlyphSet()
        self.paths = {}

    def glyph_path(self, name):
        if name not in self.paths:
            pen = SVGPathPen(self.glyphs)
            self.glyphs[name].draw(pen)
            self.paths[name] = pen.getCommands()
        return self.paths[name]

    def set(self, text, x, y, size, color, *, script="latn", features="", width=None, vertical=None):
        args = ["hb-shape", "--output-format=json", "--direction=ltr", f"--script={script}"]
        if script == "mong":
            args.append("--language=mn")
        if features:
            args.append(f"--features={features}")
        shaped = json.loads(subprocess.check_output([*args, self.file, text], text=True))
        if any(item["g"] == ".notdef" for item in shaped):
            raise ValueError(f"Missing glyph in {text}")
        scale = size / UNITS
        advance = sum(item["ax"] for item in shaped)
        if width is not None and advance:
            scale = min(scale, width / advance)
        vertical = script == "mong" if vertical is None else vertical
        rotation = " rotate(90)" if vertical else ""
        transform = f"translate({x} {y}){rotation} scale({scale:.8f} {-scale:.8f})"
        paths = []
        offset = 0
        for item in shaped:
            path = self.glyph_path(item["g"])
            if path:
                paths.append(f'<path d="{path}" transform="translate({offset + item["dx"]} {item["dy"]})"/>')
            offset += item["ax"]
        return f'<g role="img" aria-label="{escape(text)}" fill="{color}" transform="{transform}">{"".join(paths)}</g>'

def rect(x, y, w, h, fill, *, stroke=None, radius=0, thick=1):
    edge = f' stroke="{stroke}" stroke-width="{thick}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{edge}/>'

def line(x, y, x2, y2, color, opacity=1):
    return f'<path d="M{x} {y}L{x2} {y2}" stroke="{color}" opacity="{opacity}"/>'

def screen_grid(name, x, y, w, h, color, opacity, *, cross=False):
    horizontal = "".join(f"M{x} {row}h{w}" for row in range(y + 5, y + h, 6))
    vertical = "".join(f"M{col} {y}v{h}" for col in range(x + 5, x + w, 6)) if cross else ""
    clip = f'<clipPath id="{name}">{rect(x,y,w,h,"white",radius=14)}</clipPath>'
    rules = f'<path d="{horizontal}{vertical}" fill="none" stroke="{color}" opacity="{opacity}" clip-path="url(#{name})"/>'
    return clip + rules

def label(text, x, y, color, *, size=13, anchor="start", letter=1.35, weight=500, family="Menlo, monospace"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{letter}">{escape(text)}</text>')

def picture(title, elements, width=W, height=H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'role="img"><title>{escape(title)}</title>{"".join(elements)}</svg>')

def badge(x, y, color):
    return (f'<g transform="translate({x} {y})" fill="{color}">'
            '<path d="M0 0h12v3.4H7.9v10.9H12v3.4H0v-3.4h4.2V3.4H0z"/>'
            '<rect y="21" width="12" height="3.4" rx="1.7"/></g>')

def header(left, right, accent):
    return [badge(49, 38, accent), label("hovr.type", 73, 57, left, size=22, letter=-.5, weight=700,
                 family="Arial, sans-serif"), label("PIXEL TYPE / DESIGN PROOF", 672, 56, right, anchor="end")]

def mongolian_pair(face, x, x2, y, size, color):
    return [face.set(MONGOL, x, y, size, color, script="mong"),
            face.set(BICHIG, x2, y, size, color, script="mong")]

def arcade():
    regular, bold = (Typesetter("arcade", w) for w in ("Regular", "Bold"))
    amber, pale, signal, soft = "#ffcc75", "#ffe5b5", "#ff8156", "#c2a479"
    items = [rect(0,0,W,H,"#19130f"), *header(pale, soft, amber),
             rect(46,93,628,609,"#11100d",stroke="#805630",radius=28,thick=2),
             rect(55,102,610,591,"#15120e",stroke="#39291b",radius=22),
             screen_grid("scan",57,104,606,587,"#ffbc64",.13),
             label("Arcade Scoreboard", 80, 153, pale, size=27, letter=-.7, weight=700, family="Arial, sans-serif"),
             line(80,171,640,171,"#845229"), line(444,198,444,654,"#845229"),
             label("MENU TITLE", 80, 216, soft), label("МОНГОЛ БИЧИГ", 467, 216, soft),
             bold.set("PRESS",79,341,128,amber,width=345),
             bold.set("START",79,453,128,amber,width=345),
             line(80,489,413,489,"#845229"),
             regular.set("ШИНЭ",79,560,59,pale,script="cyrl"),
             regular.set("ҮСЭГ",79,623,59,pale,script="cyrl"),
             *mongolian_pair(bold, 516, 619, 268, 126, amber),
             line(471,642,639,642,"#845229"),
             label("LEFT → RIGHT", 471, 668, soft, size=11),
             line(49,731,671,731,"#805630"), label("TABULAR FIGURES",49,759,soft),
             label("CYRILLIC PAIRS",470,759,soft),
             regular.set("1997 2002",49,828,64,amber,width=394),
             bold.set("Өө Үү",469,826,54,pale,script="cyrl",width=200),
             line(49,856,671,856,"#805630"), label("REGULAR / BOLD",49,882,soft,size=11),
             rect(658,872,12,10,signal)]
    return picture("Arcade Scoreboard. Amber lettering in an arcade cabinet display.", items)

def handheld():
    regular, bold = (Typesetter("handheld", w) for w in ("Regular", "Bold"))
    ink, deep, rim, lid, olive = "#263523", "#202c1e", "#64735a", "#dfe1c6", "#afbb88"
    items = [rect(0,0,W,H,"#d4d9bc"), *header(deep,deep,"#435839"),
             rect(42,93,636,626,"#727f65",stroke="#4b5a48",radius=32,thick=2),
             rect(53,105,614,600,"#435140",radius=23),
             rect(65,118,590,574,olive,stroke="#202c1e",radius=16,thick=3),
             screen_grid("lcd",68,121,584,568,"#4a6040",.16,cross=True),
             label("Handheld LCD", 92, 169, deep, size=28, letter=-.7, weight=700, family="Arial, sans-serif"),
             line(93,187,626,187,ink,.8), line(421,209,421,646,ink,.8),
             label("MENU TITLE", 93, 225, ink), label("МОНГОЛ БИЧИГ", 451, 225, ink),
             regular.set("PRESS",91,341,140,deep,width=307),
             regular.set("START",91,451,140,deep,width=307),
             line(92,487,399,487,ink,.8),
             bold.set("ШИНЭ",91,560,59,ink,script="cyrl",width=292),
             bold.set("ҮСЭГ",91,626,59,ink,script="cyrl",width=292),
             *mongolian_pair(regular, 496, 576, 277, 151, deep),
             line(452,643,626,643,ink,.65), label("LEFT → RIGHT",452,669,ink,size=11),
             rect(42,741,636,105,lid,stroke=rim,radius=11),
             label("TABULAR FIGURES",60,769,ink), label("CYRILLIC PAIRS",462,769,ink),
             bold.set("1997 2002",60,826,61,deep,width=369), regular.set("Өө Үү",462,825,56,ink,script="cyrl",width=181),
             label("REGULAR / BOLD",48,879,ink,size=11),
             '<circle cx="638" cy="875" r="4" fill="#742f26"/>', label("LCD",671,879,ink,size=11,anchor="end")]
    return picture("Handheld LCD. Condensed pixel type on an olive liquid-crystal display.", items)

def manual():
    regular, bold = (Typesetter("manual", w) for w in ("Regular", "Bold"))
    paper, ink, blue, soft = "#f2ecdc", "#1c201d", "#1d3d9a", "#58564d"
    items = [rect(0,0,W,H,paper), *header(ink,soft,"#926409"),
             line(49,87,671,87,ink), line(49,91,671,91,ink),
             label("Cartridge Manual",49,135,ink,size=32,letter=-1.1,weight=700,family="Arial, sans-serif"),
             label("THREE-SCRIPT SPECIMEN",671,134,soft,anchor="end",size=11),
             line(49,154,671,154,ink),
             rect(408,174,263,522,blue),
             label("МОНГОЛ БИЧИГ",430,215,"#e9e3d3"),
             line(430,231,649,231,paper,.8),
             *mongolian_pair(regular, 486, 582, 267, 146, paper),
             line(430,644,649,644,paper,.8), label("LEFT → RIGHT",430,670,paper,size=11),
             label("MENU TITLE",49,214,blue),
             regular.set("PRESS",49,337,129,ink,width=338),
             regular.set("START",49,450,129,ink,width=338),
             line(49,486,385,486,ink),
             bold.set("ШИНЭ",49,560,60,blue,script="cyrl"),
             bold.set("ҮСЭГ",49,627,60,blue,script="cyrl"),
             line(49,696,385,696,ink),
             line(49,726,671,726,ink), label("TABULAR FIGURES",49,760,ink),
             label("CYRILLIC PAIRS",454,760,ink),
             regular.set("1997 2002",49,828,64,ink,width=373),
             bold.set("Өө Үү",454,824,56,blue,script="cyrl",width=221),
             line(49,855,671,855,ink), label("REGULAR / BOLD",49,882,soft,size=11)]
    return picture("Cartridge Manual. Proportional pixel lettering on a paper and cobalt specimen.", items)

def comparison():
    paper, ink, soft, rule = "#f2efe8", "#171813", "#514f44", "#c5bdae"
    items = [rect(0,0,1080,900,paper), badge(46,34,"#a37614"),
             label("hovr.type",69,53,ink,size=22,letter=-.5,weight=700,family="Arial, sans-serif"),
             label("Three directions",46,122,ink,size=52,letter=-2,weight=700,family="Arial, sans-serif"),
             label("SAME TEXT / SAME SIZES / BOTH WEIGHTS",46,160,soft,size=12),
             line(46,183,1034,183,ink)]
    for index, direction in enumerate(("arcade", "handheld", "manual")):
        name = DIRECTIONS[direction][0]
        x = 46 + index * 338
        regular, bold = (Typesetter(direction, w) for w in ("Regular", "Bold"))
        items.extend([
            label(name,x,222,ink,size=22,letter=-.45,weight=700,family="Arial, sans-serif"),
            label("TRADITIONAL MONGOLIAN",x,254,soft,size=10),
            label("REGULAR",x + 4,282,soft,size=10), label("BOLD",x + 166,282,soft,size=10),
            *mongolian_pair(regular,x + 39,x + 97,305,81,ink),
            *mongolian_pair(bold,x + 196,x + 251,305,81,ink),
            line(x,502,x + 300,502,rule),
            regular.set("PRESS START",x,552,37,ink,width=290),
            bold.set("PRESS START",x,594,37,ink,width=290),
            regular.set("ШИНЭ ҮСЭГ",x,636,37,ink,script="cyrl",width=290),
            bold.set("ШИНЭ ҮСЭГ",x,678,37,ink,script="cyrl",width=290),
            regular.set("ОӨ оө УҮ уү",x,710,26,ink,script="cyrl",width=290),
            line(x,732,x + 300,732,rule),
            label("LIGATURES",x,755,soft,size=10),
            regular.set("fi",x,796,40,ink),
            regular.set("ст",x + 80,796,40,ink,script="cyrl",features="dlig=1"),
            regular.set(JOIN,x + 196,769,53,ink,script="mong"),
            label("REGULAR / BOLD",x,854,soft,size=10),
        ])
        if index != 2:
            items.append(line(x + 318,204,x + 318,855,rule))
    return picture("Neutral paper comparison. The same typesetting in three directions and both weights.",items,1080,900)

if __name__ == "__main__":
    for key, render in (("arcade", arcade), ("handheld", handheld), ("manual", manual), ("comparison", comparison)):
        (PROOFS / f"{key}.svg").write_text(render() + "\n")
