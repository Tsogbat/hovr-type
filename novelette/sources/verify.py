"""Check repertoire, joining, substitutions, accents and desktop/web build parity."""

import json
import subprocess
import tempfile
from collections import Counter
from itertools import product
from pathlib import Path
from unicodedata import normalize

from fontTools.ttLib import TTFont

from build import HIGH, LOW, glyph_name, high_exit, layout_ink
from ink import transform
from repertoire import LETTERS, MONGOLIAN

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


def verify_pairs(alphabet):
    words = ["".join(pair) for pair in product(alphabet, repeat=2)]
    words += ["".join(pair) for pair in product(alphabet.upper(), alphabet)]
    counts = Counter()
    plain = {char: LETTERS[char] for char in LETTERS}
    plain["ё"], plain["й"] = LETTERS["е"], LETTERS["и"]
    plain["Ё"], plain["Й"] = LETTERS["Е"], LETTERS["И"]
    geometries = {}
    for word, result in zip(words, shape(words, "liga=0"), strict=True):
        left, right = word
        l, r = glyph_name(left), glyph_name(right)
        left_design, right_design = plain[left], plain[right]
        if left_design.exit:
            inbound = "finahigh" if high_exit(left_design) else "fina"
            assert names(result) == [f"{l}.init", f"{r}.{inbound}"], (word, result)
            for char, form, design in ((left, "init", left_design), (right, inbound, right_design)):
                if (char, form) not in geometries:
                    geometries[char, form] = layout_ink(design, form, char)
            outgoing, distance = geometries[left, "init"]
            incoming, _ = geometries[right, inbound]
            intersection = outgoing.intersection(transform(incoming, dx=distance))
            assert intersection.area > 80, (word, intersection.area)
            assert abs(intersection.centroid.y - (HIGH if inbound == "finahigh" else LOW)) < 24, word
            counts["joined"] += 1
        else:
            assert names(result) == [l, r], (word, result)
            counts["pen lifts"] += 1
    return counts


def verify():
    desktop, web = TTFont(DESKTOP), TTFont(WEB)
    cmap = desktop.getBestCmap()
    assert cmap == web.getBestCmap()
    assert desktop.getGlyphOrder() == web.getGlyphOrder()
    for table in ("GSUB", "GPOS", "GDEF", "hmtx"):
        assert desktop.getTableData(table) == web.getTableData(table), table
    head, metrics = desktop["head"], desktop["OS/2"]
    assert metrics.usWinAscent >= head.yMax and metrics.usWinDescent >= -head.yMin
    assert desktop["name"].getDebugName(1) == "Hovr Novelette"
    required = (set(range(0x20, 0x7F)) | set(range(0xA0, 0x180)) | set(range(0x400, 0x460)) |
                set(range(0x1E00, 0x1F00)) | set(map(ord, MONGOLIAN + MN + "№₮₸€₽₴→—„“…")))
    assert required <= set(cmap), required - set(cmap)
    counts = verify_pairs(MN) + verify_pairs(LATIN)
    prose, ligature_latin, ligature_mn, zwnj, zwj, ligature_mark = shape([
        "Өглөөний үүл", "office offline", "ст пр лл тт", "a\u200cb", "a\u200db", "fi\u030f",
    ])
    assert "uni04E9.medhigh" in names(prose)
    assert "lig_f_f_i.medhigh_med" in names(ligature_latin) and "lig_f_f_l.medhigh_med" in names(ligature_latin)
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
    assert any(name.endswith(".swshlow") for name in names(shape(["an"], "ss01=1")[0]))
    assert names(shape(["татгалзах"], "ss02=1")[0])[0].endswith(".bar")
    assert names(shape(["1/2 2/3 1/10"], "frac=1")[0]) == ["onehalf", "space", "twothirds", "space", "uni2152"]
    assert names(shape(["office"], "calt=0,liga=0")[0]) == list("office")
    print(f"{len(cmap)} mapped characters. {counts['joined']} letter pairs with touching outlines. "
          f"{counts['pen lifts']} capital pen lifts. Desktop and web OpenType tables match.")


if __name__ == "__main__":
    verify()
