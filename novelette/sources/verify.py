"""Check repertoire, joining, substitutions, accents and desktop/web build parity."""

import json
import subprocess
import tempfile
from functools import lru_cache
from itertools import product
from math import atan, degrees, isclose
from pathlib import Path
from unicodedata import normalize

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely.affinity import affine_transform, translate
from shapely.geometry import Polygon, box

from build import DOUBLES, HIGH, LIGATURES, LOW, OVERHANG, glyph_name, high_exit
from ink import SLANT
from repertoire import INITIALS, LETTERS, MONGOLIAN

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "fonts/HovrNovelette-Regular.ttf"
WEB = DESKTOP.with_suffix(".woff2")
LATIN = "abcdefghijklmnopqrstuvwxyz"
MN = MONGOLIAN.lower()


def shape(lines, features=""):
    with tempfile.TemporaryDirectory() as tmp:
        input_file = Path(tmp) / "lines.txt"
        input_file.write_text("\n".join(lines) + "\n")
        command = ["hb-shape", str(DESKTOP), "--output-format=json", f"--text-file={input_file}"]
        if features:
            command.append(f"--features={features}")
        return [json.loads(line) for line in subprocess.check_output(command, text=True).splitlines()]


def names(result):
    return [part["g"] for part in result]


class ProofPen(BasePen):
    """Read the exported quadratic outlines, including composite glyphs."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.shape = Polygon()

    def _moveTo(self, point):
        self.points = [point]

    def _lineTo(self, point):
        self.points.append(point)

    def _qCurveToOne(self, control, end):
        start = self.points[-1]
        for t in (0.25, 0.5, 0.75, 1):
            self.points.append(tuple((1 - t)**2 * a + 2 * t * (1 - t) * b + t**2 * c
                                     for a, b, c in zip(start, control, end)))

    def _closePath(self):
        if len(self.points) >= 3:
            ring = Polygon(self.points).buffer(0)
            self.shape = self.shape.symmetric_difference(ring)


def verify_pairs(alphabet, glyphs):
    @lru_cache(maxsize=None)
    def outline(name):
        pen = ProofPen(glyphs)
        glyphs[name].draw(pen)
        # Remove only the common slant to express the overlap in pen coordinates.
        # The main contours must touch so a detached lead cannot pass as a join.
        body = max(getattr(pen.shape, "geoms", [pen.shape]), key=lambda piece: piece.area)
        return affine_transform(body, (1, -SLANT, 0, 1, 0, 0))

    def check_join(left, right, word, levels):
        outgoing, incoming = outline(left["g"]), outline(right["g"])
        distance = left["ax"]
        intersection = outgoing.intersection(translate(incoming, xoff=distance))
        assert intersection.area > 100, (word, "thin join", intersection.area)
        x = distance - OVERHANG
        for seam in levels:
            region = box(x - 35, seam - 26, x + 35, seam + 26)
            if intersection.difference(region).area < 1:
                return
        raise AssertionError((word, "overlap outside the join", left, right))

    words = ["".join(pair) for pair in product(alphabet, repeat=2)]
    words += ["".join(pair) for pair in product(alphabet.upper(), alphabet)]
    count = 0
    plain = {**LETTERS, "ё": LETTERS["е"], "й": LETTERS["и"], "Ё": LETTERS["Е"], "Й": LETTERS["И"]}
    for word, result in zip(words, shape(words, "liga=0"), strict=True):
        left, right = word
        l, r = glyph_name(left), glyph_name(right)
        left_design = plain[left]
        repeat = left == right and right in DOUBLES
        inbound = "finahigh" if high_exit(left_design) else "fina"
        expected_right = f"{r}.{inbound}" + (".repeat" if repeat else "")
        assert names(result) == [f"{l}.init", expected_right], (word, result)
        check_join(*result, word, [HIGH if inbound == "finahigh" else LOW])
        count += 1

    # Check the actual alternates against every possible following letter.
    swash_words = [c + end for c in INITIALS if c in alphabet.upper() for end in alphabet]
    for word, result in zip(swash_words, shape(swash_words, "swsh=1,liga=0"), strict=True):
        assert result[0]["g"].endswith(".flourish"), word
        check_join(*result, word, [HIGH if high_exit(plain[word[0]]) else LOW])

    # Exercise the same strokes inside words with both high and low incoming
    # strokes. Leave standard ligatures enabled for this pass.
    starters = "ао" if alphabet == MN else "ao"
    pairs = ["".join(pair) for pair in product(alphabet, repeat=2)]
    pairs += [word + end for word in LIGATURES if word[0] in alphabet for end in alphabet]
    contexts = [prefix + pair + starters[0] for prefix, pair in product(starters, pairs)]
    seen = set()
    for word, result in zip(contexts, shape(contexts), strict=True):
        for left, right in zip(result, result[1:]):
            key = (left["g"], right["g"], left["ax"])
            if key not in seen:
                check_join(left, right, word, (LOW, HIGH))
                seen.add(key)
    return count, len(seen), len(swash_words)


def verify_initials(glyphs):
    # A Y or J should change its lower return only. The two arms of the
    # Mongolian capitals must also remain undisturbed in both positions.
    def ink(glyph):
        pen = ProofPen(glyphs)
        glyphs[glyph["g"]].draw(pen)
        return pen.shape

    for word in ("Y", "J", "У", "Ү", "Yours", "Journey", "Улаан", "Үүрийн"):
        plain = shape([word])[0][0]
        ornate = shape([word], "swsh=1")[0][0]
        assert plain["ax"] == ornate["ax"], word
        before, after = ink(plain), ink(ornate)
        assert after.bounds[1] < before.bounds[1] - 60, word
        upper = box(-1500, 350, 2500, 1200)
        assert after.difference(before.buffer(2)).intersection(upper).area < 1, word

    words = [c + ("ан" if c in MONGOLIAN else "an") for c in INITIALS]
    normal = shape(words)
    ornate = shape(words, "swsh=1,ss01=1")
    for word, plain, swash in zip(words, normal, ornate, strict=True):
        first = swash[0]["g"]
        assert first == plain[0]["g"] + ".flourish", word
        assert swash[0]["ax"] == plain[0]["ax"], word
        assert swash[-1]["g"].endswith(".swshlow"), word
        drawing = ink(swash[0])
        pieces = getattr(drawing, "geoms", [drawing])
        assert sum(piece.area > 55 for piece in pieces) == 1, (word, "detached flourish")


def verify():
    desktop, web = TTFont(DESKTOP), TTFont(WEB)
    cmap = desktop.getBestCmap()
    assert cmap == web.getBestCmap()
    assert desktop.getGlyphOrder() == web.getGlyphOrder()
    for table in ("GSUB", "GPOS", "GDEF", "hmtx"):
        assert desktop.getTableData(table) == web.getTableData(table), table
    head, metrics = desktop["head"], desktop["OS/2"]
    hhea = desktop["hhea"]
    assert isclose(hhea.caretSlopeRun / hhea.caretSlopeRise, SLANT, abs_tol=0.001)
    assert isclose(desktop["post"].italicAngle, -degrees(atan(SLANT)), abs_tol=0.001)
    assert hhea.ascent >= head.yMax and hhea.descent <= head.yMin
    assert metrics.usWinAscent >= head.yMax and metrics.usWinDescent >= -head.yMin
    assert desktop["name"].getDebugName(1) == "Hovr Novelette"
    required = (set(range(0x20, 0x7F)) | set(range(0xA0, 0x180)) | set(range(0x400, 0x460)) |
                set(range(0x1E00, 0x1F00)) | set(map(ord, MONGOLIAN + MN + "№₮₸€₽₴→—„“…")))
    assert required <= set(cmap), required - set(cmap)
    glyphs = desktop.getGlyphSet()
    verify_initials(glyphs)
    pairs, contexts, swash_pairs = map(sum, zip(verify_pairs(MN, glyphs), verify_pairs(LATIN, glyphs)))
    prose, ligature_latin, ligature_mn, zwnj, zwj, ligature_mark = shape([
        "Өглөөний үүл", "office offline letter still", "ст пр лл тт", "a\u200cb", "a\u200db", "fi\u030f",
    ])
    assert "uni04E9.medhigh.repeat" in names(prose) and "uni04AF.med.repeat" in names(prose)
    assert "lig_f_f_i.medhigh_med" in names(ligature_latin) and "lig_f_f_l.medhigh_med" in names(ligature_latin)
    assert "lig_t_t.med_med" in names(ligature_latin) and "lig_l_l.med_fina" in names(ligature_latin)
    assert len([name for name in names(ligature_mn) if name.startswith("lig_")]) == 4
    assert names(zwnj) == ["a", "space", "b"] and names(zwj) == ["a.init", "space", "b.fina"]
    # This mark has no precomposed i, so it exercises mark positioning.
    assert ligature_mark[-1]["ax"] == 0 and ligature_mark[-1]["dy"] > 0
    samples = ["Өглөөний үүл", "naïve façade", "Łódź", "tưởng", "jūs grįžtate", "Ģirts Siliņš", "Єї Ґґ"]
    for text in samples:
        composed, decomposed = shape([text, normalize("NFD", text)])
        assert [(g['g'], g['dx'], g['dy'], g['ax']) for g in composed] == [
            (g['g'], g['dx'], g['dy'], g['ax']) for g in decomposed], text
        assert ".notdef" not in names(composed), text
    historic = names(shape(["summers"], "hist=1")[0])
    assert historic[0] == "longs.init" and historic[-1] == "s.fina"
    assert names(shape(["цаана"])[0])[2].endswith(".repeat")
    assert any(name.endswith(".swshlow") for name in names(shape(["an"], "ss01=1")[0]))
    assert names(shape(["still"], "ss01=1")[0])[-1].endswith(".swsh")
    assert names(shape(["татгалзах"], "ss02=1")[0])[0].endswith(".bar")
    assert names(shape(["тт"], "ss02=1")[0])[0].endswith(".bar")
    assert names(shape(["1/2 2/3 1/10"], "frac=1")[0]) == ["onehalf", "space", "twothirds", "space", "uni2152"]
    assert names(shape(["office"], "calt=0,liga=0")[0]) == list("office")
    print(f"{len(cmap)} mapped characters. {pairs} pairs, {contexts} contextual joins and {swash_pairs} swash pairs on {len(INITIALS)} capitals checked. "
          "Desktop and web OpenType tables match.")


if __name__ == "__main__":
    verify()
