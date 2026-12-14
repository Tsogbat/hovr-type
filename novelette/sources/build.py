"""Build Hovr Novelette desktop and web fonts from the editable strokes."""

import argparse
from pathlib import Path

from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.ops import unary_union

from ink import SLANT, draw, sheared, stroke, transform
from repertoire import FRACTIONS, LETTERS, MARKS, SYMBOLS, accent_recipes

FAMILY = "Hovr Novelette"
VERSION = "0.900"
ROOT = Path(__file__).resolve().parents[1]
LOW, HIGH = 136, 320
FORMS = ("", "init", "med", "medhigh", "fina", "finahigh", "swsh", "swshlow", "swshhigh")
LIGATURES = ("ffi", "ffl", "ff", "fi", "fl", "ст", "пр", "лл", "тт")
BARS = "т"


def glyph_name(char):
    code = ord(char)
    return UV2AGL.get(code, f"uni{code:04X}")


def form_name(name, form):
    return f"{name}.{form}" if form else name


def top_mark(code):
    return code < 0x320


def anchor_at(x, y):
    return round(x + SLANT * y), round(y)


def high_exit(letter):
    return letter.exit and letter.exit[1] >= 280


def layout_ink(letter, form, char):
    paths = [letter.ink]
    advance = letter.advance
    if letter.entry:
        x, y = letter.entry
        if form in {"medhigh", "finahigh", "swshhigh"}:
            paths.append(stroke(f"0.74 M-6 {HIGH - 2} C24 {HIGH + 11} {max(32, x - 34)} {y - 16} {x + 2} {y + 2}"))
        elif form in {"med", "fina", "swshlow"}:
            paths.append(stroke(f"0.88 M-6 {LOW - 2} C25 {LOW + 11} {max(34, x - 33)} {y - 25} {x + 2} {y + 4}"))
        else:
            start_y = 90 if char in "лмхлљx" else 116 if y < 195 else 143
            paths.append(stroke(f"0.70 M{max(10, x - 84)} {start_y} C{x - 36} {start_y + 17} {x - 20} {y - 21} {x + 1} {y + 3}", taper=True))
    if letter.exit:
        x, y = letter.exit
        if form in {"init", "med", "medhigh"}:
            seam = HIGH if high_exit(letter) else LOW
            paths.append(stroke(f"0.86 M{x - 2} {y} C{x + 26} {y + 3} {advance - 32} {seam - 14} {advance + 6} {seam + 2}"))
        elif form.startswith("swsh"):
            tail_y = y - 70 if high_exit(letter) else y + 27
            paths.append(stroke(f"0.86 M{x - 2} {y} C{x + 28} {y - 23} {advance + 61} {tail_y - 56} {advance + 132} {tail_y + 80}", taper=True))
            advance += 151
        elif letter.entry:
            paths.append(stroke(f"0.67 M{x - 2} {y} C{x + 15} {y + 1} {advance - 42} {y + 16} {advance - 31} {y + 29}", taper=True))
    return unary_union(paths), advance


class Font:
    def __init__(self):
        self.glyphs = {}
        self.metrics = {}
        self.mapping = {}
        self.anchors = {}
        self.carets = {}
        self.ligature_anchors = {}
        self.features = []
        self.layouts = {}

    def outline(self, name, shape, advance):
        pen = TTGlyphPen(None)
        sheared_shape = sheared(shape)
        draw(sheared_shape, pen)
        glyph = pen.glyph()
        self.glyphs[name] = glyph
        self.metrics[name] = advance, round(sheared_shape.bounds[0]) if not shape.is_empty else 0

    def composite(self, name, components, advance):
        glyph_pen = TTGlyphPen(self.glyphs)
        for component, x, y in components:
            matrix = (1, 0, 0, 1, x, y)
            glyph_pen.addComponent(component, matrix)
        self.glyphs[name] = glyph_pen.glyph()
        self.metrics[name] = advance, 0

    def add_class(self, name, glyphs):
        self.features.append(f"@{name} = [{' '.join(glyphs)}];")

    def feature(self, tag, rules, flag=None):
        self.features.append(f"feature {tag} {{")
        if flag:
            self.features.append(f"    lookupflag {flag};")
        self.features.extend(f"    {rule}" for rule in rules)
        self.features.append(f"}} {tag};")


def available_forms(letter):
    if letter.entry:
        return FORMS
    if letter.exit:
        return "", "init", "swsh"
    return ("",)


def base_anchors(char, letter):
    x_min, y_min, x_max, y_max = letter.ink.bounds
    x = round((x_min + x_max) / 2)
    if char in "fłđðhkբґ":
        x = round(letter.advance * 0.46)
    top = max(y_max, 704 if char.isupper() else 433)
    # Keep below-baseline marks clear of straight and looped descenders.
    bottom = min(33, y_min + 9)
    return (x, round(top)), (x, round(bottom))


def mark_step(mark):
    return max(124, round(MARKS[mark].bounds[3] + 20)) if top_mark(mark) else -177


def draw_letters(font):
    for mark, shape in MARKS.items():
        form = glyph_name(chr(mark))
        font.outline(form, shape, 0)
        font.mapping[mark] = form

    recipes = accent_recipes()
    for char, letter in LETTERS.items():
        name = glyph_name(char)
        font.mapping[ord(char)] = name
        font.anchors[name] = base_anchors(char, letter)
        for form in available_forms(letter):
            shape, advance = layout_ink(letter, form, char)
            glyph = form_name(name, form)
            font.outline(glyph, shape, advance)
            font.layouts[glyph] = shape, advance
            font.anchors[glyph] = font.anchors[name]
            if char in BARS:
                bar = stroke("0.74 M111 519 C245 545 409 501 542 527")
                font.outline(f"{glyph}.bar", shape.union(bar), advance)
                font.anchors[f"{glyph}.bar"] = ((305, 544), font.anchors[name][1])

    for char, (base, marks) in recipes.items():
        direct_base = base
        if any(top_mark(mark) for mark in marks):
            direct_base = {"i": "ı", "j": "ȷ", "і": "ı", "ј": "ȷ"}.get(base, base)
        name = glyph_name(char)
        font.mapping[ord(char)] = name
        original = glyph_name(direct_base)
        top, bottom = font.anchors[original]
        origin_top, origin_bottom = top, bottom
        accents = []
        for mark in marks:
            top_side = top_mark(mark)
            x, y = top if top_side else bottom
            if mark == 0x328:
                x = round(LETTERS[direct_base].advance * 0.63)
            if mark == 0x31B:
                x, y = round(LETTERS[direct_base].advance * 0.75), y - 157
            accents.append((glyph_name(chr(mark)), *anchor_at(x, y)))
            if top_side:
                top = (origin_top[0], y + mark_step(mark))
            else:
                bottom = (origin_bottom[0], y + mark_step(mark))
        for form in available_forms(LETTERS[direct_base]):
            glyph = form_name(name, form)
            base_form = form_name(original, form)
            font.composite(glyph, [(base_form, 0, 0), *accents], font.metrics[base_form][0])
            font.anchors[glyph] = top, bottom
    return {**LETTERS, **{char: LETTERS[base] for char, (base, _) in recipes.items()}}


def letter_features(font, letters):
    lower = [char for char, letter in letters.items() if letter.entry]
    can_exit = [char for char, letter in letters.items() if letter.exit]
    low_exit = [char for char in can_exit if not high_exit(letters[char])]
    high = [char for char in can_exit if high_exit(letters[char])]

    def named(chars, *forms):
        return [form_name(glyph_name(char), form) for char in chars for form in forms]

    font.add_class("lower", named(lower, ""))
    font.add_class("starts", named(lower, "init"))
    font.add_class("baseExit", named(can_exit, ""))
    font.add_class("withExit", named(can_exit, "init"))
    for collection, label in ((low_exit, "low"), (high, "high")):
        outgoing = named(collection, "init")
        outgoing += named([c for c in collection if c in lower], "med", "medhigh")
        font.add_class(f"exit{label}", outgoing)
    for form in ("med", "medhigh", "fina", "finahigh"):
        font.add_class(form, named(lower, form))

    # First assign outgoing strokes, then select the incoming stroke from the preceding glyph.
    # This order lets every position in an arbitrary word see the correct preceding join height.
    font.feature("ccmp", ["sub [i j uni0456 uni0458]' @Above by [dotlessi uni0237 dotlessi uni0237];"], "0")
    font.feature("calt", [
        "lookup Outgoing {",
        "    lookupflag IgnoreMarks;",
        "    ignore sub @baseExit' uni200C;",
        "    sub @baseExit' @lower by @withExit;",
        "} Outgoing;",
        "lookup Incoming {",
        "    lookupflag IgnoreMarks;",
        "    ignore sub uni200C @starts', uni200C @lower';",
        "    sub @exithigh @starts' by @medhigh;",
        "    sub @exitlow @starts' by @med;",
        "    sub @exithigh @lower' by @finahigh;",
        "    sub @exitlow @lower' by @fina;",
        "} Incoming;",
    ])

    ligatures = []
    compatibility = {"ff": "ﬀ", "fi": "ﬁ", "fl": "ﬂ", "ffi": "ﬃ", "ffl": "ﬄ", "st": "ﬆ", "ſt": "ﬅ"}
    for word in (*LIGATURES, "st", "ſt"):
        for left, middle, right in (("init", "med", "fina"), ("med", "med", "fina"), ("medhigh", "med", "fina"),
                                    ("init", "med", "med"), ("med", "med", "med"), ("medhigh", "med", "med")):
            forms = (left, *([middle] * (len(word) - 2)), right)
            names = [form_name(glyph_name(char), form) for char, form in zip(word, forms)]
            name = "lig_" + "_".join(glyph_name(char) for char in word) + f".{left}_{right}"
            shape, advance, carets = combine_ligature(font, word, names)
            font.outline(name, shape, advance)
            font.ligature_anchors[name] = [(offset, *font.anchors[glyph])
                                            for offset, glyph in zip((0, *carets), names)]
            font.carets[name] = carets
            if word in LIGATURES:
                ligatures.append(f"sub {' '.join(names)} by {name};")
            if left == "init" and right == "fina":
                preferred = compatibility.get(word)
                if preferred:
                    font.mapping[ord(preferred)] = name
    font.feature("liga", ligatures)

    swashes = []
    for letter, form in ((low_exit, ""), (high, ""), (lower, "fina"), (lower, "finahigh")):
        suffix = {"": "swsh", "fina": "swshlow", "finahigh": "swshhigh"}[form]
        for char in letter:
            glyph = glyph_name(char)
            # Glyphs followed by a lowercase already have a connecting form after calt.
            swashes.append(f"sub {form_name(glyph, form)} by {form_name(glyph, suffix)};")
    font.feature("ss01", ["featureNames { name \"Long word endings\"; };", *swashes])
    font.feature("ss02", ["featureNames { name \"Barred Cyrillic te\"; };", *[
        f"sub {form_name(glyph_name(char), form)} by {form_name(glyph_name(char), form)}.bar;"
        for char in BARS for form in FORMS]])


def combine_ligature(font, word, names):
    shapes = []
    carets = []
    advance = 0
    for char, glyph in zip(word, names):
        ink, width = font.layouts[glyph]
        if word.startswith("ff") and char == "f":
            # One crossing of the nib replaces the separate bars on both fs.
            bar_range = stroke("2.85 M35 344 C127 364 222 350 284 361")
            body = LETTERS["f"].ink.difference(bar_range)
            restore = stroke("M88 118 C117 264 142 404 166 516")
            ink = ink.difference(bar_range).union(body).union(restore)
        shapes.append(transform(ink, dx=advance))
        advance += width
        carets.append(advance)
    if word.startswith("ff"):
        shapes.append(stroke("0.83 M58 337 C198 372 402 338 621 367"))
    if word == "ст":
        shapes.append(stroke("0.65 M286 85 C331 96 417 137 452 233", taper=True))
    return unary_union(shapes), advance, carets[:-1]


def add_symbols(font):
    for char, letter in SYMBOLS.items():
        name = glyph_name(char)
        font.outline(name, letter.ink, letter.advance)
        font.mapping[ord(char)] = name
    font.anchors[glyph_name("◌")] = ((230, 436), (230, 60))
    rules = []
    for char, digits in FRACTIONS.items():
        pieces = [*digits[0], "/", *digits[1:]]
        rules.append(f"sub {' '.join(map(glyph_name, pieces))} by {glyph_name(char)};")
        pieces[1] = "⁄"
        rules.append(f"sub {' '.join(map(glyph_name, pieces))} by {glyph_name(char)};")
    # Common and Unicode vulgar fractions receive a real single glyph when requested.
    font.feature("frac", rules)
    font.feature("sups", [f"sub {glyph_name(d)} by {glyph_name(c)};" for d, c in zip("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")])
    font.feature("subs", [f"sub {glyph_name(d)} by {glyph_name(c)};" for d, c in zip("0123456789", "₀₁₂₃₄₅₆₇₈₉")])


def positioning(font):
    groups = {True: "Above", False: "Below"}
    mark_classes = [f"markClass {glyph_name(chr(code))} <anchor 0 0> @{groups[top_mark(code)]};" for code in MARKS]
    # Mark classes need to precede the ccmp rule which also uses the generated glyph class.
    top_glyphs = " ".join(glyph_name(chr(c)) for c in MARKS if top_mark(c))
    font.features.insert(0, f"@Above = [{top_glyphs}];")
    font.features.extend(rule.replace("@Above", "@MarkAbove").replace("@Below", "@MarkBelow") for rule in mark_classes)
    rules = []
    for name, (top, bottom) in font.anchors.items():
        tx, ty = anchor_at(*top)
        bx, by = anchor_at(*bottom)
        rules.append(f"pos base {name} <anchor {tx} {ty}> mark @MarkAbove <anchor {bx} {by}> mark @MarkBelow;")
    for name, components in font.ligature_anchors.items():
        positions = []
        for offset, top, bottom in components:
            tx, ty = anchor_at(*top)
            bx, by = anchor_at(*bottom)
            positions.append(f"<anchor {tx + offset} {ty}> mark @MarkAbove <anchor {bx + offset} {by}> mark @MarkBelow")
        rules.append(f"pos ligature {name} " + " ligComponent ".join(positions) + ";")
    font.feature("mark", rules)
    rules = [f"pos mark {glyph_name(chr(code))} <anchor {round(SLANT * mark_step(code))} {mark_step(code)}> "
             f"mark @Mark{groups[top_mark(code)]};" for code in MARKS]
    font.feature("mkmk", rules)
    marks = {glyph_name(chr(code)) for code in MARKS}
    glyph_marks = " ".join(sorted(marks))
    glyph_ligatures = " ".join(font.carets)
    glyph_bases = " ".join(name for name in font.glyphs if name != ".notdef" and name not in font.carets and name not in marks)
    font.features.extend(["table GDEF {", f"    GlyphClassDef [{glyph_bases}], [{glyph_ligatures}], [{glyph_marks}], ;",
                          *(f"    LigatureCaretByPos {name} {' '.join(map(str, xs))};" for name, xs in font.carets.items()), "} GDEF;"])


def build(destination):
    font = Font()
    box = stroke("M56 46 L403 46 L403 668 L56 668 L56 46 M130 177 L334 531 M131 530 L333 179")
    font.outline(".notdef", box, 485)
    letters = draw_letters(font)
    letter_features(font, letters)
    add_symbols(font)
    positioning(font)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(font.glyphs))
    fb.setupCharacterMap(font.mapping)
    fb.setupGlyf(font.glyphs, calcGlyphBounds=True)
    # The integer glyf bounds are authoritative for TrueType sidebearings.
    metrics = {name: (advance, getattr(font.glyphs[name], "xMin", lsb)) for name, (advance, lsb) in font.metrics.items()}
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=1125, descent=-460, lineGap=32)
    fb.setupNameTable({
        "familyName": FAMILY, "styleName": "Regular", "uniqueFontIdentifier": f"hovr.type;{VERSION};HovrNovelette-Regular",
        "fullName": f"{FAMILY} Regular", "psName": "HovrNovelette-Regular", "version": f"Version {VERSION}",
        "copyright": "Copyright 2026 The hovr.type Project Authors",
        "licenseDescription": "Licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org/",
        "manufacturer": "hovr.type", "designer": "hovr.type", "description": "A connected manuscript hand for Mongolian Cyrillic and Latin.",
    })
    fb.setupOS2(version=4, sTypoAscender=1125, sTypoDescender=-460, sTypoLineGap=32, usWinAscent=1180, usWinDescent=480,
                sxHeight=443, sCapHeight=720, usWeightClass=400, fsSelection=0xC0)
    fb.setupPost(italicAngle=-10.75, underlinePosition=-135, underlineThickness=38, keepGlyphNames=True)
    fb.setupHead(fontRevision=float(VERSION), created=3879792000, modified=3879792000)
    fb.font.recalcTimestamp = False
    declarations = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem cyrl dflt;\nlanguagesystem cyrl MNG;\n"
    addOpenTypeFeaturesFromString(fb.font, declarations + "\n".join(font.features))
    destination.mkdir(parents=True, exist_ok=True)
    base = destination / "HovrNovelette-Regular"
    fb.font.save(base.with_suffix(".ttf"))
    fb.font.flavor = "woff2"
    fb.font.save(base.with_suffix(".woff2"))
    print(f"Hovr Novelette {VERSION} · {len(font.mapping)} characters · {len(font.glyphs)} glyphs · {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "fonts")
    build(parser.parse_args().output)
