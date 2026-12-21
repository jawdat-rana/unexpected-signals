"""Turn the IMF ARA data file (aradata.xlsx) into one tidy CSV.

    python analysis/currency-reserves/tidy_ara.py RAW_DIR OUT_CSV

RAW_DIR is a checkout of the raw-reserves branch. Output columns: iso3,
country, region, year, reserves_bn (incl. gold), ara_bn, reserves_pct_ara,
imports_bn, exports_bn, st_debt_bn, broad_money_bn, regime, plus the IMF's
"other liabilities" input. Source: IMF, Assessing Reserve Adequacy (ARA) data,
78 emerging markets, last updated 28 Oct 2026 (October 2026 WEO vintage).
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import openpyxl

SHEETS = {
    "ARA_EM Metric": "ara_bn",
    "Reserves _%ARA_metric": "reserves_pct_ara",
    "Reserves": "reserves_bn",
    "Imports": "imports_bn",
    "Exports": "exports_bn",
    "Short-term Debt": "st_debt_bn",
    "Broad Money": "broad_money_bn",
    "Other Liability": "other_liab_bn",
    "Ex_type": "regime",
}


def read_sheet(ws, field: str, rows: dict, names: dict) -> None:
    it = ws.iter_rows(values_only=True)
    header = next(it)
    years = {
        i: int(str(h)[:4]) for i, h in enumerate(header) if isinstance(h, str) and h.endswith("A1")
    }
    next(it)  # column-number row
    blanks = 0
    for row in it:
        code = row[1] if len(row) > 1 else None
        if not isinstance(code, str) or len(code) != 3:
            blanks += 1
            if blanks > 20:
                break
            continue
        blanks = 0
        if field in ("ara_bn", "reserves_pct_ara"):
            names.setdefault(code, (row[0], row[3]))
        for i, y in years.items():
            v = row[i] if i < len(row) else None
            if v in (None, "", "#N/A", "#REF!", "#DIV/0!"):
                continue
            if field != "regime":
                try:
                    v = float(v)
                except (TypeError, ValueError):
                    continue
            rows.setdefault((code, y), {})[field] = v


def main() -> None:
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    wb = openpyxl.load_workbook(raw / "imf" / "aradata.xlsx", read_only=True, data_only=True)
    rows: dict = {}
    names: dict = {}
    for sheet, field in SHEETS.items():
        read_sheet(wb[sheet], field, rows, names)
    fields = ["iso3", "country", "region", "year", *SHEETS.values()]
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for (code, y), vals in sorted(rows.items()):
            if code not in names:
                continue
            w.writerow(
                {
                    "iso3": code,
                    "country": names[code][0],
                    "region": names[code][1],
                    "year": y,
                    **vals,
                }
            )
    print(f"{len(names)} countries -> {out}")


if __name__ == "__main__":
    main()
