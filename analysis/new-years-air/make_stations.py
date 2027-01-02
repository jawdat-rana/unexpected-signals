"""Pick the measuring stations for the New Year's night replay.

    python analysis/new-years-air/make_stations.py RAW_FIREWORKS_DIR

RAW_FIREWORKS_DIR is a checkout of the `raw-fireworks` branch (see
analysis/fireworks-air). Keeps every Dutch station that measured PM10 or PM2.5
around New Year 2025/26 and every German station inside the map, and writes
stations.csv next to this script. fetch_raw.py then asks the live APIs for
exactly these stations, so both nights in the replay use the same set.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEASON = 2025
# The map: the Netherlands and the German states next to it (lon, lat).
WEST, SOUTH, EAST, NORTH = 3.2, 50.6, 9.2, 53.7


def inside(lon: float, lat: float) -> bool:
    return WEST <= lon <= EAST and SOUTH <= lat <= NORTH


def main(raw: Path) -> None:
    formulas: dict[tuple[str, str], set] = {}
    for country in ("nl", "de"):
        with open(raw / country / f"{SEASON}.csv", newline="") as handle:
            for row in csv.DictReader(handle):
                formulas.setdefault((country, row["station"]), set()).add(row["formula"])

    rows = []
    # RIVM's metadata file: '#' comment lines, then ';'-separated columns.
    with open(raw / "nl_locations.csv", encoding="utf-8", errors="replace") as handle:
        lines = [line for line in handle if not line.startswith("#")]
    seen = set()
    for loc in csv.DictReader(lines, delimiter=";"):
        sid = loc["meetlocatie_id"]
        if ("nl", sid) not in formulas or sid in seen:
            continue
        seen.add(sid)
        lat, lon = float(loc["breedtegraad"]), float(loc["lengtegraad"])
        rows.append(
            [
                "nl",
                sid,
                loc["meetlocatie_naam"],
                loc["meetlocatie_plaatsnaam"],
                "",
                round(lat, 5),
                round(lon, 5),
                " ".join(sorted(formulas[("nl", sid)])),
            ]
        )

    with open(raw / "de_stations.csv", newline="") as handle:
        for st in csv.DictReader(handle):
            if ("de", st["id"]) not in formulas or not st["lon"]:
                continue
            lat, lon = float(st["lat"]), float(st["lon"])
            if not inside(lon, lat):
                continue
            rows.append(
                [
                    "de",
                    st["id"],
                    st["name"],
                    st["city"],
                    st["type"],
                    round(lat, 5),
                    round(lon, 5),
                    " ".join(sorted(formulas[("de", st["id"])])),
                ]
            )

    rows.sort()
    with open(HERE / "stations.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["country", "id", "name", "city", "type", "lat", "lon", "formulas"])
        writer.writerows(rows)
    dutch = sum(r[0] == "nl" for r in rows)
    print(f"{dutch} Dutch and {len(rows) - dutch} German stations")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
