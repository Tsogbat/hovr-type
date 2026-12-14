"""Picks map symbols and opt-in OpenType substitutions."""
from itertools import product
from math import cos, pi, sin

from fontTools.misc.roundTools import otRound
from fontTools.otlLib.builder import buildLigatureSubstSubtable, buildLookup
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables import otTables
from fontTools.varLib.featureVars import sortFeatureList


SYMBOLS = {"<->": "arrowboth", "<-": "arrowleft", "->": "arrowright",
           "<=": "lessequal", ">=": "greaterequal", "!=": "notequal",
           "~=": "approxequal", "+/-": "plusminus", "...": "ellipsis",
           ":pin:": "picks.pin", ":open:": "picks.open", ":rank:": "picks.rank"}
NEW_GLYPHS = ("arrowboth", "picks.pin", "picks.open", "picks.rank")


def polygon(pen, points):
    pen.moveTo(points[0])
    for p in points[1:]:
        pen.lineTo(p)
    pen.closePath()


def circle(pen, x, y, radius, clockwise=True):
    direction = -1 if clockwise else 1
    def point(a, r):
        return otRound(x + r * cos(a)), otRound(y + r * sin(a))
    start = (x + radius, y)
    pen.moveTo(start)
    for i in range(8):
        a = direction * pi * i / 4
        pen.qCurveTo(point(a + direction*pi/8, radius/cos(pi/8)),
                     start if i == 7 else point(a + direction*pi/4, radius))
    pen.closePath()


def draw_symbols(font, weight):
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    t = (weight - 400) / 500
    order = font.getGlyphOrder()
    font.setGlyphOrder(order + list(NEW_GLYPHS))
    for name in NEW_GLYPHS:
        pen = TTGlyphPen(None)
        advance = 1500
        if name == "arrowboth":
            # Reuse the cut and depth of the source arrowhead at each master.
            points = list(glyf["arrowright"].coordinates)
            right_head = [points[i] for i in (2, 1, 0, 8, 7, 6, 5)]
            advance = 2260
            right_head = [(x + 414, y) for x, y in right_head]
            left_head = [(advance - x, y) for x, y in reversed(right_head)]
            polygon(pen, right_head + left_head)
        elif name == "picks.pin":
            pen.moveTo((750, 24))
            pen.qCurveTo((125, 647), (125, 924))
            pen.qCurveTo((125, 1470), (750, 1470))
            pen.qCurveTo((1375, 1470), (1375, 924))
            pen.qCurveTo((1375, 647), (750, 24))
            pen.closePath()
            circle(pen, 750, 953, otRound(290 - 74*t), clockwise=False)
        elif name == "picks.open":
            circle(pen, 750, 735, 609)
            circle(pen, 750, 735, otRound(494 - 78*t), clockwise=False)
            circle(pen, 750, 735, otRound(190 + 60*t))
        else:
            bar = otRound(213 + 100*t)
            for x, top in zip((315, 750, 1185), (530, 930, 1330)):
                left, right = x - bar//2, x + bar//2
                polygon(pen, [(left, 110), (left, top), (right, top), (right, 110)])
        glyph = glyf[name] = pen.glyph()
        glyph.recalcBounds(glyf)
        metrics[name] = (advance, glyph.xMin)


def add_feature(font):
    cmap = font.getBestCmap()
    # Localized i and the cursive a can already have been substituted by GSUB.
    alternates = {"a": ("a", "a.ss01"), "i": ("i", "i.loclTRK")}
    mappings = {}
    for token, glyph in SYMBOLS.items():
        letters = [alternates.get(c, (cmap[ord(c)],)) for c in token]
        for sequence in product(*letters):
            mappings[sequence] = glyph
    table = font["GSUB"].table
    lookup = buildLookup([buildLigatureSubstSubtable(mappings)])
    lookups = table.LookupList
    record = otTables.FeatureRecord()
    record.FeatureTag = "dlig"
    record.Feature = otTables.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [len(lookups.Lookup)]
    record.Feature.LookupCount = 1
    lookups.Lookup.append(lookup)
    lookups.LookupCount = len(lookups.Lookup)
    features = table.FeatureList
    index = len(features.FeatureRecord)
    features.FeatureRecord.append(record)
    features.FeatureCount = index + 1
    for script_record in table.ScriptList.ScriptRecord:
        script = script_record.Script
        systems = [script.DefaultLangSys] + [r.LangSys for r in script.LangSysRecord]
        for system in filter(None, systems):
            system.FeatureIndex.append(index)
            system.FeatureCount = len(system.FeatureIndex)
    sortFeatureList(table)
    for cmap_table in font["cmap"].tables:
        if cmap_table.isUnicode():
            cmap_table.cmap[0x2194] = "arrowboth"
