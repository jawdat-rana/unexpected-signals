"""Compare the four IMF reserve-adequacy yardsticks for one year and list the
countries where they disagree most.

    python analysis/currency-reserves/measures.py ARA_CSV OUT_CSV [YEAR]

ARA_CSV comes from tidy_ara.py. Months of imports = reserves / imports x 12
(current-year imports, so it differs a little from IMF country reports, which
use next year's imports). ara_pct uses the IMF's default metric; for countries
with capital controls the IMF also publishes an adjusted metric (see README).
"""

from __future__ import annotations

import sys

import pandas as pd

# Euro-area members and dollarised economies: reserve adequacy means something
# else there (no own currency to defend), so they are flagged, not ranked.
NO_OWN_CURRENCY = {"HRV", "SVN", "SVK", "LTU", "LVA", "PAN", "ECU", "SLV", "MNE"}


def main() -> None:
    src, out = sys.argv[1], sys.argv[2]
    year = int(sys.argv[3]) if len(sys.argv) > 3 else 2025
    d = pd.read_csv(src)
    y = d[d.year == year].copy()
    y["months_imports"] = y.reserves_bn / y.imports_bn * 12
    y["pct_st_debt"] = y.reserves_bn / y.st_debt_bn * 100
    y["pct_broad_money"] = y.reserves_bn / y.broad_money_bn * 100
    y["ara_pct"] = y.reserves_pct_ara * 100
    y = y.dropna(subset=["ara_pct", "months_imports"])
    y["no_own_currency"] = y.iso3.isin(NO_OWN_CURRENCY)
    ranked = y[~y.no_own_currency]
    y.loc[ranked.index, "rank_months"] = ranked.months_imports.rank(ascending=False)
    y.loc[ranked.index, "rank_ara"] = ranked.ara_pct.rank(ascending=False)
    y["rank_gap"] = y.rank_months - y.rank_ara
    cols = [
        "iso3",
        "country",
        "year",
        "regime",
        "no_own_currency",
        "reserves_bn",
        "months_imports",
        "ara_pct",
        "pct_st_debt",
        "pct_broad_money",
        "rank_months",
        "rank_ara",
        "rank_gap",
    ]
    y[cols].sort_values("months_imports", ascending=False).round(2).to_csv(out, index=False)
    print(f"{len(y)} countries ({len(ranked)} ranked) -> {out}")


if __name__ == "__main__":
    main()
