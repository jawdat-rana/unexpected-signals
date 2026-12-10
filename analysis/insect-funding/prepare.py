"""Write the chart data for the eu-insect-farm-money story.

There is no open dataset behind this story: the ObSAF/Eurogroup report
publishes totals, not an award-level table. The numbers below are copied from
the report (December 2026 English edition), with the page section noted, so
anyone can check them against the PDF.

    python analysis/insect-funding/prepare.py
"""

from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "stories" / "eu-insect-farm-money" / "data"

TOTAL = 62.6  # EUR million, EU contribution awarded Jan 2023 to Oct 2026 (Part 1)
BANKRUPT = 1.4  # beneficiaries bankrupt or in insolvency proceedings (Part 3, 14% share)
SYKLUS = 7.5  # Syklus, removed from the Dutch register 10 Aug 2026 (Part 3)
DIFFICULTY_AND_ABOVE = 18.1  # 29% share: adds firms in difficulty (Part 3)
UNVERIFIED = 11.6  # 16 beneficiaries whose status could not be checked (Part 3)

IN_DIFFICULTY = round(DIFFICULTY_AND_ABOVE - BANKRUPT - SYKLUS, 1)
NO_SIGN = round(TOTAL - DIFFICULTY_AND_ABOVE - UNVERIFIED, 1)

ROWS = [
    ("Bankrupt or in insolvency", BANKRUPT, "failed"),
    ("Syklus: left the Dutch register, reason not published", SYKLUS, "unclear"),
    ("Still trading, signs of difficulty", IN_DIFFICULTY, "context"),
    ("Status could not be checked", UNVERIFIED, "context"),
    ("Trading, no sign of difficulty", NO_SIGN, "context"),
]


def main() -> None:
    assert abs(sum(r[1] for r in ROWS) - TOTAL) < 0.05
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "money_by_status.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["status", "eur_million", "share", "group"])
        for status, amount, group in ROWS:
            w.writerow([status, amount, round(amount / TOTAL, 3), group])
    print(f"wrote {len(ROWS)} rows to {OUT / 'money_by_status.csv'}")


if __name__ == "__main__":
    main()
