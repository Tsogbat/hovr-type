# Tethera Mono

[hovr.type · hovr / 003](../README.md#catalogue)

A fixed-pitch typeface by hovr.type for Tethera Terminal. Version 1.100 adapts JetBrains Mono 2.304 by Philipp Nurullin and Konstantin Bulenkov. The fixed 600-unit advance, coding ligatures, language coverage and character variants come from the upstream family.

The text design starts with the rising bar of **e**. The shoulder in **n** builds up slowly and levels off near the right stem. **h**, **m** and **u** repeat that movement. Round letters use a broad curve at the upper left and a tighter turn at the upper right. That construction carries through **o**, **0** and Mongolian **Өө**. Upright **a** has two storeys, while its italic has one. The slash in **0**, horizontal flag on **i** and angled flag on **1** distinguish common identifiers.

Twenty lowercase Latin letters have new outlines. Further drawings cover selected capitals, digits, punctuation, Cyrillic and shell prompt chevrons. The three drawing masters interpolate across 100–800 in both upright and italic.

![Tethera Mono: Өгөгдөл in ExtraBold, the eight weights, and the construction of e](../illustrations/tethera-mono.png)

[Download Tethera Mono 1.100](Tethera-Mono-1.100.zip?raw=true) · [Family specimen](Specimen.png) · [Compare both cuts at terminal sizes](Text-proof.png)

## Choosing files

- **Desktop and IDEs** — Install either the two Tethera Mono variable TTFs or the 16 static TTFs. Choose Tethera Mono in your editor. Enable contextual alternates to show coding ligatures.
- **Terminal and fixed-cell text** — Tethera ships the static Tethera Mono faces and disables coding ligatures. For other applications that lack that control, install Tethera Mono NL. NL has the same drawings and weights, with coding ligature substitutions removed.
- **Web** — Use the WOFF2 upright and italic for your chosen edition. Declare each with its own font-style and with font-weight set to 100 800.
- **Style range** — Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700 and ExtraBold 800. Every weight has a matching italic. Regular and Bold form the usual terminal text and emphasis pair. Medium can give dense text more presence. Light and Thin suit larger specimen settings.

Latin and Mongolian Cyrillic include Өө, Үү and Ёё. The family includes box drawing, block elements and Powerline separators. Other icon sets use the host application's fallback fonts.

## Build

Install the Python dependencies with `python3 -m pip install -r requirements.txt`. Pillow needs libraqm for text shaping. Run `python3 build.py` in this directory. The unmodified upright and italic input masters and their licence are in `upstream/`. The script draws the foundry glyphs at three masters, compiles their variation data, instances all weights and packages the fonts. The build also renders both proof images. The comparison uses the first cut’s Regular face stored in `reference/`. Install the static and variable editions separately to avoid duplicate family/style registrations.

Upstream release and SIL Open Font License 1.1 terms apply to the entire derivative. The upstream copyright and the hovr.type modification notice are included in OFL.txt.

[JetBrains Mono 2.304 source release](https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304)
