# Hovr Datum

hovr.type · hovr / 014 · design proof 0.100

A wide neo-grotesque for tables, index lines and large titles. The rounded squares in О and Ө have broad flats that line up in a column. The crossbar of ө is level. The Q turns through a right angle below the line and the dots become short horizontal bars.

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

The Inter masters are pinned at optical size 26. Datum widens the measure and lowers the x-height slightly. This family adapts [Inter](https://github.com/google/fonts/tree/main/ofl/inter) under the [SIL Open Font License 1.1](OFL.txt). The source fonts, their [original license](upstream/OFL.txt) and the editable [build and test scripts](../text-tools/) are included.

- `Inter-Italic[opsz,wght].ttf` as [Inter-Italic.ttf](upstream/Inter-Italic.ttf)
- `Inter[opsz,wght].ttf` as [Inter.ttf](upstream/Inter.ttf)
