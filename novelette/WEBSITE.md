# Hovr Novelette website handoff

For the Claude session **HOVR digital art direction system**, which owns the hovr.type site in `~/hovr/Sources/hovr-sites/apps/type`.

Add Novelette to the local Type site as a family proof, with the same family navigation and specimen sections as the other families. Use `novelette` as the slug, `Hovr Novelette` for the font family, `Novelette` as the display name in both languages. It is version 0.930, Regular 400, with Mongolian Cyrillic and Latin coverage. The font source repository is `~/hovr/Sources/hovr-type/novelette`.

| Asset | Source |
| --- | --- |
| Browser font | `fonts/HovrNovelette-Regular.woff2` |
| Desktop font | `fonts/HovrNovelette-Regular.ttf` |
| Main specimen | `proof/Novelette-specimen.webp` (1560 × 1910) |
| English manuscript | `proof/Novelette-manuscript.webp` (1560 × 1910) |
| Character and join proof | `proof/Novelette-characters.webp` (1560 × 1910) |
| Three-page print specimen | `proof/Novelette-specimen.pdf` |
| Licence | `OFL.txt` (SIL OFL 1.1) |

Suggested live lines are `Цонхны цаана` and `An unfinished letter`. For longer Mongolian text, use `Шөнөжин цас оржээ. Өглөө цонхоо нээхэд гудамжинд ганц ч мөр байсангүй.` In the tester, use `Өвлийн өглөө · үүрийн гэгээнд` and `An unfinished letter · tweed · coffee` to show doubled-letter alternates and default ligatures. This revision replaces the 0.920 files under the same filenames. Refresh both font files and the three proof images together. The comparison sheet is for internal review.

Set the Regular font with `font-style: normal` and zero letter spacing. The 38.5° lean is built into the font. Allow room for overhangs at both edges of the line and check the long descenders on `Journey` and `шувууд` for clipping. Keep `calt` and `liga` on in browser text. Enable `ss01` on the Novelette title to match the cover. The Sonnet 18 excerpt uses `hist` for the long ſ in “summer’s”. Leave both options off for normal body copy. When extracting outlines of whole words for the cast, shape with HarfBuzz before extracting glyph paths and advances. The ink joins depend on contextual substitutions, so a renderer that reads only the character map loses them. Compare the result against the supplied live-text proofs. Use local assets and keep the proof private pending review by a fluent Mongolian reader.
