"""Slim the CEPII Gravity CSV (1.2 GB) to the columns the story needs.

    python analysis/colonial-trade/extract.py GRAVITY_CSV OUT_DIR
Gravity: CEPII, V202211, https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=8
"""

import sys

import pandas as pd

cols = [
    "year",
    "iso3_o",
    "iso3_d",
    "dist",
    "contig",
    "comlang_off",
    "comcol",
    "col_dep_ever",
    "col_dep",
    "col_dep_end_year",
    "gdp_o",
    "gdp_d",
    "pop_o",
    "pop_d",
    "eu_o",
    "eu_d",
    "tradeflow_baci",
    "country_exists_o",
    "country_exists_d",
]
parts = []
for ch in pd.read_csv(sys.argv[1], usecols=cols, chunksize=500_000, low_memory=False):
    parts.append(ch[(ch.year >= 1995)])
df = pd.concat(parts)
df.to_parquet(f"{sys.argv[2]}/gravity_slim.parquet") if False else df.to_csv(
    f"{sys.argv[2]}/gravity_slim.csv.gz", index=False
)
print(len(df))
