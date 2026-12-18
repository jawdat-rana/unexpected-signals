"""Chart data for the story "Living on pay cheques from abroad".

Reads the raw files from the `raw-migration` branch (see fetch_raw.py) and
writes three small CSVs into stories/pay-cheques-from-abroad/data/:

- dependence.csv  low- and middle-income countries with the largest personal
                  remittances relative to GDP, in the latest year (2023-2025)
                  that has remittances, exports and GDP, with remittances as a
                  share of all exports and the share of emigrants who live in
                  the single largest destination country.
- hump.csv        every country: share of people born there who live abroad
                  (UN DESA 2024) against GDP per head (PPP, 2024).
- hump_bands.csv  median share abroad per band of GDP per head.

It also prints the numbers quoted in the text.

    git worktree add /tmp/raw-migration origin/raw-migration
    python analysis/youth-migration/remittances.py /tmp/raw-migration \
        stories/pay-cheques-from-abroad/data
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

FIRST_YEAR = 2023  # older figures are too stale to rank against 2025 ones
LAST_YEAR = 2025
TOP = 20

# UN DESA uses its own names; map the ones that differ from the World Bank's.
NAME = {
    "Russian Federation": "Russia",
    "United States of America": "United States",
    "Republic of Korea": "South Korea",
    "Türkiye": "Türkiye",
    "Iran (Islamic Republic of)": "Iran",
    "Kyrgyz Republic": "Kyrgyzstan",
    "Gambia, The": "Gambia",
    "Egypt, Arab Rep.": "Egypt",
    "Yemen, Rep.": "Yemen",
    "Congo, Dem. Rep.": "DR Congo",
    "Congo, Rep.": "Congo",
    "Hong Kong SAR, China": "Hong Kong",
    "Iran, Islamic Rep.": "Iran",
    "Korea, Rep.": "South Korea",
    "Somalia, Fed. Rep.": "Somalia",
    "Micronesia, Fed. Sts.": "Micronesia",
    "West Bank and Gaza": "Palestine",
}


def wdi(raw: Path, ind: str, name: str) -> pd.DataFrame:
    d = pd.read_csv(raw / "wdi" / f"{ind}.csv").dropna(subset=["iso3"])
    return d[["iso3", "year", "value"]].rename(columns={"value": name})


def main(raw: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    meta = pd.read_csv(raw / "wdi" / "countries.csv")
    meta = meta[meta.region.notna() & (meta.region.str.strip() != "Aggregates")]
    names = meta.set_index("iso3").name.replace(NAME)

    # --- dependence: remittances vs GDP and exports, same year per country ---
    m = (
        wdi(raw, "BX.TRF.PWKR.CD.DT", "remittances")
        .merge(wdi(raw, "BX.GSR.GNFS.CD", "exports"), on=["iso3", "year"])
        .merge(wdi(raw, "NY.GDP.MKTP.CD", "gdp"), on=["iso3", "year"])
        .merge(wdi(raw, "BX.GSR.MRCH.CD", "goods_exports"), on=["iso3", "year"], how="left")
    )
    m = m[m.iso3.isin(meta.iso3) & m.year.between(FIRST_YEAR, LAST_YEAR)]
    m = m.sort_values("year").groupby("iso3").last().reset_index()
    m = m.join(meta.set_index("iso3")[["income_group", "region"]], on="iso3")
    lmic = m[
        m.income_group.isin(["Low income", "Lower middle income", "Upper middle income"])
    ].copy()
    lmic["country"] = lmic.iso3.map(names)
    lmic["pct_gdp"] = lmic.remittances / lmic.gdp * 100
    lmic["pct_exports"] = lmic.remittances / lmic.exports * 100

    # Largest destination of each country's emigrants (UN DESA 2024).
    ims = pd.read_excel(raw / "undesa_ims_2024_origin_destination.xlsx", "Table 1", header=10)
    ims.columns = [str(c).replace(".0", "") for c in ims.columns]
    wpp = pd.read_csv(
        raw / "wpp2024_demographic_indicators.csv.gz",
        low_memory=False,
        usecols=["LocID", "ISO3_code", "LocTypeName", "Time", "TPopulation1July", "MedianAgePop"],
    )
    wpp = wpp[(wpp.LocTypeName == "Country/Area") & (wpp.Time == 2024)]
    loc_iso = wpp.set_index("LocID").ISO3_code
    dest_col = "Region, development group, country or area of destination"
    pairs = ims[
        ims["Location code of destination"].isin(loc_iso.index)
        & ims["Location code of origin"].isin(loc_iso.index)
    ].copy()
    pairs["n"] = pd.to_numeric(pairs["2024"], errors="coerce")
    pairs["origin"] = pairs["Location code of origin"].map(loc_iso)
    pairs["dest"] = pairs[dest_col].str.replace("*", "", regex=False).str.strip().replace(NAME)
    world = ims[ims["Location code of destination"] == 900].copy()
    world["origin"] = world["Location code of origin"].map(loc_iso)
    total = world.dropna(subset=["origin"]).set_index("origin")["2024"].astype(float)
    top = pairs.dropna(subset=["n"]).sort_values("n").groupby("origin").last()
    lmic["top_destination"] = lmic.iso3.map(top.dest)
    lmic["top_destination_pct"] = lmic.iso3.map(top.n) / lmic.iso3.map(total) * 100

    dep = lmic.sort_values("pct_gdp", ascending=False).head(TOP)
    cols = [
        "iso3",
        "country",
        "year",
        "region",
        "remittances",
        "gdp",
        "exports",
        "goods_exports",
        "pct_gdp",
        "pct_exports",
        "top_destination",
        "top_destination_pct",
    ]
    dep[cols].to_csv(out / "dependence.csv", index=False, float_format="%.4g")

    # --- hump: share abroad vs income ---
    pop = wpp.set_index("ISO3_code").TPopulation1July * 1000
    gdppc = wdi(raw, "NY.GDP.PCAP.PP.KD", "gdp_pc_ppp")
    gdppc = gdppc[gdppc.year == 2024].set_index("iso3").gdp_pc_ppp
    h = pd.DataFrame({"emigrants": total, "population": pop}).dropna()
    h = h[h.index.isin(meta.iso3)]
    h["gdp_pc_ppp"] = gdppc
    h = h.dropna()
    h = h[h.population >= 1_000_000]  # tiny islands swamp the picture
    # Puerto Ricans on the US mainland moved within one country, not abroad.
    h = h[h.index != "PRI"]
    h["pct_abroad"] = h.emigrants / (h.population + h.emigrants) * 100
    h["country"] = h.index.map(names)
    h["median_age"] = wpp.set_index("ISO3_code").MedianAgePop
    h.index.name = "iso3"
    h.reset_index()[
        ["iso3", "country", "population", "emigrants", "pct_abroad", "gdp_pc_ppp", "median_age"]
    ].to_csv(out / "hump.csv", index=False, float_format="%.4g")

    edges = [0, 2500, 5000, 10000, 20000, 40000, 80000, 1e9]
    labels = ["under $2.5k", "$2.5–5k", "$5–10k", "$10–20k", "$20–40k", "$40–80k", "over $80k"]
    h["band"] = pd.cut(h.gdp_pc_ppp, edges, labels=labels, right=False)
    bands = h.groupby("band", observed=True).agg(
        countries=("pct_abroad", "size"),
        median_pct_abroad=("pct_abroad", "median"),
        lo=("gdp_pc_ppp", "min"),
        hi=("gdp_pc_ppp", "max"),
    )
    pairs_lo_hi = zip(edges[:-1], edges[1:], strict=True)
    bands["mid"] = [np.sqrt(max(a, 1000) * min(b, 150000)) for a, b in pairs_lo_hi]
    bands.reset_index().to_csv(out / "hump_bands.csv", index=False, float_format="%.4g")

    # --- numbers quoted in the text ---
    pd.set_option("display.width", 200)
    print(
        dep[["country", "year", "pct_gdp", "pct_exports", "top_destination", "top_destination_pct"]]
        .round(1)
        .to_string(index=False)
    )
    print("\nRemittances above all exports of goods and services:")
    print(
        lmic[lmic.pct_exports > 100][["country", "year", "pct_exports"]]
        .round(0)
        .to_string(index=False)
    )
    print("\nIncome bands:\n", bands.round(1).to_string())
    print(f"\nAll countries 1m+: median share abroad {h.pct_abroad.median():.1f}%")
    for iso in ["PAK", "IND", "BGD", "NPL", "TJK", "PHL", "NLD", "MEX", "GTM"]:
        if iso in h.index:
            r = h.loc[iso]
            rank = int((h.pct_abroad > r.pct_abroad).sum() + 1)
            print(
                f"{r.country}: {r.pct_abroad:.1f}% abroad, rank {rank}/{len(h)}, "
                f"emigrants {r.emigrants:,.0f}"
            )
    pak = m.set_index("iso3").loc["PAK"]
    print(
        f"\nPakistan {int(pak.year)}: remittances ${pak.remittances / 1e9:.2f}bn,"
        f" exports g+s ${pak.exports / 1e9:.2f}bn,"
        f" goods ${pak.goods_exports / 1e9:.2f}bn"
    )
    pk = pairs[pairs.origin == "PAK"].dropna(subset=["n"]).sort_values("n", ascending=False)
    gulf = pk[
        pk.dest.isin(["Saudi Arabia", "United Arab Emirates", "Kuwait", "Qatar", "Oman", "Bahrain"])
    ].n.sum()
    print(f"Pakistan emigrants in Gulf states: {gulf / total['PAK'] * 100:.0f}%")

    agg = {}
    for ind, nm in [
        ("BX.TRF.PWKR.CD.DT", "remittances"),
        ("BX.KLT.DINV.CD.WD", "fdi"),
        ("DT.ODA.ODAT.CD", "oda"),
    ]:
        d = pd.read_csv(raw / "wdi" / f"{ind}.csv")
        agg[nm] = d[d.iso3 == "LMY"].set_index("year").value
    a = pd.DataFrame(agg).loc[2015:]
    print("\nLow & middle income totals ($bn):\n", (a / 1e9).round(0).to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
