"""Build the static hovr.type pixel fonts with FontTools."""
import argparse
from collections import defaultdict
from pathlib import Path
from string import ascii_letters

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

from mongolian import FORMS, LETTERS, LIGATURES
from toos import TOOS_FORMS
from toos_symbols import MONGOLIAN_DIGITS, SOLIDS, SPACES, STROKES

ROOT = Path(__file__).resolve().parents[1]
LICENSE = (ROOT / "OFL.txt").read_text(encoding="utf-8").strip()
GRID = 32
UNITS = 1024
CELL = UNITS // GRID

DIRECTIONS = {
    "togloom": ("Togloom", 3, 3, 3),
    "ayan": ("Ayan", 2, 3, 2),
    "khev": ("Khev", 2, 3, 3),
    "toos": ("Toos", 2, 3, 3),
}

WEIGHTS = {
    300: "Light",
    400: "Regular",
    500: "Medium",
    700: "Bold",
    900: "Heavy",
}

ALIASES = dict(zip("АВЕМОРСТХаеорсху", "ABEMOPCTXaeopcxy", strict=True))

PATCHES = {
    "togloom": {
        "A": "..###../.##.##./##...##/##...##/#######/##...##/##...##",
        "P": "#####./##..##/##..##/#####./##..../##..../##....",
        "R": "#####./##..##/##..##/#####./##.##./##..##/##..##",
        "S": ".#####/##..../##..../.####./....##/....##/#####.",
        "T": "######/..##../..##../..##../..##../..##../..##..",
        "0": ".###./##.##/##.##/#####/##.##/##.##/.###.",
        "1": ".##./###./.##./.##./.##./.##./####",
    },
    "ayan": {
        "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
        "P": "####./#...#/#...#/####./#..../#..../#....",
        "R": "####./#...#/#...#/####./#.#../#..#./#...#",
        "E": "#####/#..../#..../####./#..../#..../#####",
        "S": ".####/#..../#..../.###./....#/....#/####.",
        "T": "#####/..#../..#../..#../..#../..#../..#..",
        "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.",
        "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
        "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
        "C": ".####/#..../#..../#..../#..../#..../.####",
        "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
        "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
        "Ү": "##..##/##..##/.####./..##../..##../..##../..##..",
        "ү": "....../....../#....#/##..##/.####./..##../..##../..##../..##..",
        "Ө": ".####./##..##/#....#/######/#....#/##..##/.####.",
        "ө": "...../...../.###./#...#/#####/#...#/.###.",
        "Ш": "#.#.#/#.#.#/#.#.#/#.#.#/#.#.#/#.#.#/#####",
    },
    "khev": {
        "A": "..###../..###../.##.##./.##.##./##...##/#######/##...##",
        "P": "#####../##..##./##...##/##..##./#####../##...../##.....",
        "R": "#####../##..##./##...##/##..##./#####../##.##../##..##.",
        "E": "######/##..../##..../#####./##..../##..../######",
        "S": ".#####./##...../##...../.#####./.....##/.....##/######.",
        "T": "######/..##../..##../..##../..##../..##../..##..",
        "0": "..###../.##.##./##...##/##...##/##...##/.##.##./..###..",
        "O": "..###../.##.##./##...##/##...##/##...##/.##.##./..###..",
        "Ү": "##....##/.###.##./..####../...##.../...##.../...##.../...##...",
        "ү": "....../....../##..##/.##.##/..###./..##../..##../..##../..##..",
        "Ө": "..####../.##..##./##....##/########/##....##/.##..##./..####..",
        "ө": "....../....../.####./##..##/######/##..##/.####.",
    },
}

def load_letters(direction):
    patterns = {}
    files = ("letters.txt", "toos_letters.txt") if direction == "toos" else ("letters.txt",)
    for file in files:
        for line in (ROOT / "sources" / file).read_text().splitlines():
            char, pattern = line.split(maxsplit=1)
            patterns[char] = pattern.split("/")
    for char, pattern in PATCHES.get(direction, {}).items():
        patterns[char] = pattern.split("/")
    for char, source in ALIASES.items():
        patterns[char] = patterns[source]
    for char, source, marks in (("Ё","Е","#..#"),("ё","е","#..#"),("Й","И",".##."),("й","и",".##.")):
        lines = patterns[source].copy()
        mark_row = marks.center(len(lines[0]), ".")
        if char.isupper():
            lines = [mark_row, "." * len(mark_row), *lines]
        else:
            lines[0] = mark_row
        patterns[char] = lines
    return patterns

def rectangle(cells, x, y, width, height):
    cells.update((cx, cy) for cx in range(x, x + width) for cy in range(y, y + height))

def direction_index(a, b):
    return ((1, 0), (0, 1), (-1, 0), (0, -1)).index((b[0] - a[0], b[1] - a[1]))

def outlines(cells):
    """Trace the outer and inner contours of the union of square cells."""
    edges = defaultdict(set)
    for x, y in cells:
        sides = (((0,-1),(x,y),(x+1,y)), ((1,0),(x+1,y),(x+1,y+1)),
                 ((0,1),(x+1,y+1),(x,y+1)), ((-1,0),(x,y+1),(x,y)))
        for (dx, dy), start, end in sides:
            if (x + dx, y + dy) not in cells:
                edges[start].add(end)
    while edges:
        start = min(edges)
        point = start
        end = min(edges[point])
        contour = [start]
        while True:
            edges[point].remove(end)
            if not edges[point]:
                del edges[point]
            if end == start:
                break
            contour.append(end)
            incoming = direction_index(point, end)
            point = end
            preference = (1, 0, 3, 2)
            end = min(edges[point], key=lambda p: preference.index((direction_index(point, p) - incoming) % 4))
        yield [p for i, p in enumerate(contour)
               if direction_index(contour[i - 1], p) != direction_index(p, contour[(i + 1) % len(contour)])]

def glyph_from_cells(cells, cell_size):
    pen = TTGlyphPen(None)
    for contour in outlines(cells):
        for i, (x, y) in enumerate(contour):
            draw = pen.moveTo if i == 0 else pen.lineTo
            draw((x * cell_size, -y * cell_size))
        pen.closePath()
    return pen.glyph()

def optical_weight(cells, weight_class):
    if weight_class in {400, 700}:
        return cells, CELL
    half_grid = {(2*x + dx, 2*y + dy) for x, y in cells for dx in (0, 1) for dy in (0, 1)}
    if weight_class == 300:
        # Thin exposed edges while preserving a one-pixel stroke or join.
        thinned = {
            (x, y) for x, y in half_grid
            if ((x + 1, y) in half_grid or (x - 2, y) not in half_grid)
            and ((x, y - 1) in half_grid or (x, y + 2) not in half_grid)
        }
        return thinned, CELL // 2
    expanded = {(x + dx, y - dy) for x, y in half_grid for dx in (0, 1) for dy in (0, 1)}
    return expanded, CELL // 2

def horizontal_cells(pattern, char, direction, bold):
    _, x_step, y_step, spacing = DIRECTIONS[direction]
    if direction == "toos" and len(pattern) >= 11:
        y_step = 2
        top = -26 if char in "ЁЙ" else -22
    else:
        top = -27 if char in "ЁЙ" else -21
    cells = set()
    pixels = {(col, row) for row, line in enumerate(pattern)
              for col, pixel in enumerate(line) if pixel == "#"}
    weight_step = int(bold)
    stitch_corners = char.isalpha() and not bold
    for col, row in pixels:
        x, y = 1 + col * x_step, top + row * y_step
        rectangle(cells, x, y - weight_step, x_step + weight_step, y_step + weight_step)
        if stitch_corners and (col, row + 1) not in pixels:
            # A single grid cell joins strokes that otherwise meet at a point.
            for dx, edge in ((-1, x), (1, x + x_step - 1)):
                if (col + dx, row + 1) in pixels and (col + dx, row) not in pixels:
                    cells.add((edge, y + y_step))
    advance = max(map(len, pattern)) * x_step + spacing + int(bold)
    if char in ascii_letters:
        x_min = min(x for x, _ in cells)
        ink_width = max(x for x, _ in cells) - x_min + 1
        left_bearing = 1 if char in "TVWXY" else 2
        right_bearing = 2 if direction == "ayan" or char in "TVWXY" else 3
        cells = {(x + left_bearing - x_min, y) for x, y in cells}
        advance = left_bearing + ink_width + right_bearing
    elif char in "0123456789":
        slots = {"khev": 7, "toos": 10}.get(direction, 5)
        advance = slots * x_step + spacing + int(bold)
        ink_width = max(x for x, _ in cells) - min(x for x, _ in cells) + 1
        shift = (advance - ink_width) // 2 - 1
        cells = {(x + shift, y) for x, y in cells}
    return cells, advance

def steps(a, b):
    """Rasterize a straight segment with evenly spaced stair steps."""
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    count = max(abs(dx), abs(dy), 1)
    last = a
    for n in range(count + 1):
        point = (round(x + dx * n / count), round(y + dy * n / count))
        if point[0] != last[0] and point[1] != last[1]:
            yield point[0], last[1]
        yield point
        last = point

def mongolian_cells(form, direction, bold):
    drawings = TOOS_FORMS if direction == "toos" and form in TOOS_FORMS else FORMS
    width, strokes = drawings[form]
    along, across, stroke = {
        "togloom": (1.05, 1.12, 3),
        "ayan": (.85, .86, 2),
        "khev": (1.08, 1.20, 2),
        "toos": (1.0, 1.15, 2),
    }[direction]
    stroke += int(bold)
    advance = round(width * along)
    cells = set()
    for index, points in enumerate(strokes):
        is_dot = form in {"ng_g.medi", "g.medi", "toos_g.medi"} and index >= len(strokes) - 2
        scaled = [(round(x * along), round(y * across)) for x, y in points]
        for a, b in zip(scaled, scaled[1:]):
            for x, y in steps(a, b):
                nib = min(stroke, 2) if is_dot else stroke
                if form in {"ng_g.medi", "g.medi"} and y < 0:
                    nib = min(nib, 2 if direction == "ayan" else 3)
                if form == "g.fina" and y >= round(7 * across):
                    nib = max(2, nib - 1)
                rectangle(cells, x, y - nib // 2, nib, nib)
    position = form.rsplit(".", 1)[1]
    if position in {"medi", "fina"}:
        cells = {(x, y) for x, y in cells if x >= 0}
        rectangle(cells, -1, -(stroke // 2), 3, stroke)
    if position in {"init", "medi"}:
        cells = {(x, y) for x, y in cells if x < advance}
        # Neighboring stems overlap by one cell on either side of the join.
        rectangle(cells, advance - 2, -(stroke // 2), 3, stroke)
    return cells, advance

def symbol_cells(paths, bold):
    cells = set()
    stroke = 2 + int(bold)
    for path in paths:
        if len(path) == 1:
            x, y = path[0]
            rectangle(cells, x, y - stroke // 2, stroke + 1, stroke + 1)
        for start, end in zip(path, path[1:]):
            for x, y in steps(start, end):
                rectangle(cells, x, y - stroke // 2, stroke, stroke)
    return cells

def solid_cells(polygon):
    cells = set()
    sides = list(zip(polygon, polygon[1:] + polygon[:1]))
    for row in range(min(y for _, y in polygon), max(y for _, y in polygon)):
        scan_y = row + .5
        crossings = sorted(
            x1 + (scan_y - y1) * (x2 - x1) / (y2 - y1)
            for (x1, y1), (x2, y2) in sides
            if min(y1, y2) <= scan_y < max(y1, y2)
        )
        for left, right in zip(crossings[::2], crossings[1::2]):
            cells.update((x, row) for x in range(int(left), int(right) + 1) if left <= x + .5 < right)
    return cells

def compile_font(direction, weight_class):
    direction_name, _, _, _ = DIRECTIONS[direction]
    bold = weight_class >= 700
    weight = WEIGHTS[weight_class]
    glyphs, metrics, cmap = {}, {}, {}
    letters = LETTERS
    if direction == "toos":
        letters = {
            **LETTERS,
            0x1824: ("u", {"medi": "o.medi", "fina": "u.fina"}),
            0x1830: ("s", {"medi": "s.medi"}),
        }

    def add(name, cells, advance, codepoint=None):
        ink, grid_size = optical_weight(cells, weight_class)
        glyphs[name] = glyph_from_cells(ink, grid_size)
        lsb = min((x for x, _ in ink), default=0)
        metrics[name] = (advance * CELL, lsb * grid_size)
        if codepoint is not None:
            cmap[codepoint] = name

    add(".notdef", {(x,y) for x in range(12) for y in range(-20,0) if x in {0,11} or y in {-20,-1}}, 14)
    add("space", set(), 8, 0x20)
    for char, pattern in load_letters(direction).items():
        add(f"u{ord(char):04X}", *horizontal_cells(pattern, char, direction, bold), ord(char))
    for char, (advance, paths) in STROKES.items():
        cells = symbol_cells(paths, bold)
        if char in MONGOLIAN_DIGITS:
            advance = 29 + int(bold)
            left, right = min(x for x, _ in cells), max(x for x, _ in cells)
            offset = (advance - (right - left + 1)) // 2 - left
            cells = {(x + offset, y) for x, y in cells}
        add(f"u{ord(char):04X}", cells, advance, ord(char))
    for char, (advance, polygon) in SOLIDS.items():
        add(f"u{ord(char):04X}", solid_cells(polygon), advance, ord(char))
    for char, advance in SPACES.items():
        add(f"u{ord(char):04X}", set(), advance, ord(char))

    for codepoint, (letter, forms) in letters.items():
        # Encoded prototype bases and the adjacent positional forms needed for the proof.
        base = next(iter(forms.values()))
        add("mn_" + letter, *mongolian_cells(base, direction, bold), codepoint)
        for position in ("init", "medi", "fina"):
            add(f"mn_{letter}.{position}", *mongolian_cells(forms.get(position, base), direction, bold))

    for _, form in LIGATURES:
        add("mn_" + form, *mongolian_cells(form, direction, bold))
    if direction == "toos":
        add("mn_toos_g.medi", *mongolian_cells("toos_g.medi", direction, bold))

    patterns = load_letters(direction)
    f, _ = horizontal_cells(patterns["f"], "f", direction, bold)
    i, i_advance = horizontal_cells(patterns["i"], "i", direction, bold)
    shift = max(x for x, y in f if y < -9) - 2
    i = {(x + shift, y) for x, y in i if y >= -15}
    add("f_i", f | i, shift + i_advance)
    c, c_advance = horizontal_cells(patterns["с"], "с", direction, bold)
    t, t_advance = horizontal_cells(patterns["т"], "т", direction, bold)
    merged_cyrillic = c | {(x + c_advance - 2, y) for x, y in t}
    add("cyr_c_t", merged_cyrillic, c_advance + t_advance - 2)

    features = ["languagesystem DFLT dflt;", "languagesystem latn dflt;",
                "languagesystem cyrl dflt;", "languagesystem mong dflt;"]
    for position in ("init", "medi", "fina"):
        features.append(f"feature {position} {{ script mong;")
        features.extend(f"sub mn_{letter} by mn_{letter}.{position};" for letter, _ in letters.values())
        features.append(f"}} {position};")
    features.append("feature rlig { script mong;")
    if direction == "toos":
        features.append("sub mn_o.medi mn_g.medi' mn_u.medi by mn_toos_g.medi;")
    features.extend(f"sub {pair} by mn_{result};" for pair, result in LIGATURES)
    features.extend(["} rlig;", "feature liga { script latn; sub u0066 u0069 by f_i; } liga;",
                     "feature dlig { script cyrl; sub u0441 u0442 by cyr_c_t; } dlig;"])
    features.append("feature kern { script latn;")
    for left, right in ("AT", "AV", "AW", "AY", "LT", "LY", "TA", "TO", "VA", "WA", "YA"):
        features.append(f"pos u{ord(left):04X} u{ord(right):04X} -{CELL};")
    features.append("} kern;")

    family = f"Hovr {direction_name}"
    slug = f"Hovr{direction_name}-{weight}"
    revision = 0.7
    legacy_bold = weight_class == 700
    legacy_family = family if weight_class in {400, 700} else f"{family} {weight}"
    description = "Open design preview. Includes Mongolian figures, punctuation and the specimen words."
    font = FontBuilder(UNITS, isTTF=True)
    font.setupGlyphOrder(list(glyphs))
    font.setupCharacterMap(cmap)
    font.setupGlyf(glyphs)
    font.setupHorizontalMetrics(metrics)
    font.setupHorizontalHeader(ascent=960, descent=-320)
    font.setupNameTable({
        "familyName": legacy_family, "styleName": "Bold" if legacy_bold else "Regular", "psName": slug,
        "typographicFamily": family, "typographicSubfamily": weight,
        "fullName": f"{family} {weight}", "uniqueFontIdentifier": f"{slug}; preview {revision}",
        "version": f"Version {revision:.3f}", "manufacturer": "hovr.type",
        "description": description,
        "copyright": LICENSE.splitlines()[0], "licenseDescription": LICENSE,
        "licenseInfoURL": "https://openfontlicense.org/",
    })
    font.setupOS2(version=4, sTypoAscender=960, sTypoDescender=-320, usWinAscent=960, usWinDescent=320,
                  usWeightClass=weight_class, fsSelection=0xA0 if legacy_bold else 0xC0)
    font.font["head"].macStyle = int(legacy_bold)
    font.font["head"].fontRevision = revision
    font.setupPost()
    addOpenTypeFeaturesFromString(font.font, "\n".join(features))
    output = ROOT / "proofs/fonts"
    output.mkdir(parents=True, exist_ok=True)
    font.save(output / (slug + ".ttf"))
    return slug

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directions", nargs="*", metavar="DIRECTION")
    args = parser.parse_args()
    previous_names = {"arcade": "togloom", "handheld": "ayan", "manual": "khev"}
    directions = [previous_names.get(name, name) for name in args.directions]
    unknown = set(directions) - DIRECTIONS.keys()
    if unknown:
        parser.error(f"Unknown direction {', '.join(sorted(unknown))}. Choose from {', '.join(DIRECTIONS)}.")
    for direction in directions or DIRECTIONS:
        for weight_class in WEIGHTS:
            print(compile_font(direction, weight_class))
