"""Character repertoire, drawn variants and recurring components."""

from dataclasses import dataclass, replace
from math import cos, pi, sin
from pathlib import Path
from unicodedata import category, normalize

from shapely.geometry import Point
from shapely.ops import unary_union

from ink import stroke, transform

HERE = Path(__file__).parent
MONGOLIAN = "АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ"
CYRILLIC_EXTRA = "ҐҖҘҚҜҢҪҮҰҲҶҺҸӀӏӔӘӨ"
LATIN_EXTRA = "ȘșȚțȦȧȨȩȪȫȬȭȮȯȰȱȲȳȷſẞƠơƯư"


@dataclass(frozen=True)
class Letter:
    advance: int
    entry: tuple | None
    exit: tuple | None
    ink: object


def anchor(pair):
    return None if pair == "-" else tuple(map(int, pair.split()))


def rows(filename):
    for line in (HERE / filename).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("# ") or line == "#":
            continue
        yield [cell.strip() for cell in line.split("|")]


def read_letters(filename):
    return {
        char: Letter(int(advance), anchor(entry), anchor(exit), unary_union([stroke(path) for path in paths]))
        for char, advance, entry, exit, *paths in rows(filename)
    }


def swash_capitals(letters):
    # Replace a pen stroke at its source, retaining the other strokes and
    # both the regular advance and the join to the following letter.
    paths = {char: strokes for char, _, _, _, *strokes in rows("letters.txt")}
    paths["А"] = paths["A"]
    capitals = {}
    for char, index, path in rows("initials.txt"):
        strokes = paths[char].copy()
        strokes[int(index)] = path
        capitals[char] = replace(letters[char], ink=unary_union([stroke(s) for s in strokes]))
    capitals["A"] = capitals["А"]
    return capitals


def point_transform(p, sx, sy, x, y):
    if p is None:
        return None
    px, py, *direction = p
    return (round(px * sx + x), round(py * sy + y),
            *(round(length * scale) for length, scale in zip(direction, (sx, sy))))


def shifted(glyph, sx=1, sy=1, x=0, y=0, advance=None):
    return Letter(
        round(glyph.advance * sx + x) if advance is None else advance,
        point_transform(glyph.entry, sx, sy, x, y), point_transform(glyph.exit, sx, sy, x, y),
        transform(glyph.ink, sx, sy, x, y),
    )


def extended_letters():
    letters = read_letters("letters.txt")

    def add(char, base, *paths, advance=None, entry=None, exit=None):
        original = letters[base]
        letters[char] = Letter(advance or original.advance, entry or original.entry, exit or original.exit,
                               unary_union([original.ink, *(stroke(path) for path in paths)]))

    for chars in ("AА BВ CС EЕ IІ JЈ KК OО PР XХ aа cс eе iі jј oо").split():
        latin, cyrillic = chars
        letters[cyrillic] = letters[latin]

    add("Ð", "D", "0.81 M48 318 C127 339 219 309 305 339")
    add("Đ", "D", "0.81 M48 318 C127 339 219 309 305 339")
    add("ð", "d", "0.76 M287 606 C338 626 408 581 463 602")
    add("đ", "d", "0.77 M275 558 C329 577 400 548 467 571")
    add("Ø", "O", "0.77 M65 7 C229 212 402 470 556 743")
    add("ø", "o", "0.74 M66 13 C160 129 278 307 371 471")
    add("Ł", "L", "0.82 M58 259 C150 295 244 363 333 413")
    add("ł", "l", "0.83 M56 283 C118 302 204 379 249 421")
    add("Ħ", "H", "0.85 M127 503 C279 534 481 483 600 530")
    add("ħ", "h", "0.82 M92 520 C161 542 272 519 336 545")
    add("Ŧ", "T", "0.86 M148 374 C244 402 348 360 433 393")
    add("ŧ", "t", "0.85 M48 211 C108 229 201 206 250 226")
    add("Ɨ", "I", "0.82 M79 343 C148 358 214 331 275 351")
    add("ɨ", "i", "0.82 M42 233 C96 249 162 227 199 249")
    add("Ŀ", "L", "1.18 M427 314 L441 323", advance=539)
    add("ŀ", "l", "1.06 M225 262 L237 271", advance=304)
    add("Ơ", "O", "0.92 M472 462 C510 459 546 495 545 545", advance=591)
    add("ơ", "o", "0.93 M319 333 C356 336 373 381 370 413", advance=413)
    add("Ư", "U", "0.94 M485 501 C530 494 563 541 561 582", advance=581)
    add("ư", "u", "0.94 M302 350 C344 347 370 385 367 419", advance=442)
    add("Қ", "К", "M431 102 C464 88 462 32 430 -68")
    add("қ", "к", "M282 88 C310 77 315 18 278 -112")
    add("Ң", "Н", "M488 96 C519 70 507 20 479 -67")
    add("ң", "н", "M331 87 C363 67 349 -6 318 -112")
    add("Ҳ", "Х", "M460 85 C497 65 491 4 463 -74")
    add("ҳ", "х", "M281 84 C317 69 308 7 282 -107")
    add("Җ", "Ж", "M703 92 C741 65 728 -12 695 -87")
    add("җ", "ж", "M468 86 C507 64 490 -16 450 -113")
    add("Ҷ", "Ч", "M438 125 C432 45 419 -31 397 -113")
    add("ҷ", "ч", "M297 113 C294 23 276 -61 254 -135")
    add("Ҹ", "Ч", "0.89 M309 399 C285 317 272 261 266 216")
    add("ҹ", "ч", "0.89 M223 211 C208 152 199 97 190 54")
    add("Џ", "И", "M395 166 C369 70 353 -28 335 -116")
    add("џ", "и", "M249 141 C226 57 213 -37 199 -114")
    add("Ћ", "Һ", "0.83 M52 529 C130 552 232 518 286 551")
    add("ћ", "һ", "0.83 M42 512 C121 542 221 510 270 539")
    add("Ђ", "Ћ", "M401 115 C393 15 352 -119 285 -156 C238 -180 213 -155 223 -127")
    add("ђ", "ћ", "M304 130 C299 31 281 -141 215 -210 C169 -254 111 -232 123 -195")
    for char, base, mark, x, y in [("Ҙ", "З", 0x327, 234, 48), ("ҙ", "з", 0x327, 194, -70),
                                   ("Ҫ", "С", 0x327, 242, 37), ("ҫ", "с", 0x327, 191, 43)]:
        original = letters[base]
        letters[char] = replace(original, ink=unary_union([original.ink, transform(MARKS[mark], dx=x, dy=y)]))

    add("Þ", "P", "M235 610 C277 649 437 639 491 546 C557 435 397 316 277 314 C237 313 207 323 180 342")
    add("þ", "p", "M164 673 C133 496 94 245 68 73")
    add("Ӏ", "I", "M242 667 C216 522 174 278 154 132")
    letters["ӏ"] = letters["l"]

    for char, sequence in {"Ĳ": "IJ", "ĳ": "ij", "Љ": "ЛЬ", "љ": "ль", "Њ": "НЬ", "њ": "нь",
                           "Ỻ": "LL", "ỻ": "ll"}.items():
        left, right = map(letters.__getitem__, sequence)
        right = shifted(right, sx=0.80, x=round(left.advance - right.advance * 0.30))
        inks = [left.ink, right.ink]
        if left.exit and right.entry:
            x, y, *_ = left.exit
            rx, ry, *_ = right.entry
            inks.append(stroke(f"0.87 M{x} {y} C{x + 45} {y - 4} {rx - 37} {ry - 21} {rx} {ry}"))
        letters[char] = Letter(right.advance, left.entry, right.exit, unary_union(inks))

    n = letters["n"]
    apostrophe = shifted(SYMBOLS["’"], 0.75, 0.75, x=-25, y=15)
    moved = shifted(n, x=93)
    letters["ŉ"] = replace(moved, ink=unary_union([moved.ink, apostrophe.ink]))
    right_nib = shifted(apostrophe, x=355, y=124)
    letters["ẚ"] = replace(letters["a"], ink=letters["a"].ink.union(right_nib.ink))
    return letters


def read_symbols():
    symbols = {}
    for char, advance, *paths in rows("symbols.txt"):
        if char == "":
            char, advance, *paths = "|", paths[0], *paths[1:]
            assert len(paths) >= 1
        symbols[char] = Letter(int(advance), None, None, unary_union([stroke(path) for path in paths if path]))
    blank_widths = {" ": 282, "\u00a0": 282, "\u2000": 500, "\u2001": 1000, "\u2002": 500, "\u2003": 1000,
                    "\u2004": 333, "\u2005": 250, "\u2006": 167, "\u2007": 502, "\u2008": 180, "\u2009": 158,
                    "\u200a": 84, "\u202f": 158, "\u200b": 0, "\u200c": 0, "\u200d": 0, "\u2060": 0,
                    "\u200e": 0, "\u200f": 0, "\ufeff": 0}
    symbols.update({char: Letter(width, None, None, Polygon_EMPTY) for char, width in blank_widths.items()})
    symbols["\u00ad"] = symbols["‐"]
    symbols["‑"] = symbols["‐"]
    symbols["∙"] = symbols["·"]
    symbols["ʼ"] = symbols["’"]
    return symbols


Polygon_EMPTY = unary_union([])
MARKS = {int(code, 16): unary_union([stroke(path) for path in paths]) for code, *paths in rows("marks.txt")}
SYMBOLS = read_symbols()
LETTERS = extended_letters()
REPEATS = read_letters("repeats.txt")
INITIALS = swash_capitals(LETTERS)
JOINED_J = stroke("M101 329 C116 400 149 319 112 124 C94 22 79 -222 0 -285 C-64 -336 -87 -241 -43 -169 C-6 -109 72 23 151 72")
REPEATS["а"] = REPEATS["a"]
REPEATS["о"] = REPEATS["o"]
REPEATS["е"] = REPEATS["e"]
UNCROSSED = {
    char: replace(LETTERS[char], ink=stroke(paths[0]))
    for char, _advance, _entry, _exit, *paths in rows("letters.txt") if char in "ft"
}


def add_symbol(char, width, *inks):
    SYMBOLS[char] = Letter(width, None, None, unary_union(inks))


for char, mark in {"ˆ": 0x302, "˜": 0x303, "˘": 0x306, "˙": 0x307, "˚": 0x30A, "˛": 0x328,
                   "ˇ": 0x30C, "˝": 0x30B, "ˉ": 0x304}.items():
    add_symbol(char, 265, transform(MARKS[mark], dx=122, dy=605 if mark != 0x328 else 40))

for small, large in {"ª": "a", "º": "o"}.items():
    add_symbol(small, 325, transform(LETTERS[large].ink, 0.58, 0.58, 9, 352),
               stroke("0.73 M56 320 C112 334 201 316 256 334"))

ring = stroke("0.88 M649 373 C665 548 549 675 382 676 C203 676 86 541 73 368 C58 190 167 55 340 56 C512 56 636 194 649 373")
for char, inner in (("©", "C"), ("®", "R"), ("Ⓟ", "P")):
    add_symbol(char, 720, ring, transform(LETTERS[inner].ink, 0.55, 0.55, 197, 151))
add_symbol("™", 722, transform(LETTERS["T"].ink, 0.52, 0.52, 15, 325),
           transform(LETTERS["M"].ink, 0.52, 0.52, 273, 325))
add_symbol("℠", 722, transform(LETTERS["S"].ink, 0.52, 0.52, 15, 325),
           transform(LETTERS["M"].ink, 0.52, 0.52, 273, 325))
add_symbol("℅", 692, transform(LETTERS["c"].ink, 0.61, 0.61, 0, 390),
           transform(LETTERS["o"].ink, 0.61, 0.61, 383, 25), transform(SYMBOLS["/"].ink, dx=150))
add_symbol("ℓ", LETTERS["l"].advance, LETTERS["l"].ink)
add_symbol("µ", 450, LETTERS["u"].ink, stroke("M94 265 C85 145 57 -34 43 -174"))
add_symbol("∕", SYMBOLS["/"].advance, SYMBOLS["/"].ink)
add_symbol("⁄", 313, transform(SYMBOLS["/"].ink, 0.88, 0.94, 0, 35))

for char, base in zip("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789"):
    add_symbol(char, 293, transform(SYMBOLS[base].ink, 0.55, 0.55, 6, 305))
for char, base in zip("₀₁₂₃₄₅₆₇₈₉", "0123456789"):
    add_symbol(char, 293, transform(SYMBOLS[base].ink, 0.55, 0.55, 6, -96))


def fraction(numerator, denominator):
    return Letter(650, None, None, unary_union([
        transform(SYMBOLS[numerator].ink, 0.52, 0.52, 11, 319),
        transform(SYMBOLS["/"].ink, 0.63, 0.84, 183, 65),
        transform(SYMBOLS[denominator].ink, 0.52, 0.52, 376, 16),
    ]))


FRACTIONS = {"¼": "14", "½": "12", "¾": "34", "⅐": "17", "⅑": "19", "⅒": "110", "⅓": "13", "⅔": "23",
             "⅕": "15", "⅖": "25", "⅗": "35", "⅘": "45", "⅙": "16", "⅚": "56", "⅛": "18", "⅜": "38",
             "⅝": "58", "⅞": "78", "↉": "03"}
for char, digits in FRACTIONS.items():
    f = fraction(digits[0], digits[1])
    if len(digits) > 2:
        f = replace(f, advance=867, ink=unary_union([f.ink, transform(SYMBOLS[digits[2]].ink, 0.52, 0.52, 573, 16)]))
    SYMBOLS[char] = f

# A dotted circle for showing a combining mark as a standalone character.
add_symbol("◌", 484, *(Point(230 + 155 * cos(i * pi / 7), 250 + 165 * sin(i * pi / 7)).buffer(13)
                       for i in range(14)))


def accent_recipes():
    candidates = (set(map(chr, range(0x00C0, 0x0180))) | set(map(chr, range(0x1E00, 0x1F00))) |
                  set(map(chr, range(0x0400, 0x0460))) | set(LATIN_EXTRA) | set(CYRILLIC_EXTRA) |
                  set(MONGOLIAN + MONGOLIAN.lower()))
    recipes = {}
    for char in sorted(candidates):
        if char in LETTERS or char in SYMBOLS or category(char)[0] != "L":
            continue
        base, *marks = normalize("NFD", char)
        if base in LETTERS and marks and all(ord(mark) in MARKS for mark in marks):
            codes = tuple(map(ord, marks))
            if char == "ģ":
                codes = (0x312,)
            elif char in "ĢĶķĻļŅņŖŗ":
                codes = (0x326,)
            elif 0x31B in codes:
                base = {"O": "Ơ", "o": "ơ", "U": "Ư", "u": "ư"}[base]
                codes = tuple(code for code in codes if code != 0x31B)
            recipes[char] = (base, codes)
    return recipes
