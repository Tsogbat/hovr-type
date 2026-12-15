# Hovr Relay

hovr.type · hovr / 013 · design proof 0.100

A narrow grotesque for tickets, route numbers and short headlines. One deep and one shallow bevel turn the O into a cut section of tubing. The same cuts recur in the R, n and 8. Ү holds its two upright tips before it branches. Ө carries a rising bar.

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

The Roboto masters are set at width 78. Relay tightens the horizontal measure and lifts the x-height. This family adapts [Roboto](https://github.com/google/fonts/tree/main/ofl/roboto) under the [SIL Open Font License 1.1](OFL.txt). The source fonts, their [original license](upstream/OFL.txt) and the editable [build and test scripts](../text-tools/) are included.

- `Roboto-Italic[wdth,wght].ttf` as [Roboto-Italic.ttf](upstream/Roboto-Italic.ttf)
- `Roboto[wdth,wght].ttf` as [Roboto.ttf](upstream/Roboto.ttf)
