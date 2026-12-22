"""Draw the sugar-vs-protein scatter (one dot per brand) as an inline SVG.

Reads us-profile.csv from prepare.py. Dot size = number of US products on
Open Food Facts; hollow = fewer than 10 products with nutrition data; colour =
what the Cornell/JMR GLP-1 study found for that category.

    python analysis/snack-aisle/chart.py analysis/snack-aisle/us-profile.csv out.svg
"""

# ruff: noqa: E501
from __future__ import annotations

import csv
import math
import sys

X0, X1, Y0, Y1 = 70, 850, 480, 40  # plot box; y runs upward
SUGAR_MAX, PROTEIN_MAX = 80, 25
INK, PAPER, CORAL, TEAL, PLUM, LINE = (
    "#2b2140",
    "#fbf2e2",
    "#f0553f",
    "#1b8c8c",
    "#6b2f5c",
    "#e4d5b8",
)
COLOUR = {"Nutrition bars": TEAL, "Cereal and bars": PLUM}  # everything else falls

# brand -> (label dx, dy, anchor); placed by hand because the sweets overlap
LABELS = {
    "RXBAR": (22, 5, "start"),
    "KIND": (30, 5, "start"),
    "Special K": (18, 5, "start"),
    "Cheez-It": (14, -10, "start"),
    "Pringles": (24, 5, "start"),
    "Pop-Tarts": (-14, -14, "end"),
    "Rice Krispies Treats": (-4, 38, "end"),
    "Snickers": (-6, -20, "end"),
    "M&M's": (24, -8, "start"),
    "Twix": (-16, 6, "end"),
    "Mars (bar)": (16, 24, "start"),
    "Milky Way": (10, 38, "start"),
    "Skittles": (0, -22, "middle"),
    "Starburst": (-14, -16, "end"),
}


def px(sugar: float) -> float:
    return X0 + sugar / SUGAR_MAX * (X1 - X0)


def py(protein: float) -> float:
    return Y0 - protein / PROTEIN_MAX * (Y0 - Y1)


def main(src: str, out: str) -> None:
    rows = [r for r in csv.DictReader(open(src, encoding="utf-8")) if int(r["with_nutrition"]) >= 3]
    parts = [
        '<svg viewBox="0 0 900 560" role="img" aria-label="Sugar against protein per 100 grams for '
        'Mars and Kellanova brands: the two nutrition-bar brands sit top left, candy bottom right">'
    ]
    for g in (0, 20, 40, 60, 80):
        parts.append(f'<line x1="{px(g)}" y1="{Y1}" x2="{px(g)}" y2="{Y0}" stroke="{LINE}"/>')
        parts.append(
            f'<text x="{px(g)}" y="{Y0 + 26}" text-anchor="middle" font-size="14" fill="#6c6180">{g} g</text>'
        )
    for g in (0, 10, 20):
        parts.append(f'<line x1="{X0}" y1="{py(g)}" x2="{X1}" y2="{py(g)}" stroke="{LINE}"/>')
        parts.append(
            f'<text x="{X0 - 10}" y="{py(g) + 5}" text-anchor="end" font-size="14" fill="#6c6180">{g} g</text>'
        )
    parts.append(
        f'<text x="{X1}" y="{Y0 + 50}" text-anchor="end" font-size="16" font-weight="700" fill="{INK}">'
        "sugar per 100 g →</text>"
    )
    parts.append(
        f'<text x="{X0}" y="{Y1 - 16}" font-size="16" font-weight="700" fill="{INK}">↑ protein per 100 g</text>'
    )
    for r in sorted(rows, key=lambda r: -int(r["us_products"])):
        name = r["brand"]
        x, y = px(float(r["sugars_g_100g"])), py(float(r["protein_g_100g"]))
        rad = 5 + math.sqrt(int(r["us_products"])) * 1.1
        c = COLOUR.get(r["cornell_category"], CORAL)
        thin = int(r["with_nutrition"]) < 10
        fill = "none" if thin else c
        parts.append(
            f'<g data-brand="{name}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{rad:.1f}" fill="{fill}" '
            f'fill-opacity=".78" stroke="{c}" stroke-width="2.5"/>'
        )
        dx, dy, anchor = LABELS[name]
        if abs(dy) > 30:  # a label far from its dot gets a thin leader line
            parts.append(
                f'<line x1="{x:.0f}" y1="{y + rad:.0f}" x2="{x + dx:.0f}" y2="{y + dy - 16:.0f}" '
                f'stroke="{c}" stroke-width="1.5"/>'
            )
        parts.append(
            f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}" font-size="15" '
            f'font-weight="700" fill="{INK}">{name}</text></g>'
        )
    parts.append("</svg>")
    open(out, "w", encoding="utf-8").write("\n".join(parts))
    print(f"wrote {out}: {len(rows)} brands")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
