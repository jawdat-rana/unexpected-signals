"""Bridges on the Gent–Terneuzen canal, for the ghent-port-bridges story.

The canal links the port of Ghent to the Western Scheldt and runs through
Zeeuws-Vlaanderen. Between the locks at Terneuzen and the Belgian border two
movable road bridges cross it, at Sluiskil and at Sas van Gent, plus the
bridges over the Terneuzen locks. This script reads NDW's live openings for
those bridges (probability "certain") over whole local days and writes small
chart CSVs.

    git fetch origin data
    git worktree add data-branch origin/data
    python analysis/ndw-bridges/canal.py data-branch/data 2026-11-23 2026-11-29 2026-11-26

The last argument is the day drawn in the one-day chart. An opening runs from
its start time to the collector's last sighting of it, which can be up to one
collection interval (5 minutes) before the bridge actually closed.
"""

from __future__ import annotations

import csv
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "stories" / "ghent-port-bridges" / "data"
AMS = ZoneInfo("Europe/Amsterdam")
RUSH_HOURS = {7, 8, 16, 17}
# A few records never get a closing update and stay in the feed for hours (on
# 24 November 2026 three bridges here "opened" just before noon and stayed open
# until midnight). Lock bridges can stay up for an hour while a ship locks
# through, so anything longer than this is treated as stuck and left out.
MAX_OPEN = timedelta(minutes=90)

# Location codes in the situation id. The Sluiskil bridge carries Terneuzen's
# code (TNZ) because Sluiskil is part of the municipality of Terneuzen.
CROSSINGS = {
    "NLTNZ001300522000264": "sluiskil",
    "NLSVG001300521600186": "sas_van_gent",
    "NLTNZ130B20497800009": "terneuzen_locks",
    "NLTNZ130B20497600005": "terneuzen_locks",
    "NLTNZ001300522400303": "terneuzen_locks",
    "NLTNZ001300522600307": "terneuzen_locks",
}
LABEL = {
    "terneuzen_locks": "Terneuzen locks",
    "sluiskil": "Sluiskil",
    "sas_van_gent": "Sas van Gent",
}


def local(stamp: str) -> datetime:
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")[:19] + "+00:00").astimezone(AMS)


def end_of(row: dict[str, str], start: datetime) -> datetime:
    """When the opening ended. These bridges send a closing update (version 3
    or later) whose version time is the close; without one, fall back on the
    collector's last sighting."""
    if int(row["version"]) >= 3 and local(row["version_time"]) > start:
        return local(row["version_time"])
    return max(start, local(row["last_seen"]))


def merged(spans: list[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    out: list[tuple[datetime, datetime]] = []
    for s, e in sorted(spans):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def minutes(spans: list[tuple[datetime, datetime]]) -> set[datetime]:
    """Every whole minute covered by the spans."""
    covered = set()
    for s, e in spans:
        t = s.replace(second=0, microsecond=0)
        while t < e:
            covered.add(t)
            t += timedelta(minutes=1)
    return covered


def write_csv(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {(OUT / name).relative_to(HERE.parent.parent)}")


def main(data: Path, first: date, last: date, show: date) -> None:
    days = (last - first).days + 1
    latest: dict[str, dict[str, str]] = {}
    for path in sorted((data / "bridges").rglob("*.csv")):
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["probability"] != "certain":
                    continue
                if row["situation_id"].split("_")[1] not in CROSSINGS:
                    continue
                old = latest.get(row["record_id"])
                if old is None or int(row["version"]) > int(old["version"]):
                    latest[row["record_id"]] = row

    # Per physical bridge, then per crossing.
    spans: dict[str, list[tuple[datetime, datetime]]] = defaultdict(list)
    bridges: dict[str, str] = {}
    for row in latest.values():
        start = local(row["start_time"])
        if not first <= start.date() <= last:
            continue
        code = row["situation_id"].split("_")[1]
        end = end_of(row, start)
        if end - start > MAX_OPEN:
            print(f"left out {code}: seen open {start:%d %b %H:%M} to {end:%d %b %H:%M}")
            continue
        spans[code].append((start, end))
        bridges[code] = CROSSINGS[code]

    summary = []
    for crossing in LABEL:
        codes = [c for c, k in bridges.items() if k == crossing]
        opens = [s for c in codes for s in spans[c]]
        if not opens:
            continue
        shut = sum((e - s).total_seconds() for c in codes for s, e in merged(spans[c])) / 60
        weekday = [s for s, _ in opens if s.weekday() < 5]
        weekdays = max(1, len({s.date() for s in weekday}))
        rush = sum(s.hour in RUSH_HOURS for s in weekday)
        night = sum(s.hour >= 23 or s.hour < 6 for s, _ in opens)
        summary.append(
            {
                "crossing": crossing,
                "label": LABEL[crossing],
                "bridges": len(codes),
                "openings_per_day": round(len(opens) / days, 1),
                # Summed over the crossing's bridges: a lower bound per bridge.
                "minutes_open_per_bridge_per_day": round(shut / days / len(codes)),
                "median_minutes_open": round(
                    statistics.median((e - s).total_seconds() / 60 for s, e in opens), 1
                ),
                "weekday_rush_hour_openings_per_day": round(rush / weekdays, 1),
                "night_openings_per_day": round(night / days, 1),
            }
        )
    write_csv("canal_crossings.csv", summary)

    road = {
        k: merged([s for c, kk in bridges.items() if kk == k for s in spans[c]])
        for k in ("sluiskil", "sas_van_gent")
    }
    both = minutes(road["sluiskil"]) & minutes(road["sas_van_gent"])
    print(f"Sluiskil and Sas van Gent open at the same time: {len(both) / days:.0f} minutes a day")

    hours = []
    for crossing in ("sluiskil", "sas_van_gent"):
        starts = [s.hour for c, k in bridges.items() if k == crossing for s, _ in spans[c]]
        hours += [
            {"crossing": crossing, "hour": h, "openings_per_day": round(starts.count(h) / days, 2)}
            for h in range(24)
        ]
    write_csv("canal_hours.csv", hours)

    day = []
    for crossing in LABEL:
        codes = [c for c, k in bridges.items() if k == crossing]
        for c in codes:
            for s, e in sorted(spans[c]):
                if s.date() != show:
                    continue
                midnight = s.replace(hour=0, minute=0, second=0, microsecond=0)
                day.append(
                    {
                        "crossing": crossing,
                        "bridge": c,
                        "start_hour": round(s.hour + s.minute / 60 + s.second / 3600, 3),
                        "end_hour": round(min(24.0, (e - midnight).total_seconds() / 3600), 3),
                    }
                )
    write_csv("canal_day.csv", day)

    for row in summary:
        print(row)


if __name__ == "__main__":
    data_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "data-branch/data")
    a = date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today() - timedelta(7)
    b = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else date.today() - timedelta(1)
    c = date.fromisoformat(sys.argv[4]) if len(sys.argv) > 4 else b
    main(data_dir, a, b, c)
