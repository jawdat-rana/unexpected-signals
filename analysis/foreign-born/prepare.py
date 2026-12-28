"""Foreign-born share and origin mix for ten countries.

Reads the UN DESA International Migrant Stock 2024 workbook and UN WPP 2024
from the raw-migration branch (see analysis/youth-migration/fetch_raw.py):

    git worktree add /tmp/raw-migration origin/raw-migration
    python analysis/foreign-born/prepare.py /tmp/raw-migration stories/who-lives-here/data

citizens.csv holds the official citizen counts used where a country publishes them.
"""

import sys
from pathlib import Path

import pandas as pd

raw, out = sys.argv[1], sys.argv[2]
NAMES = {  # DESA destination name -> (label, WPP name)
    "Qatar": ("Qatar", "Qatar"),
    "United Arab Emirates": ("UAE", "United Arab Emirates"),
    "Kuwait": ("Kuwait", "Kuwait"),
    "Bahrain": ("Bahrain", "Bahrain"),
    "Oman": ("Oman", "Oman"),
    "Saudi Arabia": ("Saudi Arabia", "Saudi Arabia"),
    "Australia*": ("Australia", "Australia"),
    "Netherlands*": ("Netherlands", "Netherlands"),
    "Denmark*": ("Denmark", "Denmark"),
    "United States of America*": ("USA", "United States of America"),
}
d = pd.read_excel(f"{raw}/undesa_ims_2024_origin_destination.xlsx", "Table 1", header=10)
d.columns = [str(c) for c in d.columns]
dc, oc, code = d.columns[1], d.columns[5], "Location code of origin"
p = pd.read_csv(
    f"{raw}/wpp2024_demographic_indicators.csv.gz",
    usecols=["Location", "Time", "TPopulation1July", "Variant"],
    low_memory=False,
)
p = p[(p.Time == 2024) & (p.Variant == "Medium")].set_index("Location").TPopulation1July * 1000
official = pd.read_csv(Path(__file__).with_name("citizens.csv"))
official = official.set_index("country").non_citizen_pct

rows = []
for dest, (label, wpp) in NAMES.items():
    s = d[d[dc] == dest]
    fb = float(s[s[oc] == "World"]["2024"].iloc[0])
    top = s[s[code] < 900].sort_values("2024", ascending=False).iloc[0]
    nc = official.get("United Arab Emirates" if label == "UAE" else label)
    nc = float(nc) if nc == nc and nc is not None else None
    pct = 100 * fb / p[wpp]
    if label == "Qatar":
        basis = "non-citizens, adults 15+ (census 2020)"
    elif nc is not None:
        basis = "official non-citizen share"
    elif label == "UAE":
        basis = "UN estimate (no official split)"
    else:
        basis = "born abroad"
    rows.append(
        dict(
            country=label,
            foreign_born=fb,
            population=round(p[wpp]),
            foreign_born_pct=pct,
            non_citizen_pct=nc,
            basis=basis,
            shown_pct=nc if nc is not None else pct,
            top_origin=str(top[oc]).rstrip("*"),
            top_origin_pct=100 * top["2024"] / fb,
        )
    )
res = pd.DataFrame(rows).sort_values("foreign_born_pct", ascending=False).round(1)
res.to_csv(f"{out}/foreign_born.csv", index=False)
