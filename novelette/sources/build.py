"""Build Hovr Novelette desktop and web fonts from the editable strokes."""

import argparse
from math import atan, degrees
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.ops import unary_union

from ink import SLANT, draw, hand, pen_height, sheared, stroke, transform
from repertoire import (FRACTIONS, INITIALS, JOINED_J, LETTERS, MARKS, REPEATS, SYMBOLS, UNCROSSED,
                        accent_recipes, shifted)

FAMILY = "Hovr Novelette"
VERSION = "0.940"
ROOT = Path(__file__).resolve().parents[1]
LOW, HIGH = 41, 162
OVERHANG = 145
FORMS = ("", "init", "med", "medhigh", "fina", "finahigh", "swsh", "swshlow", "swshhigh")
LIGATURES = ("ffi", "ffl", "ff", "fi", "fl", "tt", "ll", "ст", "пр", "лл", "тт")
DOUBLES = "aаoоөүуeеэnн"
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
    return letter.exit and letter.exit[1] >= 245


def inlet(anchor, level):
    x, y, *direction = anchor
    dx, dy = direction or (24, 28)
    if level is None:
        start_y = max(41, y - 114)
        return stroke(f"M-85 {start_y} C-18 {start_y - 12} {x - dx} {y - dy} {x + 3} {y + 4}",
                      taper=True, hairline=True)
    if level == HIGH:
        return stroke(f"M-{OVERHANG + 14} {level} C-10 {level} 18 {y} {x + 5} {y}", hairline=True)
    return stroke(f"M-{OVERHANG + 16} {level - 1} C-75 {level + 13} {x - dx} {y - dy} {x + 3} {y + 2}",
                  hairline=True)


def outlet(anchor, advance, form, char, capital, high):
    x, y, *direction = anchor
    dx, dy = direction or (28, 16)
    if form in {"init", "med", "medhigh"}:
        # The end of the body is the join itself. The next letter draws the
        # complete hairline from that point to its bowl, arch or ascender.
        return None, x + OVERHANG
    if form.startswith("swsh"):
        # Return under compact bowls, lift clear of descenders and keep
        # high exits aloft. Each curve begins in the direction of the pen.
        lead = f"M{x - 4} {y} C{x + dx * 3} {y + dy * 3}"
        if high:
            tail = f"{lead} {x + 187} {y - 73} {x + 283} {y + 68}"
        elif char in "gjpqyzfдзуфрүцщ":
            tail = f"{lead} {x + 170} {y + 151} {x + 281} {y + 110}"
        elif char in "eеcсэ":
            tail = (f"{lead} {x + 370} 133 {x + 271} -47 "
                    f"C{x + 147} -272 {x - 747} 28 {x - 1090} -295")
        elif char in "аaинuшnmпт":
            tail = (f"{lead} {x + 236} 218 {x + 258} 134 "
                    f"C{x + 286} 25 {x - 38} -149 {x - 377} -126 "
                    f"C{x - 528} -116 {x - 464} -37 {x - 339} -71")
        elif char in "лкж":
            tail = (f"{lead} {x + 304} 72 {x + 237} -73 "
                    f"C{x + 173} -211 {x - 155} -98 {x - 327} -164")
        elif char in "bhlвьъы":
            tail = (f"{lead} {x + 235} -97 {x + 128} -156 "
                    f"C{x + 70} -188 {x - 44} -156 {x - 117} -113")
        else:
            tail = f"{lead} {x + 169} {y - 53} {x + 315} {y + 89}"
        return stroke("0.89 " + tail, taper=True), max(advance, x + 310)
    if capital:
        return None, advance
    if high:
        path = f"M{x - 4} {y} C{x + 22} {y + 6} {advance + 42} {y - 20} {advance + 109} {y + 43}"
    elif char in "eganлпрмнедаг":
        path = f"M{x - 4} {y} C{x + dx} {y + dy} {advance + 68} {y - 28} {advance + 168} {y + 75}"
    else:
        path = f"M{x - 4} {y} C{x + dx} {y + dy} {advance + 32} {y - 5} {advance + 91} {y + 64}"
    return stroke(path, taper=True, hairline=True), advance + (94 if form else 24)


# Short, tall and receding strokes of the quill. The baseline changes through
# the word while the two join levels stay fixed in the writer's coordinates.
def movement(char, form, letter):
    if char in "eесcхxгбьъ":
        slant, lift, height = 0.05, 2, 0.59
    elif char in "mnиaаоoшдgуyп":
        slant, lift, height = -0.035, -7, 0.645
    elif char in "hklfвtнтэ":
        slant, lift, height = -0.055, 7, 0.625
    else:
        slant, lift, height = 0.015, 1, 0.64
    if form in ("", "init", "swsh"):
        slant, lift, height = slant + 0.025, lift + 3, height + 0.045
    if form in ("medhigh", "finahigh", "swshhigh"):
        slant, lift, height = slant + 0.046, lift - 8, height - 0.03
    if form in ("fina", "swshlow"):
        return slant - 0.03, lift + 6, height + 0.025
    if form in {"init", "med", "medhigh"}:
        lift = (HIGH if high_exit(letter) else LOW) - letter.exit[1] * height
    return slant, lift, height


def body_width(char):
    # Keep the small counters open where a crossbar divides the bowl.
    if char in "өӨэЭюЮьъыфФжЖ":
        return 0.89
    return 0.85 if char.isupper() else 0.80


def layout_ink(letter, form, char):
    # Narrow only the body. The length of the joining hairline is independent.
    scale = body_width(char)
    letter = shifted(letter, sx=scale)
    advance = letter.advance
    if letter.entry:
        slant, lift, height = movement(char, form, letter)

        def place(anchor):
            x, y, *direction = anchor
            y = pen_height(y, lift, height)
            return round(x + slant * (y - 116)), round(y), *direction
        ink = letter.ink
        if char in "jјȷ" and form not in ("", "init", "swsh"):
            ink = JOINED_J
            if char != "ȷ":
                ink = ink.union(stroke("1.31 M129 491 L141 478"))
            ink = transform(ink, scale_x=scale)
        body = hand(ink, slant, lift, height)
        entry, end = place(letter.entry), place(letter.exit)
        level = {"medhigh": HIGH, "finahigh": HIGH, "swshhigh": HIGH,
                 "med": LOW, "fina": LOW, "swshlow": LOW}.get(form)
        paths = [body, inlet(entry, level)]
    else:
        paths = [letter.ink]
        end = letter.exit
        if end and form == "init":
            x, y, *_ = end
            target = HIGH if high_exit(letter) else LOW
            paths = [transform(letter.ink, dy=target - y)]
            end = (x, target)
    if end:
        ending, advance = outlet(end, advance, form, char, not letter.entry, high_exit(letter))
        if ending is not None:
            paths.append(ending)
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

    def outline(self, name, shape, advance, slope=SLANT):
        pen = TTGlyphPen(None)
        sheared_shape = sheared(shape, slope)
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


def base_anchors(char, letter, form):
    letter = shifted(letter, sx=body_width(char))
    x_min, y_min, x_max, y_max = letter.ink.bounds
    x = round((x_min + x_max) / 2)
    if letter.entry:
        slant, lift, height = movement(char, form, letter)
        y_min = pen_height(y_min, lift, height)
        y_max = pen_height(y_max, lift, height)
        x += slant * (y_max - 116)
    elif form == "init" and letter.exit:
        shift = (HIGH if high_exit(letter) else LOW) - letter.exit[1]
        y_min += shift
        y_max += shift
    if char in "fłđðhkґ":
        x = round(letter.advance * 0.46)
    top = max(y_max, 704 if char.isupper() else 261)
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
        for form in available_forms(letter):
            shape, advance = layout_ink(letter, form, char)
            glyph = form_name(name, form)
            font.outline(glyph, shape, advance)
            font.layouts[glyph] = shape, advance
            font.anchors[glyph] = base_anchors(char, letter, form)
            if char in BARS:
                bar = stroke("0.89 M62 343 C171 376 316 337 424 365")
                font.outline(f"{glyph}.bar", shape.union(bar), advance)
                font.anchors[f"{glyph}.bar"] = ((245, 390), font.anchors[glyph][1])

    # Apply flourishes after narrowing the capital so the pen reaches out
    # over the following letters. Keep its existing exit stroke and advance.
    for char, flourish in INITIALS.items():
        base = form_name(glyph_name(char), "init")
        shape, advance = font.layouts[base]
        dy = (HIGH if high_exit(LETTERS[char]) else LOW) - LETTERS[char].exit[1]
        ink = shape.union(transform(flourish, dy=dy))
        font.outline(base + ".flourish", ink, advance)
        top, bottom = font.anchors[base]
        font.anchors[base + ".flourish"] = (top[0], round(ink.bounds[3])), bottom

    for char, letter in REPEATS.items():
        name = glyph_name(char)
        for form in ("med", "medhigh", "fina", "finahigh", "swshlow", "swshhigh"):
            shape, advance = layout_ink(letter, form, char)
            glyph = form_name(name, form) + ".repeat"
            font.outline(glyph, shape, advance)
            font.layouts[glyph] = shape, advance
            font.anchors[glyph] = base_anchors(char, letter, form)

    for char, (base, marks) in recipes.items():
        direct_base = base
        if any(top_mark(mark) for mark in marks):
            direct_base = {"i": "ı", "j": "ȷ", "і": "ı", "ј": "ȷ"}.get(base, base)
        name = glyph_name(char)
        font.mapping[ord(char)] = name
        original = glyph_name(direct_base)
        for form in available_forms(LETTERS[direct_base]):
            glyph = form_name(name, form)
            base_form = form_name(original, form)
            top, bottom = font.anchors[base_form]
            origin_top, origin_bottom = top, bottom
            accents = []
            for mark in marks:
                top_side = top_mark(mark)
                x, y = top if top_side else bottom
                if mark == 0x328:
                    x = round(LETTERS[direct_base].advance * body_width(direct_base) * 0.63)
                if mark == 0x31B:
                    x, y = round(LETTERS[direct_base].advance * body_width(direct_base) * 0.75), y - 157
                accents.append((glyph_name(chr(mark)), *anchor_at(x, y)))
                if top_side:
                    top = (origin_top[0], y + mark_step(mark))
                else:
                    bottom = (origin_bottom[0], y + mark_step(mark))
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
    repeats = ["lookup DoubleLetter {", "    lookupflag IgnoreMarks;"]
    for char in DOUBLES:
        name = glyph_name(char)
        variants = [form_name(name, form) for form in ("init", "med", "medhigh")]
        previous = "[" + " ".join(variants) + "]"
        for form in ("med", "medhigh", "fina", "finahigh"):
            glyph = form_name(name, form)
            repeats.append(f"    sub {previous} {glyph}' by {glyph}.repeat;")
    repeats.append("} DoubleLetter;")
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
        *repeats,
    ])

    ligatures = []
    swashes = []
    compatibility = {"ff": "ﬀ", "fi": "ﬁ", "fl": "ﬂ", "ffi": "ﬃ", "ffl": "ﬄ", "st": "ﬆ", "ſt": "ﬅ"}
    for word in (*LIGATURES, "st", "ſt"):
        for left, middle, right in (("init", "med", "fina"), ("med", "med", "fina"), ("medhigh", "med", "fina"),
                                    ("init", "med", "med"), ("med", "med", "med"), ("medhigh", "med", "med")):
            forms = (left, *([middle] * (len(word) - 2)), right)
            names = [form_name(glyph_name(char), form) for char, form in zip(word, forms)]
            name = "lig_" + "_".join(glyph_name(char) for char in word) + f".{left}_{right}"
            shape, advance, carets = combine_ligature(font, word, names)
            font.outline(name, shape, advance)
            font.layouts[name] = shape, advance
            forms_used = list(names)
            if word in {"ll", "лл", "тт"}:
                forms_used[-1] += ".repeat"
            font.ligature_anchors[name] = [(offset, *font.anchors[glyph])
                                            for offset, glyph in zip((0, *carets), forms_used)]
            font.carets[name] = carets
            if word in LIGATURES:
                ligatures.append(f"sub {' '.join(names)} by {name};")
                if right == "fina":
                    long_name = name + ".swsh"
                    final = [*names[:-1], names[-1].replace(".fina", ".swshlow")]
                    shape, advance, carets = combine_ligature(font, word, final)
                    font.outline(long_name, shape, advance)
                    font.layouts[long_name] = shape, advance
                    font.carets[long_name] = carets
                    font.ligature_anchors[long_name] = font.ligature_anchors[name]
                    swashes.append(f"sub {name} by {long_name};")
            if left == "init" and right == "fina":
                preferred = compatibility.get(word)
                if preferred:
                    font.mapping[ord(preferred)] = name
    font.feature("liga", ligatures)
    font.feature("hist", [f"sub {form_name('s', form)} by {form_name(glyph_name('ſ'), form)};"
                          for form in ("init", "med", "medhigh")])
    barred_ligatures = []
    for name in font.carets:
        if name.startswith(f"lig_{glyph_name('т')}_{glyph_name('т')}."):
            shape, width = font.layouts[name]
            cut = name + ".bar"
            x = width - (347 if name.endswith(".swsh") else 119)
            bar = stroke(f"0.89 M65 351 C315 389 {x - 218} 330 {x} 372")
            font.outline(cut, shape.union(bar), width)
            barred_ligatures.append((name, cut))
    for name, cut in barred_ligatures:
        font.carets[cut] = font.carets[name]
        font.ligature_anchors[cut] = font.ligature_anchors[name]

    for letter, form in ((low_exit, ""), (high, ""), (lower, "fina"), (lower, "finahigh")):
        suffix = {"": "swsh", "fina": "swshlow", "finahigh": "swshhigh"}[form]
        for char in letter:
            glyph = glyph_name(char)
            # Glyphs followed by a lowercase already have a connecting form after calt.
            swashes.append(f"sub {form_name(glyph, form)} by {form_name(glyph, suffix)};")
            if char in DOUBLES and form:
                swashes.append(f"sub {form_name(glyph, form)}.repeat by {form_name(glyph, suffix)}.repeat;")
    font.feature("swsh", [f"sub {glyph_name(c)}.init by {glyph_name(c)}.init.flourish;"
                          for c in INITIALS])
    font.feature("ss01", ["featureNames { name \"Long word endings\"; };", *swashes])
    bars = [f"sub {form_name(glyph_name(char), form)} by {form_name(glyph_name(char), form)}.bar;"
            for char in BARS for form in FORMS]
    bars.extend(f"sub {name} by {cut};" for name, cut in barred_ligatures)
    font.feature("ss02", ["featureNames { name \"Barred Cyrillic te\"; };", *bars])


def combine_ligature(font, word, names):
    shapes = []
    carets = []
    advance = 0
    for position, (char, glyph) in enumerate(zip(word, names)):
        if position == 1 and word in {"ll", "лл", "тт"}:
            glyph += ".repeat"
        ink, width = font.layouts[glyph]
        if (word.startswith("ff") and char == "f") or word == "tt":
            # The pen crosses a pair of stems in one stroke, after writing both shafts.
            ink, width = layout_ink(UNCROSSED[char], glyph.split(".")[1], char)
        if position == 1 and word in ("ст", "пр"):
            # Draw the second letter closer in, starting at the same join.
            scale = 0.91 if word == "ст" else 0.94
            ink = transform(ink, scale_x=scale, dx=(scale - 1) * OVERHANG)
            width = round(width * scale) if glyph.endswith(".med") else round((width + OVERHANG) * scale) - OVERHANG
        shapes.append(transform(ink, dx=advance))
        advance += width
        carets.append(advance)
    if word.startswith("ff"):
        shapes.append(stroke("0.99 M14 179 C182 217 431 170 571 241", taper=True))
    if word == "tt":
        shapes.append(stroke("0.98 M-31 190 C187 246 379 163 558 237", taper=True))
    return unary_union(shapes), advance, carets[:-1]


def add_symbols(font):
    for char, letter in SYMBOLS.items():
        name = glyph_name(char)
        # Figures sit a little lower and have a quieter lean than the text.
        if char.isdecimal():
            font.outline(name, transform(letter.ink, scale_y=0.84), letter.advance, slope=0.47)
        elif char in "±−+×÷=<>≤≥≠≈∞∑∫√∂∏∆∇∈∉∩∪∧∨¬∼→←↑↓↔↕":
            font.outline(name, letter.ink, letter.advance, slope=0.21)
        elif char in FRACTIONS or char.isdigit() or char in "€₮$₽£₴₸¥¢№%‰©®™℠Ⓟ":
            font.outline(name, letter.ink, letter.advance, slope=0.47)
        else:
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
    fb.setupHorizontalHeader(ascent=1125, descent=-710, lineGap=32,
                             caretSlopeRise=1000, caretSlopeRun=round(SLANT * 1000))
    fb.setupNameTable({
        "familyName": FAMILY, "styleName": "Regular", "uniqueFontIdentifier": f"hovr.type;{VERSION};HovrNovelette-Regular",
        "fullName": f"{FAMILY} Regular", "psName": "HovrNovelette-Regular", "version": f"Version {VERSION}",
        "copyright": "Copyright 2026 The hovr.type Project Authors",
        "licenseDescription": "Licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org/",
        "manufacturer": "hovr.type", "designer": "hovr.type", "description": "A connected manuscript hand for Mongolian Cyrillic and Latin.",
    })
    fb.setupOS2(version=4, sTypoAscender=1125, sTypoDescender=-710, sTypoLineGap=32, usWinAscent=1180, usWinDescent=720,
                sxHeight=240, sCapHeight=711, usWeightClass=400, fsSelection=0xC0)
    fb.setupPost(italicAngle=-degrees(atan(SLANT)), underlinePosition=-135, underlineThickness=38, keepGlyphNames=True)
    fb.setupHead(fontRevision=float(VERSION), created=3879792000, modified=3879792000)
    fb.font.recalcTimestamp = False
    declarations = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem cyrl dflt;\nlanguagesystem cyrl MNG;\n"
    addOpenTypeFeaturesFromString(fb.font, declarations + "\n".join(font.features))
    destination.mkdir(parents=True, exist_ok=True)
    base = destination / "HovrNovelette-Regular"
    fb.font.save(base.with_suffix(".ttf"))
    fb.font.flavor = "woff2"
    fb.font.save(base.with_suffix(".woff2"))
    if destination == ROOT / "fonts":
        archive = ROOT / f"Hovr-Novelette-{VERSION}-proof.zip"
        with ZipFile(archive, "w") as package:
            for file in (base.with_suffix(".ttf"), ROOT / "OFL.txt"):
                entry = ZipInfo(file.name, (2026, 12, 15, 0, 0, 0))
                entry.external_attr = 0o100644 << 16
                package.writestr(entry, file.read_bytes(), compress_type=ZIP_DEFLATED)
    print(f"Hovr Novelette {VERSION} · {len(font.mapping)} characters · {len(font.glyphs)} glyphs · {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "fonts")
    build(parser.parse_args().output)
