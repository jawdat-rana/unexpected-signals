"""Read Mars and Kellanova products from the Open Food Facts data dump and check coverage.

The search API was too slow and flaky for ~20 brands (503s, 100 per page), so this
reads the official Parquet dump on Hugging Face with DuckDB, which pushes the
brand filter down and only downloads the needed columns.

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
import subprocess
import sys
import time
from pathlib import Path

DUMP = "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet"
COUNTRIES = {
    "en:netherlands": "NL",
    "en:united-states": "US",
    "en:united-kingdom": "GB",
    "en:germany": "DE",
    "en:france": "FR",
}
NUTRIENTS = {
    "energy-kcal": "energy-kcal_100g",
    "energy": "energy_100g",
    "sugars": "sugars_100g",
    "proteins": "proteins_100g",
    "fiber": "fiber_100g",
}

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


def load(tags: list[str]) -> dict[str, list[dict]]:
    """All products whose brands_tags hit one of tags, grouped by tag."""
    import duckdb

    # Hugging Face answers 429 to DuckDB's many small range requests, so download
    # the file once (a few GB) and query it locally.
    local = "/tmp/food.parquet"
    subprocess.run(
        [
            "curl",
            "-sSL",
            "--retry",
            "8",
            "--retry-delay",
            "30",
            "--retry-all-errors",
            "-o",
            local,
            DUMP,
        ],
        check=True,
    )
    print("downloaded", Path(local).stat().st_size // 1_000_000, "MB")
    DUMP_LOCAL = local
    con = duckdb.connect()
    schema = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{DUMP_LOCAL}')").fetchall()
    print("columns:", [(r[0], r[1][:60]) for r in schema])
    names = {r[0] for r in schema}
    pick = [
        c
        for c in (
            "code",
            "brands",
            "brands_tags",
            "countries_tags",
            "quantity",
            "product_quantity",
            "serving_size",
            "serving_quantity",
            "nutriscore_grade",
            "categories_tags",
            "data_sources_tags",
            "last_modified_t",
            "product_name",
            "nutriments",
        )
        if c in names
    ]
    tag_list = ", ".join("'" + t + "'" for t in tags)
    rows = con.execute(
        f"SELECT {', '.join(pick)} FROM read_parquet('{DUMP_LOCAL}') "
        f"WHERE len(list_intersect(brands_tags, [{tag_list}])) > 0"
    ).fetchall()
    print("rows:", len(rows))
    out: dict[str, list[dict]] = {t: [] for t in tags}
    for r in rows:
        d = dict(zip(pick, r, strict=True))
        name = d.get("product_name")
        if isinstance(name, list):  # list of {lang, text}
            texts = [x.get("text") for x in name if isinstance(x, dict) and x.get("text")]
            d["product_name"] = texts[0] if texts else ""
        nut = {}
        for n in d.get("nutriments") or []:
            if isinstance(n, dict) and n.get("name") in NUTRIENTS and n.get("100g") is not None:
                nut[NUTRIENTS[n["name"]]] = n["100g"]
        d["nutriments"] = nut
        for t in d.get("brands_tags") or []:
            if t in out:
                out[t].append(d)
    return out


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
        "nutriscore_pct": pct(
            sum((p.get("nutriscore_grade") or "") in list("abcde") for p in products)
        ),
        "category_pct": pct(sum(bool(p.get("categories_tags")) for p in products)),
        "producer_pct": pct(
            sum(any("producer" in t for t in (p.get("data_sources_tags") or [])) for p in products)
        ),
        "odd_serving": odd,
        "updated_2024_pct": pct(
            sum((p.get("last_modified_t") or 0) >= 1704067200 for p in products)
        ),
    }


def main(out: str) -> None:
    root = Path(out)
    (root / "products").mkdir(parents=True, exist_ok=True)
    rows = []
    all_tags = sorted({t for _, _, tags in BRANDS for t in tags})
    loaded = load(all_tags)
    for owner, brand, tags in BRANDS:
        by_code: dict[str, dict] = {}
        for tag in tags:
            got = loaded[tag]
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

    cols = [
        "owner",
        "brand",
        "scope",
        "products",
        "named_pct",
        "energy_pct",
        "sugars_pct",
        "protein_pct",
        "fibre_pct",
        "serving_pct",
        "serving_text_pct",
        "pack_pct",
        "nutriscore_pct",
        "category_pct",
        "producer_pct",
        "odd_serving",
        "updated_2024_pct",
    ]
    with open(root / "coverage.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="")
        w.writeheader()
        w.writerows(rows)

    lines = [
        "# Open Food Facts coverage, Mars + Kellanova",
        "",
        f"Fetched {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}. "
        "% of products with each field.",
        "",
        "| Brand | World | NL | US | GB | Sugars | Protein | Fibre | Serving g | Pack g "
        "| Nutri-Score | Odd servings |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for _owner, brand, _ in BRANDS:
        r = {x["scope"]: x for x in rows if x["brand"] == brand}
        w_ = r["World"]
        if not w_["products"]:
            lines.append(f"| {brand} | 0 | 0 | 0 | 0 | | | | | | | |")
            continue
        lines.append(
            f"| {brand} | {w_['products']} | {r['NL']['products']} | {r['US']['products']} | "
            f"{r['GB']['products']} | {w_['sugars_pct']} | {w_['protein_pct']} | "
            f"{w_['fibre_pct']} | {w_['serving_pct']} | {w_['pack_pct']} | "
            f"{w_['nutriscore_pct']} | {w_['odd_serving']} |"
        )
    (root / "coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "raw")
