# hovr.type

An independent Mongolian type foundry drawing for Mongolian Cyrillic, Latin and traditional Mongolian. [SIL Open Font License 1.1](OFL.txt) applies to the fonts. The catalogue includes released families and design proofs.

![Sixteen individual hovr.type poster studies in catalogue order](campaigns/covers.jpg)

## Catalogue

**hovr.type** is the foundry. **hovr / 001** is the permanent catalogue ID. **Toos** is the family. Keep those three strings separate, including the spaces around the slash. A new weight, package, spelling revision, translation or version keeps the existing number. Each pixel family has its own ID.

<!-- catalogue -->
| Catalogue | Typeface | Build | Static cuts | Status |
|---|---|---|---:|---|
| hovr / 001 | [Toos](pixel/) | 0.700 | 5 | preview |
| hovr / 002 | [Hovr Selvedge](selvedge/) | 0.300 | 4 | released |
| hovr / 003 | [Tethera Mono](tethera-mono/) | 1.100 | 16 | released |
| hovr / 004 | [Dense Display](dense-display/) | 0.700 | 8 | released |
| hovr / 005 | [Picks Display](picks-display/) | 1.100 | 8 | released |
| hovr / 006 | [Togloom](pixel/) | 0.700 | 5 | preview |
| hovr / 007 | [Ayan](pixel/) | 0.700 | 5 | preview |
| hovr / 008 | [Khev](pixel/) | 0.700 | 5 | preview |
| hovr / 009 | [Hovr Novelette](novelette/) | 0.950 | 1 | proof |
| hovr / 010 | [Rekha](rekha/) | 0.200 | 9 | proof |
| hovr / 011 | [Ritsa](ritsa/) | 0.100 | 9 | proof |
| hovr / 012 | [Bichig](bichig/) | 0.100 | 9 | proof |
| hovr / 013 | [Hovr Relay](relay/) | 0.100 | 18 | proof |
| hovr / 014 | [Hovr Datum](datum/) | 0.100 | 18 | proof |
| hovr / 015 | [Hovr Folio](folio/) | 0.100 | 18 | proof |
| hovr / 016 | [Kitblock](kitblock/) | 0.110 | 9 | proof |
<!-- /catalogue -->

The cut count includes static desktop files in the primary set. Variable files and the no-ligature edition of Tethera Mono are additional. The pixel collection's traditional script coverage remains limited to its preview repertoire.

### Next family

Append one record to [catalogue.json](catalogue.json), the shared register for websites, specimen covers and release posts. Keep numbers permanent in ascending order. Reserve the next unused number and start at proof status. Leave existing font menu names and PostScript names intact. Update this index with `python campaigns/catalogue.py --write`. Run it without `--write` to check the index, names and file paths. See the [website handoff](WEBSITE.md) and [poster and carousel guide](campaigns/README.md).

### New studies

| Catalogue | Drawing | Specimen |
| --- | --- | --- |
| hovr / 010 | Rekha draws short caps, coiled bowls and low pen returns from a Mongolian storybook map. | [Weights](rekha/proof/Weights.png) |
| hovr / 011 | Ritsa uses short heads and tapered exits inspired by Tibetan Uchen and Ume. | [Weights](ritsa/proof/Weights.png) |
| hovr / 012 | Bichig is a vertical Mongolian brush hand with traditional figures and contextual joins. | [Vertical proof](bichig/proof/vertical.png) |
| hovr / 013 | Hovr Relay cuts unequal bevels into the bowls of a narrow grotesque. | [Styles](relay/proof.png) |
| hovr / 014 | Hovr Datum uses wide, almost square counters and a stepped Q tail. | [Styles](datum/proof.png) |
| hovr / 015 | Hovr Folio brings almond dots and a curved Ө bar to an editorial serif. | [Styles](folio/proof.png) |
| hovr / 016 | Kitblock turns a square marker into round corners, gloss cuts and swashes. | [Marker settings](kitblock/proof/Marker.png) |

The seven names are working names. Keep these studies in review until print proofs, spacing, language and names have been approved. Rekha and Ritsa encode Latin and Cyrillic. They do not typeset Devanagari or Tibetan. Bichig uses traditional Mongolian characters and digits with shared symbols. The [Bichig shaping report](bichig/proof/report.json) accompanies the [vertical reader proof](bichig/proof/index.html). Fluent reader review is outstanding.

## Existing downloads

| Family | Styles | Scripts | Version | Download |
| --- | --- | --- | --- | --- |
| [Dense Display](dense-display/) | 4 weights with italics | Mongolian Cyrillic, Latin | 0.700 | [ZIP](dense-display/DenseDisplay-Family.zip?raw=true) |
| [Hovr Selvedge](selvedge/) | 2 weights with italics | Mongolian Cyrillic, Latin | 0.300 | [ZIP](selvedge/Hovr-Selvedge-0.300.zip?raw=true) |
| [Tethera Mono](tethera-mono/) | 100–800 with italics, variable | Mongolian Cyrillic, Latin | 1.100 | [ZIP](tethera-mono/Tethera-Mono-1.100.zip?raw=true) |
| [Picks Display](picks-display/) | 400–900 with italics, variable | Mongolian Cyrillic, Latin | 1.100 | [ZIP](picks-display/release/Picks-Display.zip?raw=true) |
| [Hovr Novelette](novelette/) | Regular | Mongolian Cyrillic, extended Latin | 0.950 proof | [TTF](novelette/fonts/HovrNovelette-Regular.ttf?raw=true) |
| [Toos, Togloom, Ayan, Khev](pixel/) | 5 weights each | traditional Mongolian, Mongolian Cyrillic, Latin | 0.700 preview | [ZIP](https://github.com/Tsogbat/hovr-type/releases/download/v0.7.0/hovr-type-pixel-v0.7.0.zip) |

## Dense Display

![Dense Display: ӨГЛӨӨНИЙ ҮҮЛ in Black, its weights and italics, and the construction of Ө](illustrations/dense-display.png)

A condensed display family for headlines. The capitals stand tall and narrow, so a long Mongolian line still fits one measure. [More about Dense Display](dense-display/README.md)

## Hovr Selvedge

![Hovr Selvedge: Хөвөө in Italic, the four styles, and the construction of Ү](illustrations/selvedge.png)

A high-contrast display serif with fine, lightly bracketed serifs and an italic that leans into its curves. [More about Hovr Selvedge](selvedge/README.md)

## Tethera Mono

![Tethera Mono: Өгөгдөл in ExtraBold, the eight weights, and the construction of e](illustrations/tethera-mono.png)

The reading cut for Tethera Terminal, adapted from JetBrains Mono. A taller lowercase and a curved l keep l, I and 1 apart when code runs small. A no-ligature NL edition ships alongside. [More about Tethera Mono](tethera-mono/README.md)

## Picks Display

![Picks Display: picks 9.4 in Black, the weights from 400 to 900, and the construction of 9](illustrations/picks-display.png)

Made for Picks and adapted from Geologica: map labels in Bold, scores in Black, with open counters in 6, 8, 9 and Ө for clear figures. [More about Picks Display](picks-display/README.md)

## Hovr Novelette

An original, connected manuscript hand drawn around Mongolian Cyrillic and extended to Latin. Its pen strokes change at the start, middle and end of each word. [Specimens and source](novelette/README.md)

## Pixel collection

![Toos, Togloom, Ayan and Khev, each with its weights and a vertical line of traditional Mongolian](illustrations/pixel.png)

8-bit game lettering through traditional Mongolian, Mongolian Cyrillic and Latin. The four families share one grid. Toos is drawn around vertical Mongolian, Togloom is for game titles and scoreboards, Ayan for compact interfaces, and Khev for manuals, posters and headlines. [More about the pixel collection](pixel/README.md)

## Repository

Each family keeps its fonts, editable sources, build script, read-me and licence in its own folder:

```
dense-display/   Dense Display: fonts/, source/ UFOs, build.py, release.py
selvedge/        Hovr Selvedge: fonts/, source/ (Python masters and UFOs)
tethera-mono/    Tethera Mono: fonts/, upstream/ masters, build.py
picks-display/   Picks Display: release/, source/ Geologica, build.py
novelette/       Hovr Novelette: fonts/, pen paths in sources/, proof/
pixel/           Toos, Togloom, Ayan, Khev: sources/ pixel maps, proofs/
script-tools/    Shared drawing and test tools for Rekha, Ritsa and Kitblock
text-tools/      Production scripts for Hovr Relay, Hovr Datum and Hovr Folio
campaigns/       Catalogue checks and editable social proofs
illustrations/   The images in these read-mes, rendered from the font files
```

The build steps for each family are in its read-me. To redraw the illustrations, install fontTools, HarfBuzz (for `hb-view` and `hb-shape`) and Chrome, then run `python illustrations/build.py`. Set `HOVR_CHROME` if Chrome is not in the usual macOS place. Every specimen is set in the family it names, the construction drawings are traced from the font outlines, and the traditional Mongolian is shaped by HarfBuzz from the font file.

## License

All fonts and their sources are licensed under the SIL Open Font License 1.1. Each family folder carries its own `OFL.txt` with its copyright notice. Dense Display and Hovr Selvedge reserve their font names. Tethera Mono and Picks Display keep the JetBrains Mono and Geologica copyrights alongside the hovr.type modifications.

Bichig adapts Noto Sans Mongolian. Hovr Relay, Hovr Datum and Hovr Folio adapt Roboto, Inter and Noto Serif Display respectively. Those families include their upstream notices. Rekha, Ritsa and Kitblock share components with Hovr Novelette. See each family folder for its build notes and full credits.
