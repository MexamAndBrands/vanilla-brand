"""Put the mock-up labels on the product photos, and colour the white packaging.

Reads   images/product-images/<photo>.png    the blank-label product photos
        images/hero-images/all-products.jpg  the line-up on the home page
        brand/mockup-labels/<id>.png         the flat labels (export_mockup_labels.js)
Writes  images/product-images/labelled/<id>.webp
        images/hero-images/all-products-labelled.webp, @2x.webp and .jpg

Each label (front and back) is wrapped round a cylinder the width of its
container in the photo, front to the camera, and the photo's own light across
the blank label is multiplied back in. Bean tubes take theirs turned a
quarter, text running up the tube, as the label document sets out.
White packaging (the aluminium sleeve, the squeeze tube, the white cap) is
recoloured Cacao oscuro #3f1b19, the website footer, keeping its light and shade.

    python3 brand/tools/label_product_photos.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
LABELS = ROOT / "brand" / "mockup-labels"
WORK = 3                                     # work at 3x the photo: smooth edges, sharp type
SEAM = 5                                     # mm between a label's two ends on its container
DEEP = np.array([63, 27, 25], np.float32)    # #3f1b19
SHINE = np.array([214, 178, 168], np.float32)  # what a highlight on it looks like

# Label sizes, from the label maker's products (mm).
LAB = {
    "pod-01": dict(w=76, h=80, arrange="col", front=36),
    "pod-02": dict(w=76, h=80, arrange="col", front=36),
    "extract-01": dict(w=150, h=64, arrange="row", front=80),
    "extract-02": dict(w=150, h=64, arrange="row", front=80),
    "paste-01": dict(w=200, h=54, arrange="row", front=100),
    "paste-02": dict(w=140, h=88, arrange="row", front=72, visible=78),  # flattened tube: the front fills the face
}

# Where each product sits in a photo, in photo pixels.
#   cy     the label's centre row         shade  rows of blank label to read the light from
#   edges  "auto" straight sides, or "taper" a fitted line per side
#   xwin   columns to look for the container in, when a photo holds several
#   clean  rows of printing on the blank to paint out
#   paint  rows of white packaging to recolour
P = "images/product-images/"
HERO = "images/hero-images/"
JOBS = [
    dict(src=P + "bean-glass-tube.png", out=[(P + "labelled/pod-01.webp", 2)], items=[
        dict(key="pod-01", cy=502, shade=(432, 572), bend=2, edges="auto")]),
    dict(src=P + "bean-plastic-tube.png", out=[(P + "labelled/pod-02.webp", 2)], items=[
        dict(key="pod-02", cy=530, shade=(440, 620), bend=2, edges="auto", paint=[(247, 866)])]),
    dict(src=P + "extract-glass-bottle.png", out=[(P + "labelled/extract-01.webp", 2)], items=[
        dict(key="extract-01", cy=487, shade=(380, 550), bend=3, edges="auto")]),
    dict(src=P + "extract-plastic-bottle.png", out=[(P + "labelled/extract-02.webp", 2)], items=[
        dict(key="extract-02", cy=483, shade=(380, 550), bend=3, edges="auto", paint=[(132, 226)])]),
    dict(src=P + "paste-jar.png", out=[(P + "labelled/paste-01.webp", 2)], items=[
        dict(key="paste-01", cy=432, shade=(340, 500), bend=3, edges="auto")]),
    dict(src=P + "paste-squeeze-tube.png", out=[(P + "labelled/paste-02.webp", 2)], items=[
        dict(key="paste-02", cy=312, shade=(150, 470), bend=0, edges="taper", clean=(490, 548), paint=[(74, 672)])]),
    dict(src=HERO + "all-products.jpg", out=[(HERO + "all-products-labelled.webp", 1), (HERO + "all-products-labelled@2x.webp", 2),
              (HERO + "all-products-labelled.jpg", 1)],
         items=[
             dict(key="pod-01", xwin=(66, 216), cy=502, shade=(435, 570), bend=2, edges="auto"),
             dict(key="pod-02", xwin=(280, 432), cy=530, shade=(440, 620), bend=2, edges="auto", paint=[(247, 866)]),
             dict(key="paste-01", xwin=(456, 738), cy=683, shade=(590, 740), bend=3, edges="auto"),
             dict(key="paste-02", xwin=(730, 1016), cy=516, shade=(354, 674), bend=0, edges="taper", clean=(694, 752),
                  paint=[(278, 876)]),
             dict(key="extract-01", xwin=(1010, 1250), cy=653, shade=(545, 720), bend=3, edges="auto"),
             dict(key="extract-02", xwin=(1274, 1508), cy=659, shade=(555, 725), bend=3, edges="auto", paint=[(307, 404)]),
         ]),
]


def lum(a):
    return a[..., :3].astype(np.float32).mean(-1)


def span(L, y, xa, xb, thr=250):
    """First and last column of the container in row y, between xa and xb."""
    xs = np.where(L[y, xa:xb] < thr)[0] + xa
    xs = xs[(xs > 3) & (xs < L.shape[1] - 4)]       # some photos have a stray line at their border
    return (xs.min(), xs.max()) if len(xs) else (None, None)


def blur(a, r):
    """Box blur of a 2-D array, radius r."""
    k = 2 * r + 1
    p = np.pad(a, r, mode="edge").cumsum(0).cumsum(1)
    p = np.pad(p, ((1, 0), (1, 0)))
    return (p[k:, k:] - p[:-k, k:] - p[k:, :-k] + p[:-k, :-k]) / (k * k)


def sample(tex, x, y):
    """Bilinear sample of tex (H, W, 3 float) at float pixel coordinates."""
    h, w = tex.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    a, b = tex[y0, x0], tex[y0, x0 + 1]
    c, d = tex[y0 + 1, x0], tex[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


class Item:
    """One product in a photo: its sides, its light, and how to draw on it."""

    def __init__(self, c, L0):
        self.c, self.lab = c, LAB[c["key"]]
        self.L0 = L0
        self.xa, self.xb = c.get("xwin", (0, L0.shape[1]))
        ys = np.arange(*c["shade"])
        e = np.array([span(L0, y, self.xa, self.xb) for y in ys], dtype=float)
        if c["edges"] == "taper":
            fl, fr = np.polyfit(ys, e[:, 0], 1), np.polyfit(ys, e[:, 1] + 1, 1)
            self.edge = lambda y: (np.polyval(fl, y), np.polyval(fr, y))
        else:
            xl, xr = np.median(e[:, 0]), np.median(e[:, 1]) + 1
            self.edge = lambda y: (np.full_like(y, xl, dtype=float), np.full_like(y, xr, dtype=float))
        # the light across the blank label, by position round the container (-1 .. 1)
        U, V = [], []
        for y, l, r in zip(ys, *self.edge(ys.astype(float))):
            xs = np.arange(int(np.ceil(l)), int(r))
            U.append((xs + 0.5 - (l + r) / 2) / ((r - l) / 2)); V.append(L0[y, xs])
        U, V = np.concatenate(U), np.concatenate(V)
        self.bins = np.linspace(-1, 1, 121)
        idx = np.clip(np.digitize(U, self.bins) - 1, 0, 119)
        prof = np.array([np.median(V[idx == i]) if np.any(idx == i) else np.nan for i in range(120)])
        good = ~np.isnan(prof)
        prof = np.interp(np.arange(120), np.where(good)[0], prof[good])
        self.prof = np.convolve(np.pad(prof, 3, mode="edge"), np.ones(7) / 7, mode="valid")
        self.ref = np.percentile(self.prof, 97)

    def shade(self, u):
        return np.interp(u, (self.bins[:-1] + self.bins[1:]) / 2, self.prof / self.ref)

    def clean(self, img):
        """Paint out printing on the blank with the plain surface's light."""
        if "clean" not in self.c:
            return
        y0, y1 = self.c["clean"]
        for y in range(y0 * WORK, y1 * WORK):
            l, r = self.edge(np.array([(y + 0.5) / WORK]))
            xs = np.arange(int(l[0] * WORK) + 6, int(r[0] * WORK) - 6)
            u = (xs / WORK - (l[0] + r[0]) / 2) / ((r[0] - l[0]) / 2)
            img[y, xs] = (self.shade(u) * self.ref)[:, None]

    def paint(self, img):
        """Recolour white packaging Cacao oscuro, keeping its light and shade."""
        for y0, y1 in self.c.get("paint", []):
            rows = img[y0 * WORK:y1 * WORK, self.xa * WORK:self.xb * WORK]
            Lr, Sr = lum(rows), rows.max(-1) - rows.min(-1)
            Lb = blur(Lr, 2 * WORK)                         # the light without the photo's grain
            # the outline, row by row from the photo, with odd rows (a rim's shadow, a speck)
            # filtered out; past the top it may close in but not widen, for at the base
            # the floor's shadow is as grey as the packaging's edge
            W0 = self.L0.shape[1]
            e = np.array([span(self.L0, y, max(self.xa, 4), min(self.xb, W0 - 4), thr=252) for y in range(y0, y1)], float)
            n = len(e)
            ref = np.array([np.nanmedian(e[max(0, i - 6):i + 7], 0) for i in range(n)])
            for i in range(15, n):
                ref[i, 0] = max(ref[i, 0], ref[i - 1, 0])
                ref[i, 1] = min(ref[i, 1], ref[i - 1, 1])
            for j in range(rows.shape[0]):
                rl, rr = ref[j // WORK]
                if np.isnan(rl):
                    continue
                lo, hi = int((rl - self.xa - 1) * WORK), int((rr - self.xa + 2) * WORK)
                l, r = span(Lr, j, max(lo, 0), min(hi, rows.shape[1]), thr=252)
                if l is None:
                    continue
                m = np.zeros(rows.shape[1], bool)
                m[l:r + 1] = True
                m &= (Sr[j] < 28) & (Lr[j] > 120)
                s = np.clip(Lb[j, m] / self.ref, 0, 1.15)
                # the packaging's light, stretched so its shading still reads on the dark colour
                k = 1 + 2.4 * (s - 0.95)
                xs = np.where(m)[0]
                edge = np.clip((np.minimum(xs - l, r - xs) + 1) / WORK, 0, 1)[m[xs]]  # soft at the sides
                col = DEEP[None] * np.clip(k, 0.45, 1.9)[:, None]
                spec = np.clip((s - 1.0) / 0.13, 0, 1)[:, None] ** 2 * 0.45   # gloss keeps a soft shine
                col = col * (1 - spec) + SHINE * spec
                rows[j, m] = col * edge[:, None] \
                    + rows[j, m] * (1 - edge[:, None])

    def label(self, img, tex):
        c, lab = self.c, self.lab
        H = img.shape[0]
        tpm = tex.shape[1] / lab["w"]                      # texture pixels per mm
        wrap_len = lab["w"] if lab["arrange"] == "row" else lab["h"]
        R_mm = lab["visible"] / np.pi if "visible" in lab else (wrap_len + SEAM) / (2 * np.pi)
        C_mm = 2 * np.pi * R_mm
        a0, a1 = self.edge(np.array([float(c["cy"])]))
        mmpp = R_mm / ((a1[0] - a0[0]) / 2)                # mm per photo pixel at the centre row
        along = lab["h"] if lab["arrange"] == "row" else lab["w"]
        half = along / 2 / mmpp
        top = max(int((c["cy"] - half - c["bend"] - 2) * WORK), 0)
        bot = min(int((c["cy"] + half + c["bend"] + 2) * WORK), H)
        X0, X1 = self.xa * WORK, self.xb * WORK
        Y, X = np.mgrid[top:bot, X0:X1].astype(np.float32)
        yp, xp = (Y + 0.5) / WORK, (X + 0.5) / WORK
        l, r = self.edge(yp)
        u = (xp - (l + r) / 2) / ((r - l) / 2)
        inside = np.abs(u) < 0.999
        u = np.clip(u, -0.999, 0.999)
        ring = (lab["front"] / 2 + R_mm * np.arcsin(u)) % C_mm     # mm from the label's first edge
        dy = (yp - c["cy"] - c["bend"] * np.sqrt(1 - u ** 2)) * mmpp
        if lab["arrange"] == "row":
            tx, ty = ring, lab["h"] / 2 + dy
            ok = inside & (ring < lab["w"]) & (ty >= 0) & (ty < lab["h"])
        else:                                              # text runs up the tube
            tx, ty = lab["w"] / 2 - dy, ring
            ok = inside & (ring < lab["h"]) & (tx >= 0) & (tx < lab["w"])
        col = sample(tex, tx * tpm - 0.5, ty * tpm - 0.5) * self.shade(u)[..., None]
        region = img[top:bot, X0:X1]
        region[ok] = np.clip(col[ok], 0, 255)
        return mmpp, 2 * half


def run(job):
    photo = Image.open(ROOT / job["src"]).convert("RGB")
    W0, H0 = photo.size
    L0 = lum(np.asarray(photo))
    img = np.asarray(photo.resize((W0 * WORK, H0 * WORK), Image.LANCZOS)).astype(np.float32)
    items = [Item(c, L0) for c in job["items"]]      # all the light is read before anything is drawn
    for it in items:
        it.clean(img)
        it.paint(img)
    for it in items:
        tex = np.asarray(Image.open(LABELS / f"{it.c['key']}.png").convert("RGB")).astype(np.float32)
        mmpp, px = it.label(img, tex)
        print(f"  {it.c['key']}: {mmpp:.3f} mm per photo pixel, label {px:.0f} px")
    big = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    for path, scale in job["out"]:
        out = big.resize((W0 * scale, H0 * scale), Image.LANCZOS)
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        kw = dict(quality=90, method=6) if path.endswith(".webp") else dict(quality=88, optimize=True, progressive=True)
        out.save(ROOT / path, **kw)
        print(f"{job['src']} -> {path} ({out.width} x {out.height})")


if __name__ == "__main__":
    for j in JOBS:
        run(j)
