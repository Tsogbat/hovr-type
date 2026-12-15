# hovr / 016 · Kitblock

**hovr.type · design proof 0.110 · [SIL Open Font License 1.1](OFL.txt)**

Kitblock starts with a square marker and the quick upward kick of a tag. The bowls of **О**, **Ө** and **a** have soft shoulders and a square pocket of air. A fast return under **K** and a raised tip on **F** break the grid. The marker flattens as it gets heavier so both counters of **Өө** stay open in Black.

![Kitblock Black in four settings with optional highlights and swashes](proof/Marker.png)

### Two ways to change the ink

| OpenType feature | Result |
| --- | --- |
| `ss01` | A glint and a round bead cut out of the upper left of the letter. |
| `swsh` | A flick under the end of a word when the last letter has a swash. Leave room below the line. |

Try **Kitblock** or **Өндөр** in Black. These settings can be combined. The effects apply to the core letters and digits. Ligatures and extended accented forms have their own outlines. For a continuous run of highlights, turn off standard and discretionary ligatures.

```css
@import url("./fonts.css");

.tag {
  font-family: "Kitblock", sans-serif;
  font-weight: 900;
  font-feature-settings: "ss01" 1, "swsh" 1;
  line-height: 1.25;
}
```

### Drawings and coverage

[All nine weights](proof/Weights.png) · [Thin](proof/Thin.png) · [Regular](proof/Regular.png) · [Black](proof/Black.png) · [Desktop and web files](fonts/) · [Coverage report](tests.json)

Each static weight from Thin 100 through Black 900 contains 585 mapped characters and 837 glyphs. Latin, Mongolian Cyrillic, lining digits, currency signs including ₮, math signs, punctuation and geometric symbols are included. Tabular figures are the default. Use `pnum` for proportional figures. The [shared production guide](../script-tools/README.md) lists all 48 ligature sequences and the supported number features.

Edit the [letter and numeral paths](paths.txt) and [marker, pressure, glints and flicks](make.py). The family uses the foundry's shared [font builder](../script-tools/build.py), [OpenType features](../script-tools/features.py) and some of Novelette’s punctuation and accent paths. These sources are under the SIL OFL.

From the repository root, install the [shared dependencies](../script-tools/requirements.txt), HarfBuzz's hb-shape command and a RAQM-enabled Pillow, then run

```sh
python kitblock/make.py
python kitblock/check.py
python kitblock/tags.py
```

The checks compare TTF and WOFF2 metadata, character maps and widths, shape all ligatures, exercise the two display options, and verify that counters remain open across the weights. Before release, inspect the smallest counters in Black on a printed poster and review Cyrillic spacing with a Mongolian reader.

### Provenance

Fat Kat was a visual reference for the rounded graffiti direction. The letter and numeral drawings in [paths.txt](paths.txt) are original work for Kitblock.
