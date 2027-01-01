"""Turn the raw New Year's nights into the replay's data.

    python analysis/new-years-air/prepare.py RAW_DIR

RAW_DIR is a checkout of the `raw-new-years-air` branch (see fetch_raw.py).
Writes replays/new-years-air/data/air.csv (one row per season, pollutant and
hour; one column per station) and charts/meta.js (stations, seasons, wind and
the medians the timeline draws), and prints the numbers the text quotes.

Definitions (times UTC; the Netherlands and Germany are UTC+1 in winter):

- the replay runs from 31 December 11:00 to 1 January 11:00 UTC, i.e. noon to
  noon local time, one frame per hourly average;
- a station is shown for a season and pollutant when it has at least
  MIN_HOURS of the 25 hours; otherwise it is grey for that night;
- the timeline's country lines are medians over the stations that are shown
  in every season, so a station that only reported one year can't move them;
- "the night" is the mean of the hours starting 22:00 to 02:00 UTC (23:00 to
  04:00 local), the same five hours as the fireworks story uses;
- wind is the mean hourly wind speed over all KNMI stations.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPLAY = ROOT / "replays" / "new-years-air"
FORMULAS = ["PM25", "PM10"]
HOURS = 25
MIN_HOURS = 18
NIGHT = [22, 23, 0, 1, 2]
LABEL = {
    2025: "2025/26, the last New Year with fireworks on sale",
    2026: "2026/27, the first New Year under the ban",
}


def start(season: int) -> dt.datetime:
    return dt.datetime(season, 12, 31, 11)


def local(season: int, i: int) -> str:
    """Amsterdam time at the start of hour i of the window."""
    return f"{start(season) + dt.timedelta(hours=i + 1):%d %b %H:00}"


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle))


def load(raw: Path) -> tuple[dict, list[int]]:
    """values[(season, formula, country, station)] = [25 hourly values or None]."""
    values: dict = {}
    seasons = []
    for path in sorted((raw / "air").glob("*.csv")):
        season = int(path.stem)
        t0 = start(season)
        for row in read(path):
            try:
                value = float(row["value"])
            except (TypeError, ValueError):
                continue
            if value < 0 or value > 5000:  # negative or impossible readings
                continue
            when = dt.datetime.strptime(row["time_utc"][:19], "%Y-%m-%d %H:%M:%S")
            i = int((when - t0).total_seconds() // 3600)
            if 0 <= i < HOURS:
                key = (season, row["formula"], row["country"], row["station"])
                values.setdefault(key, [None] * HOURS)[i] = value
        seasons.append(season)
    # Drop series with too many gaps.
    values = {k: v for k, v in values.items() if sum(x is not None for x in v) >= MIN_HOURS}
    return values, seasons


def wind(raw: Path, season: int) -> list[float | None]:
    by_hour = defaultdict(list)
    t0 = start(season)
    for row in read(raw / "wind" / f"{season}.csv"):
        if row["ff"] == "":
            continue
        when = dt.datetime.strptime(row["time_utc"][:19], "%Y-%m-%d %H:%M:%S")
        i = int((when - t0).total_seconds() // 3600)
        if 0 <= i < HOURS:
            by_hour[i].append(float(row["ff"]))
    return [round(statistics.fmean(by_hour[i]), 1) if by_hour[i] else None for i in range(HOURS)]


def night_mean(series: list) -> float | None:
    hours = [series[(h - 11) % 24] for h in NIGHT]  # index of hour h UTC in the window
    hours = [v for v in hours if v is not None]
    return statistics.fmean(hours) if len(hours) >= 4 else None


def main(raw: Path) -> None:
    stations = read(HERE / "stations.csv")
    values, seasons = load(raw)
    if not seasons:
        sys.exit(f"No air/*.csv in {raw}")
    shown = {
        (s["country"], s["id"])
        for s in stations
        if any(k[2:] == (s["country"], s["id"]) for k in values)
    }
    stations = [s for s in stations if (s["country"], s["id"]) in shown]
    for i, s in enumerate(stations):
        s["key"] = f"s{i}"

    # air.csv: one row per season, pollutant and hour.
    out_rows = []
    for season in seasons:
        for formula in FORMULAS:
            for i in range(HOURS):
                row = {
                    "season": season,
                    "formula": formula,
                    "t": f"{start(season) + dt.timedelta(hours=i):%Y-%m-%dT%H:00Z}",
                }
                for s in stations:
                    series = values.get((season, formula, s["country"], s["id"]))
                    v = series[i] if series else None
                    row[s["key"]] = "" if v is None else round(v)
                out_rows.append(row)
    (REPLAY / "data").mkdir(parents=True, exist_ok=True)
    with open(REPLAY / "data" / "air.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(out_rows[0].keys()))
        writer.writeheader()
        writer.writerows(out_rows)

    # Medians over the stations shown in every season.
    medians, summary = {}, []
    for formula in FORMULAS:
        for country in ("nl", "de"):
            common = [
                s
                for s in stations
                if s["country"] == country
                and all((x, formula, country, s["id"]) in values for x in seasons)
            ]
            for season in seasons:
                series = [values[(season, formula, country, s["id"])] for s in common]
                if not series:  # e.g. Germany hasn't published the newest night yet
                    continue
                line = []
                for i in range(HOURS):
                    hour = [v[i] for v in series if v[i] is not None]
                    line.append(round(statistics.median(hour), 1) if hour else None)
                medians[f"{season}-{formula}-{country}"] = line
                nights = [n for n in (night_mean(v) for v in series) if n is not None]
                peak_i = max(range(HOURS), key=lambda i: line[i] or -1)
                top = max(
                    (
                        (v[i], s["name"], i)
                        for s, v in zip(common, series, strict=True)
                        for i in range(HOURS)
                        if v[i] is not None
                    ),
                    default=(0, "", 0),
                )
                summary.append(
                    {
                        "season": season,
                        "formula": formula,
                        "country": country,
                        "stations": len(common),
                        "median_night": round(statistics.median(nights), 1) if nights else None,
                        "median_peak": line[peak_i],
                        "median_peak_local": local(season, peak_i),
                        "highest_hour": round(top[0]),
                        "highest_station": top[1],
                        "highest_local": local(season, top[2]),
                    }
                )

    meta = {
        "stations": [
            {
                "key": s["key"],
                "country": s["country"],
                "name": s["name"],
                "city": s["city"],
                "type": s["type"],
                "lat": float(s["lat"]),
                "lon": float(s["lon"]),
            }
            for s in stations
        ],
        "seasons": [
            {"season": x, "label": LABEL.get(x, f"{x}/{str(x + 1)[-2:]}")} for x in seasons
        ],
        "wind": {str(x): wind(raw, x) for x in seasons},
        "medians": medians,
    }
    with open(REPLAY / "charts" / "meta.js", "w") as handle:
        handle.write(
            "// Written by analysis/new-years-air/prepare.py from RIVM Luchtmeetnet,\n"
            "// Umweltbundesamt and KNMI data.\n"
        )
        for key, value in meta.items():
            handle.write(f"export const {key} = {json.dumps(value, ensure_ascii=False)};\n")
    print(f"{len(stations)} stations, seasons {seasons}\n")
    print(
        "season formula country stations night_median peak_median (local) highest (station, local)"
    )
    for r in summary:
        print(
            f"{r['season']} {r['formula']:4} {r['country']} {r['stations']:3} "
            f"{r['median_night']} {r['median_peak']} ({r['median_peak_local']}) "
            f"{r['highest_hour']} ({r['highest_station']}, {r['highest_local']})"
        )
    for x in seasons:
        w = meta["wind"][str(x)]
        if not any(v is not None for v in w):
            print(f"wind {x}: no data yet")
            continue
        night = [w[(h - 11) % 24] for h in NIGHT if w[(h - 11) % 24] is not None]
        print(
            f"wind {x}: night mean {statistics.fmean(night):.1f} m/s" if night else f"wind {x}: -"
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
