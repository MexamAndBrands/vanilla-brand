"""Put each product's mock-up label onto its product photo.

Reads   images/product-images/<photo>.png        the blank-label product photos
        brand/mockup-labels/<id>.png            the flat labels (export_mockup_labels.js)
Writes  images/product-images/labelled/<id>.webp the photos with their labels

The whole label (front and back) is wrapped round a cylinder the width of the
container in the photo, front to the camera, so its sides curve away as a real
label does. The photo's own light across its blank label is multiplied back in.
The bean tubes take their label turned a quarter, text running up the tube, as
the label document sets out.

    python3 brand/tools/label_product_photos.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PHOTOS = ROOT / "images" / "product-images"
LABELS = ROOT / "brand" / "mockup-labels"
OUT = PHOTOS / "labelled"
WORK = 3      # work at 3x the photo, then save at 2x: smooth edges, sharp type
SAVE = 2
SEAM = 5      # mm between the label's two ends on the container

# Per product: the photo; the label's size in mm and how its panels sit;
# where the blank label is in the photo (photo pixels). edges=None finds the
# container's sides on every row (the squeeze tube tapers).
P = {
    "pod-01": dict(photo="bean-glass-tube.png", w=76, h=80, arrange="col", front=36, cy=502, shade=(432, 572), bend=2, edges="auto"),
    "pod-02": dict(photo="bean-plastic-tube.png", w=76, h=80, arrange="col", front=36, cy=530, shade=(440, 620), bend=2, edges="auto"),
    "extract-01": dict(photo="extract-glass-bottle.png", w=150, h=64, arrange="row", front=80, cy=487, shade=(380, 550), bend=3, edges="auto"),
    "extract-02": dict(photo="extract-plastic-bottle.png", w=150, h=64, arrange="row", front=80, cy=483, shade=(380, 550), bend=3, edges="auto"),
    "paste-01": dict(photo="paste-jar.png", w=200, h=54, arrange="row", front=100, cy=432, shade=(340, 500), bend=3, edges="auto"),
    "paste-02": dict(photo="paste-squeeze-tube.png", w=140, h=88, arrange="row", front=72, cy=312, shade=(150, 470), bend=0, edges=None, visible=78,
                     clean=(490, 548)),
}


def lum(a):
    return a[..., :3].astype(np.float32).mean(-1)


def row_edges(L, y, thr=251):
    xs = np.where(L[y] < thr)[0]
    xs = xs[(xs > 3) & (xs < L.shape[1] - 4)]       # some photos have a stray line at their border
    return (xs.min(), xs.max()) if len(xs) else (None, None)


def sample(tex, x, y):
    """Bilinear sample of tex (H, W, 3 float) at float pixel coords."""
    h, w = tex.shape[:2]
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    a, b = tex[y0, x0], tex[y0, x0 + 1]
    c, d = tex[y0 + 1, x0], tex[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def build(key, c):
    photo = Image.open(PHOTOS / c["photo"]).convert("RGB")
    W0, H0 = photo.size
    big = photo.resize((W0 * WORK, H0 * WORK), Image.LANCZOS)
    img = np.asarray(big).astype(np.float32)
    L0 = lum(np.asarray(photo))
    tex = np.asarray(Image.open(LABELS / f"{key}.png").convert("RGB")).astype(np.float32)
    tpm = tex.shape[1] / c["w"]                     # texture pixels per mm

    # the container's sides, in photo pixels
    y0s, y1s = c["shade"]
    if c["edges"] == "auto":
        e = np.array([row_edges(L0, y) for y in range(y0s, y1s)], dtype=float)
        xl, xr = np.median(e[:, 0]), np.median(e[:, 1]) + 1
        edge = lambda y: (np.full_like(y, xl, dtype=float), np.full_like(y, xr, dtype=float))
    else:
        # a tapering tube: fit each side as a straight line over the label's rows
        ys = np.arange(y0s, y1s)
        e = np.array([row_edges(L0, y) for y in ys], dtype=float)
        fl, fr = np.polyfit(ys, e[:, 0], 1), np.polyfit(ys, e[:, 1] + 1, 1)
        edge = lambda y: (np.polyval(fl, y), np.polyval(fr, y))

    wrap_len = c["w"] if c["arrange"] == "row" else c["h"]
    if "visible" in c:                              # a flattened tube: front fills the face
        R_mm = c["visible"] / np.pi
    else:                                           # a round container: the label goes all round
        R_mm = (wrap_len + SEAM) / (2 * np.pi)
    C_mm = 2 * np.pi * R_mm
    a0, a1 = edge(np.array([float(c["cy"])]))
    mm_per_px = R_mm / ((a1[0] - a0[0]) / 2)        # photo pixels, at the label's centre row
    along = c["h"] if c["arrange"] == "row" else c["w"]
    half_px = along / 2 / mm_per_px

    # light across the blank label, as a function of position round the container
    ys = np.arange(y0s, y1s)
    l_, r_ = edge(ys.astype(float))
    U, V = [], []
    for y, l, r in zip(ys, l_, r_):
        xs = np.arange(int(np.ceil(l)), int(r))
        u = (xs + 0.5 - (l + r) / 2) / ((r - l) / 2)
        U.append(u); V.append(L0[y, xs])
    U, V = np.concatenate(U), np.concatenate(V)
    bins = np.linspace(-1, 1, 121)
    idx = np.clip(np.digitize(U, bins) - 1, 0, 119)
    prof = np.array([np.median(V[idx == i]) if np.any(idx == i) else np.nan for i in range(120)])
    good = ~np.isnan(prof)
    prof = np.interp(np.arange(120), np.where(good)[0], prof[good])
    prof = np.convolve(np.pad(prof, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    shade_of = lambda u: np.interp(u, (bins[:-1] + bins[1:]) / 2, prof / np.percentile(prof, 97))

    # every working pixel the label might cover
    top = int((c["cy"] - half_px - c["bend"] - 2) * WORK)
    bot = int((c["cy"] + half_px + c["bend"] + 2) * WORK)
    Y, X = np.mgrid[max(top, 0):min(bot, H0 * WORK), 0:W0 * WORK].astype(np.float32)
    yp, xp = (Y + 0.5) / WORK, (X + 0.5) / WORK     # in photo pixels
    l, r = edge(yp)
    u = (xp - (l + r) / 2) / ((r - l) / 2)
    inside = np.abs(u) < 0.999
    u = np.clip(u, -0.999, 0.999)
    arc = R_mm * np.arcsin(u)                       # mm round from the front's centre
    ring = (c["front"] / 2 + arc) % C_mm            # mm from the label's first edge
    dy = (yp - c["cy"] - c["bend"] * np.sqrt(1 - u ** 2)) * mm_per_px  # mm from the centre line
    if c["arrange"] == "row":
        tx, ty = ring, c["h"] / 2 + dy
        ok = inside & (ring < c["w"]) & (ty >= 0) & (ty < c["h"])
    else:                                           # text runs up the tube
        tx, ty = c["w"] / 2 - dy, ring
        ok = inside & (ring < c["h"]) & (tx >= 0) & (tx < c["w"])

    col = sample(tex, tx * tpm - 0.5, ty * tpm - 0.5) * shade_of(u)[..., None]
    if "clean" in c:                                # paint out printing on the blank photo
        cy0, cy1 = c["clean"]
        for y in range(cy0 * WORK, cy1 * WORK):
            l, r = edge(np.array([(y + 0.5) / WORK]))
            xs = np.arange(int(l[0] * WORK) + 6, int(r[0] * WORK) - 6)
            uu = (xs / WORK - (l[0] + r[0]) / 2) / ((r[0] - l[0]) / 2)
            img[y, xs] = (shade_of(uu) * np.percentile(prof, 97))[:, None]
    region = img[int(Y[0, 0]):int(Y[-1, 0]) + 1]
    region[ok] = np.clip(col[ok], 0, 255)

    out = Image.fromarray(img.astype(np.uint8)).resize((W0 * SAVE, H0 * SAVE), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / f"{key}.webp", quality=90, method=6)
    print(f"{key}: {c['photo']} -> labelled/{key}.webp ({out.width} x {out.height}), "
          f"{mm_per_px:.3f} mm per photo pixel, label {2 * half_px:.0f} px tall")


if __name__ == "__main__":
    for k, c in P.items():
        build(k, c)
