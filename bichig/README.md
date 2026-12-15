# hovr.type · hovr / 012 · Bichig

**Design proof 0.100.** The catalogue number is reserved. This family still needs review by a fluent traditional Mongolian reader.

[Try the editable vertical proof](proof/index.html) locally. Move the slider through weights 100–900 or replace the red sample with traditional Mongolian text.

![Bichig in Chrome with nine weights arranged in vertical Mongolian columns, brush terminals in red and a line of traditional figures](proof/vertical.png)

## The hand

A brush runs down a fine central spine. Pressure pools at the underside of each loop and releases in a long hairline. The high hooks lean against the writing direction. A teardrop marks the pause of the nib in both dots and punctuation.

[brush.py](brush.py) defines pressure paths for 278 forms, including core letters, contextual components, syllable ligatures, traditional digits, punctuation and the tugrik sign. The pen follows cubic paths fitted to compatible quadratic edges. Companion and specialist forms adapt the upstream outlines with an oblique, curved pen and stroke modulation. [build.py](build.py) keeps the original joining positions in the run, assembles the components and interpolates three masters for the variable files.

## Fonts

- [Regular](fonts/Bichig-Regular.ttf) and [eight other static weights](fonts/) from Thin to Black.
- [Variable desktop TTF](fonts/Bichig%5Bwght%5D.ttf) and [variable web WOFF2](fonts/Bichig%5Bwght%5D.woff2) with nine named instances.
- The family menu reads **Bichig**. Select either the variable font or the static set for installation.

The font encodes 272 characters with 3,283 glyphs. Its repertoire includes all assigned characters in the Unicode Mongolian and Mongolian Supplement blocks as checked in Python 3.14, Mongolian figures **᠐᠑᠒᠓᠔᠕᠖᠗᠘᠙**, punctuation, ₮ and common symbols. Enter traditional digits U+1810–U+1819 directly. Latin, Cyrillic and ASCII digits intentionally fall back. Use a separate face for the foundry name and catalogue ID.

Use vertical columns running top to bottom, ordered left to right. Keep tracking at zero and contextual shaping enabled. For direct HarfBuzz graphics, shape the entire run as Mongolian left to right, then turn the result 90° clockwise. In the browser use the native writing mode.

```css
@font-face {
  font-family: Bichig;
  src: url("fonts/Bichig[wght].woff2") format("woff2");
  font-weight: 100 900;
}
[lang="mn-Mong"] {
  font: 400 80px/1.5 Bichig;
  writing-mode: vertical-lr;
  text-orientation: mixed;
  letter-spacing: normal;
}
```

## Checks

From this directory, in a virtual environment, run the following commands.

```sh
python -m pip install -r requirements.txt
python build.py
python check.py
```

[Report for all eleven files](proof/report.json). HarfBuzz compares 2,503 shaping samples per file with the source family, including four valid free variation selector contexts, suffixes and vowel separators. The shaping engine uses contextual substitutions including `rclt`. The family retains 1,548 distinct ligature output glyphs. The test checks ink intersections at 2,188 distinct joins across U+1820–U+1840. U+1841 and U+1842 are included in shaping tests only because their upstream initial forms can break the join. It also compares connected ink areas and counter counts in 277 redrawn forms against the source. The newly added ₮ has no upstream equivalent.

Chrome loaded all eleven files. The screenshot above shows the WOFF2 rendered natively with vertical writing enabled. The variable fonts undergo outline checks at the default instance. All nine static weights are checked individually. These checks cover the stated cases only. Fluent review of combinations, variation selectors, orthography and secondary script traditions remains open.

## Source and licence

SIL Open Font License 1.1. The bundled [Noto Sans Mongolian 3.103](upstream/NotoSansMongolian-Regular.ttf) supplies the shaping tables, metrics, component structure and base outlines. Source files came from [Google Fonts](https://github.com/google/fonts/tree/main/ofl/notosansmongolian). The build verifies the binary by SHA-256 before use. [Upstream licence](upstream/OFL.txt) and [Bichig licence](OFL.txt) retain the source notices. [Noto Mongolian project](https://github.com/notofonts/mongolian).
