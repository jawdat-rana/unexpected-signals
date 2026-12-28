"""Chart data for the story "Gold did the saving" (stories/gold-did-the-saving).

    python analysis/currency-reserves/prepare.py RAW_DIR

RAW_DIR is a checkout of the raw-reserves branch. Writes to
stories/gold-did-the-saving/data/:

  world_monthly.csv   gold and non-gold official reserves, all reporters with a
                      full monthly series Jan 2024 - Oct 2026, US$ bn
  split_2025.csv      the 2025 change in reserves of every IRFCL reporter, split
                      into gold price, gold bought or sold, and everything else
  countries_2025.csv  the same split per emerging market, % of end-2024 reserves
  jordan_monthly.csv  Jordan's reserves, gold and the rest, monthly
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gold_effect import TROY_OZ_PER_TONNE, load  # noqa: E402

OUT = HERE.parent.parent / "stories" / "gold-did-the-saving" / "data"
AGGREGATES = {"G163"}
# No own currency to defend in 2025: euro members and dollarised economies.
NO_OWN_CURRENCY = {
    "HRV",
    "SVN",
    "SVK",
    "LTU",
    "LVA",
    "MNE",
    "PAN",
    "ECU",
    "SLV",
}  # euro-area total; its members and the ECB report separately
START, END = "2024-M12", "2025-M12"


def month_end(period: str) -> str:
    p = pd.Period(period.replace("-M", "-"), freq="M")
    return p.end_time.strftime("%Y-%m-%d")


def split(tot, gold, vol, c, start, end):
    t0, t1 = tot[(c, start)], tot[(c, end)]
    g0, g1 = gold.get((c, start), 0.0), gold.get((c, end), 0.0)
    v0, v1 = vol.get((c, start), 0.0), vol.get((c, end), 0.0)
    if (g0 and not v0) or (g1 and not v1):
        raise ValueError(f"{c}: gold value without gold volume")
    p0 = g0 / v0 if v0 else 0.0
    p1 = g1 / v1 if v1 else 0.0
    price = v0 * (p1 - p0)
    bought = (v1 - v0) * p1
    return {
        "start_bn": t0 / 1e9,
        "end_bn": t1 / 1e9,
        "gold_price_bn": price / 1e9,
        "gold_bought_bn": bought / 1e9,
        "other_bn": ((t1 - t0) - (g1 - g0)) / 1e9,
        "change_bn": (t1 - t0) / 1e9,
        "gold_share_end": g1 / t1 if t1 else 0.0,
        "usd_per_oz_end": p1,
        "tonnes_end": v1 / TROY_OZ_PER_TONNE,
    }


def main() -> None:
    raw = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    tot, gold, vol = load(raw, "IRFCL65_USD"), load(raw, "IRFCL56_USD"), load(raw, "IRFCL56V_FTO")
    names = (
        pd.read_csv(HERE / "out" / "ara_tidy.csv")[["iso3", "country"]]
        .drop_duplicates("iso3")
        .set_index("iso3")
        .country
    )
    em = set(names.index)

    # 1. World, monthly, balanced panel
    months = [f"{y}-M{m:02d}" for y in (2024, 2025, 2026) for m in range(1, 13)]
    months = [m for m in months if m <= "2026-M10"]
    countries = sorted(set(tot.index.get_level_values(0)) - AGGREGATES)
    full = [c for c in countries if all((c, m) in tot.index for m in months)]
    rows = []
    for m in months:
        t = sum(tot[(c, m)] for c in full)
        g = sum(gold.get((c, m), 0.0) for c in full)
        rows.append({"month": month_end(m), "gold_bn": g / 1e9, "other_bn": (t - g) / 1e9})
    pd.DataFrame(rows).round(1).to_csv(OUT / "world_monthly.csv", index=False)
    print(f"world_monthly: {len(full)} reporters with every month")

    # 2. 2025 split, all reporters
    per = {}
    for c in countries:
        try:
            per[c] = split(tot, gold, vol, c, START, END)
        except KeyError:
            continue
        except ValueError as err:
            print(f"left out: {err}")
    df = pd.DataFrame.from_dict(per, orient="index")
    s = df[["gold_price_bn", "gold_bought_bn", "other_bn", "change_bn"]].sum()
    pd.DataFrame(
        [
            {"part": "Gold already held, price rise", "bn": s.gold_price_bn},
            {"part": "Gold bought (net)", "bn": s.gold_bought_bn},
            {"part": "Everything else", "bn": s.other_bn},
            {"part": "Total change", "bn": s.change_bn},
        ]
    ).assign(reporters=len(df)).round(1).to_csv(OUT / "split_2025.csv", index=False)
    print(f"split_2025: {len(df)} reporters, {s.round(1).to_dict()}")

    # 3. Emerging markets in the IMF ARA set, US$2bn+ in reserves
    e = df[df.index.isin(em) & ~df.index.isin(NO_OWN_CURRENCY) & (df.start_bn >= 2)].copy()
    e["country"] = e.index.map(names)
    e["gold_price_pct"] = e.gold_price_bn / e.start_bn * 100
    e["rest_pct"] = (e.gold_bought_bn + e.other_bn) / e.start_bn * 100
    e["total_pct"] = e.change_bn / e.start_bn * 100
    e = e.sort_values("gold_price_pct", ascending=False)
    cols = [
        "country",
        "start_bn",
        "end_bn",
        "change_bn",
        "gold_price_bn",
        "gold_bought_bn",
        "other_bn",
        "gold_share_end",
        "gold_price_pct",
        "rest_pct",
        "total_pct",
    ]
    e.index.name = "iso3"
    e[cols].round(2).to_csv(OUT / "countries_2025.csv")
    print(f"countries_2025: {len(e)} emerging markets")

    # 4. Jordan
    rows = []
    for m in months:
        if ("JOR", m) not in tot.index:
            continue
        t, g = tot[("JOR", m)], gold.get(("JOR", m), 0.0)
        rows.append(
            {
                "month": month_end(m),
                "gold_bn": g / 1e9,
                "other_bn": (t - g) / 1e9,
                "tonnes": vol.get(("JOR", m), 0.0) / TROY_OZ_PER_TONNE,
            }
        )
    pd.DataFrame(rows).round(2).to_csv(OUT / "jordan_monthly.csv", index=False)


if __name__ == "__main__":
    main()
