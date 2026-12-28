"""Join migration, age, income and remittance data into one table per country.

Reads the raw files from the `raw-migration` branch (see fetch_raw.py) and writes
countries_2024.csv: one row per country with the 2024 emigrant stock (UN DESA),
emigration rate, median age (WPP 2024), GDP per head (PPP), remittances,
exports and the ratio between them (World Bank, latest year up to 2024).

    git worktree add /tmp/raw-migration origin/raw-migration
    python analysis/youth-migration/prepare.py /tmp/raw-migration analysis/youth-migration
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


def wdi_latest(raw: Path, ind: str, upto: int = 2024) -> pd.Series:
    df = pd.read_csv(raw / "wdi" / f"{ind}.csv")
    df = df[(df.year <= upto) & df.iso3.notna()].sort_values("year")
    last = df.groupby("iso3").last()
    return last["value"].rename(ind), last["year"].rename(ind + "_year")


def main(raw: Path, out: Path) -> None:
    wpp = pd.read_csv(raw / "wpp2024_demographic_indicators.csv.gz", low_memory=False)
    wpp = wpp[(wpp.LocTypeName == "Country/Area") & (wpp.Time == 2024)]
    wpp = wpp[["LocID", "ISO3_code", "Location", "MedianAgePop", "TPopulation1July"]].rename(
        columns={
            "ISO3_code": "iso3",
            "Location": "country",
            "MedianAgePop": "median_age",
            "TPopulation1July": "population_k",
        }
    )

    ims = pd.read_excel(raw / "undesa_ims_2024_origin_destination.xlsx", "Table 1", header=10)
    ims.columns = [str(c).replace(".0", "") for c in ims.columns]
    world = ims[ims["Location code of destination"] == 900]
    emig = world[["Location code of origin", "2024", "2000"]].rename(
        columns={
            "Location code of origin": "LocID",
            "2024": "emigrants_2024",
            "2000": "emigrants_2000",
        }
    )
    t = wpp.merge(emig, on="LocID", how="left")
    t["emigration_rate"] = t.emigrants_2024 / (t.population_k * 1000 + t.emigrants_2024)

    for ind, name in [
        ("NY.GDP.PCAP.PP.KD", "gdp_pc_ppp"),
        ("BX.TRF.PWKR.CD.DT", "remittances_usd"),
        ("BX.TRF.PWKR.DT.GD.ZS", "remittances_pct_gdp"),
        ("BX.GSR.MRCH.CD", "goods_exports_usd"),
        ("BX.GSR.GNFS.CD", "exports_gs_usd"),
        ("BX.KLT.DINV.CD.WD", "fdi_usd"),
        ("DT.ODA.ODAT.CD", "aid_usd"),
        ("SP.POP.0014.TO.ZS", "under15_pct"),
    ]:
        val, yr = wdi_latest(raw, ind)
        t = t.join(val.rename(name), on="iso3").join(yr.rename(name + "_year"), on="iso3")
    meta = pd.read_csv(raw / "wdi" / "countries.csv").set_index("iso3")
    t = t.join(meta[["region", "income_group"]], on="iso3")
    t["remit_to_goods"] = t.remittances_usd / t.goods_exports_usd
    t["remit_to_exports"] = t.remittances_usd / t.exports_gs_usd
    t = t.drop(columns="LocID").sort_values("country")
    t.to_csv(out / "countries_2024.csv", index=False, float_format="%.6g")
    print(f"{len(t)} countries -> {out / 'countries_2024.csv'}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
