# Picks Display

[hovr.type · hovr / 005](../README.md#catalogue)

A display family made for Picks, adapted from Geologica 1.010 by Sindre Bremnes and Frode Helland. Map labels are set in Bold and scores in Black. Version 1.100.

![Picks Display from Regular to Black with its italics](../illustrations/picks-display.png)

[Download Picks Display 1.100](release/Picks-Display.zip?raw=true) · [Specimen](release/Specimen.html) · [SIL Open Font License 1.1](OFL.txt)

## Fonts

| Weight | Use | Tracking |
| --- | --- | --- |
| Regular 400 | Place descriptions, menus and captions | normal |
| Bold 700 | Map labels and small display text | normal |
| ExtraBold 800 | Place names and headlines | −0.02em |
| Black 900 | Scores and posters | −0.04em |

Every weight has a matching italic, with Geologica's 12-degree slant and cursive forms, including the single-storey a.

- **Desktop:** install the eight TTFs in `release/Desktop`, or the two variable TTFs in `release/Variable` for apps with a weight slider (400–900). Install one format at a time.
- **Web:** link `release/Web/PicksDisplay.css` and keep both WOFF2 files beside it.

The custom decimal, the footed 1 and open counters in 6, 8, 9, Ө and ө keep scores clear at display weights. Use tabular figures (`tnum`) for changing scores and ranking columns.

## OpenType features

Standard ligatures (`liga`) join **fi, fl, ff, ffi, ffl**. Discretionary ligatures (`dlig`) turn these shortcuts into symbols. On the web, set `font-variant-ligatures: discretionary-ligatures` on the selection.

| Shortcut | Symbol | Shortcut | Symbol | Shortcut | Symbol |
| --- | --- | --- | --- | --- | --- |
| `->` | right arrow | `<-` | left arrow | `<->` | two-way arrow |
| `<=` | less or equal | `>=` | greater or equal | `!=` | unequal |
| `~=` | approximately | `+/-` | plus or minus | `...` | ellipsis |
| `:pin:` | place marker | `:open:` | open-now dot | `:rank:` | ranking bars |

## Build

`source/` holds the unmodified Geologica variable font and its licence. With fonttools and brotli installed, run `python build.py` in this directory to rebuild everything in `release/`, then `python verify.py` to check the result. `symbols.py` draws the Picks symbols.

## License

SIL Open Font License 1.1. The Geologisk and Geologica copyrights and the Picks Display modification notice are in [OFL.txt](OFL.txt).
