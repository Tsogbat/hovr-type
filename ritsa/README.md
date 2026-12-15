# hovr / 011 · Ritsa

**hovr.type · design proof 0.100 · [SIL Open Font License 1.1](OFL.txt)**

In Ritsa the pen touches down with a broad, sloping edge and lifts to a point. Each capital has its own short strokes at the top. The lowercase moves more freely, with a long return in **у**, a diamond dot over **i** and a tight turn into the tail of **a**. In **Өө** the bar rises slightly with the pen.

The visual references are the headed and headless qualities of [Tibetan Uchen and Ume](https://www.unicode.org/versions/Unicode17.0.0/UnicodeStandard-17.0.pdf#page=673). Ritsa types Latin and Cyrillic, including Mongolian Cyrillic. Its character set has no Tibetan glyphs or stacking.

![Ritsa, nine weights in Latin and Mongolian Cyrillic](proof/Weights.png)

[Thin](proof/Thin.png) · [Regular](proof/Regular.png) · [Black](proof/Black.png) · [Font files](fonts/) · [Web styles](fonts.css)

Nine upright cuts from Thin 100 to Black 900, each in desktop TTF and web WOFF2. Each cut contains 585 mapped characters and 637 glyphs. Figures are tabular by default. Use proportional figures for text. The 48 ligatures, complete figure set, supported characters and tests are documented in the [source guide](../script-tools/README.md) and [build report](tests.json).

Edit [Ritsa’s pen paths](../script-tools/ritsa.txt) or the [build script](../script-tools/build.py). Before release, inspect the hairline exits in Thin and the tight curves of Black in print, and review word spacing with a Mongolian reader.
