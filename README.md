# hovr.type

Open-source typefaces from a Mongolian type foundry. This first collection explores 8-bit game lettering through traditional Mongolian, Mongolian Cyrillic and basic Latin.

[Download all 20 fonts](https://github.com/Tsogbat/hovr-type/releases/download/v0.7.0/hovr-type-pixel-v0.7.0.zip) · [Releases](https://github.com/Tsogbat/hovr-type/releases) · [SIL Open Font License 1.1](OFL.txt)

![Toos specimen with Latin, Mongolian Cyrillic and vertical Mongolian lettering in Regular and Bold](proofs/toos-proof.png)

## Terminal family

[Tethera Mono](tethera-mono/README.md) is the hovr.type family for Tethera Terminal. Eight weights have matching italics, with variable desktop and web builds and a no-ligature edition. Adapted from JetBrains Mono under the SIL Open Font License. [Download the family](tethera-mono/Tethera-Mono-1.100.zip?raw=true).

![Tethera Mono with a terminal text sample and its eight upright and italic weights](tethera-mono/Specimen.png)

## Pixel collection

| Typeface | Design | Specimen |
| --- | --- | --- |
| Toos | Broad counters and stepped shoulders, drawn around vertical Mongolian | [PDF](proofs/toos-specimens.pdf) · [Figures and symbols](proofs/toos-symbols.png) |
| Togloom | Wide capitals and heavy figures for game titles and scoreboards | [PNG](proofs/togloom.png) |
| Ayan | Condensed lettering for compact interfaces | [PNG](proofs/ayan.png) |
| Khev | Proportional lettering for manuals, posters and headlines | [PNG](proofs/khev.png) |

Each family ships five upright TTFs in Light (300), Regular (400), Medium (500), Bold (700) and Heavy (900). They share printable ASCII, the Mongolian Cyrillic alphabet, tabular Western and Mongolian digits, six Mongolian punctuation marks, and typography, currency, math, arrow and interface symbols.

Traditional Mongolian letterforms and joining ligatures in this preview cover the specimen words. Full Hudum coverage and variation selectors are pending. OpenType features also include a Latin `fi` ligature and a discretionary Cyrillic `ст` ligature.

To install, unzip the download and open the TTFs in your system font installer. Look for Hovr Toos, Hovr Togloom, Hovr Ayan and Hovr Khev in the font menu.

## Build the fonts

With Python 3.10 or newer, install the build dependency and compile the editable pixel maps into TTFs.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sources/build.py
```

The output goes to `proofs/fonts/`. Run `python sources/build.py toos` to build Toos alone.

## Rebuild the specimens

Install HarfBuzz so `hb-shape` is on your PATH, then run the specimen scripts. For PNG and PDF output, install Puppeteer Core with Node.js and point `HOVR_CHROME` to Chrome or Chromium.

```sh
python sources/specimens.py
python sources/toos_specimens.py
npm install --no-save --package-lock=false puppeteer-core@24.43.1
HOVR_CHROME=/path/to/chrome node sources/export.mjs
```

## License and references

The font binaries, glyph recipes and font build tools are licensed under the [SIL Open Font License 1.1](OFL.txt). The pixel maps and stepped outlines are original. Unicode and Noto Sans Mongolian informed the shaping work.

- [Unicode Mongolian specification](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-13/)
- [Unicode Technical Note #57](https://unicode.org/notes/tn57/)
- [Noto Sans Mongolian reference builds](https://notofonts.github.io/mongolian/)
- [Toos cover illustration and art direction](proofs/art/toos-gobi-dust.prompt.txt)
