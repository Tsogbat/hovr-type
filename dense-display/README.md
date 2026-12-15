# Dense Display

[hovr.type · hovr / 004](../README.md#catalogue)

A condensed display family by hovr.type for headlines in Latin and Mongolian Cyrillic. The capitals stand tall and narrow, so a long Mongolian line still fits one measure. Version 0.700.

![Dense Display in its four weights and italics](../illustrations/dense-display.png)

[Download Dense Display 0.700](DenseDisplay-Family.zip?raw=true) · [Specimen](proofs/DenseDisplay-Specimen.png) · [SIL Open Font License 1.1](OFL.txt)

## Fonts

| Weight | Upright | Italic |
| --- | --- | --- |
| 400 | Regular | Italic |
| 500 | Medium | Medium Italic |
| 700 | Bold | Bold Italic |
| 900 | Black | Black Italic |

Install the eight TTFs in `fonts/` for desktop apps and choose Dense Display in the font menu. For the heavy, tightly packed caption style, use Black upright. On the web, use the WOFF2 files with `font-family: "Dense Display"` and weights 400, 500, 700 or 900.

Each style covers basic Latin, Western European accents, all 35 modern Mongolian Cyrillic letters in both cases (with Өө and Үү), figures, punctuation, № and the ₮ sign.

## OpenType features

Standard ligatures (`liga`) join **ff, fi, fl, ffi, ffl**. Discretionary ligatures (`dlig`) turn these shortcuts into symbols. On the web, set `font-variant-ligatures: discretionary-ligatures` on the selection.

| Shortcut | Symbol | Shortcut | Symbol | Shortcut | Symbol |
| --- | --- | --- | --- | --- | --- |
| `->` | → | `<-` | ← | `<->` | ↔ |
| `=>` | ⇒ | `<=>` | ⇔ | `!=` | ≠ |
| `<=` | ≤ | `>=` | ≥ | `+/-` | ± |
| `...` | … | | | | |

## Build

The outlines are original drawings kept as path data in `build.py`, with the weight construction and italic forms in `family_design.py`. With fonttools, skia-pathops and brotli installed, run `python build.py` in this directory to rebuild the TTFs and WOFF2s in `fonts/` and the editable UFOs in `source/`. Run `python release.py` with Pillow (Raqm enabled) to render the specimen in `proofs/` and package the ZIP.

## License

SIL Open Font License 1.1, with Reserved Font Name "Dense Display". See [OFL.txt](OFL.txt).
