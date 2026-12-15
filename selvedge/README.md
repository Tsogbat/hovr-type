# Hovr Selvedge

[hovr.type · hovr / 002](../README.md#catalogue)

An original display serif by hovr.type for Latin and Mongolian Cyrillic. High-contrast strokes end in fine, lightly bracketed serifs, and the italic r has a short exit in both weights. Version 0.300.

![Hovr Selvedge in Regular, Italic, Bold and Bold Italic](../illustrations/selvedge.png)

[Download Hovr Selvedge 0.300](Hovr-Selvedge-0.300.zip?raw=true) · [SIL Open Font License 1.1](OFL.txt)

## Fonts

| Weight | Upright | Italic |
| --- | --- | --- |
| 400 | Regular | Italic |
| 700 | Bold | Bold Italic |

Install the four OTFs in `fonts/` for desktop apps. The WOFF2 files in the same folder have matching glyphs and OpenType features for the web.

Each style covers basic Latin, selected accented Latin, all 35 modern Mongolian Cyrillic letters in both cases, figures, punctuation and the ₮ sign.

## OpenType features

Standard ligatures (`liga`) join **ff, fi, fl, ffi, ffl**. Type the letters normally. Discretionary ligatures (`dlig`) turn these shortcuts into symbols. On the web, apply `font-variant-ligatures: discretionary-ligatures` to the selection.

| Shortcut | Symbol | Shortcut | Symbol | Shortcut | Symbol |
| --- | --- | --- | --- | --- | --- |
| `->` | → | `<-` | ← | `<->` | ↔ |
| `<=` | ≤ | `>=` | ≥ | `!=` | ≠ |
| `1/2` | ½ | `1/4` | ¼ | `3/4` | ¾ |
| `(c)` | © | `(r)` | ® | `(tm)` | ™ |
| `+/-` | ± | `<3` | ♥ | `...` | … |

The fraction shortcuts leave longer numeric strings such as 11/20 alone.

## Build

The letters are drawn in Python in `source/`: `draw.py` holds the upright Regular, `italic.py` and `bold.py` derive the other masters, and `symbols.py` builds the symbols from the family's own outlines. With fonttools, skia-pathops and brotli installed, run `python source/build.py --family` to rebuild all four styles, their UFOs and the ZIP. For a single style use `--bold`, `--italic`, both flags together, or neither for Regular.

## License

SIL Open Font License 1.1, with Reserved Font Name "Hovr Selvedge". See [OFL.txt](OFL.txt).
