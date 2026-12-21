"""Turn the RVO data-centre reports and CBS totals into the tables for
"Most Dutch data centres don't publish their energy use".

- CBS: electricity delivered to Dutch data centres, 2017-2025 (2025 provisional),
  in GWh and as a share of national consumption. Context only: it covers a different
  set of sites and counts grid electricity, while RVO's "total energy consumption"
  includes fuels and other energy used for cooling (EU Delegated Regulation 2024/1364),
  so the two are never subtracted from each other.
- RVO: the published EED reports for 2025 (publication of 5 October 2026, file
  dated November 2026). One row per data centre. A blank field means the
  operator did not publish that figure: either it marked the answer
  confidential or it left it empty. RVO's file doesn't say which.

    python analysis/data-centres/prepare.py RAW_DIR

RAW_DIR is a checkout of the `raw-datacentres` branch (see fetch_raw.py).
Needs openpyxl (pip install openpyxl).
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import openpyxl

STORY = Path(__file__).resolve().parents[2] / "stories" / "hidden-meters" / "data"

# CBS, "Data centres consume 5 percent of the Netherlands' electricity", 18 Nov 2026,
# and the Excel table of 15 Dec 2025. GWh delivered through the public grid,
# split by sites using under and over 10 GWh a year; share of national use.
CBS = [
    # year, <10 GWh, >10 GWh, share %
    (2017, 358, 1295, 1.5),
    (2018, 387, 1980, 2.1),
    (2019, 365, 2382, 2.4),
    (2020, 373, 2810, 2.8),
    (2021, 336, 3394, 3.3),
    (2022, 383, 3923, 4.0),
    (2023, 356, 4133, 4.2),
    (2024, 398, 4662, 4.6),
    (2025, 374, 5289, 5.0),  # provisional
]

# The figures a reader would want for each site, in the order the report card shows them.
FIELDS = [
    ("it_power_kw", "itPowerDemand Installed", "Installed IT power"),
    ("energy_kwh", "totalEnergy Consumption", "Energy used"),
    ("it_energy_kwh", "totalEnergy ITEquipment Consumption", "Of which by IT equipment"),
    ("renewable_kwh", "totalRenewable EnergyConsumption", "Renewable energy"),
    ("water_m3", "total WaterInput", "Water used"),
    ("heat_reused_kwh", "wasteHeat Reused", "Waste heat reused"),
    ("floor_m2", "totalFloorArea", "Floor area"),
    ("computer_room_m2", "totalComputerRoom FloorArea", "Computer room floor area"),
]

TYPES = {
    "COLOCATION": "Colocation (rents space to many customers)",
    "CO_HOSTING": "Co-hosting (rents servers or cloud)",
    "ENTERPRISE": "Enterprise (runs its own IT)",
}

# Operators whose sites the published reports list under several company names.
OPERATOR_GROUPS = [
    (r"^Interxion", "Digital Realty / Interxion"),
    (r"^Digital (Realty|Hoofddorp)", "Digital Realty / Interxion"),
    (r"^QTS", "QTS"),
    (r"^Switch ?datacenters|^GTDC", "Switch Datacenters"),
    (r"^Microsoft", "Microsoft"),
    (r"^Equinix", "Equinix"),
    (r"^NorthC", "NorthC"),
    (r"^Eurofiber", "Eurofiber"),
    (r"^EdgeConneX", "EdgeConneX"),
    (r"^KPN", "KPN"),
    (r"^Cyrusone", "CyrusOne"),
    (r"ICT-?SSC|ICT Shared Service|^SSC-ICT", "Government ICT shared services"),
]


def group(operator: str) -> str:
    for pattern, name in OPERATOR_GROUPS:
        if re.search(pattern, operator, re.I):
            return name
    return operator


def kind(code: str) -> str:
    for key, label in TYPES.items():
        if code.startswith(key):
            return label
    return code.title()


def num(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load_rvo(raw: Path) -> list[dict]:
    files = sorted((raw / "rvo").glob("*Rapportages*.xlsx"))
    if not files:
        sys.exit(f"No RVO reports in {raw / 'rvo'}")
    sheet = openpyxl.load_workbook(files[-1], read_only=True, data_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    header = next(i for i, r in enumerate(rows) if r and r[0] == "referenceId")
    names = rows[header]
    return [dict(zip(names, r, strict=False)) for r in rows[header + 1 :] if r and r[0]]


def load_municipalities(raw: Path) -> dict[str, dict]:
    with (raw / "pdok" / "gemeenten.csv").open(encoding="utf-8") as fh:
        return {r["code"]: r for r in csv.DictReader(fh)}


def write(name: str, rows: list[dict]) -> None:
    STORY.mkdir(parents=True, exist_ok=True)
    with (STORY / name).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {name}: {len(rows)} rows")


def main(raw: Path) -> None:
    write(
        "cbs_trend.csv",
        [
            {
                "year": y,
                "small_gwh": s,
                "large_gwh": b,
                "total_gwh": s + b,
                "share_pct": p,
                "provisional": int(y == 2025),
            }
            for y, s, b, p in CBS
        ],
    )

    places = load_municipalities(raw)
    sites = []
    for r in load_rvo(raw):
        place = places.get(r["lauCode"], {})
        row = {
            "id": r["referenceId"],
            "name": str(r["name"]).strip(),
            "operator": str(r["operator_name"]).strip(),
            "group": group(str(r["operator_name"]).strip()),
            "type": kind(r["type"] or ""),
            "over_500kw": int(r["> 500 kW"] == "Ja"),
            "opened": r["operational StartYear"] or "",
            "municipality": place.get("name", r["lauCode"]),
            "province": place.get("province", ""),
            "longitude": place.get("longitude", ""),
            "latitude": place.get("latitude", ""),
        }
        for key, source, _label in FIELDS:
            value = num(r.get(source))
            row[key] = "" if value is None else round(value)
        row["published"] = sum(row[k] != "" for k, _s, _l in FIELDS)
        energy, it = (
            num(r.get("totalEnergy Consumption")),
            num(r.get("totalEnergy ITEquipment Consumption")),
        )
        row["pue"] = round(energy / it, 2) if energy and it else ""
        renew = num(r.get("totalRenewable EnergyConsumption"))
        row["renewable_pct"] = round(100 * renew / energy) if energy and renew is not None else ""
        sites.append(row)
    sites.sort(key=lambda s: (-(s["energy_kwh"] or 0), s["group"], s["name"]))
    write("sites.csv", sites)

    # Per operator group: sites in the register, and how many published their electricity.
    by = defaultdict(lambda: {"sites": 0, "with_energy": 0, "gwh": 0.0})
    for s in sites:
        g = by[s["group"]]
        g["sites"] += 1
        if s["energy_kwh"] != "":
            g["with_energy"] += 1
            g["gwh"] += s["energy_kwh"] / 1e6
    operators = [
        {
            "group": k,
            "sites": v["sites"],
            "with_energy": v["with_energy"],
            "without_energy": v["sites"] - v["with_energy"],
            "gwh": round(v["gwh"], 1),
        }
        for k, v in by.items()
        if v["sites"] >= 2
    ]
    operators.sort(key=lambda o: (-o["sites"], o["group"]))
    write("operators.csv", operators)

    # Who is behind the energy figures RVO publishes. Only RVO's own file is used here:
    # CBS counts grid electricity at a different set of sites, so we don't subtract.
    with_energy = [s for s in sites if s["energy_kwh"] != ""]
    total = sum(s["energy_kwh"] for s in with_energy) / 1e6
    micro = sum(s["energy_kwh"] for s in with_energy if s["group"] == "Microsoft") / 1e6
    dr_sites = [s for s in with_energy if s["group"] == "Digital Realty / Interxion"]
    dr = sum(s["energy_kwh"] for s in dr_sites) / 1e6
    n_other = len(with_energy) - 2 - len(dr_sites)
    other = total - micro - dr
    write(
        "published.csv",
        [
            {
                "part": "Microsoft's two buildings in Middenmeer",
                "gwh": round(micro),
                "pct": round(100 * micro / total, 1),
            },
            {
                "part": f"Digital Realty / Interxion, {len(dr_sites)} sites",
                "gwh": round(dr),
                "pct": round(100 * dr / total, 1),
            },
            {
                "part": f"The other {n_other} sites that published",
                "gwh": round(other),
                "pct": round(100 * other / total, 1),
            },
        ],
    )
    n_obliged = sum(s["over_500kw"] == 1 for s in sites)
    print(
        f"{len(sites)} sites, {len(with_energy)} published energy ({total:,.0f} GWh); "
        f"{n_obliged} say they are over 500 kW; "
        f"Microsoft {100 * micro / total:.1f}%, Digital Realty {100 * dr / total:.1f}%"
    )
    print("sites with none of the key figures:", sum(s["published"] == 0 for s in sites))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "analysis/data-centres/raw"))
