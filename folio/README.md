# Hovr Folio

hovr.type · hovr / 015 · design proof 0.100

An editorial serif for a masthead, opening spread or pull quote. A small lowercase under tall capitals leaves room for a pointed ink drop above the i. The bar in Ө rises like a fine pen stroke and Q trails below the line. Check the hairlines at the intended print size.

![Weight and shaping proof](proof.png)

## Files and coverage

[18 static TrueType cuts](fonts/) span Thin to Black, 100 through 900 by hundreds. Each weight includes an italic. Install these files for review. The masters in `upstream/` belong to the source family.

All cuts include Latin, Mongolian Cyrillic with Ө ө Ү ү, decimal figures, punctuation, mathematical symbols, arrows and currency signs including ₮.

| Feature | Verified combinations |
| --- | --- |
| Standard ligatures, liga | ff fi fl ffi ffl |
| Discretionary ligatures, dlig | st ct ft tt fj fb fh fk Th OO oo ОО оо ӨӨ өө ҮҮ үү ТТ |

Discretionary joins are intended for short titles and can be enabled with `font-variant-ligatures: common-ligatures discretionary-ligatures`. The standard ligatures follow the language settings of the text. [Per-cut checks and hashes](tests.json) record the exact tested sets.

## Sources

The Noto Serif Display masters are set at width 89. Folio lowers the x-height by 50 units per em, tilts the upper flags on upright stems and introduces narrow, high-contrast bowls. This family adapts [Noto Serif Display](https://github.com/google/fonts/tree/main/ofl/notoserifdisplay) under the [SIL Open Font License 1.1](OFL.txt). The source fonts, their [original license](upstream/OFL.txt) and the editable [build and test scripts](../text-tools/) are included.

- `NotoSerifDisplay-Italic[wdth,wght].ttf` as [NotoSerifDisplay-Italic.ttf](upstream/NotoSerifDisplay-Italic.ttf)
- `NotoSerifDisplay[wdth,wght].ttf` as [NotoSerifDisplay.ttf](upstream/NotoSerifDisplay.ttf)
