"""Does trade still echo empire? CEPII Gravity -> chart-ready CSVs.

    python analysis/colonial-trade/extract.py Gravity_V202211.csv OUT_DIR   # once
    python analysis/colonial-trade/prepare.py OUT_DIR/gravity_slim.csv.gz \
        stories/colonial-trade-ties/data

Colony lists are hand-compiled (COLONIES below), NOT CEPII's col_dep_ever flag, which
leaves out Indonesia (Dutch East Indies) and Congo (Belgium), and includes oddities such
as Spain-USA. Independence years are the year the colony became a sovereign state.
"""

import sys

import numpy as np
import pandas as pd

COLONIES = {  # colonizer -> {colony ISO3: independence year}
    "NLD": {"IDN": 1949, "SUR": 1975},
    "PRT": {"BRA": 1822, "AGO": 1975, "MOZ": 1975, "GNB": 1974, "CPV": 1975, "STP": 1975},
    "GBR": {
        "IND": 1947,
        "PAK": 1947,
        "NGA": 1960,
        "GHA": 1957,
        "KEN": 1963,
        "MYS": 1957,
        "SGP": 1965,
        "JAM": 1962,
    },
    "FRA": {
        "DZA": 1962,
        "MAR": 1956,
        "TUN": 1956,
        "SEN": 1960,
        "CIV": 1960,
        "CMR": 1960,
        "VNM": 1954,
        "MDG": 1960,
    },
    "ESP": {"MEX": 1821, "ARG": 1816, "COL": 1819, "CHL": 1818, "PER": 1821, "PHL": 1898},
}
NAMES = {
    "NLD": "Netherlands",
    "PRT": "Portugal",
    "GBR": "United Kingdom",
    "FRA": "France",
    "ESP": "Spain",
    "IDN": "Indonesia",
    "SUR": "Suriname",
    "BRA": "Brazil",
    "AGO": "Angola",
    "MOZ": "Mozambique",
    "GNB": "Guinea-Bissau",
    "CPV": "Cabo Verde",
    "STP": "São Tomé and Príncipe",
    "IND": "India",
    "PAK": "Pakistan",
    "NGA": "Nigeria",
    "GHA": "Ghana",
    "KEN": "Kenya",
    "MYS": "Malaysia",
    "SGP": "Singapore",
    "JAM": "Jamaica",
    "DZA": "Algeria",
    "MAR": "Morocco",
    "TUN": "Tunisia",
    "SEN": "Senegal",
    "CIV": "Côte d'Ivoire",
    "CMR": "Cameroon",
    "VNM": "Vietnam",
    "MDG": "Madagascar",
    "MEX": "Mexico",
    "ARG": "Argentina",
    "COL": "Colombia",
    "CHL": "Chile",
    "PER": "Peru",
    "PHL": "Philippines",
}
Y0, Y1 = 2000, 2020
src, out = sys.argv[1], sys.argv[2]
d = pd.read_csv(src)
d = d[(d.country_exists_o == 1) & (d.country_exists_d == 1) & d.year.between(Y0, Y1)].copy()
d = d[d.iso3_o != d.iso3_d]
d["x"] = d.tradeflow_baci * 1000  # BACI is in thousand US$
d = d[d.x.notna()]
col_pairs = {(c, k): y for c, ks in COLONIES.items() for k, y in ks.items()}

# world imports by destination and year (all exporters), to give the neutral benchmark
M = d.groupby(["year", "iso3_d"]).x.sum().rename("M").reset_index()


def intensity(c, group, year, direction):
    """Share of c's trade that goes to `group`, divided by the group's share of the
    world's trade with everybody except c. >1 means c is over-exposed to the group."""
    if direction == "export":  # c -> group
        s = d[(d.year == year) & (d.iso3_o == c)]
        part = s[s.iso3_d.isin(group)].x.sum()
        tot = s.x.sum()
        w = d[(d.year == year) & (d.iso3_o != c) & (d.iso3_d != c)]
        base = w[w.iso3_d.isin(group)].x.sum() / w.x.sum()
    else:  # group -> c  (c's imports)
        s = d[(d.year == year) & (d.iso3_d == c)]
        part = s[s.iso3_o.isin(group)].x.sum()
        tot = s.x.sum()
        w = d[(d.year == year) & (d.iso3_o != c) & (d.iso3_d != c)]
        base = w[w.iso3_o.isin(group)].x.sum() / w.x.sum()
    return part, tot, base


rows = []
for c, ks in COLONIES.items():
    for y in range(Y0, Y1 + 1):
        for dr in ("export", "import"):
            part, tot, base = intensity(c, list(ks), y, dr)
            rows.append(
                dict(
                    colonizer=c,
                    year=y,
                    direction=dr,
                    share=part / tot,
                    world_share=base,
                    intensity=(part / tot) / base,
                    usd_bn=part / 1e9,
                )
            )
grp = pd.DataFrame(rows)
grp["colonizer_name"] = grp.colonizer.map(NAMES)
grp.round(5).to_csv(f"{out}/group_intensity.csv", index=False)

# pair level, NL and PT
prow = []
for c in ("NLD", "PRT"):
    for k, ind in COLONIES[c].items():
        for y in range(Y0, Y1 + 1):
            for dr in ("export", "import"):
                part, tot, base = intensity(c, [k], y, dr)
                prow.append(
                    dict(
                        colonizer=c,
                        colony=k,
                        name=NAMES[k],
                        independence=ind,
                        year=y,
                        direction=dr,
                        share=part / tot,
                        world_share=base,
                        intensity=(part / tot) / base if base > 0 and part > 0 else np.nan,
                        usd_m=part / 1e6,
                    )
                )
pd.DataFrame(prow).round(6).to_csv(f"{out}/pair_intensity.csv", index=False)

# does the echo fade? intensity 2018-2020 average vs years since independence, every listed pair
frows = []
for (c, k), ind in col_pairs.items():
    vals = {}
    for dr in ("export", "import"):
        v = []
        for y in (2018, 2019, 2020):
            part, tot, base = intensity(c, [k], y, dr)
            v.append((part, tot, base))
        part = sum(a for a, _, _ in v)
        tot = sum(b for _, b, _ in v)
        base = np.mean([cc for _, _, cc in v])
        vals[dr] = (part / tot) / base if part > 0 else np.nan
    frows.append(
        dict(
            colonizer=c,
            colonizer_name=NAMES[c],
            colony=k,
            colony_name=NAMES.get(k, k),
            independence=ind,
            years_since=2019 - ind,
            export_intensity=vals["export"],
            import_intensity=vals["import"],
        )
    )
pd.DataFrame(frows).round(3).to_csv(f"{out}/fade.csv", index=False)

# peer check: the colony next to its neighbours that were never colonised by that colonizer
PEERS = {
    "NLD": ["IDN", "THA", "VNM", "MYS", "PHL", "IND", "KOR", "JPN", "CHN", "SGP"],
    "PRT": [
        "BRA",
        "MEX",
        "ARG",
        "COL",
        "CHL",
        "PER",
        "ZAF",
        "EGY",
        "MAR",
        "NGA",
        "GHA",
        "AGO",
        "MOZ",
    ],
}
prow = []
for c, ps in PEERS.items():
    for k in ps:
        part, tot, base = intensity(c, [k], 2020, "export")
        prow.append(
            dict(
                colonizer=c,
                partner=k,
                colony=int((c, k) in col_pairs),
                usd_m=part / 1e6,
                intensity=(part / tot) / base if base > 0 else np.nan,
            )
        )
pd.DataFrame(prow).round(3).to_csv(f"{out}/peers_2020.csv", index=False)


# PPML gravity: do colonial pairs trade more than size, distance, language and EU explain?
def ppml(year):
    s = d[d.year == year].copy()
    s = s[(s.gdp_o > 0) & (s.gdp_d > 0) & (s.dist > 0)]
    s["col"] = [
        int(((a, b) in col_pairs) or ((b, a) in col_pairs))
        for a, b in zip(s.iso3_o, s.iso3_d, strict=True)
    ]
    s["nlpt"] = [
        int(a in ("NLD", "PRT") or b in ("NLD", "PRT")) * c
        for a, b, c in zip(s.iso3_o, s.iso3_d, s.col, strict=True)
    ]
    s["eu"] = ((s.eu_o == 1) & (s.eu_d == 1)).astype(int)
    X = np.column_stack(
        [
            np.ones(len(s)),
            np.log(s.gdp_o),
            np.log(s.gdp_d),
            np.log(s.dist),
            s.contig.fillna(0),
            s.comlang_off.fillna(0),
            s.eu,
            s.col,
            s.nlpt,
        ]
    )
    names = [
        "const",
        "ln_gdp_exporter",
        "ln_gdp_importer",
        "ln_distance",
        "contiguous",
        "common_language",
        "both_in_EU",
        "colonial_pair",
        "extra_for_NL_PT_pairs",
    ]
    y = s.x.values
    b = np.zeros(X.shape[1])
    b[0] = np.log(y.mean())
    for _ in range(60):
        mu = np.exp(X @ b)
        z = X @ b + (y - mu) / mu
        W = mu
        bn = np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (W * z))
        if np.abs(bn - b).max() < 1e-9:
            b = bn
            break
        b = bn
    mu = np.exp(X @ b)
    r = y - mu
    A = np.linalg.inv(X.T @ (X * mu[:, None]))
    Bm = X.T @ (X * (r**2)[:, None])
    V = A @ Bm @ A
    se = np.sqrt(np.diag(V))
    return [
        dict(year=year, term=n, coef=c, se=e, n=len(s))
        for n, c, e in zip(names, b, se, strict=True)
    ]


g = pd.DataFrame([r for y in (2000, 2010, 2019) for r in ppml(y)])
g["multiplier"] = np.exp(g.coef)
g["lo"] = np.exp(g.coef - 1.96 * g.se)
g["hi"] = np.exp(g.coef + 1.96 * g.se)
g.round(4).to_csv(f"{out}/gravity_fit.csv", index=False)
print(
    g[g.term.isin(["colonial_pair", "extra_for_NL_PT_pairs", "common_language", "ln_distance"])]
    .round(3)
    .to_string()
)
