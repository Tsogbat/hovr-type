# hovr.type reading faces

These scripts build Hovr Relay, Hovr Datum and Hovr Folio from the six unmodified masters in the respective family folders. The family IDs are read from [catalogue.json](../catalogue.json). They appear in the description field of each proof, separate from its installable family, style, PostScript name and version.

Run from the repository root in a Python environment with Pillow's Raqm support.

```sh
python -m pip install -r text-tools/requirements.txt
python text-tools/build.py
python text-tools/test.py
python text-tools/proof.py
```

For a targeted rebuild, run `python text-tools/build.py relay:700 datum:400i folio:100`. Check all cuts again after a change. The optional `node text-tools/browser.cjs` uses a local installation of puppeteer-core and Chrome. Set `HOVR_PUPPETEER` to its absolute module directory and `HOVR_CHROME` to the browser executable if necessary.

- `build.py` sets width, optical size, x-height, metrics, weight, style linkage, names and credit. Each weight starts from a source interpolation. Italics use their own masters.
- `draw.py` constructs outlines. The bowls, counters, shoulders, terminals and figures vary by family. Source outlines carry the balance of each character set.
- `extras.py` adds symbols and ligatures. The inherited OpenType layout is retained alongside the new substitutions.
- `test.py` checks the local binaries and writes `tests.json` with hashes, glyph counts, code point counts, required text and shaped sequences. Tests include kerning, weight, style and separate forms of Ө О Ү У and their lowercase pairs. The ligature checks compare shaping with the feature enabled and disabled.
- `proof.py` generates one per-family proof sheet from those binaries.

Every family uses SIL OFL 1.1. Keep the matching notices in its folder when distributing fonts. The shared build scripts carry the repository's OFL terms.

These proofs still need reader feedback, text-size and print testing, a pass on difficult spacing and accent combinations, and final name approval. Coverage beyond the tested repertoires varies with the upstream project. No traditional Mongolian shaping is claimed for these three families.
