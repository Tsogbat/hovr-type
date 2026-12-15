# Hovr Novelette website handoff

For the Claude session **HOVR digital art direction system**, which owns the hovr.type site in `~/hovr/Sources/hovr-sites/apps/type`.

Refresh the existing Novelette proof at `/novelette/` and `/en/novelette/` from `~/hovr/Sources/hovr-type/novelette`. Use **Сорьц 0.940** and **Proof 0.940**. Keep the display name Novelette, menu family Hovr Novelette and Regular 400. hovr.type catalogue numbers use the form `hovr / NNN`. Keep any confirmed catalogue ID separate from the proof version and family name.

| Asset | Source |
| --- | --- |
| Browser font | `fonts/HovrNovelette-Regular.woff2` |
| Download | `Hovr-Novelette-0.940-proof.zip` (TTF and OFL) |
| Desktop font | `fonts/HovrNovelette-Regular.ttf` |
| Main specimen | `proof/Novelette-specimen.webp` (1560 × 1910) |
| Mongolian manuscript | `proof/Novelette-mongolian.webp` (1560 × 1910) |
| English manuscript | `proof/Novelette-manuscript.webp` (1560 × 1910) |
| Character and join proof | `proof/Novelette-characters.webp` (1560 × 1910) |
| Four-page print specimen | `proof/Novelette-specimen.pdf` |
| Licence | `OFL.txt` (SIL OFL 1.1) |

Refresh the font, label subset, HarfBuzz-shaped cast, download filename and byte count, all four proof images and the PDF together. The comparison sheet is for internal review. Keep the family private pending review by a fluent Mongolian reader.

For the main title, use `font-feature-settings: "swsh" 1, "ss01" 1` to match the cover. Try `Өглөө`, `Үүрийн гэгээ` and `Монгол` for the flourished capitals. The new Cyrillic forms distinguish Ү from Ч and keep the second strokes of өө, үү and уу distinct. The first lines of Sonnet 18 use `hist` for the long ſ.

Use `font-style: normal` and zero letter spacing. The font already leans 45.1° from vertical. Leave contextual alternates and standard ligatures on and extra flourishes off in running text. Check the returns in `Нүүдлийн шувууд` and `Journey` for clipping. Use local files for both routes.
