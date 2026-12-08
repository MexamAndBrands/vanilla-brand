"""Build every Origin Vanilla logo file from one set of measurements.

Writes SVGs (lettering converted to outlines, so no font is needed to view
them) and transparent PNGs into images/logo/.

Needs: Python 3, fontTools, Pillow, Node with Playwright (for PNG export),
and the Tenor Sans font file (SIL Open Font License):
  https://github.com/google/fonts/tree/main/ofl/tenorsans

Usage:
  python3 brand/tools/build_logo.py path/to/TenorSans-Regular.ttf
"""
import json, math, os, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'images', 'logo')

# ---- Brand colours ---------------------------------------------------------
CACAO, VAINILLA, CANELA, MIEL = '#582725', '#fce9d0', '#b16b21', '#ebb137'
BLACK, WHITE = '#000000', '#ffffff'

# ---- Mark geometry (1 module = pill width = 20 units) ----------------------
U = 20
RX, RY = 1.125 * U, 0.5 * U            # pill: 2.25 x 1 modules
R_IN, R_OUT = 2.75 * U, 5.05 * U        # ring radii to pill centres
A_IN, A_OUT, TILT = 15, 8, 20           # degrees
ARMS = [30, 90, 150, 210, 270, 330]
OUTER_ARMS = [30, 90, 150, 210, 330]    # the 270 degree arm stays open
PILL_LEN = 2 * RX                       # clear space and lockup gap


def pills():
    p = [(R_IN, a + s * A_IN, a + s * TILT) for a in ARMS for s in (-1, 1)]
    p += [(R_OUT, a + s * A_OUT, a - s * TILT) for a in OUTER_ARMS for s in (-1, 1)]
    return p


def mark_bbox():
    xs, ys = [], []
    for r, p, t in pills():
        cx, cy = r * math.cos(math.radians(p)), -r * math.sin(math.radians(p))
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        for k in range(720):
            a = k * math.pi / 360
            u, v = RX * math.cos(a), RY * math.sin(a)
            xs.append(cx + u * c - v * s)
            ys.append(cy - (u * s + v * c))
    return min(xs), min(ys), max(xs), max(ys)


MX0, MY0, MX1, MY1 = mark_bbox()
MW, MH = MX1 - MX0, MY1 - MY0


def f(n):
    return f'{n:.2f}'.rstrip('0').rstrip('.')


def mark_elements(dx=0.0, dy=0.0, k=1.0):
    """Ellipses for the mark, its bbox top-left placed at (dx, dy), scaled by k."""
    out = []
    for r, p, t in pills():
        cx = (r * math.cos(math.radians(p)) - MX0) * k + dx
        cy = (-r * math.sin(math.radians(p)) - MY0) * k + dy
        out.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(RX * k)}" ry="{f(RY * k)}" '
                   f'transform="rotate({f(-t)} {f(cx)} {f(cy)})"/>')
    return '\n'.join(out)


# ---- Wordmark --------------------------------------------------------------
TRACK = 0.08  # +80 tracking, in em


class Wordmark:
    def __init__(self, ttf):
        from fontTools.ttLib import TTFont   # imported here so the geometry can be reused without it
        self.font = TTFont(ttf)
        self.gs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        self.upm = self.font['head'].unitsPerEm
        self.cap = self.font['OS/2'].sCapHeight

    def word(self, text, size, x, baseline):
        """Path data for text at font size `size` (px), starting at x. Returns (d, end_x)."""
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.pens.transformPen import TransformPen
        k = size / self.upm
        pen = SVGPathPen(self.gs)
        for i, ch in enumerate(text):
            g = self.cmap[ord(ch)]
            TransformPen_ = TransformPen(pen, (k, 0, 0, -k, x, baseline))
            self.gs[g].draw(TransformPen_)
            x += self.gs[g].width * k + (TRACK * size if i < len(text) - 1 else 0)
        return pen.getCommands(), x

    def ink_left(self, ch, size):
        from fontTools.pens.boundsPen import BoundsPen
        bp = BoundsPen(self.gs)
        self.gs[self.cmap[ord(ch)]].draw(bp)
        return bp.bounds[0] * size / self.upm

    def width(self, text, size):
        k = size / self.upm
        w = sum(self.gs[self.cmap[ord(c)]].width * k for c in text)
        return w + TRACK * size * (len(text) - 1)

    def space(self, size):
        return self.gs[self.cmap[32]].width * size / self.upm + 2 * TRACK * size

    def line(self, size, x, baseline, c1, c2):
        """'ORIGIN VANILLA' with VANILLA in its own colour. Returns (svg, width)."""
        x -= self.ink_left('O', size)
        d1, x = self.word('ORIGIN', size, x, baseline)
        x += self.space(size)
        d2, x = self.word('VANILLA', size, x, baseline)
        return (f'<path fill="{c1}" d="{d1}"/>\n<path fill="{c2}" d="{d2}"/>', x)

    def line_width(self, size):
        return (self.width('ORIGIN', size) + self.space(size) + self.width('VANILLA', size)
                - self.ink_left('O', size))


# ---- Colourways ------------------------------------------------------------
# name: (mark, ORIGIN, VANILLA, intended background)
WAYS = {
    'primary':  (CACAO, CACAO, CANELA, 'light grounds, Vainilla or white'),
    'reversed': (VAINILLA, VAINILLA, MIEL, 'dark grounds, Cacao or black'),
    'black':    (BLACK, BLACK, BLACK, 'one-colour print on light grounds'),
    'white':    (WHITE, WHITE, WHITE, 'one-colour print on dark grounds'),
}
MARK_COLOURS = {'cacao': CACAO, 'vainilla': VAINILLA, 'canela': CANELA, 'miel': MIEL,
                'black': BLACK, 'white': WHITE}


def svg_doc(w, h, body, label, bg=None):
    rect = f'<rect width="{f(w)}" height="{f(h)}" fill="{bg}"/>\n' if bg else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" '
            f'width="{f(w)}" height="{f(h)}" role="img" aria-label="{label}">\n'
            f'<title>{label}</title>\n{rect}{body}\n</svg>\n')


def build_mark(fill, bg=None, pad=PILL_LEN):
    """Mark on a square artboard with one pill length of clear space."""
    side = max(MW, MH) + 2 * pad
    dx, dy = (side - MW) / 2, (side - MH) / 2
    body = f'<g fill="{fill}">\n{mark_elements(dx, dy)}\n</g>'
    return svg_doc(side, side, body, 'Origin Vanilla', bg), side, side


def build_horizontal(wm, way):
    m, c1, c2, _ = WAYS[way]
    H = MH                                   # mark height sets the scale
    cap = 0.37 * H                           # cap height of the lettering
    size = cap / wm.cap * wm.upm
    gap = PILL_LEN
    pad = PILL_LEN
    text_w = wm.line_width(size)
    w = pad + MW + gap + text_w + pad
    h = pad + H + pad
    baseline = pad + H / 2 + cap / 2
    text, _ = wm.line(size, pad + MW + gap, baseline, c1, c2)
    body = f'<g fill="{m}">\n{mark_elements(pad, pad)}\n</g>\n{text}'
    return svg_doc(w, h, body, 'Origin Vanilla'), w, h


def build_stacked(wm, way):
    m, c1, c2, _ = WAYS[way]
    H = MH
    cap = 0.21 * H
    size = cap / wm.cap * wm.upm
    gap = PILL_LEN
    pad = PILL_LEN
    text_w = wm.line_width(size)
    inner_w = max(MW, text_w)
    w = pad + inner_w + pad
    h = pad + H + gap + cap + pad
    mx = (w - MW) / 2
    text, _ = wm.line(size, (w - text_w) / 2, pad + H + gap + cap, c1, c2)
    body = f'<g fill="{m}">\n{mark_elements(mx, pad)}\n</g>\n{text}'
    return svg_doc(w, h, body, 'Origin Vanilla'), w, h


def build_favicon(rounded=True):
    """Vainilla mark on a Cacao tile, tight padding for small sizes."""
    side = 256
    pad = 26
    k = (side - 2 * pad) / max(MW, MH)
    dx, dy = (side - MW * k) / 2, (side - MH * k) / 2
    r = 48 if rounded else 0
    body = (f'<rect width="{side}" height="{side}" rx="{r}" fill="{CACAO}"/>\n'
            f'<g fill="{VAINILLA}">\n{mark_elements(dx, dy, k)}\n</g>')
    return svg_doc(side, side, body, 'Origin Vanilla'), side, side


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as fh:
        fh.write(text)
    return path


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    wm = Wordmark(sys.argv[1])
    renders = []   # (svg path, png path, pixel width)

    for name, fill in MARK_COLOURS.items():
        svg, w, h = build_mark(fill)
        p = write(f'svg/mark/origin-vanilla-mark-{name}.svg', svg)
        for px in (512, 1024, 2048):
            renders.append((p, os.path.join(OUT, f'png/mark/origin-vanilla-mark-{name}-{px}.png'), px))
    svg, w, h = build_mark(WHITE, BLACK)
    p = write('svg/mark/origin-vanilla-mark-white-on-black.svg', svg)
    renders.append((p, os.path.join(OUT, 'png/mark/origin-vanilla-mark-white-on-black-1024.png'), 1024))

    for way in WAYS:
        svg, w, h = build_horizontal(wm, way)
        p = write(f'svg/horizontal/origin-vanilla-horizontal-{way}.svg', svg)
        for px in (1200, 2400):
            renders.append((p, os.path.join(OUT, f'png/horizontal/origin-vanilla-horizontal-{way}-{px}.png'), px))
        svg, w, h = build_stacked(wm, way)
        p = write(f'svg/stacked/origin-vanilla-stacked-{way}.svg', svg)
        for px in (800, 1600):
            renders.append((p, os.path.join(OUT, f'png/stacked/origin-vanilla-stacked-{way}-{px}.png'), px))

    svg, *_ = build_favicon()
    p = write('favicon/favicon.svg', svg)
    for px, name in ((32, 'favicon-32.png'), (192, 'icon-192.png'), (512, 'icon-512.png')):
        renders.append((p, os.path.join(OUT, 'favicon', name), px))
    svg, *_ = build_favicon(rounded=False)   # iOS rounds the corners itself
    p = write('favicon/apple-touch-icon-source.svg', svg)
    renders.append((p, os.path.join(OUT, 'favicon', 'apple-touch-icon.png'), 180))

    render_pngs(renders)

    from PIL import Image
    ico = Image.open(os.path.join(OUT, 'favicon', 'icon-192.png'))
    ico.save(os.path.join(OUT, 'favicon', 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    os.remove(os.path.join(OUT, 'favicon', 'apple-touch-icon-source.svg'))
    print(f'Wrote {len(renders)} PNGs and their SVGs under {OUT}')


RENDER_JS = r"""
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage();
  for (const [svgPath, pngPath, px] of jobs) {
    const svg = fs.readFileSync(svgPath, 'utf8');
    const m = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
    const w = px, h = Math.round(px * (+m[2]) / (+m[1]));
    await page.setViewportSize({width: w, height: h});
    const sized = svg.replace(/width="[\d.]+" height="[\d.]+"/, `width="${w}" height="${h}"`);
    await page.setContent(`<html><body style="margin:0;background:transparent">${sized}</body></html>`);
    fs.mkdirSync(require('path').dirname(pngPath), {recursive: true});
    await page.screenshot({path: pngPath, omitBackground: true, clip: {x: 0, y: 0, width: w, height: h}});
  }
  await browser.close();
})();
"""


def render_pngs(jobs):
    with tempfile.TemporaryDirectory() as d:
        jp, sp = os.path.join(d, 'jobs.json'), os.path.join(d, 'render.js')
        with open(jp, 'w') as fh:
            json.dump(jobs, fh)
        with open(sp, 'w') as fh:
            fh.write(RENDER_JS)
        subprocess.run(['node', sp, jp], check=True)


if __name__ == '__main__':
    main()
