"""Build brand/label-maker.html from label-maker.template.html.

The logo and pattern are inlined so the page works as a single file.
Products already saved in an existing brand/label-maker.html are kept;
the starting products below are used only when there is none yet.

    python3 brand/tools/build_label_maker.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "brand" / "label-maker.html"
TEMPLATE = Path(__file__).with_name("label-maker.template.html")


def svg(path):
    s = (ROOT / path).read_text()
    return re.sub(r"<title>.*?</title>\s*", "", s, flags=re.S)


def wrap(arrange="row", w=150, h=64, front=80, inset=6, logo=36, pad=4, gap=2.5):
    return {"arrange": arrange, "w": w, "h": h, "front": front, "circ": 0, "back": "auto",
            "inset": inset, "tile": 40, "logo": logo, "pad": pad, "gap": gap}


SAMPLE_PACKER = "Packed by Origin Vanilla, postal address."
ORIGIN = "Grown and cured in Papantla, Veracruz, Mexico."
WRAP_TYPE = {"name": 5.5, "desc": 2.6, "amt": 4.6, "head": 2.2, "body": 2.5}
TUBE_TYPE = {"name": 3.6, "desc": 2.2, "amt": 3.0, "head": 1.9, "body": 2.0}


def slots(*words, n=4):
    s = [{"kind": "text", "text": w, "img": ""} for w in words]
    return s + [{"kind": "none", "text": "", "img": ""} for _ in range(n - len(s))]


CODE = {"source": "number", "digits": "", "img": "", "w": 29.83, "h": 20.74, "lot": True, "lotH": 7}
EXTRACT = {"front": {"name": "Pure vanilla\nextract", "desc": "Mexican vanilla from Papantla, Veracruz", "amt": "100 ml · 3.4 fl oz"},
           "back": {"ingH": "Ingredients", "ing": "Vanilla bean extractives in water and alcohol (35% vol).",
                    "dirH": "Directions", "dir": "Use 1 teaspoon in place of 1 teaspoon of any vanilla. Store closed, away from heat and light.",
                    "origin": ORIGIN, "packer": SAMPLE_PACKER, "extra": ""},
           "certs": {"count": 4, "size": 9, "gap": 2.5, "slots": slots("HALAL", "VEGAN")}}
PASTE = {"front": {"name": "Vanilla\nbean paste", "desc": "Seeds and extract of Mexican vanilla", "amt": "100 ml · 3.4 fl oz"},
         "back": {"ingH": "Ingredients", "ing": "Sugar, water, vanilla extract, ground vanilla beans, gum tragacanth.",
                  "dirH": "Directions", "dir": "Use 1 teaspoon for each vanilla bean. Keep closed, cool and dark.",
                  "origin": ORIGIN, "packer": SAMPLE_PACKER, "extra": ""},
         "certs": {"count": 4, "size": 9, "gap": 2.5, "slots": slots("VEGAN")}}
BEANS = {"front": {"name": "Whole vanilla beans", "desc": "", "amt": "3 beans · net wt __ g"},
         "back": {"ingH": "Ingredients", "ing": "Whole cured vanilla beans (Vanilla planifolia).",
                  "dirH": "Directions", "dir": "Split, scrape the seeds, steep the pod. Keep sealed, cool and dark.",
                  "origin": ORIGIN, "packer": SAMPLE_PACKER, "extra": ""},
         "certs": {"count": 4, "size": 7, "gap": 1.5, "slots": slots("HALAL", "VEGAN", "KOSHER")}}


def product(key, title, base, layout, typ):
    p = json.loads(json.dumps(base))
    p.update({"key": key, "title": title, "layout": layout, "type": dict(typ), "code": dict(CODE)})
    return p


TUBE = wrap("col", 76, 80, 36, 4, 30, 3, 2.2)
# The jar is wide and short: a longer, lower wrap with the name on one line.
JAR = wrap("row", 200, 54, 100, 6, 36, 4, 2.5)
JAR["back"] = "side"
PASTE_JAR = json.loads(json.dumps(PASTE))
PASTE_JAR["front"]["name"] = "Vanilla bean paste"
# The squeeze tube is printed, not labelled: one tall panel per face.
SQUEEZE = wrap("row", 140, 88, 72, 5, 36, 4, 2.5)

# The six products of data/products.json, keyed by their product ids.
STARTERS = [
    product("pod-01", "Whole vanilla beans, glass tube (3 beans)", BEANS, TUBE, TUBE_TYPE),
    product("pod-02", "Whole vanilla beans, aluminium sleeve (3 beans)", BEANS, TUBE, TUBE_TYPE),
    product("extract-01", "Pure vanilla extract, amber glass bottle (100 ml)", EXTRACT, wrap(), WRAP_TYPE),
    product("extract-02", "Pure vanilla extract, amber bottle (100 ml)", EXTRACT, wrap(), WRAP_TYPE),
    product("paste-01", "Vanilla bean paste, amber glass jar (100 ml)", PASTE_JAR, JAR, WRAP_TYPE),
    product("paste-02", "Vanilla bean paste, squeeze tube (100 ml)", PASTE, SQUEEZE, WRAP_TYPE),
]


def existing_products():
    if not OUT.exists():
        return None
    m = re.search(r'<script type="application/json" id="products" data-keep>(.*?)</script>', OUT.read_text(), re.S)
    return json.loads(m.group(1)) if m else None


def main():
    products = existing_products() or STARTERS
    assets = {
        "stacked": svg("images/logo/svg/stacked/origin-vanilla-stacked-primary.svg"),
        "pattern": (ROOT / "images/patterns/svg/origin-vanilla-pattern-primary.svg").read_text(),
    }
    page = TEMPLATE.read_text()
    page = page.replace("__PRODUCTS__", json.dumps(products, indent=1, ensure_ascii=False).replace("<", "\\u003c"))
    page = page.replace("__ASSETS__", json.dumps(assets).replace("</", "<\\/"))
    OUT.write_text(page)
    print(f"wrote {OUT.relative_to(ROOT)} with {len(products)} products")


if __name__ == "__main__":
    main()
