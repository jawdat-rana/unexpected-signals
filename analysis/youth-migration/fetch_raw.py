"""Download the open data behind the youth-migration and remittances analysis.

Sources (all free to reuse with attribution):

- World Bank World Development Indicators (CC BY 4.0): remittances received,
  exports, GDP per head, population and youth share, for every country and year.
- UN DESA International Migrant Stock 2024: migrants by country of origin and
  destination, 1990-2024 ("UN DESA, Population Division").
- UN World Population Prospects 2024: median age and population by country
  ("UN DESA, Population Division, WPP 2024").

Standard library only. Runs in GitHub Actions (these hosts are not reachable
from every environment) and writes into OUT_DIR:

    wdi/<indicator>.csv        iso3,country,year,value
    wdi/countries.csv          iso3,name,region,income_group,lending
    undesa_ims_2024_origin_destination.xlsx
    wpp2024_demographic_indicators.csv.gz
    manifest.csv               file,source,bytes,status

    python analysis/youth-migration/fetch_raw.py OUT_DIR
"""

from __future__ import annotations

import csv
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HEADERS = {"User-Agent": "unexpected-signals (github.com/jawdat-rana/unexpected-signals)"}

WDI = {
    "BX.TRF.PWKR.CD.DT": "Personal remittances, received (current US$)",
    "BX.TRF.PWKR.DT.GD.ZS": "Personal remittances, received (% of GDP)",
    "BM.TRF.PWKR.CD.DT": "Personal remittances, paid (current US$)",
    "BX.GSR.GNFS.CD": "Exports of goods and services (BoP, current US$)",
    "BX.GSR.MRCH.CD": "Goods exports (BoP, current US$)",
    "BX.KLT.DINV.CD.WD": "Foreign direct investment, net inflows (BoP, current US$)",
    "DT.ODA.ODAT.CD": "Net official development assistance received (current US$)",
    "NY.GDP.MKTP.CD": "GDP (current US$)",
    "NY.GDP.PCAP.PP.KD": "GDP per capita, PPP (constant 2021 international $)",
    "NY.GNP.PCAP.CD": "GNI per capita, Atlas method (current US$)",
    "SP.POP.TOTL": "Population, total",
    "SP.POP.0014.TO.ZS": "Population ages 0-14 (% of total)",
    "SM.POP.TOTL": "International migrant stock, total",
    "SL.UEM.1524.ZS": "Unemployment, youth total (% of labor force ages 15-24, modeled ILO)",
}
WB_URL = "https://api.worldbank.org/v2/country/all/indicator/{ind}?format=json&per_page=20000&date=1990:2025&page={page}"
WB_COUNTRIES = "https://api.worldbank.org/v2/country?format=json&per_page=400"

# UN DESA has renamed these files before; try each until one works.
IMS_URLS = [
    "https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx",
    "https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/files/documents/2024/Jan/undesa_pd_2024_ims_stock_by_sex_destination_and_origin.xlsx",
]
WPP_URLS = [
    "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Demographic_Indicators_Medium.csv.gz",
]


def get(url: str, tries: int = 6) -> bytes:
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=300) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code == 404:
                raise
            if attempt == tries - 1:
                raise
            print(f"  retry {url}: {exc}")
            time.sleep(20 * (attempt + 1))  # the World Bank API has bursts of 502s
    raise RuntimeError("unreachable")


def main(out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    (out / "wdi").mkdir(exist_ok=True)
    manifest = []

    for ind, label in WDI.items():
        rows, page, pages = [], 1, 1
        try:
            while page <= pages:
                meta, data = json.loads(get(WB_URL.format(ind=ind, page=page)))
                pages = meta["pages"]
                for r in data or []:
                    if r["value"] is not None:
                        rows.append(
                            [r["countryiso3code"], r["country"]["value"], r["date"], r["value"]]
                        )
                page += 1
            path = out / "wdi" / f"{ind}.csv"
            with path.open("w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow(["iso3", "country", "year", "value"])
                w.writerows(rows)
            manifest.append([f"wdi/{ind}.csv", label, path.stat().st_size, f"ok {len(rows)} rows"])
            print(f"{ind}: {len(rows)} rows")
        except Exception as exc:  # keep going; the manifest says what failed
            manifest.append([f"wdi/{ind}.csv", label, 0, f"failed: {exc}"])
            print(f"{ind}: FAILED {exc}")

    try:
        meta, data = json.loads(get(WB_COUNTRIES))
        path = out / "wdi" / "countries.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["iso3", "name", "region", "income_group", "lending"])
            for c in data:
                w.writerow(
                    [
                        c["id"],
                        c["name"],
                        c["region"]["value"],
                        c["incomeLevel"]["value"],
                        c["lendingType"]["value"],
                    ]
                )
        manifest.append(
            ["wdi/countries.csv", "World Bank country metadata", path.stat().st_size, "ok"]
        )
    except Exception as exc:
        manifest.append(["wdi/countries.csv", "World Bank country metadata", 0, f"failed: {exc}"])

    for name, urls, label in [
        (
            "undesa_ims_2024_origin_destination.xlsx",
            IMS_URLS,
            "UN DESA International Migrant Stock 2024",
        ),
        ("wpp2024_demographic_indicators.csv.gz", WPP_URLS, "UN World Population Prospects 2024"),
    ]:
        status = "failed"
        for url in urls:
            try:
                body = get(url)
                (out / name).write_bytes(body)
                status = f"ok {url}"
                break
            except Exception as exc:
                status = f"failed: {exc} ({url})"
                print(f"{name}: {status}")
        size = (out / name).stat().st_size if (out / name).exists() else 0
        manifest.append([name, label, size, status])
        print(f"{name}: {status}")

    with (out / "manifest.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["file", "source", "bytes", "status"])
        w.writerows(manifest)
    # A partial fetch must not replace a complete one on the raw branch.
    failed = [row[0] for row in manifest if str(row[3]).startswith("failed")]
    if failed:
        print("Failed: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "raw")))
