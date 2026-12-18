"""Fetch Mars and Kellanova products from Open Food Facts and check coverage.

Open Food Facts (ODbL) is crowd-sourced, so before using it for a story we
check, per brand, how many products it has and how complete the fields we
need are: nutrition (sugars, protein, fibre), portion size, pack size and
Nutri-Score. Writes raw/products/<brand>.json, raw/coverage.csv and
raw/coverage.md.

    python analysis/snack-aisle/fetch_raw.py raw
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://world.openfoodfacts.org/api/v2/search"
UA = "unexpected-signals/1.0 (github.com/jawdat-rana/unexpected-signals)"
FIELDS = ",".join([
    "code", "product_name", "brands", "brands_tags", "brand_owner", "countries_tags",
    "quantity", "product_quantity", "serving_size", "serving_quantity",
    "nutriscore_grade", "categories_tags", "nutriments", "data_sources_tags",
    "last_modified_t", "completeness",
])
COUNTRIES = {"en:netherlands": "NL", "en:united-states": "US", "en:united-kingdom": "GB",
             "en:germany": "DE", "en:france": "FR"}

# owner, brand, Open Food Facts brand tags (unioned by barcode)
BRANDS = [
    ("Mars", "M&M's", ["m-m-s", "m-ms", "m-m-s-mars"]),
    ("Mars", "Snickers", ["snickers"]),
    ("Mars", "Twix", ["twix"]),
    ("Mars", "Mars (bar)", ["mars"]),
    ("Mars", "Bounty", ["bounty"]),
    ("Mars", "Milky Way", ["milky-way"]),
    ("Mars", "Maltesers", ["maltesers"]),
    ("Mars", "Galaxy", ["galaxy"]),
    ("Mars", "Dove (chocolate)", ["dove-chocolate"]),
    ("Mars", "Skittles", ["skittles"]),
    ("Mars", "Starburst", ["starburst"]),
    ("Mars", "Extra (gum)", ["extra", "wrigley-s-extra"]),
    ("Mars", "Orbit", ["orbit"]),
    ("Mars", "KIND", ["kind", "kind-snacks"]),
    ("Kellanova", "Pringles", ["pringles"]),
    ("Kellanova", "Cheez-It", ["cheez-it"]),
    ("Kellanova", "Pop-Tarts", ["pop-tarts", "kellogg-s-pop-tarts"]),
    ("Kellanova", "Rice Krispies Treats", ["rice-krispies-treats"]),
    ("Kellanova", "RXBAR", ["rxbar", "rx-bar"]),
    ("Kellanova", "Nutri-Grain", ["nutri-grain"]),
    ("Kellanova", "Special K", ["special-k"]),
    ("Mars", "Hotel Chocolat", ["hotel-chocolat"]),
]


FAILED: list[str] = []


def get(params: dict, tries: int = 10) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa: BLE001
            wait = min(30 * (attempt + 1), 180)  # the search API often answers 503 for a while
            print(f"  retry in {wait}s: {e}")
            time.sleep(wait)
    raise RuntimeError(f"failed: {url}")


def fetch_tag(tag: str) -> list[dict]:
    products, page = [], 1
    while True:
        # The search API returns at most 100 products a page.
        try:
            data = get({"brands_tags": tag, "fields": FIELDS, "page_size": 100, "page": page})
        except RuntimeError as e:
            print(f"  GAVE UP on {tag} page {page}: {e}")
            FAILED.append(f"{tag} p{page}")
            return products
        batch = data.get("products", [])
        products += batch
        time.sleep(10)  # search API allows ~10 requests a minute
        if not batch or page * 100 >= int(data.get("count") or 0) or page >= 40:
            return products
        page += 1


def has(n: dict, key: str) -> bool:
    v = n.get(key)
    return isinstance(v, (int, float)) or (isinstance(v, str) and v.strip() != "")


def serving_ok(p: dict) -> bool:
    try:
        return float(p.get("serving_quantity") or 0) > 0
    except (TypeError, ValueError):
        return False


def pack_g(p: dict) -> float | None:
    try:
        v = float(p.get("product_quantity") or 0)
        return v if v > 0 else None
    except (TypeError, ValueError):
        return None


def stats(products: list[dict]) -> dict:
    n = len(products)
    if n == 0:
        return {"products": 0}
    nut = [p.get("nutriments") or {} for p in products]
    pct = lambda k: round(100 * k / n)  # noqa: E731
    serving = sum(serving_ok(p) for p in products)
    serving_text = sum(bool((p.get("serving_size") or "").strip()) for p in products)
    pack = sum(pack_g(p) is not None for p in products)
    # Portion red flags: serving bigger than the pack, or a serving under 3 g
    # for a non-gum product.
    odd = 0
    for p in products:
        if not serving_ok(p):
            continue
        s, q = float(p["serving_quantity"]), pack_g(p)
        if (q and s > q * 1.01) or s < 3:
            odd += 1
    return {
        "products": n,
        "named_pct": pct(sum(bool((p.get("product_name") or "").strip()) for p in products)),
        "energy_pct": pct(sum(has(x, "energy-kcal_100g") or has(x, "energy_100g") for x in nut)),
        "sugars_pct": pct(sum(has(x, "sugars_100g") for x in nut)),
        "protein_pct": pct(sum(has(x, "proteins_100g") for x in nut)),
        "fibre_pct": pct(sum(has(x, "fiber_100g") for x in nut)),
        "serving_pct": pct(serving),
        "serving_text_pct": pct(serving_text),
        "pack_pct": pct(pack),
        "nutriscore_pct": pct(sum((p.get("nutriscore_grade") or "") in list("abcde") for p in products)),
        "category_pct": pct(sum(bool(p.get("categories_tags")) for p in products)),
        "producer_pct": pct(sum(any("producer" in t for t in (p.get("data_sources_tags") or [])) for p in products)),
        "odd_serving": odd,
        "updated_2024_pct": pct(sum((p.get("last_modified_t") or 0) >= 1704067200 for p in products)),
    }


def main(out: str) -> None:
    root = Path(out)
    (root / "products").mkdir(parents=True, exist_ok=True)
    rows = []
    for owner, brand, tags in BRANDS:
        by_code: dict[str, dict] = {}
        for tag in tags:
            got = fetch_tag(tag)
            print(f"{brand}: tag {tag} -> {len(got)}")
            for p in got:
                if p.get("code"):
                    by_code.setdefault(p["code"], p)
        products = list(by_code.values())
        slug = re.sub(r"[^a-z0-9]+", "-", brand.lower()).strip("-")
        (root / "products" / f"{slug}.json").write_text(json.dumps(products, ensure_ascii=False))
        scopes = {"World": products}
        for tag, code in COUNTRIES.items():
            scopes[code] = [p for p in products if tag in (p.get("countries_tags") or [])]
        for scope, items in scopes.items():
            rows.append({"owner": owner, "brand": brand, "scope": scope, **stats(items)})

    cols = ["owner", "brand", "scope", "products", "named_pct", "energy_pct", "sugars_pct",
            "protein_pct", "fibre_pct", "serving_pct", "serving_text_pct", "pack_pct",
            "nutriscore_pct", "category_pct", "producer_pct", "odd_serving", "updated_2024_pct"]
    with open(root / "coverage.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="")
        w.writeheader()
        w.writerows(rows)

    lines = ["# Open Food Facts coverage, Mars + Kellanova", "",
             f"Fetched {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. % of products with each field.", "",
             "| Brand | World | NL | US | GB | Sugars | Protein | Fibre | Serving g | Pack g | Nutri-Score | Odd servings |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for owner, brand, _ in BRANDS:
        r = {x["scope"]: x for x in rows if x["brand"] == brand}
        w_ = r["World"]
        if not w_["products"]:
            lines.append(f"| {brand} | 0 | 0 | 0 | 0 | | | | | | | |")
            continue
        lines.append(f"| {brand} | {w_['products']} | {r['NL']['products']} | {r['US']['products']} | "
                     f"{r['GB']['products']} | {w_['sugars_pct']} | {w_['protein_pct']} | {w_['fibre_pct']} | "
                     f"{w_['serving_pct']} | {w_['pack_pct']} | {w_['nutriscore_pct']} | {w_['odd_serving']} |")
    if FAILED:
        lines += ["", "Incomplete (API errors): " + ", ".join(FAILED)]
    (root / "coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "raw")
