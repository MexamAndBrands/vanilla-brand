"""Build the Origin Vanilla bloom pattern from the logo's own measurements.

The pattern is one rectangular repeat tile. Laid edge to edge (CSS
background-repeat, Illustrator/Figma pattern swatch, a printer's step and
repeat) it fills any area with no visible seams.

Writes into images/patterns/:
  svg/origin-vanilla-pattern-<colourway>.svg    one tile, the master
  png/origin-vanilla-pattern-<colourway>-<px>.png    one tile, for Canva, Word, etc.
  png/origin-vanilla-pattern-<colourway>-swatch.png  a 2400 px wide field, for previews
and into brand/boards/:
  origin-vanilla-pattern-board-<colourway>.svg/.png  presentation board, logo beside pattern

Needs: Python 3, Node with Playwright (for PNG export). No font needed.

Usage:
  python3 brand/tools/build_pattern.py
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from build_logo import (U, RX, RY, R_IN, R_OUT, A_IN, A_OUT, TILT, ARMS, OUTER_ARMS,   # noqa: E402
                        CACAO, VAINILLA, CANELA, MIEL, f, render_pngs)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'images', 'patterns')
BOARDS = os.path.join(ROOT, 'brand', 'boards')

# ---- Repeat (in logo units; 1 module = pill width = 20 units) --------------
# Blooms sit on a centred rectangular grid: one in each corner of the tile and
# one in the middle. The outer pairs of each bloom tuck into the gaps between
# its neighbours, so the field reads as one lace rather than separate stamps.
STEP_X = 12 * U        # column to column
STEP_Y = 10.5 * U      # bloom to bloom down one column; the next column is offset by half
TILE_W, TILE_H = 2 * STEP_X, STEP_Y


def bloom_pills():
    """(radius, position angle, tilt, colour slot) for every pill of the mark.

    Exactly the logo, open arm included: in the repeat, the top pair of the
    bloom below fills that gap, so the column reads as one continuous vine.
    """
    p = [(R_IN, a + s * A_IN, a + s * TILT, i % 2)
         for i, (a, s) in enumerate((a, s) for a in ARMS for s in (-1, 1))]
    p += [(R_OUT, a + s * A_OUT, a - s * TILT, (i + 1) % 2)
          for i, (a, s) in enumerate((a, s) for a in OUTER_ARMS for s in (-1, 1))]
    return p


def lattice():
    """Bloom centres covering the tile and one bloom's reach beyond each edge."""
    pts = []
    for i in range(-1, 2):
        for j in range(-1, 3):
            pts.append((i * TILE_W, j * STEP_Y))                         # column A
            pts.append((i * TILE_W + TILE_W / 2, j * STEP_Y + STEP_Y / 2))  # column B, half a step down
    return pts


def tile_svg(ink1, ink2, ground):
    groups = {0: [], 1: []}
    for bx, by in lattice():
        for r, p, t, slot in bloom_pills():
            cx = bx + r * math.cos(math.radians(p))
            cy = by - r * math.sin(math.radians(p))
            if cx + 2 * RX < 0 or cx - 2 * RX > TILE_W or cy + 2 * RX < 0 or cy - 2 * RX > TILE_H:
                continue
            groups[slot].append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(RX)}" ry="{f(RY)}" '
                                f'transform="rotate({f(-t)} {f(cx)} {f(cy)})"/>')
    body = (f'<rect width="{f(TILE_W)}" height="{f(TILE_H)}" fill="{ground}"/>\n'
            f'<g fill="{ink1}">\n' + '\n'.join(groups[0]) + '\n</g>\n'
            f'<g fill="{ink2}">\n' + '\n'.join(groups[1]) + '\n</g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(TILE_W)} {f(TILE_H)}" '
            f'width="{f(TILE_W)}" height="{f(TILE_H)}">\n{body}\n</svg>\n')


def swatch_svg(tile, cols=5, rows=3):
    """A field of tiles, for previews and presentations."""
    inner = tile.split('\n', 1)[1].rsplit('</svg>', 1)[0]
    uses = ''.join(f'<use href="#t" x="{f(i * TILE_W)}" y="{f(j * TILE_H)}"/>'
                   for i in range(cols) for j in range(rows))
    w, h = cols * TILE_W, rows * TILE_H
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" '
            f'width="{f(w)}" height="{f(h)}"><defs><svg id="t" width="{f(TILE_W)}" height="{f(TILE_H)}" '
            f'viewBox="0 0 {f(TILE_W)} {f(TILE_H)}" overflow="hidden">{inner}</svg></defs>{uses}</svg>\n')


# name: (first ink, second ink, ground, use)
WAYS = {
    'primary':  (CACAO, CANELA, VAINILLA, 'Default. Labels, website, packaging'),
    'reversed': (CANELA, MIEL, CACAO, 'Dark grounds. Footer, gift boxes'),
    'tonal':    ('#f3d6b0', '#ecc99b', VAINILLA, 'Quiet background behind text'),
    'canela':   (VAINILLA, MIEL, CANELA, 'Accent bands, tissue paper, stickers'),
}


# ---- Presentation board ----------------------------------------------------
BOARD_W, BOARD_H = 3840, 2160          # 16:9, 4K
BOARD_SPLIT = 0.375                    # pattern starts at this fraction of the width
BOARD_TILE = 640                       # tile width on the board, px
BOARD_LOGO = 960                       # stacked lockup width (file includes its clear space)
BOARD_LOGO_WAY = {'primary': 'primary', 'tonal': 'primary', 'reversed': 'reversed', 'canela': 'reversed'}


def board_svg(tile, way):
    """Stacked logo centred on the left, the pattern running off the right, top and bottom."""
    import re
    logo = open(os.path.join(ROOT, 'images', 'logo', 'svg', 'stacked',
                             f'origin-vanilla-stacked-{BOARD_LOGO_WAY[way]}.svg')).read()
    lw, lh = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', logo).groups())
    logo_inner = re.sub(r'<title>.*?</title>', '', logo.split('\n', 1)[1].rsplit('</svg>', 1)[0])
    tile_inner = tile.split('\n', 1)[1].rsplit('</svg>', 1)[0]
    k = BOARD_TILE / TILE_W
    tw, th = BOARD_TILE, TILE_H * k
    x0 = BOARD_W * BOARD_SPLIT
    w, h = BOARD_LOGO, BOARD_LOGO * lh / lw
    ground = WAYS[way][2]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {BOARD_W} {BOARD_H}" '
            f'width="{BOARD_W}" height="{BOARD_H}">\n'
            f'<defs><pattern id="bloom" patternUnits="userSpaceOnUse" x="{f(x0 - tw / 4)}" y="0" '
            f'width="{f(tw)}" height="{f(th)}"><svg width="{f(tw)}" height="{f(th)}" '
            f'viewBox="0 0 {f(TILE_W)} {f(TILE_H)}">{tile_inner}</svg></pattern></defs>\n'
            f'<rect width="{BOARD_W}" height="{BOARD_H}" fill="{ground}"/>\n'
            f'<rect x="{f(x0)}" width="{f(BOARD_W - x0)}" height="{BOARD_H}" fill="url(#bloom)"/>\n'
            f'<svg x="{f(x0 / 2 - w / 2)}" y="{f(BOARD_H / 2 - h / 2)}" width="{f(w)}" height="{f(h)}" '
            f'viewBox="0 0 {f(lw)} {f(lh)}">{logo_inner}</svg>\n</svg>\n')


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        fh.write(text)
    return path


def main():
    renders = []
    tmp = []
    for name, (a, b, g, _) in WAYS.items():
        tile = tile_svg(a, b, g)
        p = write(f'svg/origin-vanilla-pattern-{name}.svg', tile)
        for px in (480, 960):
            renders.append((p, os.path.join(OUT, f'png/origin-vanilla-pattern-{name}-{px}.png'), px))
        sp = write(f'.swatch-{name}.svg', swatch_svg(tile))
        tmp.append(sp)
        renders.append((sp, os.path.join(OUT, f'png/origin-vanilla-pattern-{name}-swatch.png'), 2400))
        bp = os.path.join(BOARDS, f'origin-vanilla-pattern-board-{name}.svg')
        os.makedirs(BOARDS, exist_ok=True)
        with open(bp, 'w') as fh:
            fh.write(board_svg(tile, name))
        renders.append((bp, bp[:-4] + '.png', BOARD_W))
    render_pngs(renders)
    for sp in tmp:
        os.remove(sp)
    print(f'Tile {f(TILE_W)} x {f(TILE_H)} units. Wrote {len(WAYS)} SVGs and {len(renders)} PNGs under {OUT}')


if __name__ == '__main__':
    main()
