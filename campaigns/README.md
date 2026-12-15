# Poster editions

[See all sixteen covers](covers.jpg) · [Register](../catalogue.json) · [Image plates and prompts](plates/README.md)

Choose a subject that belongs to the letterform. Ayan sits in the reeds of a pixel pond. Selvedge catches on a torn thread. Tethera Mono builds the moon out of punctuation. A good first image leaves room for a second discovery when someone reads the letters.

Give the sequence its own rhythm. Drawings, overprints, negative space, scans and optical distortions can all carry the type. Each page should stand alone as a print. Let the last page complete its story. Technical weights, symbol sheets and coverage lists live with the family proofs.

The artwork carries the design alone. Keep foundry logos, catalogue codes, licence information, progress counters, feature labels and repeating headers or footers outside the image. Family names can become the central piece of lettering. Use the brand, exact catalogue ID and full family name separately in captions, metadata and site navigation.

Keep the original type. Shape the run with the actual font before any decorative transformations. Preserve the counter of Ө, the branch of Ү and the pen joins of Bichig. Read the full line from a phone. Compare every page across families to catch repeated layouts, awkward crops and type lost in an image.

## Source

The owner's IMG_6650.HEIC suggested the contrast between dense black plates, a saturated red field and a displaced alphabet. Pinterest's [specimen compositions](https://guide.pinterest.com/design/gen-z-font-trends/) and [bubble lettering](https://guide.pinterest.com/design/best-canva-bubble-fonts/) informed scale and silhouette checks. Rekha’s lettering follows the map in the owner's IMG_6610.HEIC. The reference images are excluded. Six original imagegen backgrounds are included separately from the type. The other art comes from local drawing code.

| Studio files | Editions | Method |
| --- | --- | --- |
| [pixels.py](pixels.py) | 001, 006–008 | Dither, reflective lettering, illustrated pond and woven patterns |
| [press.py](press.py) | 003, 004, 013, 014 | Sound waves, folded type, speed and spatial lettering |
| [editions.py](editions.py) | 005, 009 | Fruit illustrations and engraved correspondence |
| [atelier.py](atelier.py) | 002, 010–012, 015, 016 | Organza, a storybook map, blue snow, ink, flowers and chrome |

## Production

Install [requirements.txt](requirements.txt) with RAQM-enabled Pillow. Run from the monorepo root.

```sh
python campaigns/catalogue.py
python campaigns/render.py
python campaigns/review.py
python campaigns/book.py
```

Pass numbers such as `10 16` to render.py to re-export just those editions. The current set contains five 1080 × 1350 PNGs per family with Mongolian captions and image descriptions. Output goes to the local out/ folder. The proof pack covers the seven new families. Use the static files or the variable Bichig, choosing one version of Bichig for installation.

For the next family append to [catalogue.json](../catalogue.json), run `python campaigns/catalogue.py --write`, author a caption in art.py and register its own drawing function in render.py. Start with an original composition and write the alt text alongside the drawing. Check the licence, actual glyphs, language, release status and permissions before publication. Seek fluent reader review for vertical Mongolian. The owner reviews and posts manually through @hovr.type with @hovr.magazine and @hovr.studio as collaborators. Social post numbers are independent of family catalogue IDs.
