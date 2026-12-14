# Hovr Novelette

![Novelette specimen with a Mongolian opening and its English translation, set in Hovr Novelette Regular](proof/Novelette-specimen.webp)

Novelette is an original, connected handwriting face drawn for Mongolian Cyrillic. Its long loops, quick hairlines and thicker downstrokes borrow the rhythm of a novelist writing a letter. Ө keeps a visible cross-stroke even in the middle of a word. Ү drops into a straight descender, distinct from the loop on у. Latin has its own letterforms and shares the same movement and spacing.

[Installable TTF](fonts/HovrNovelette-Regular.ttf) · [WOFF2](fonts/HovrNovelette-Regular.woff2) · [Two-page specimen PDF](proof/Novelette-specimen.pdf) · [Character proof](proof/Novelette-characters.webp) · [SIL Open Font License 1.1](OFL.txt)

## Regular 0.900

- All 35 Mongolian Cyrillic letters in both cases, including Ё/ё, Ө/ө and Ү/ү. The Cyrillic repertoire also includes U+0400–U+045F and additional letters such as Ә/ә, Қ/қ, Ң/ң and Ұ/ұ.
- Printable ASCII, Latin-1, Latin Extended-A and Latin Extended Additional, plus selected Extended-B letters. Support includes combining marks and stacked accents for languages such as Vietnamese.
- Western figures, superscripts, subscripts, common fractions, smart quotes, dashes, editorial marks, arrows, basic math and currencies including ₮, ₽, ₴, ₸ and €.

The face comes in one intrinsically slanted Regular. The `calt` feature chooses initial, medial and final strokes, with two join heights for forms such as о/ө and Latin o/v/w. Lowercase words join throughout, and capitals join where the pen naturally continues into the next letter. Spaces, punctuation and ZWNJ lift the pen. `liga` supplies contextual ff, fi, fl, ffi, ffl, ст, пр, лл and тт. `ss01` gives word endings longer strokes, `ss02` bars Cyrillic т, and `frac`, `sups` and `subs` are optional. For web use, set `font-style: normal`, keep letter spacing at zero and leave contextual alternates and standard ligatures enabled.

## Build and proof

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sources/build.py
python sources/verify.py
python sources/specimen.py
```

`letters.txt`, `symbols.txt` and `marks.txt` contain editable pen paths. `ink.py` expands the strokes and `build.py` compiles the outlines and OpenType layout. `verify.py` uses HarfBuzz to shape the alphabets pairwise, checks that the joining outlines meet, and compares both font binaries. The specimen needs Pillow with libraqm. Its small reference labels use the system mono font.

Cyrillic handwriting conventions were checked against the [Mongolian school writing workbook](https://informatics.edu.mn/bbu/images/7_5_dasgalAjil.pdf) and the [open teaching text on Mongolian Cyrillic](https://informatics.edu.mn/bbu/buleg5.php). The outlines and the specimen text are original. The two-page layout was proofed from the built font. Version 0.900 is a proof; a fluent reader’s review is pending.
