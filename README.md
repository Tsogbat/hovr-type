# hovr.type

![hovr.type: Dense Display on an ultramarine band, Tethera Mono, Hovr Selvedge, Toos, Picks Display and a vertical line of traditional Mongolian](illustrations/hovr-type.png)

Open-source typefaces from a Mongolian type foundry, for traditional Mongolian, Mongolian Cyrillic and Latin. Every family in this repository is free to use, modify and share under the [SIL Open Font License 1.1](OFL.txt).

![The collection: each of the eight families set in its own face](illustrations/collection.png)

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
illustrations/   The images in these read-mes, rendered from the font files
```

The build steps for each family are in its read-me. To redraw the illustrations, install fontTools, HarfBuzz (for `hb-view` and `hb-shape`) and Chrome, then run `python illustrations/build.py`. Set `HOVR_CHROME` if Chrome is not in the usual macOS place. Every specimen is set in the family it names, the construction drawings are traced from the font outlines, and the traditional Mongolian is shaped by HarfBuzz from the font file.

## License

All fonts and their sources are licensed under the SIL Open Font License 1.1. Each family folder carries its own `OFL.txt` with its copyright notice. Dense Display and Hovr Selvedge reserve their font names. Tethera Mono and Picks Display keep the JetBrains Mono and Geologica copyrights alongside the hovr.type modifications.
