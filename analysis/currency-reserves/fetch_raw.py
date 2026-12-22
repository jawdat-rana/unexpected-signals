"""Download raw sources for the currency-reserves analysis.

- IMF Assessing Reserve Adequacy (ARA) data file for emerging markets
- World Bank WDI reserve series (total, excluding gold, months of imports, ...)
- World Bank Pink Sheet monthly commodity prices (gold, USD/troy oz)
- IMF SDMX API: dataflow list and IRFCL structure (to find gold volumes)

Standard library only; runs in GitHub Actions (imf.org and worldbank.org are
not reachable from the analysis container):

    python analysis/currency-reserves/fetch_raw.py OUT_DIR
"""

from __future__ import annotations

import csv
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (unexpected-signals; github.com/jawdat-rana/unexpected-signals)"}
manifest: list[dict] = []

WB_INDICATORS = [
    "FI.RES.TOTL.CD",  # total reserves incl. gold, current US$
    "FI.RES.XGLD.CD",  # total reserves minus gold, current US$
    "FI.RES.TOTL.MO",  # total reserves in months of imports
    "FI.RES.TOTL.DT.ZS",  # total reserves, % of total external debt
    "DT.DOD.DSTC.CD",  # short-term external debt stocks, current US$
    "FM.LBL.BMNY.ZG",  # broad money growth (sanity)
    "NE.IMP.GNFS.CD",  # imports of goods and services, current US$
    "NY.GDP.MKTP.CD",  # GDP, current US$
]


def get(url: str, headers: dict | None = None, tries: int = 4) -> bytes:
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"{url}: {last}")


def log(item: str, status: str, detail: str = "") -> None:
    manifest.append({"item": item, "status": status, "detail": detail})
    print(f"{item:45} {status} {detail}", flush=True)


def save(out: Path, name: str, url: str, headers: dict | None = None) -> bytes | None:
    try:
        data = get(url, headers)
    except Exception as e:  # noqa: BLE001
        log(name, "FAILED", str(e)[:200])
        return None
    (out / name).parent.mkdir(parents=True, exist_ok=True)
    (out / name).write_bytes(data)
    log(name, "ok", f"{len(data):,} bytes from {url}")
    return data


def worldbank(out: Path) -> None:
    for ind in WB_INDICATORS:
        rows = []
        page, pages = 1, 1
        try:
            while page <= pages:
                url = (
                    f"https://api.worldbank.org/v2/country/all/indicator/{ind}"
                    f"?format=json&per_page=20000&date=1995:2026&page={page}"
                )
                meta, data = json.loads(get(url))
                pages = meta["pages"]
                for d in data or []:
                    rows.append(
                        {
                            "iso3": d["countryiso3code"],
                            "country": d["country"]["value"],
                            "year": d["date"],
                            "value": d["value"],
                            "lastupdated": meta.get("lastupdated", ""),
                        }
                    )
                page += 1
        except Exception as e:  # noqa: BLE001
            time.sleep(20)
            log(f"worldbank/{ind}.csv", "FAILED", str(e)[:200])
            continue
        path = out / "worldbank" / f"{ind}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        log(f"worldbank/{ind}.csv", "ok", f"{len(rows)} rows, updated {rows[0]['lastupdated']}")


def pink_sheet(out: Path) -> None:
    page = "https://www.worldbank.org/en/research/commodity-markets"
    try:
        html = get(page).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        log("pinksheet", "FAILED", str(e)[:200])
        return
    links = re.findall(r'https?://[^"\']+CMO-Historical-Data-Monthly\.xlsx', html)
    if not links:
        log("pinksheet", "FAILED", "no CMO-Historical-Data-Monthly.xlsx link on page")
        return
    save(out, "worldbank/CMO-Historical-Data-Monthly.xlsx", links[0])


def imf(out: Path) -> None:
    save(out, "imf/aradata.xlsx", "https://www.imf.org/external/datamapper/aradata.xlsx")
    # SDMX: find the dataflows and IRFCL structure so the next run can ask for gold volumes.
    save(
        out,
        "imf/sdmx_dataflows.xml",
        "https://api.imf.org/external/sdmx/2.1/dataflow/all/all/latest",
    )
    save(
        out,
        "imf/sdmx_irfcl_structure.xml",
        "https://api.imf.org/external/sdmx/2.1/dataflow/IMF.STA/IRFCL/latest?references=all",
    )
    save(
        out,
        "imf/sdmx_ifs_structure.xml",
        "https://api.imf.org/external/sdmx/2.1/dataflow/IMF.STA/IFS/latest?references=all",
    )
    # IRFCL monthly: total official reserves, gold value, gold volume (mn fine troy oz)
    csvh = {"Accept": "application/vnd.sdmx.data+csv;version=1.0.0"}
    for ind in ["IRFCLDT1_IRFCL65_USD", "IRFCLDT1_IRFCL56_USD", "IRFCLDT1_IRFCL56V_FTO"]:
        save(
            out,
            f"imf/irfcl_{ind}.csv",
            f"https://api.imf.org/external/sdmx/2.1/data/IMF.STA,IRFCL/.{ind}..M?startPeriod=2018-01",
            csvh,
        )
    # PCPS gold price, monthly (fallback for the Pink Sheet)
    save(
        out,
        "imf/pcps_gold.xml",
        "https://api.imf.org/external/sdmx/2.1/data/IMF.RES,PCPS/.PGOLD.USD.M?startPeriod=2000",
    )


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    imf(out)
    worldbank(out)
    pink_sheet(out)
    with (out / "manifest.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "status", "detail"])
        w.writeheader()
        w.writerows(manifest)


if __name__ == "__main__":
    main()
