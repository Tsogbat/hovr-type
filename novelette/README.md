# Hovr Novelette

[hovr.type · hovr / 009](../README.md#catalogue)

![Novelette specimen with a Mongolian opening and its English translation, set in Hovr Novelette Regular](proof/Novelette-specimen.webp)

Novelette is a connected manuscript hand drawn around Mongolian Cyrillic. An angled quill gives the downstrokes weight and leaves a fine hairline as the hand rises into the next letter. The compact lowercase leaves room for tall loops and long returns below the line. The middle stroke of Ө arcs into the bowl, dips and rises on the right. In ө and өө it continues into the next letter. Ү has open arms that meet in a single stem. Lowercase ү descends in a long straight pull, while у loops back beneath the line. The Latin shares the slant and stroke weight of the Cyrillic.

[Font and licence](Hovr-Novelette-0.950-proof.zip) · [Installable TTF](fonts/HovrNovelette-Regular.ttf) · [WOFF2](fonts/HovrNovelette-Regular.woff2) · [Four-page specimen PDF](proof/Novelette-specimen.pdf) · [Mongolian proof](proof/Novelette-mongolian.webp) · [English proof](proof/Novelette-manuscript.webp) · [Pen strokes](proof/Novelette-strokes.png) · [Character proof](proof/Novelette-characters.webp) · [SIL Open Font License 1.1](OFL.txt)

## Regular 0.950

The font maps 876 characters to a repertoire of 4,395 glyphs, including contextual forms and ligatures.

- All 35 Mongolian Cyrillic letters in both cases, including Ё/ё, Ө/ө and Ү/ү. The Cyrillic repertoire also includes U+0400–U+045F and additional letters such as Ә/ә, Қ/қ, Ң/ң and Ұ/ұ.
- Printable ASCII, Latin-1, Latin Extended-A and Latin Extended Additional, plus selected Extended-B letters. Support includes combining marks and stacked accents for languages such as Vietnamese.
- Western figures, superscripts, subscripts, common fractions, smart quotes, dashes, editorial marks, arrows, basic math and currencies including ₮, ₽, ₴, ₸ and €.

Letters lean 45.1° from vertical. Narrower bodies leave room for the long joins. The bowls of Ө and ө have extra width to keep the crossbar clear. Cyrillic Н, М and Т have their own strokes, and each doubled vowel in өглөө, үүр and шувууд has a second drawing.

The face grew out of the rhythm of a May 1755 letter. Its low lowercase and long returning loops carry through both alphabets. The numerals take a gentler angle. The `calt` feature chooses initial, medial and final strokes, with two join heights for forms such as о/ө and Latin o/v/w. All Mongolian Cyrillic and Latin capitals can lead into lowercase. Common doubled letters such as аа, өө, үү and ээ get redrawn second strokes. Spaces, punctuation and ZWNJ lift the pen. `liga` supplies contextual ff, fi, fl, ffi, ffl, tt, ll, ст, пр, лл and тт.

| Optional feature | Effect |
| --- | --- |
| `swsh` | 22 alternate capitals, alone or before lowercase. Y, J and У sweep below the baseline. Ү keeps a straight lower stem. Ө extends its cross-stroke to the left. |
| `ss01` | Flourished endings. Try it on a name or the last word of a line. |
| `ss02` | Barred Cyrillic т |
| `hist` | Long ſ inside Latin words, with round s at the end |
| `frac`, `sups`, `subs` | Fractions, superscript and subscript figures |

For web use, set `font-style: normal`, keep letter spacing at zero and leave contextual alternates and standard ligatures enabled. On a title, `font-feature-settings: "swsh" 1, "ss01" 1` turns on both flourishes. Leave space above and below for the pen to clear the next line.

## Build and proof

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sources/build.py
python sources/verify.py
python sources/specimen.py
```

`letters.txt`, `initials.txt`, `repeats.txt`, `symbols.txt` and `marks.txt` contain editable pen paths. `ink.py` expands the strokes and `build.py` compiles the outlines and OpenType layout. `verify.py` uses HarfBuzz to shape the alphabets pairwise, measures the exported TrueType outlines for 3,802 pairs and 4,724 contextual joins, checks 707 swash pairs across 22 capitals and compares both font binaries. Install the HarfBuzz command-line tools for `hb-shape`. The specimen uses Pillow with libraqm and a system serif for the small labels.

Cyrillic handwriting conventions were checked against the [Mongolian school writing workbook](https://informatics.edu.mn/bbu/images/7_5_dasgalAjil.pdf) and the [open teaching text on Mongolian Cyrillic](https://informatics.edu.mn/bbu/buleg5.php).

The compact proportions and looped strokes take cues from [Hand D in *Sir Thomas More*, attributed to Shakespeare](https://shakespearedocumented.folger.edu/resource/document/shakespeares-handwriting-hand-d-booke-sir-thomas-more). The third page sets the first two lines of Shakespeare’s Sonnet 18 with `hist` enabled. The other prose and the letterforms are original.

Version 0.950 is a design proof pending review by a fluent Mongolian reader.
