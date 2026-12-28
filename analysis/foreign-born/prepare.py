"""Foreign-born share and origin mix for ten countries.

Reads the UN DESA International Migrant Stock 2024 workbook and UN WPP 2024
from the raw-migration branch (see analysis/youth-migration/fetch_raw.py):

    git worktree add /tmp/raw-migration origin/raw-migration
    python analysis/foreign-born/prepare.py /tmp/raw-migration stories/who-lives-here/data
"""
import sys, pandas as pd

raw, out = sys.argv[1], sys.argv[2]
NAMES = {  # DESA destination name -> (label, WPP name)
    "Qatar": ("Qatar", "Qatar"), "United Arab Emirates": ("UAE", "United Arab Emirates"),
    "Kuwait": ("Kuwait", "Kuwait"), "Bahrain": ("Bahrain", "Bahrain"), "Oman": ("Oman", "Oman"),
    "Saudi Arabia": ("Saudi Arabia", "Saudi Arabia"), "Australia*": ("Australia", "Australia"),
    "Netherlands*": ("Netherlands", "Netherlands"), "Denmark*": ("Denmark", "Denmark"),
    "United States of America*": ("USA", "United States of America"),
}
d = pd.read_excel(f"{raw}/undesa_ims_2024_origin_destination.xlsx", "Table 1", header=10)
d.columns = [str(c) for c in d.columns]
dc, oc, code = d.columns[1], d.columns[5], "Location code of origin"
p = pd.read_csv(f"{raw}/wpp2024_demographic_indicators.csv.gz",
                usecols=["Location", "Time", "TPopulation1July", "Variant"], low_memory=False)
p = p[(p.Time == 2024) & (p.Variant == "Medium")].set_index("Location").TPopulation1July * 1000
rows, origins = [], []
for dest, (label, wpp) in NAMES.items():
    s = d[d[dc] == dest]
    fb = float(s[s[oc] == "World"]["2024"].iloc[0])
    c = s[s[code] < 900].sort_values("2024", ascending=False)
    top = c.iloc[0]
    rows.append(dict(country=label, foreign_born=fb, population=round(p[wpp]), foreign_born_pct=100 * fb / p[wpp],
                     top_origin=str(top[oc]).rstrip("*"), top_origin_pct=100 * top["2024"] / fb,
                     origins_over_1000=int((c["2024"] >= 1000).sum())))
    for _, r in c.head(5).iterrows():
        origins.append(dict(country=label, origin=str(r[oc]).rstrip("*"), people=int(r["2024"]), pct_of_foreign_born=100 * r["2024"] / fb))
pd.DataFrame(rows).sort_values("foreign_born_pct", ascending=False).round(1).to_csv(f"{out}/foreign_born.csv", index=False)
pd.DataFrame(origins).round(1).to_csv(f"{out}/top_origins.csv", index=False)
