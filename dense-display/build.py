"""Build the Dense Display family from its original outlines.

Requires fonttools, skia-pathops and brotli. Run with Python 3.10 or later.
The UFO retains cubic curves. The TTF and WOFF2 share quadratic outlines.
"""
from dataclasses import dataclass
from math import radians, tan
from family_design import ITALIC, caption_y, change_weight, remap_y
from pathlib import Path
from types import SimpleNamespace
from string import printable
import unicodedata

import pathops
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.pointPen import SegmentToPointPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from fontTools.ufoLib import UFOWriter

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
SOURCE = ROOT / "source"
PROOFS = ROOT / "proofs"
COPYRIGHT = "Copyright 2026 The Dense Display Project Authors (https://github.com/Tsogbat/hovr-type)"
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"
FAMILY = "Dense Display"
WEIGHTS = (("Regular",400,1.0), ("Medium",500,.72), ("Bold",700,.36), ("Black",900,0.0))
SLANT = tan(radians(10))
CAP = 740
XH = 570
ASC = 754
DESC = -176

# Drawing-grid to final em. Scale advances and kerning with the outlines.
WIDTH_SCALE = .945
HEIGHT_SCALE = 1.15
LINE_ASCENT = 1230
LINE_DESCENT = -280


def final_y(units):
    return round(caption_y(units) * HEIGHT_SCALE)


def outline(commands):
    p = pathops.Path()
    parse_path(commands, p.getPen())
    p.fillType = pathops.FillType.EVEN_ODD
    return pathops.simplify(p)


def box(x0, y0, x1, y1):
    return outline(f"M{x0} {y0}H{x1}V{y1}H{x0}Z")


def capsule(x0, y0, x1, y1, rx, ry):
    # Flat sides meet broad shoulders; inner shoulders use smaller radii.
    k = .552285
    p = pathops.Path()
    p.moveTo(x0 + rx, y0)
    p.lineTo(x1 - rx, y0)
    p.cubicTo(x1-rx+rx*k, y0, x1, y0+ry-ry*k, x1, y0+ry)
    p.lineTo(x1, y1-ry)
    p.cubicTo(x1, y1-ry+ry*k, x1-rx+rx*k, y1, x1-rx, y1)
    p.lineTo(x0+rx, y1)
    p.cubicTo(x0+rx-rx*k, y1, x0, y1-ry+ry*k, x0, y1-ry)
    p.lineTo(x0, y0+ry)
    p.cubicTo(x0, y0+ry-ry*k, x0+rx-rx*k, y0, x0+rx, y0)
    p.close()
    return p


def union(*parts):
    result = parts[0]
    for part in parts[1:]:
        result = pathops.op(result, part, pathops.PathOp.UNION)
    return result


def cut(shape, aperture):
    return pathops.op(shape, aperture, pathops.PathOp.DIFFERENCE)


def scale(shape, x=1, y=1, dx=0, dy=0):
    return shape.transform(x, 0, 0, y, dx, dy)


def ink(commands, weight):
    # Used for small symbols and marks with a constant pen width.
    p = pathops.Path()
    parse_path(commands, p.getPen())
    p.stroke(weight, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads(.20)
    return pathops.simplify(p)


def ring(w, h, stem, bar, radius=120, shoulder=144):
    outer = capsule(0, -8, w, h+8, radius, shoulder)
    # Give tall counters a little extra room at the condensed width.
    inset = stem - 3
    counter = w - 2 * inset
    inner = capsule(inset, bar-3, w-inset, h-bar+3, counter/2, min(36, counter*.58))
    return cut(outer, inner)


@dataclass
class Letter:
    shape: pathops.Path
    left: int
    right: int
    width: int | None = None


def make_letters(italic):
    letters = {}

    def add(ch, drawing, left=15, right=15, width=None):
        if italic and ch in ITALIC:
            drawing = ITALIC[ch]
        if isinstance(drawing, str):
            drawing = outline(drawing)
        letters[ch] = Letter(drawing, left, right, width)
        return drawing

    def shape(ch):
        return letters[ch].shape

    def copy(ch, source):
        letters[ch] = letters[source]

    # Capitals. Flat letters have slightly more sidebearing than curved letters.
    add("A", "M0 0L76 740H201L278 0H181L168 151H105L91 0Z M114 244H159L137 548Z", 8, 8)
    add("B", """M0 0V740H126C222 740 256 694 256 595V490Q256 407 205 382
                 Q266 358 266 264V151Q266 0 130 0Z
                 M96 431H121Q159 431 159 489V589Q159 649 120 649H96Z
                 M96 91H124Q168 91 168 160V266Q168 340 123 340H96Z""", 18, 13)
    O = add("O", ring(272, CAP, 100, 91, 105, 101), 12, 12)
    add("C", cut(O, outline("M150 253H300V491H150Z")), 12, 11)
    add("D", """M0 0V740H120C222 740 270 676 270 554V188C270 64 222 0 120 0Z
                 M99 94H115Q169 94 169 187V554Q169 646 115 646H99Z""", 18, 13)
    add("E", "M0 0V740H226V647H100V426H207V335H100V93H231V0Z", 18, 11)
    add("F", "M0 0V740H226V646H100V419H205V325H100V0Z", 18, 10)
    add("G", union(shape("C"), box(173, 128, 272, 363), box(132, 303, 271, 380)), 12, 13)
    add("H", "M0 0V740H100V433H170V740H270V0H170V337H100V0Z", 18, 18)
    add("I", box(0, 0, 101, 740), 19, 19)
    add("J", """M1 193L96 213V146Q96 86 130 86Q163 86 163 146V740H263V157
               Q263 -8 130 -8Q1 -8 1 148Z""", 8, 17)
    add("K", "M0 0V740H99V426L178 740H282L171 368L284 0H179L99 303V0Z", 18, 7)
    add("L", "M0 0V740H100V94H226V0Z", 18, 8)
    add("M", "M0 0V740H129L177 348L226 740H355V0H260L262 509L207 132H147L92 509L94 0Z", 18, 18)
    add("N", "M0 0V740H96L185 317L182 740H275V0H181L90 427L93 0Z", 18, 18)
    add("P", """M0 0V740H127Q266 740 266 584V449Q266 290 127 290H99V0Z
                 M99 382H122Q167 382 167 450V578Q167 648 122 648H99Z""", 18, 11)
    add("Q", union(O, outline("M141 56L205 96L274 -58H185Z")), 12, 7)
    add("R", union(shape("P"), outline("M112 335L204 355L280 0H176Z")), 18, 7)
    add("S", """M0 205H97V153Q97 85 136 85Q173 85 173 146V196
                 C173 253 148 284 90 340C25 403 3 446 3 529V581
                 Q3 748 136 748Q263 748 263 589V534H167V584
                 Q167 655 134 655Q99 655 99 590V550C99 504 115 479 174 421
                 C248 349 271 302 271 216V153Q271 -8 135 -8Q0 -8 0 155Z""", 11, 12)
    add("T", "M0 647V740H269V647H184V0H85V647Z", 5, 5)
    add("U", """M0 740H100V158Q100 85 137 85Q174 85 174 158V740H274V164
                 Q274 -8 137 -8Q0 -8 0 164Z""", 17, 17)
    add("V", "M0 740H103L145 182L188 740H290L211 0H80Z", 6, 6)
    add("W", "M0 740H98L128 212L183 740H268L319 212L351 740H450L381 0H260L224 421L187 0H68Z", 6, 6)
    add("X", "M0 0L86 378L4 740H106L151 496L199 740H296L211 377L300 0H197L148 259L97 0Z", 7, 7)
    add("Y", "M0 740H104L148 461L197 740H297L198 323V0H98V323Z", 6, 6)
    add("Z", "M0 0V81L151 647H9V740H259V659L108 93H263V0Z", 10, 10)

    # Lowercase. Bowls are redrawn at the x-height to preserve stem weight.
    o = add("o", ring(242, XH, 92, 84, 93, 89), 11, 11)
    add("c", cut(o, outline("M128 190H266V370H128Z")), 11, 10)
    add("e", """M0 138V429Q0 578 122 578Q242 578 242 435V251H89V143
                 Q89 74 124 74Q156 74 156 133V175H242V139Q242 -8 122 -8Q0 -8 0 138Z
                 M86 328H158V432Q158 495 122 495Q86 495 86 432Z""", 11, 11)
    add("a", """M0 148V188Q0 285 93 330L151 358V434Q151 495 120 495Q88 495 88 434V405H3V435
                 Q3 578 122 578Q242 578 242 431V0H158L154 43Q128 -8 79 -8Q0 -8 0 112Z
                 M154 278L123 264Q86 246 86 197V143Q86 78 117 78Q154 78 154 149Z""", 11, 15)
    b = add("b", """M0 0V754H92V531Q120 578 166 578Q247 578 247 447V120Q247 -8 164 -8
                    Q116 -8 87 42L81 0Z
                    M92 152Q92 79 122 79Q156 79 156 145V430Q156 490 125 490Q93 490 92 420Z""", 16, 11)
    add("d", scale(b, -1, 1, 247), 11, 16)
    add("p", union(cut(b, box(-1, 570, 92, 760)), box(0, DESC, 92, 565)), 16, 11)
    add("q", scale(shape("p"), -1, 1, 247), 11, 16)
    add("g", """M0 135V437Q0 578 86 578Q134 578 158 531L163 570H246V-39
                 Q246 -180 122 -180Q8 -180 4 -75L90 -58Q93 -99 123 -99Q155 -99 155 -39V44
                 Q127 -1 82 -1Q0 -1 0 135Z
                 M91 149Q91 84 121 84Q155 84 155 155V422Q155 488 124 488Q91 488 91 427Z""", 11, 15)
    n = add("n", """M0 0V570H83L87 522Q112 578 167 578Q249 578 249 448V0H157V428
                    Q157 487 127 487Q92 487 92 413V0Z""", 16, 15)
    add("h", union(n, box(0, 476, 92, ASC)), 16, 15)
    add("m", union(n, scale(n, dx=157)), 16, 15)
    add("u", scale(n, -1, -1, 249, XH), 15, 16)
    add("r", """M0 0V570H89V523Q113 575 175 575H187V466H159Q92 466 92 373V0Z""", 16, 6)
    add("f", """M38 0V486H0V570H38V619Q38 758 150 758Q175 758 198 752V666
                  Q181 671 169 671Q130 671 130 619V570H194V486H130V0Z""", 7, 6)
    add("t", """M36 663H128V570H192V486H128V143Q128 82 165 82Q177 82 193 87V4
                 Q171 -5 143 -5Q36 -5 36 133V486H0V570H36Z""", 6, 8)
    dot = box(0, 647, 92, 745)
    add("i", union(box(0, 0, 92, XH), dot), 17, 17)
    add("j", union(outline("M43 570H135V-52Q135 -179 40 -179Q15 -179 0 -173V-92Q43 -99 43 -46Z"), scale(dot, dx=43)), 6, 16)
    add("l", box(0, 0, 92, ASC), 17, 17)
    add("k", "M0 0V754H92V328L161 570H258L166 284L266 0H164L92 233V0Z", 16, 6)
    add("s", """M0 158H86V128Q86 73 121 73Q153 73 153 121V143
                 C153 182 136 207 82 248C24 292 2 329 2 394V432Q2 578 121 578Q236 578 236 442V406
                 H150V436Q150 496 119 496Q88 496 88 440V418C88 380 109 360 157 321
                 C221 270 241 229 241 165V133Q241 -8 120 -8Q0 -8 0 129Z""", 10, 10)
    add("v", "M0 570H96L135 133L174 570H266L198 0H69Z", 6, 6)
    add("w", "M0 570H92L119 139L165 570H244L293 139L320 570H408L353 0H243L205 351L166 0H57Z", 6, 6)
    add("x", "M0 0L76 293L4 570H99L135 383L177 570H268L193 294L272 0H175L133 197L89 0Z", 6, 6)
    add("y", """M0 570H100L140 168L177 570H274L190 7Q169 -165 60 -165H12V-78H49Q88 -78 96 -6Z""", 6, 6)
    add("z", "M0 0V77L128 485H7V570H228V496L99 84H231V0Z", 10, 10)

    # Lining figures share a tabular advance; narrow 1 has a flag and a foot.
    def figure(ch, drawing):
        return add(ch, drawing, 0, 0, 297)


    figure("0", ring(258, CAP, 95, 95, 106, 120))
    figure("1", "M0 587V681Q56 690 89 740H166V93H224V0H9V93H69V623Z")
    figure("2", """M0 0V76C0 169 51 249 112 343C153 407 166 451 166 505V584Q166 655 133 655
                   Q94 655 94 581V520L0 500V578Q0 748 135 748Q264 748 264 586V510
                   C264 417 239 354 178 263Q102 150 98 94H266V0Z""")
    three = figure("3", """M0 193L94 213V151Q94 85 132 85Q170 85 170 152V260Q170 332 124 332H78V423H120
                           Q162 423 162 493V588Q162 655 130 655Q95 655 95 588V548L2 529V585Q2 748 132 748
                           Q259 748 259 590V493Q259 405 206 380Q268 355 268 258V151Q268 -8 131 -8Q0 -8 0 152Z""")
    figure("4", """M0 154V239L111 740H235V245H273V154H235V0H141V154Z
                   M83 245H141V552Z""")
    figure("5", """M0 195L96 214V149Q96 85 131 85Q169 85 169 150V308Q169 369 134 369
                   Q107 369 92 326L7 342L18 740H250V647H107L100 435Q124 460 163 460
                   Q267 460 267 323V154Q267 -8 130 -8Q0 -8 0 147Z""")
    six = figure("6", """M0 167V575Q0 748 136 748Q259 748 261 598L168 579Q166 656 134 656
                         Q97 656 97 586V423Q124 465 169 465Q266 465 266 322V155Q266 -8 132 -8Q0 -8 0 167Z
                         M97 157Q97 84 132 84Q169 84 169 152V307Q169 373 135 373Q97 373 97 297Z""")
    figure("7", "M0 647V740H265V660L126 0H23L165 647Z")
    figure("8", """M4 578Q4 748 133 748Q262 748 262 578V493Q262 408 211 378Q269 348 269 259V153
                   Q269 -8 133 -8Q-3 -8 -3 153V259Q-3 348 55 378Q4 408 4 493Z
                   M100 494Q100 427 133 427Q166 427 166 494V587Q166 656 133 656Q100 656 100 587Z
                   M95 151Q95 84 133 84Q171 84 171 151V266Q171 333 133 333Q95 333 95 266Z""")
    figure("9", scale(six, -1, -1, 266, CAP))

    # Cyrillic. Tubular shoulders, base serifs and tails use the same drawing units.
    for cyr, lat in zip("АВСЕНКМОРТХҮ", "ABCEHKMOPTXY"):
        copy(cyr, lat)
    add("Б", """M0 0V740H239V647H99V462H127Q267 462 267 307V157Q267 0 128 0Z
               M99 92H122Q168 92 168 162V301Q168 369 121 369H99Z""", 18, 12)
    add("Г", "M0 0V740H225V646H100V0Z", 18, 8)
    add("Д", """M0 -136V93H26Q55 172 60 315L78 740H292V93H331V-136H242V0H89V-136Z
                M126 93H193V646H165L151 315Q145 179 126 93Z""", 8, 8)
    add("Ж", """M0 0L106 377L5 740H105L190 422V740H286V422L370 740H472L368 377L476 0H371
                L286 315V0H190V315L105 0Z""", 6, 6)
    add("З", three, 11, 12)
    add("И", scale(shape("N"), -1, 1, 275), 18, 18)
    breve = outline("M0 854L57 863Q62 815 104 815Q145 815 150 863L207 854Q201 749 104 749Q7 749 0 854Z")
    add("Й", union(shape("И"), scale(breve, .88, .90, 47, 87)), 18, 18)
    add("Л", """M0 -3V94Q43 95 50 198L80 740H286V0H186V646H167L140 176Q126 -8 17 -5Z""", 6, 17)
    add("П", "M0 0V740H270V0H170V646H100V0Z", 18, 18)
    add("У", """M0 740H106L159 354L203 740H304L221 220Q192 -8 41 -8H20V88H37Q104 88 113 187Z""", 6, 5)
    add("Ө", union(O, box(65, 326, 205, 413)), 12, 12)
    add("Ф", union(ring(358, 590, 81, 87, 127, 136).transform(1,0,0,1,0,75), box(135, 0, 223, CAP)), 11, 11)
    add("Ц", "M0 0V740H100V94H169V740H269V94H308V-136H220V0Z", 18, 8)
    add("Ч", """M0 740H100V453Q100 376 138 376Q154 376 175 388V740H274V0H175V298Q142 277 103 277
                  Q0 277 0 432Z""", 16, 17)
    add("Ш", "M0 0V740H97V94H157V740H254V94H314V740H411V0Z", 18, 18)
    add("Щ", union(shape("Ш"), box(363, -136, 451, 94)), 18, 8)
    add("Ь", """M0 0V740H99V453H126Q266 453 266 305V155Q266 0 128 0Z
                M99 92H122Q167 92 167 163V294Q167 362 122 362H99Z""", 18, 12)
    add("Ъ", union(scale(shape("Ь"), dx=55), box(0, 647, 90, 740)), 6, 12)
    add("Ы", union(shape("Ь"), box(300, 0, 398, 740)), 18, 18)
    add("Э", union(scale(shape("C"), -1, 1, 272), box(68, 329, 187, 419)), 11, 12)
    add("Ю", union(scale(O, dx=149), box(0, 0, 99, 740), box(92, 330, 176, 423)), 17, 12)
    add("Я", scale(shape("R"), -1, 1, 280), 7, 18)
    def twin_dots(width, base_y, dot_size, spread):
        center = width/2
        return union(box(center-spread-dot_size/2, base_y, center-spread+dot_size/2, base_y+dot_size),
                     box(center+spread-dot_size/2, base_y, center+spread+dot_size/2, base_y+dot_size))


    add("Ё", union(shape("E"), twin_dots(231, 776, 68, 55)), 18, 11)
    for cyr, lat in zip("асеорух", "aceopyx"):
        copy(cyr, lat)
    # Cyrillic lowercase к has a short stem. т, ш and и retain upright print forms.
    for cyr in "вгджзиклмнптфцчшщъыьэюя":
        if cyr == "ф":
            continue
        parent = letters[cyr.upper()]
        add(cyr, scale(parent.shape, .91, XH/CAP), round(parent.left*.93), round(parent.right*.93))

    add("б", """M0 144V421C0 611 22 676 136 701Q184 710 217 739L238 656Q202 626 153 618
                 Q88 604 86 495Q110 523 154 523Q245 523 245 392V144Q245 -8 122 -8Q0 -8 0 144Z
                 M90 147Q90 74 122 74Q155 74 155 147V379Q155 442 124 442Q90 442 90 376Z""", 11, 12)
    add("ө", union(o, box(57, 245, 183, 324)), 11, 11)
    add("ү", "M0 570H95L132 321L175 570H266L178 204V-176H87V204Z", 6, 6)
    add("ф", union(scale(ring(315, XH, 76, 80, 102, 120)), box(117, DESC, 198, ASC)), 10, 10)
    add("й", union(shape("и"), scale(breve, .81, .78, 42, 18)), 16, 16)
    add("ё", union(shape("e"), twin_dots(242, 633, 65, 54)), 11, 11)

    if italic:
        for cyr, latin in (("д","g"), ("и","u"), ("п","n"), ("т","m")):
            copy(cyr,latin)
        add("г", ITALIC["г"], 10, 12)
        add("й", union(shape("и"), scale(breve,.81,.78,42,18)),16,16)

    # Punctuation and symbols. Punctuation sides are spaced independently of letters.
    add(" ", pathops.Path(), 0, 0, 122)
    copy("\u00a0", " ")
    period = add(".", capsule(0, -2, 105, 101, 52.5, 51.5), 17, 17)
    comma = add(",", "M4 49Q4 100 49 101Q100 101 100 44Q100 13 88 -16L48 -100H7L34 2Q4 9 4 49Z", 16, 16)
    add(":", union(period, scale(period, dy=363)), 17, 17)
    add(";", union(comma, scale(period, dy=363)), 16, 16)
    add("!", union(outline("M0 740H104L88 162H15Z"), period.transform(1,0,0,1,5,0)), 20, 20)
    add("?", union(outline("""M0 501V578Q0 748 128 748Q255 748 255 587V517Q255 433 206 366
                      Q157 298 157 223V165H64V228Q64 331 126 422Q160 471 160 529V588Q160 655 128 655
                      Q94 655 94 584V521Z"""), scale(period, dx=55)), 12, 12)
    add("'", "M0 740H82L68 535H14Z", 16, 16)
    add('"', union(shape("'"), scale(shape("'"), dx=116)), 15, 15)
    add("’", scale(comma, .90, .87, dy=653), 12, 12)
    add("‘", scale(shape("’"), -1, -1, 90, 1288), 12, 12)
    add("“", union(shape("‘"), scale(shape("‘"), dx=111)), 12, 12)
    add("”", union(shape("’"), scale(shape("’"), dx=111)), 12, 12)
    for ch, span in [("-", 152), ("–", 288), ("—", 495)]:
        add(ch, box(0, 263, span, 337), 16, 16)
    add("•", capsule(0, 232, 139, 371, 69.5, 69.5), 24, 24)
    add("·", capsule(0, 254, 80, 334, 40, 40), 18, 18)
    add("−", box(0, 277, 294, 348), 18, 18)
    add("…", union(period, scale(period, dx=128), scale(period, dx=256)), 17, 17)
    add("(", "M170 784C102 633 90 503 90 307C90 114 104 -18 168 -166H86C21 -36 0 101 0 307C0 517 20 650 87 784Z", 14, 11)
    add(")", scale(shape("("), -1, 1, 170), 11, 14)
    add("[", "M0 -148V770H155V690H83V-68H155V-148Z", 18, 10)
    add("]", scale(shape("["), -1, 1, 155), 10, 18)
    add("{", """M177 770V695Q119 696 119 622V434Q119 347 67 315Q119 287 119 206V1Q119 -70 177 -68
                 V-148Q38 -151 38 -11V194Q38 275 0 276V353Q38 353 38 437V630Q38 770 177 770Z""", 12, 10)
    add("}", scale(shape("{"), -1, 1, 177), 10, 12)
    add("/", "M0 -64L185 771H257L72 -64Z", 8, 8)
    add("\\", scale(shape("/"), -1, 1, 257), 8, 8)
    add("_", box(0, -129, 300, -58), 3, 3)
    add("|", box(0, -132, 66, 769), 24, 24)
    add("+", union(box(0, 277, 294, 348), box(111, 158, 182, 469)), 18, 18)
    add("=", union(box(0, 213, 263, 282), box(0, 349, 263, 418)), 20, 20)
    add("<", "M0 277V349L245 494V405L79 314L245 221V131Z", 14, 14)
    add(">", scale(shape("<"), -1, 1, 245), 14, 14)
    add("^", "M0 458L102 740H172L275 458H196L137 635L78 458Z", 12, 12)
    add("~", ink("M0 280 Q48 372 118 317 T242 345", 62), 18, 18)
    add("`", outline("M0 752H82L126 627H74Z"), 13, 13)
    add("*", union(ink("M95 740V492", 46), ink("M0 675L188 555", 46), ink("M0 555L188 675", 46)), 14, 14)
    add("#", union(ink("M100 699L36 42 M239 699L175 42", 52), box(4, 224, 267, 288), box(21, 448, 286, 512)), 11, 11)
    add("$", union(shape("S"), box(100, -67, 169, 65), box(100, 681, 169, 811)), 13, 13)
    def small_ring(w, h, thickness):
        return cut(capsule(0, 0, w, h, w/2, w/2),
                   capsule(thickness, thickness, w-thickness, h-thickness,
                           (w-2*thickness)/2, (w-2*thickness)/2))


    add("%", union(scale(small_ring(151, 286, 47), dy=458), scale(small_ring(151, 286, 47), dx=221, dy=-4),
                   outline("M42 -4L272 744H328L99 -4Z")), 12, 12)
    add("&", """M11 185C11 281 45 337 94 397Q36 504 36 584Q36 746 147 746Q255 746 255 609
                 Q255 498 187 399L217 315L245 231Q259 290 260 364H341Q338 230 287 134L341 0H243L227 41
                 Q189 -8 130 -8Q11 -8 11 151Z
                 M103 177Q103 84 142 84Q169 84 191 122L131 303Q103 251 103 177Z
                 M120 591Q120 546 146 482Q177 540 177 604Q177 659 150 659Q120 659 120 591Z""", 12, 8)
    add("@", """M0 162V554Q0 748 191 748Q383 748 383 555V246Q383 143 300 143Q249 143 231 183
                 Q210 146 173 146Q109 146 109 239V455Q109 556 174 556Q204 556 226 527L231 549H288V255
                 Q288 215 306 215Q324 215 324 253V547Q324 676 192 676Q68 676 68 548V171
                 Q68 52 183 52Q233 52 282 76L282 8Q239 -15 178 -15Q0 -15 0 162Z
                 M177 256Q177 215 199 215Q221 215 221 257V442Q221 484 201 484Q177 484 177 441Z""", 14, 14)
    add("°", scale(small_ring(164, 183, 48), dy=565), 14, 14)
    add("×", union(ink("M17 170L255 447", 65), ink("M17 447L255 170", 65)), 18, 18)
    add("₮", union(shape("T"), ink("M20 302L248 383 M20 178L248 259", 54)), 6, 6)
    add("№", union(shape("N"), scale(small_ring(128, 211, 39), dx=308, dy=529), box(308, 449, 436, 495)), 18, 12)
    add("«", union(scale(shape("<"), .55, .8, dy=45), scale(shape("<"), .55, .8, dx=110, dy=45)), 13, 13)
    add("»", scale(shape("«"), -1, 1, 246), 13, 13)

    # Precomposed Latin accents for captions and names.
    ACUTE = outline("M0 0L49 106H135L66 0Z")
    GRAVE = scale(ACUTE, -1, 1, 135)
    CIRCUMFLEX = outline("M0 0L64 105H125L190 0H125L94 45L64 0Z")
    TILDE = ink("M0 23Q37 78 82 43T170 60", 45)
    DIAERESIS = twin_dots(174, 0, 64, 54)
    RING = small_ring(115, 115, 31)
    MARKS = {"acute": ACUTE, "grave": GRAVE, "circumflex": CIRCUMFLEX,
             "tilde": TILDE, "diaeresis": DIAERESIS, "ring": RING}
    for char in "ÀÁÂÃÄÅÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŸàáâãäåèéêëìíîïñòóôõöùúûüýÿ":
        base, combining = unicodedata.normalize("NFD", char)
        mark_name = unicodedata.name(combining).split()[1].lower()
        mark = MARKS[mark_name]
        letter = letters[base]
        body = box(0, 0, 92, XH) if base == "i" else letter.shape
        x0, _, x1, _ = body.bounds
        mx0, _, mx1, _ = mark.bounds
        center = (x0+x1)/2
        if base in "ijI":
            mark = scale(mark, .79)
            mx0, _, mx1, _ = mark.bounds
        above = 778 if base.isupper() else 610
        joined = union(body, scale(mark, dx=center-(mx0+mx1)/2, dy=above))
        # Keep the base's origin and advance when an accent overhangs its body.
        left, _, right, _ = joined.bounds
        add(char, joined, round(letter.left + left-x0), round(letter.right - (right-x1)))

    for char, base in [("Ç", "C"), ("ç", "c")]:
        parent = letters[base]
        cedilla = outline("M98 6H152L140 -24Q189 -33 182 -74Q175 -131 76 -133V-95Q125 -93 126 -75Q127 -61 88 -60Z")
        add(char, union(parent.shape, cedilla), parent.left, parent.right)

    add_ligatures(letters, italic)
    return letters


def glyph_name(ch):
    if len(ch) != 1:
        return ch
    return UV2AGL.get(ord(ch), f"uni{ord(ch):04X}")


def positioned(ch, letter, factor, italic):
    if not letter.shape.verbs:
        return letter.shape, round(letter.width * WIDTH_SCALE), 0
    # Mathematical signs use a narrower nib, so their bars stay separate.
    sign = ch in set(SYMBOLS.values()) or ch in "«».,;:–—-_!|~’‘“”'`^+=<>°"
    strength = .50 if sign else 1
    drawing = remap_y(change_weight(letter.shape, factor, strength), caption_y)
    original_left, _, original_right, _ = letter.shape.bounds
    ink_width = original_right-original_left
    advance = letter.width if letter.width is not None else round(ink_width)+letter.left+letter.right+13
    lsb = (advance-ink_width)/2 if letter.width is not None else letter.left+6.5
    drawing = scale(drawing, WIDTH_SCALE, HEIGHT_SCALE, dx=(lsb-original_left)*WIDTH_SCALE)
    if italic:
        drawing = drawing.transform(1,0,SLANT,1,-SLANT*final_y(XH)/2,0)
    return drawing, round(advance*WIDTH_SCALE), round(drawing.bounds[0])


# Similar outlines across scripts share pair adjustments. Each rule is expanded
# so the UFO preserves editable individual pairs as well as glyph outlines.
def kern_pairs():
    pairs = {}
    def pair(left, right, amount):
        for first in left:
            for second in right:
                pairs[(glyph_name(first), glyph_name(second))] = round(amount * WIDTH_SCALE)

    pair("AАÀÁÂÃÄÅ", "VWTТYҮУ", -24)
    pair("VW", "AАÀÁÂÃÄÅ", -24)
    pair("TТГ", "AАÀÁÂÃÄÅ", -28)
    pair("YҮУ", "AАÀÁÂÃÄÅ", -29)
    pair("VW", "acegopqsаеорөсэ", -15)
    pair("TТГYҮУ", "acegopqsuаеорөсэу", -24)
    pair("FРP", "AАÀÁÂÃÄÅ", -17)
    pair("L", "TТVWYҮ", -31)
    pair("TТГFPРVWYҮУrvwyгу", ".,", -22)
    pair("PР", ".,", -36)
    pair("f", ".,", -14)
    pair("rг", "aаeеoоө", -5)
    pair("Дд", "Лл", 8)
    for (left, right), value in list(pairs.items()):
        for ch in "àáâãäåèéêëòóôõöùúûüç":
            base = unicodedata.normalize("NFD", ch)[0]
            if right == glyph_name(base):
                pairs[(left, glyph_name(ch))] = value
    return pairs


# These have Unicode inputs as well as ASCII ligature sequences. A pasted arrow
# and a shaped arrow therefore use the same weight-specific contours.
SYMBOLS = {
    "<=>":"⇔", "<->":"↔", "+/-":"±", "...":"…",
    "->":"→", "<-":"←", "=>":"⇒", "!=":"≠", "<=":"≤", ">=":"≥",
}
TEXT = {"ffi":"ﬃ", "ffl":"ﬄ", "ff":"ﬀ", "fi":"ﬁ", "fl":"ﬂ"}


def add_ligatures(letters, italic):
    f = letters["f"].shape
    first = remap_y(f, lambda y: y + max(0,y-570)*.09)
    # Let the taller first f and the next letter share a horizontal arm.
    # The special fi cap takes over the i dot in the connected pair.
    pair_stem = outline("""M38 0V486H0V570H38V619Q38 758 154 758H190
        Q250 758 250 692V657H171V671H156Q130 671 130 620V570H214V486H130V0Z""")
    if italic:
        pair_stem = union(pair_stem, cut(f, box(-80,45,350,780)))
    i_stem = cut(letters["i"].shape, box(-20,610,160,800))
    follower = 182
    bridge = box(88,486,230,570)
    fi = union(pair_stem, scale(i_stem,dx=follower), bridge)
    # A full-height stem closes fl; its shoulder is separate from the crossbar.
    arch = outline("""M38 0V486H0V570H38V618Q38 754 154 754H215V669H160
        Q130 669 130 619V570H218V486H130V0Z""")
    if italic:
        arch = union(arch, cut(f, box(-80,45,350,780)))
    fl = union(arch,scale(letters["l"].shape,dx=follower),bridge)
    column = 190
    for token, drawing in (("fi",fi),("fl",fl),("ff",union(first,scale(f,dx=column),bridge)),
                           ("ffi",union(first,scale(fi,dx=column),bridge)),
                           ("ffl",union(first,scale(fl,dx=column),bridge))):
        letters[TEXT[token]] = Letter(drawing,7,12)

    line = 53
    def pen(path):
        return ink(path,line)
    right_head = pen("M312 438L435 300L312 162")
    right = union(pen("M0 300H431"),right_head)
    left = scale(right,-1,1,435)
    both = union(right,scale(right_head,-1,1,435))
    # Double arrows meet the arrowhead at two separate heights.
    double_head = pen("M285 447L432 300L285 153")
    double = union(pen("M0 333H397 M0 267H397"),double_head)
    double_both = union(pen("M33 333H397 M33 267H397"),double_head,scale(double_head,-1,1,432))
    eq = union(box(3,218,265,218+line),box(3,355,265,355+line))
    ne = union(eq, pen("M53 138L223 457"))
    le = union(pen("M243 469L24 339L243 214"),box(15,130,248,130+line))
    pm = union(pen("M0 365H264 M132 227V491"),box(0,133,264,133+line))
    for ch, drawing in (("→",right),("←",left),("↔",both),("⇒",double),("⇔",double_both),
                        ("≠",ne),("≤",le),("≥",scale(le,-1,1,248)),("±",pm)):
        letters[ch] = Letter(drawing,22,22)


def substitutions():
    scripts = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem cyrl dflt;\n"
    blocks = []
    for tag, mappings in (("liga",TEXT),("dlig",SYMBOLS)):
        rules = []
        for sequence, result in sorted(mappings.items(),key=lambda pair: -len(pair[0])):
            inputs = " ".join(glyph_name(ch) for ch in sequence)
            rules.append(f"    sub {inputs} by {glyph_name(result)};")
        blocks.append(f"feature {tag} {{\n" + "\n".join(rules) + f"\n}} {tag};\n")
    return scripts + "\n".join(blocks)


def build_style(weight_name, weight, factor, italic):
    full_style = ("Italic" if weight == 400 else weight_name+" Italic") if italic else weight_name
    ps_name = "DenseDisplay-" + full_style.replace(" ","")
    full_name = f"{FAMILY} {full_style}"
    # Legacy menus group the regular/bold quartet. Medium and Black each
    # form their own upright/italic pair; modern menus share one family.
    legacy_family = FAMILY if weight in (400,700) else FAMILY+" "+weight_name
    legacy_style = ("Bold Italic" if italic else "Bold") if weight == 700 else ("Italic" if italic else "Regular")
    is_bold = weight == 700
    selection = 128 | int(italic) | (32 if is_bold else 0) | (64 if not italic and not is_bold else 0)
    angle = -10 if italic else 0
    slope = round(1000*SLANT) if italic else 0
    letters = make_letters(italic)
    cyrillic = "АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ"
    assert set(printable[:95]+cyrillic+cyrillic.lower()) <= letters.keys()
    notdef = cut(box(0,0,252,CAP),box(53,56,199,CAP-56))
    chars = {".notdef": Letter(notdef,16,16), **dict(sorted(letters.items()))}
    order = [glyph_name(ch) for ch in chars]
    geometry = {glyph_name(ch): positioned(ch,letter,factor,italic) for ch,letter in chars.items()}
    cmap = {ord(ch):glyph_name(ch) for ch in letters}
    glyphs, widths = {}, {}
    for name,(drawing,width,lsb) in geometry.items():
        tt_pen = TTGlyphPen(None)
        pathops.simplify(drawing,clockwise=True).draw(Cu2QuPen(tt_pen,max_err=.65))
        glyphs[name] = tt_pen.glyph()
        widths[name] = (width,lsb)
    fb = FontBuilder(1000,isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    for name,glyph in glyphs.items():
        if glyph.numberOfContours:
            widths[name] = (widths[name][0],glyph.xMin)
    fb.setupHorizontalMetrics(widths)
    fb.setupHorizontalHeader(ascent=LINE_ASCENT,descent=LINE_DESCENT,caretSlopeRise=1000,caretSlopeRun=slope)
    fb.setupNameTable({
        "familyName":legacy_family, "styleName":legacy_style,
        "fullName":full_name, "psName":ps_name, "uniqueFontIdentifier":f"0.700;DENS;{ps_name}",
        "version":"Version 0.700", "typographicFamily":FAMILY, "typographicSubfamily":full_style,
        "copyright":COPYRIGHT, "manufacturer":"hovr.type", "vendorURL":"https://github.com/Tsogbat/hovr-type",
        "description":"A condensed display family for Latin and Mongolian Cyrillic headlines.",
        "licenseDescription":LICENSE, "licenseInfoURL":"https://openfontlicense.org",
    })
    fb.setupOS2(version=4,usWeightClass=weight,usWidthClass=1,fsType=0,
                sTypoAscender=LINE_ASCENT,sTypoDescender=LINE_DESCENT,sTypoLineGap=0,
                usWinAscent=LINE_ASCENT,usWinDescent=-LINE_DESCENT,sxHeight=final_y(XH),sCapHeight=final_y(CAP),
                achVendID="DENS",fsSelection=selection)
    fb.setupPost(italicAngle=angle,underlinePosition=final_y(-126),underlineThickness=final_y(64))
    fb.setupMaxp()
    fb.font["head"].fontRevision=.700
    fb.font["head"].macStyle=int(is_bold) | (2 if italic else 0)
    kerning=kern_pairs()
    gsub=substitutions()
    rules="\n".join(f"    pos {a} {b} {v};" for (a,b),v in sorted(kerning.items()))
    addOpenTypeFeaturesFromString(fb.font,gsub+"\nfeature kern {\n"+rules+"\n} kern;\n")
    fb.save(FONTS/(ps_name+".ttf"))
    fb.font.flavor="woff2"
    fb.save(FONTS/(ps_name+".woff2"))

    with UFOWriter(SOURCE/(ps_name+".ufo"),formatVersion=3) as writer:
        info=SimpleNamespace(
            familyName=FAMILY,styleName=full_style,styleMapFamilyName=legacy_family,styleMapStyleName=legacy_style.lower(),
            unitsPerEm=1000,ascender=final_y(ASC),descender=final_y(DESC),xHeight=final_y(XH),capHeight=final_y(CAP),
            versionMajor=0,versionMinor=700,postscriptFontName=ps_name,openTypeOS2WeightClass=weight,
            openTypeOS2WidthClass=1,italicAngle=angle,openTypeOS2VendorID="DENS",openTypeOS2Selection=[7],
            openTypeOS2Type=[],openTypeHheaAscender=LINE_ASCENT,openTypeHheaDescender=LINE_DESCENT,openTypeHheaLineGap=0,
            openTypeHheaCaretSlopeRise=1000,openTypeHheaCaretSlopeRun=slope,openTypeOS2TypoAscender=LINE_ASCENT,
            openTypeOS2TypoDescender=LINE_DESCENT,openTypeOS2TypoLineGap=0,openTypeOS2WinAscent=LINE_ASCENT,
            openTypeOS2WinDescent=-LINE_DESCENT,postscriptUnderlinePosition=final_y(-126),postscriptUnderlineThickness=final_y(64))
        writer.writeInfo(info)
        writer.writeKerning(kerning)
        writer.writeFeatures(gsub)
        writer.writeLib({"public.glyphOrder":order})
        gs=writer.getGlyphSet()
        for ch in chars:
            name=glyph_name(ch)
            drawing,advance,_=geometry[name]
            def draw(pen,path=drawing):
                pathops.simplify(path).draw(RoundingPen(SegmentToPointPen(pen)))
            item=SimpleNamespace(width=advance,unicodes=[] if ch==".notdef" else [ord(ch)])
            gs.writeGlyph(name,glyphObject=item,drawPointsFunc=draw)
        gs.writeContents()
        writer.writeLayerContents()
    print(f"{full_name}: {len(order)} glyphs")


def build():
    for weight in WEIGHTS:
        for italic in (False,True):
            build_style(*weight,italic)


if __name__=="__main__":
    build()
