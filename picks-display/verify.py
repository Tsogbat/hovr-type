"""Verify the exported files with fontTools and HarfBuzz's hb-shape."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fontTools.ttLib import TTFont
from symbols import SYMBOLS


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "release"
ALPHABET = "АБВГДЕЁЖЗИЙКЛМНОӨПРСТУҮФХЦЧШЩЪЫЬЭЮЯ"


def shape(path, text, *options):
    return json.loads(subprocess.check_output(
        ["hb-shape", str(path), "--output-format=json", *options, "--", text]))


def main():
    files = sorted([*OUT.glob("Desktop/*.ttf"), *OUT.glob("Variable/*.ttf"), *OUT.glob("Web/*.woff2")])
    assert len(files) == 12
    with TemporaryDirectory() as temporary:
        for path in files:
            face = TTFont(path)
            italic = "Italic" in path.name
            assert face["name"].getDebugName(16) == "Picks Display"
            assert bool(face["OS/2"].fsSelection & 1) == italic
            assert bool(face["head"].macStyle & 2) == italic
            assert face["post"].italicAngle == (-12 if italic else 0)
            assert set(map(ord, ALPHABET + ALPHABET.lower() + "₮№↔")) <= face.getBestCmap().keys()
            if path.suffix == ".woff2":
                path = Path(temporary) / (path.stem + ".ttf")
                face.flavor = None
                face.save(path)
            samples = [()] if "fvar" not in face else [
                (), *[(f"--variations=wght={w}",) for w in (400, 475, 550, 650, 700, 800, 875, 900)]]
            if "fvar" in face:
                axis, = face["fvar"].axes
                assert (axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) == ("wght", 400, 400, 900)
            for args in samples:
                tokens = " ".join(SYMBOLS)
                glyphs = [g["g"] for g in shape(path, tokens, *args, "--features=dlig") if g["g"] != "space"]
                assert glyphs == list(SYMBOLS.values()), (path, args, glyphs)
                literal = shape(path, tokens, *args)
                assert len(literal) == len(tokens), (path, args, literal)
                assert {g["ax"] for g in shape(path, "0123456789", *args, "--features=tnum")} == {1296}
                assert [g["g"] for g in shape(path, "aаg", *args)] == (
                    ["a.ss01", "uni0430.ss01", "g.ss01"] if italic else ["a", "uni0430", "g"])
                assert [g["g"] for g in shape(path, "ff fi fl ffi ffl", *args) if g["g"] != "space"] == [
                    "f_f", "fi", "fl", "f_f_i", "f_f_l"]
    with ZipFile(OUT / "Picks-Display.zip") as bundle:
        assert bundle.testzip() is None
        for path in files:
            assert bundle.read(str(path.relative_to(OUT))) == path.read_bytes()
    print("Verified all eight static styles, both variable TTFs and both webfonts.")


if __name__ == "__main__":
    main()
