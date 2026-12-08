# Origin Vanilla logo files

The full guidelines (construction, colour, clear space, minimum sizes, misuse) are in
[`brand/logo.html`](../../brand/logo.html).

## Which file to use

| You need | Use |
| --- | --- |
| Website, anything that scales | `svg/` |
| Word, PowerPoint, Canva, social posts, email | `png/` (transparent background) |
| Browser tab and home-screen icons | `favicon/` |

- **mark**: the bloom on its own. Colours: `cacao`, `vainilla`, `canela`, `miel`, `black`, `white`, and `white-on-black` as originally supplied.
- **horizontal**: the bloom with ORIGIN VANILLA beside it.
- **stacked**: the bloom with ORIGIN VANILLA underneath.

Lockup colourways:

| Name | Colours | Use on |
| --- | --- | --- |
| `primary` | Cacao, VANILLA in Canela | Vainilla or white backgrounds |
| `reversed` | Vainilla, VANILLA in Miel | Cacao or black backgrounds |
| `black` | All black | One-colour print, light backgrounds |
| `white` | All white | One-colour print, dark backgrounds |

PNG file names end in their width in pixels. Every file already includes one pill length of clear space
around the logo, so place it edge to edge without adding padding.

The lettering in the SVGs is converted to outlines, so the files look right without Tenor Sans installed.

## Favicons

```html
<link rel="icon" href="images/logo/favicon/favicon.ico" sizes="32x32">
<link rel="icon" href="images/logo/favicon/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="images/logo/favicon/apple-touch-icon.png">
```

## Rebuilding

Every file is generated from the same measurements by `brand/tools/build_logo.py`
(needs fontTools, Pillow, Node with Playwright, and the Tenor Sans font file):

```bash
python3 brand/tools/build_logo.py path/to/TenorSans-Regular.ttf
```
