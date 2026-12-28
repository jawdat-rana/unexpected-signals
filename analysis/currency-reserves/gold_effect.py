"""Split the change in official reserves into gold price, gold purchases and
everything else, per country, from IMF IRFCL monthly data.

    python analysis/currency-reserves/gold_effect.py RAW_DIR OUT_CSV [START END]

For each country (sector S1XS1311 = monetary authorities + central government,
falling back to S1X), between two months:
  gold price effect  = gold volume at START x (gold value per ounce at END - at START)
  gold bought/sold   = (gold volume at END - at START) x gold value per ounce at END
  other              = change in total reserves - gold value change
Gold value per ounce is each country's own reported gold value / volume, so the
split is consistent with what the country reports.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

TROY_OZ_PER_TONNE = 32150.7466


def load(raw: Path, ind: str) -> pd.Series:
    d = pd.read_csv(
        raw / "imf" / f"irfcl_IRFCLDT1_{ind}.csv",
        usecols=["COUNTRY", "SECTOR", "TIME_PERIOD", "OBS_VALUE"],
        low_memory=False,
    )
    d = d.dropna(subset=["OBS_VALUE"])
    rank = {"S1XS1311": 0, "S1X": 1, "S1311": 2}
    d["r"] = d.SECTOR.map(rank).fillna(9)
    # one sector per country: the best-ranked one it reports
    best = d.groupby("COUNTRY").r.min()
    d = d[d.r == d.COUNTRY.map(best)]
    return d.set_index(["COUNTRY", "TIME_PERIOD"]).OBS_VALUE


def main() -> None:
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    start, end = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ("2024-M12", "2025-M12")
    tot, gold, vol = load(raw, "IRFCL65_USD"), load(raw, "IRFCL56_USD"), load(raw, "IRFCL56V_FTO")
    rows = []
    for c in sorted(set(tot.index.get_level_values(0))):
        try:
            t0, t1 = tot[(c, start)], tot[(c, end)]
        except KeyError:
            continue
        g0 = gold.get((c, start), 0.0)
        g1 = gold.get((c, end), 0.0)
        v0 = vol.get((c, start), float("nan"))
        v1 = vol.get((c, end), float("nan"))
        p0 = g0 / v0 if v0 and v0 > 0 else float("nan")
        p1 = g1 / v1 if v1 and v1 > 0 else float("nan")
        if g0 == 0 and g1 == 0:
            price, bought = 0.0, 0.0
        else:
            price = v0 * (p1 - p0) if v0 == v0 and p0 == p0 and p1 == p1 else float("nan")
            bought = (v1 - v0) * p1 if p1 == p1 else float("nan")
        rows.append(
            {
                "iso3": c,
                "start": start,
                "end": end,
                "reserves_start_bn": t0 / 1e9,
                "reserves_end_bn": t1 / 1e9,
                "change_bn": (t1 - t0) / 1e9,
                "gold_start_bn": g0 / 1e9,
                "gold_end_bn": g1 / 1e9,
                "gold_tonnes_start": v0 / TROY_OZ_PER_TONNE,
                "gold_tonnes_end": v1 / TROY_OZ_PER_TONNE,
                "usd_per_oz_start": p0,
                "usd_per_oz_end": p1,
                "gold_price_effect_bn": price / 1e9,
                "gold_bought_bn": bought / 1e9,
                "other_bn": ((t1 - t0) - (g1 - g0)) / 1e9,
            }
        )
    df = pd.DataFrame(rows)
    df["gold_share_end"] = df.gold_end_bn / df.reserves_end_bn
    df["price_share_of_change"] = df.gold_price_effect_bn / df.change_bn
    df.round(4).to_csv(out, index=False)
    print(f"{len(df)} countries -> {out}")


if __name__ == "__main__":
    main()
