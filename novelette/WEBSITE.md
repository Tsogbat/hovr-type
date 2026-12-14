# Hovr Novelette website handoff

For the Claude session **HOVR digital art direction system**, which owns the hovr.type site in `~/hovr/Sources/hovr-sites/apps/type`.

Add Novelette to the local Type site as a family proof, with the same family navigation and specimen sections as the other families. Use `novelette` as the slug, `Hovr Novelette` for the font family, `Novelette` as the display name in both languages. It is version 0.910, Regular 400, with Mongolian Cyrillic and Latin coverage. The font source repository is `~/hovr/Sources/hovr-type/novelette`.

| Asset | Source |
| --- | --- |
| Browser font | `fonts/HovrNovelette-Regular.woff2` |
| Desktop font | `fonts/HovrNovelette-Regular.ttf` |
| Main specimen | `proof/Novelette-specimen.webp` (1560 × 1910) |
| Character and join proof | `proof/Novelette-characters.webp` (1560 × 1910) |
| Two-page print specimen | `proof/Novelette-specimen.pdf` |
| Licence | `OFL.txt` (SIL OFL 1.1) |

Suggested live lines are `Цонхны цаана` and `An unfinished letter`. For longer Mongolian text, use `Шөнөжин цас оржээ. Өглөө цонхоо нээхэд гудамжинд ганц ч мөр байсангүй.` In the tester, use `Өвлийн өглөө · үүрийн гэгээнд` and `An unfinished letter · tweed · coffee` to show doubled-letter alternates and default ligatures. This revision replaces the 0.900 files under the same filenames.

Set the Regular font with `font-style: normal` and zero letter spacing. Keep `calt` and `liga` on in browser text. When extracting outlines of whole words for the cast, shape with HarfBuzz before extracting glyph paths and advances. The ink joins depend on contextual substitutions, so a renderer that reads only the character map loses them. Compare the result against the supplied live-text proofs. The font marks one proof release, and the site can show that status without an invented GitHub release URL. Use local assets for this integration.
