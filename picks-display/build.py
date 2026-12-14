"""Build Picks Display from the bundled Geologica 1.010 with fonttools[woff]."""
from copy import deepcopy
from math import cos, pi, sin
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont

from symbols import NEW_GLYPHS, add_feature, draw_symbols

HERE = Path(__file__).resolve().parent
FAMILY = "Picks Display"
STYLES = {400: "Regular", 700: "Bold", 800: "ExtraBold", 900: "Black"}
ROUND_MARKS = {
    # Glyph, index of the dot contour, diameter relative to the original width.
    "uni0307": (0, 1.08), "uni0307.case": (0, 1.00),
    "period": (0, .88), "question": (1, .88), "exclam": (1, .88),
    "questiondown": (1, .88), "exclamdown": (1, .88), "bullet": (0, .96),
}
COUNTERS = ("six", "eight", "nine")
CYRILLIC_OE = ("uni04E8", "uni04E9")
WORDMARK = ("p", "i", "dotlessi", "c", "k", "s")
GLYPHS = (*WORDMARK, *ROUND_MARKS, *COUNTERS, *CYRILLIC_OE, "one", "one.tf", "six.tf")


def rounded_dot(glyph, index, size):
    """Replace one contour with eight clockwise quadratic arcs, preserving the rest."""
    pen = TTGlyphPen(None)
    first = 0
    for i, end in enumerate(glyph.endPtsOfContours):
        points = glyph.coordinates[first:end + 1]
        if i == index:
            xs, ys = zip(*points)
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            radius = max(max(xs) - min(xs), max(ys) - min(ys)) * size / 2

            def point(angle, r):
                return otRound(cx + r * cos(angle)), otRound(cy + r * sin(angle))

            start = point(pi / 2, radius)
            pen.moveTo(start)
            for arc in range(8):
                angle = pi / 2 - arc * pi / 4
                pen.qCurveTo(point(angle - pi / 8, radius / cos(pi / 8)),
                             start if arc == 7 else point(angle - pi / 4, radius))
        else:
            # The non-dot contours of ? ! and their inverted forms start on-curve.
            assert glyph.flags[first] & 1
            pen.moveTo(points[0])
            controls = []
            for p, flag in zip(points[1:], glyph.flags[first + 1:end + 1]):
                if flag & 1:
                    if controls:
                        pen.qCurveTo(*controls, p)
                        controls.clear()
                    else:
                        pen.lineTo(p)
                else:
                    controls.append(p)
            if controls:
                pen.qCurveTo(*controls, points[0])
        pen.closePath()
        first = end + 1
    return pen.glyph()


def scale_contour(glyph, index, sx, sy):
    first = glyph.endPtsOfContours[index - 1] + 1 if index else 0
    end = glyph.endPtsOfContours[index] + 1
    xs, ys = zip(*glyph.coordinates[first:end])
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    for i in range(first, end):
        x, y = glyph.coordinates[i]
        glyph.coordinates[i] = otRound(cx + (x - cx) * sx), otRound(cy + (y - cy) * sy)


def ranking_one(weight, tabular, italic, width):
    # A compact foot under the angled flag gives a single digit rank a firm baseline.
    stem, shelf, left, flag, joint, right = {
        400: (209, 157, 60, 76, 1122, 642),
        700: (308, 253, 48, 66, 1023, 693),
        900: (408, 311, 41, 64, 952, 719),
    }[weight]
    stem_right = right + (147 if tabular else 0)
    stem_left = stem_right - stem
    shift = 145 if tabular else 0
    vertices = [(left + shift, 0), (left + shift, shelf), (stem_left, shelf),
                (stem_left, joint), (flag + shift + 42, joint - 120),
                (flag + shift, 1206), (stem_right - 38, 1430), (stem_right, 1430),
                (stem_right, shelf), (width - left - shift, shelf), (width - left - shift, 0)]
    pen = TTGlyphPen(None)
    if italic:
        vertices = [(otRound(x + .213 * (y - 500)), y) for x, y in vertices]
    pen.moveTo(vertices[0])
    for point in vertices[1:]:
        pen.lineTo(point)
    pen.closePath()
    return pen.glyph()


def draw_master(font, weight, italic):
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    for name, (index, size) in ROUND_MARKS.items():
        glyf[name] = rounded_dot(glyf[name], index, size)
    for name in COUNTERS:
        for index in range(1, glyf[name].numberOfContours):
            scale_contour(glyf[name], index, {400: 1.02, 700: 1.05, 900: 1.11}[weight],
                          {400: 1.01, 700: 1.04, 900: 1.10}[weight])
    for name in CYRILLIC_OE:
        # Open the two small windows above and below the horizontal bar.
        scale_contour(glyf[name], 0, 1, {400: .98, 700: .90, 900: .86}[weight])
    for name in ("one", "one.tf"):
        glyf[name] = ranking_one(weight, name.endswith(".tf"), italic, metrics[name][0])
    advance, _ = metrics["zero.tf"]
    glyf["six.tf"].components[0].x = otRound((advance - metrics["six"][0]) / 2)
    metrics["six.tf"] = (advance, 0)
    draw_symbols(font, weight)
    for name in GLYPHS:
        glyf[name].recalcBounds(glyf)
        metrics[name] = (metrics[name][0], glyf[name].xMin)


def sync_bearings(font):
    # Accents, fi and Cyrillic composites inherit the new dot overhang.
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.isComposite():
            glyph.recalcBounds(glyf)
            metrics[name] = (metrics[name][0], glyph.xMin)


def style_name(style, italic):
    if italic:
        return "Italic" if style == "Regular" else style + " Italic"
    return style


def metadata(font, weight, italic, variable=False):
    names = font["name"]
    style = STYLES[weight]
    full_style = style_name(style, italic)
    ps_style = full_style.replace(" ", "")
    for name_id in (1, 2, 3, 4, 5, 6, 8, 11, 12, 16, 17, 21, 22, 25):
        names.removeNames(nameID=name_id)
    legacy_family = FAMILY if style in ("Regular", "Bold") else f"{FAMILY} {style}"
    linked = style_name("Bold" if style == "Bold" else "Regular", italic)
    ps = "PicksDisplay-" + (("ItalicVariable" if italic else "Variable") if variable else ps_style)
    values = {1: legacy_family, 2: linked, 3: f"1.100;PICK;{ps}",
              4: f"{FAMILY} {full_style}", 5: "Version 1.100", 6: ps, 8: "hovr.studio",
              16: FAMILY, 17: full_style, 10: "Picks adaptation of Geologica by Sindre Bremnes "
              "and Frode Helland. Picks score figures, map symbols and Mongolian Cyrillic refinements."}
    values[0] = names.getDebugName(0).split("\n")[0] + "\nPicks Display modifications copyright 2026 hovr.studio."
    if variable:
        values[25] = "PicksDisplayItalic" if italic else "PicksDisplay"
    for key, value in values.items():
        names.removeNames(nameID=key)
        names.setName(value, key, 3, 1, 0x409)
    font["head"].fontRevision = 1.1
    os2 = font["OS/2"]
    os2.achVendID = "PICK"
    os2.usWeightClass = weight
    bold = style == "Bold"
    os2.fsSelection = (os2.fsSelection & ~0x261) | (0x20 if bold else 0) | int(italic)
    if not (bold or italic):
        os2.fsSelection |= 0x40
    font["head"].macStyle = (font["head"].macStyle & ~3) | int(bold) | (2 if italic else 0)
    weights = [dict(value=w, name=n, flags=2 if w == 400 else 0)
               for w, n in STYLES.items() if variable or w == weight]
    axes = [dict(tag="wght", name="Weight", values=weights),
            dict(tag="ital", name="Italic", values=[dict(value=int(italic),
                 name="Italic" if italic else "Roman", flags=0 if italic else 2)])]
    buildStatTable(font, axes, elidedFallbackName="Regular")
    if variable:
        instances = font["fvar"].instances
        instances[:] = [i for i in instances if int(i.coordinates["wght"]) in STYLES]
        for instance in instances:
            label = style_name(STYLES[int(instance.coordinates["wght"])], italic)
            instance.subfamilyNameID = names.addName(label, platforms=((3, 1, 0x409),))
            instance.postscriptNameID = names.addName("PicksDisplay-" + label.replace(" ", ""),
                                                      platforms=((3, 1, 0x409),))
    names.removeUnusedNames(font)


def build_face(source, out, italic):
    axes = {"slnt": -12 if italic else 0, "CRSV": int(italic), "SHRP": 0}
    font = instantiateVariableFont(source, {**axes, "wght": (400, 400, 900)})
    masters = []
    for weight in (400, 700, 900):
        master = instantiateVariableFont(source, {**axes, "wght": weight})
        draw_master(master, weight, italic)
        masters.append(master)
    font.setGlyphOrder(font.getGlyphOrder() + list(NEW_GLYPHS))
    for name in (*GLYPHS, *NEW_GLYPHS):
        base, bold, black = [m["glyf"]._getCoordinatesAndControls(name, m["hmtx"].metrics)[0]
                             for m in masters]
        font["glyf"][name] = deepcopy(masters[0]["glyf"][name])
        font["hmtx"][name] = masters[0]["hmtx"][name]
        font["gvar"].variations[name] = [
            TupleVariation({"wght": (0, .6, 1)}, list(bold - base)),
            TupleVariation({"wght": (.6, 1, 1)}, list(black - base))]
    # Use TrueType phantom points for the tabular advances and logo metrics.
    del font["HVAR"]
    sync_bearings(font)
    if italic:
        # CRSV is fixed on in this face. Make its cursive forms available even
        # to static shapers and at the new 400 default of the weight axis.
        features = font["GSUB"].table.FeatureList.FeatureRecord
        cursive = next(r.Feature.LookupListIndex[0] for r in features if r.FeatureTag == "rvrn")
        for record in features:
            if record.FeatureTag == "ccmp":
                record.Feature.LookupListIndex.insert(0, cursive)
                record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    add_feature(font)
    metadata(font, 400, italic, variable=True)
    stem = "PicksDisplay-Italic" if italic else "PicksDisplay"
    vf = out / "Variable" / (stem + "-Variable.ttf")
    font.save(vf)
    for weight, style in STYLES.items():
        instance = instantiateVariableFont(TTFont(vf, recalcTimestamp=False), {"wght": weight})
        sync_bearings(instance)
        metadata(instance, weight, italic)
        filename = style_name(style, italic).replace(" ", "")
        instance.save(out / "Desktop" / f"PicksDisplay-{filename}.ttf")
    font.flavor = "woff2"
    font.save(out / "Web" / (stem + ".woff2"))


def main():
    source = TTFont(HERE / "source/Geologica.ttf", recalcTimestamp=False)
    out = HERE / "release"
    for folder in ("Desktop", "Web", "Variable"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    for italic in (False, True):
        build_face(source, out, italic)
    (out / "Web/PicksDisplay.css").write_bytes((HERE / "Web.css").read_bytes())
    (out / "Specimen.html").write_bytes((HERE / "Specimen.html").read_bytes())
    with ZipFile(out / "Picks-Display.zip", "w", compression=ZIP_DEFLATED) as bundle:
        for path in sorted([*out.glob("*/*"), out / "Specimen.html", HERE / "OFL.txt", HERE / "Readme.txt"]):
            bundle.write(path, path.relative_to(out) if path.is_relative_to(out) else path.name)
    print(f"{FAMILY} · 8 desktop styles · upright and italic variable fonts · {out}")


if __name__ == "__main__":
    main()
