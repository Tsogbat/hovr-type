# Two display families from hovr.type

[hovr / 010 · Rekha](../rekha/) and [hovr / 011 · Ritsa](../ritsa/) have separate editable drawings. Each line of the text masters begins with a character. Coordinates use a 1,000-unit em. The baseline is at 0. The main strokes of the lowercase and caps rise to 470 and 638.

| Path | Action |
| --- | --- |
| M, L, C | Move, straight stroke, cubic curve |
| S | Start a pull with a tapered exit |
| V | Draw a stem at x, optionally supplying the top and bottom |
| D | Stamp a diamond at x, y |
| H | Cut a short header at x, y |
| U, N | Rekha’s light top stroke and its connecting stroke |

Shared components, marks and pressure are editable in [build.py](build.py) and [features.py](features.py). The curves for core letters and digits were drawn for these families. The path reader, final contour pen and some punctuation and mark paths come from the foundry’s [Novelette sources](../novelette/sources/) under the [SIL OFL](../OFL.txt). Build from this repository to keep those dependencies available. The proofs use Tethera Mono for small labels.

## Build and check

From the repository root, use Python 3.11 or later with the packages in [requirements.txt](requirements.txt) and HarfBuzz’s hb-shape executable. The proof renderer requires Pillow with RAQM support.

```sh
python script-tools/build.py
python script-tools/verify.py
python script-tools/screen.py
```

Use `--families Rekha --weights 400 700` with build.py to work on individual masters. Rerun the full build before generating reports. The verifier checks coverage, style names, independent weight progression, mark placement, ligature substitution, kerning, numerals, fractions and desktop/web parity. It writes each family's tests.json and fonts.css. Run `node script-tools/browser.cjs` with puppeteer-core and a local Chromium installation for browser acceptance. HOVR_CHROME and HOVR_PUPPETEER may point to local installations.

[hovr / 016 · Kitblock](../kitblock/) shares the character inventory and export code. Its marker, alternates and build commands live in its own directory. The browser check covers all three families.

## OpenType

The families cover printable ASCII, Latin-1, Latin Extended-A, U+0400–045F and Mongolian Өө and Үү. Other characters include ₮, $, €, ₽, ₿, ₹, currency signs, arrows, geometric symbols, typographic punctuation, arithmetic and 19 vulgar fractions. The [test report](../rekha/tests.json) records the core coverage checks. The font cmap lists the full character set.

- Standard ligatures (`liga`) include **ffi ffl ffj ff fi fl ft fj tt**.
- Discretionary ligatures (`dlig`) include **st ct fb fh fk oo ОО sp sk rt ri ll ss th ch ck ti tr ſt Th ST OO ӨӨ ҮҮ ТТ ЛЛ ст от пр тр тт лл оо өө үү уу аа ээ нг**.
- Digits 0–9 align in columns. Use `pnum` for proportional spacing, `frac` for supported fractions, `sups` for superscripts and `subs` for subscripts.
- `ccmp`, `mark` and `mkmk` handle combining marks. Both families include GDEF ligature carets and 172 pair adjustments in `kern`.

Both are display proofs. The weight range consists of nine static upright cuts. The designs have no italic or variable files. The catalogue numbers identify the families and stay independent of the internal font names and build version.
