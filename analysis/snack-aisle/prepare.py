"""US nutrition profile per brand, from the raw-snack-aisle products.

Maps each brand to the category the Cornell/JMR GLP-1 study reports on, then
takes the median per 100 g over US products that have energy, sugar and protein.

    git archive origin/raw-snack-aisle | tar -x -C /tmp/snack
    python analysis/snack-aisle/prepare.py /tmp/snack analysis/snack-aisle/us-profile.csv
"""

from __future__ import annotations

import csv
import json
import statistics as st
import sys
from pathlib import Path

# brand slug -> (name, owner, category in the Cornell study)
BRANDS = {
    "pringles": ("Pringles", "Kellanova", "Savory snacks"),
    "cheez-it": ("Cheez-It", "Kellanova", "Savory snacks"),
    "snickers": ("Snickers", "Mars", "Sweets"),
    "m-m-s": ("M&M's", "Mars", "Sweets"),
    "twix": ("Twix", "Mars", "Sweets"),
    "mars-bar": ("Mars (bar)", "Mars", "Sweets"),
    "milky-way": ("Milky Way", "Mars", "Sweets"),
    "galaxy": ("Galaxy", "Mars", "Sweets"),
    "skittles": ("Skittles", "Mars", "Sweets"),
    "starburst": ("Starburst", "Mars", "Sweets"),
    "pop-tarts": ("Pop-Tarts", "Kellanova", "Baked goods"),
    "rice-krispies-treats": ("Rice Krispies Treats", "Kellanova", "Baked goods"),
    "special-k": ("Special K", "Kellanova", "Cereal and bars"),
    "kind": ("KIND", "Mars", "Nutrition bars"),
    "rxbar": ("RXBAR", "Kellanova", "Nutrition bars"),
}
NEEDED = ("energy-kcal_100g", "sugars_100g", "proteins_100g")


def med(products: list[dict], key: str) -> float | None:
    values = [p["nutriments"][key] for p in products if key in p["nutriments"]]
    return round(st.median(values), 1) if values else None


def main(raw: str, out: str) -> None:
    rows = []
    for slug, (name, owner, category) in BRANDS.items():
        path = Path(raw) / "products" / f"{slug}.json"
        us = [
            p
            for p in json.loads(path.read_text())
            if "en:united-states" in (p.get("countries_tags") or [])
        ]
        full = [p for p in us if all(k in p["nutriments"] for k in NEEDED)]
        per_kcal = [
            p["nutriments"]["proteins_100g"] / p["nutriments"]["energy-kcal_100g"] * 100
            for p in full
            if p["nutriments"]["energy-kcal_100g"] > 0
        ]
        rows.append(
            {
                "brand": name,
                "owner": owner,
                "cornell_category": category,
                "us_products": len(us),
                "with_nutrition": len(full),
                "kcal_100g": med(full, "energy-kcal_100g"),
                "sugars_g_100g": med(full, "sugars_100g"),
                "protein_g_100g": med(full, "proteins_100g"),
                "fibre_g_100g": med(full, "fiber_100g"),
                "protein_g_per_100kcal": round(st.median(per_kcal), 1) if per_kcal else None,
            }
        )
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out}: {len(rows)} brands")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
