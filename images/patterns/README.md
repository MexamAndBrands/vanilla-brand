# Origin Vanilla bloom pattern

The logo mark, unchanged, repeated on a half-drop grid. Full rules (scale, colourways, what not to do)
are in the pattern design document, [`brand/pattern.html`](../../brand/pattern.html).

| You need | Use |
| --- | --- |
| Website, Illustrator, Figma, printer files | `svg/origin-vanilla-pattern-<colourway>.svg` (one seamless tile, the master) |
| Canva, Word, PowerPoint | `png/origin-vanilla-pattern-<colourway>-960.png` (tile; set the fill to "tile"/"repeat") |
| A presentation slide, logo beside pattern | `brand/boards/origin-vanilla-pattern-board-<colourway>.png` (3840 × 2160, SVG alongside) |
| A quick preview or mood board | `png/origin-vanilla-pattern-<colourway>-swatch.png` |

Colourways: `primary` (Cacao + Canela on Vainilla), `reversed` (Canela + Miel on Cacao),
`canela` (Vainilla + Miel on Canela), `tonal` (two tints on Vainilla, the only one to put text on).

On the website, add the class `pattern-bloom` (plus `pattern-bloom--reversed`, `--canela` or `--tonal`)
to any element; it is defined in `css/main.css`. The tonal tile also sits, washed out, behind every page (the `body` rule in `css/main.css`).

For print, send the SVG and say "repeat this tile edge to edge, no gaps". Tile width on labels: 40–60 mm.

Rebuild every file from the logo's measurements:

```bash
python3 brand/tools/build_pattern.py
```

`banner-tile.png` and `vanilla-pattern.webp` are older assets still used by the site's `.pattern-band`.
