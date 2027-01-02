"""Download New Year's night, hour by hour, for the replay.

For each turn of the year Y -> Y+1 ("season" Y) we keep 31 December 08:00 UTC
to 1 January 13:00 UTC, for the stations in stations.csv:

- Luchtmeetnet open API (api.luchtmeetnet.nl): hourly PM10 and PM2.5 for the
  Dutch stations. Unvalidated, the same feed for every season, so the nights
  compare like for like. Cite "RIVM Luchtmeetnet".
- Umweltbundesamt air data API v3: hourly PM10 and PM2.5 for the German
  stations. Cite "Umweltbundesamt".
- KNMI hourly observations (uurgegevens), all stations: wind. CC0, "bron: KNMI".

Standard library only. Runs in GitHub Actions (these hosts are not reachable
from every environment) and writes into OUT_DIR:

    air/<Y>.csv     country,station,formula,time_utc,value
    wind/<Y>.csv    stn,time_utc,dd,ff        (degrees, m/s)
    log.md          what each run fetched

time_utc is the start of the hour. Values are ug/m3.

    python analysis/new-years-air/fetch_raw.py OUT_DIR [SEASON ...]

Without seasons it fetches every season from 2025 that isn't stored yet, and
always the newest one, so a run in the morning of 1 January adds the night that
just passed. The `fetch` workflow (name=new-years-air) runs it and commits to
the `raw-new-years-air` branch; pushing a change to `seasons.txt` re-runs it.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADERS = {
    "User-Agent": "unexpected-signals (github.com/jawdat-rana/unexpected-signals)",
    "Accept": "application/json, text/csv, */*",
}
LML = "https://api.luchtmeetnet.nl/open_api"
UBA = "https://www.umweltbundesamt.de/api/air_data/v3"
KNMI = "https://www.daggegevens.knmi.nl/klimatologie/uurgegevens"
UBA_COMPONENTS = {"PM10": 1, "PM25": 9}
UBA_HOURLY = 2  # scope: one-hour average
API_PAUSE = 1.5  # seconds between Luchtmeetnet calls; it rate-limits hard
FIRST = 2025
NOW = dt.datetime.now(dt.UTC).replace(tzinfo=None)
LOG: list[str] = []


def say(line: str) -> None:
    print(line)
    LOG.append(line)


def window(season: int) -> tuple[dt.datetime, dt.datetime]:
    return dt.datetime(season, 12, 31, 8), dt.datetime(season + 1, 1, 1, 13)


def last_day(end: dt.datetime) -> dt.date:
    """The last day to ask for: the end of the window, but never today or later,
    because the agencies publish a day's hours after it is over."""
    return min(end.date() + dt.timedelta(days=1), (NOW - dt.timedelta(days=1)).date())


def get(url: str, data: bytes | None = None, retries: int = 6) -> bytes | None:
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, data=data, headers=HEADERS)
            with urllib.request.urlopen(request, timeout=300) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (400, 404, 422):
                return None
            if error.code == 429 and attempt < retries - 1:
                print(f"429 from {url[:60]}, waiting 120s", file=sys.stderr)
                time.sleep(120)
                continue
            if attempt == retries - 1:
                raise
        except Exception:
            if attempt == retries - 1:
                raise
        time.sleep(2 ** (attempt + 1))
    return None


def get_json(url: str):
    payload = get(url)
    return None if payload is None else json.loads(payload)


def stations() -> list[dict]:
    with open(HERE / "stations.csv", newline="") as handle:
        return list(csv.DictReader(handle))


def luchtmeetnet(number: str, formula: str, start: dt.datetime, end: dt.datetime) -> list[list]:
    rows, page = [], 1
    while True:
        query = urllib.parse.urlencode(
            {
                "station_number": number,
                "formula": formula,
                "start": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "page": page,
                "order_by": "timestamp_measured",
                "order_direction": "asc",
            }
        )
        reply = get_json(f"{LML}/measurements?{query}")
        time.sleep(API_PAUSE)
        if not reply:
            return rows
        for m in reply.get("data", []):
            # The API stamps the END of the hour; store the start.
            end_of_hour = dt.datetime.fromisoformat(m["timestamp_measured"]).astimezone(dt.UTC)
            when = end_of_hour.replace(tzinfo=None) - dt.timedelta(hours=1)
            if start <= when <= end and m.get("value") is not None:
                rows.append(["nl", number, formula, f"{when:%Y-%m-%d %H:%M:%S}", m["value"]])
        if page >= (reply.get("pagination") or {}).get("last_page", 1):
            return rows
        page += 1


def fetch_nl(season: int, nl: list[dict]) -> list[list]:
    start, end = window(season)
    end = min(end, NOW)
    rows = []
    for st in nl:
        for formula in st["formulas"].split():
            rows += luchtmeetnet(st["id"], formula, start, end)
    series = len({(r[1], r[2]) for r in rows})
    say(f"| Luchtmeetnet | {season} | {len(rows):,} | {series} series from {len(nl)} stations |")
    return rows


def fetch_de(season: int, de: list[dict]) -> list[list]:
    start, end = window(season)
    wanted = {st["id"] for st in de}
    rows = []
    for formula, component in UBA_COMPONENTS.items():
        # UBA hours run 1..24 in local time (CET); ask a day either side.
        query = urllib.parse.urlencode(
            {
                "date_from": (start - dt.timedelta(days=1)).strftime("%Y-%m-%d"),
                "time_from": 1,
                "date_to": last_day(end).strftime("%Y-%m-%d"),
                "time_to": 24,
                "component": component,
                "scope": UBA_HOURLY,
            }
        )
        reply = get_json(f"{UBA}/measures/json?{query}")
        if reply and isinstance(reply.get("data"), dict):
            first = next(iter(reply["data"].items()), None)
            print(
                f"UBA {season} {formula}: {len(reply['data'])} stations; first: "
                f"{json.dumps(first)[:300]}; {query}",
                file=sys.stderr,
            )
        if not reply or not isinstance(reply.get("data"), dict):
            print(f"UBA {season} {formula}: {json.dumps(reply)[:400]}", file=sys.stderr)
            continue
        for sid, series in reply["data"].items():
            if sid not in wanted:
                continue
            for stamp, cells in series.items():
                # cells: [component, scope, value, date_end, index]; stamp is
                # the start of the hour in CET.
                value = cells[2] if len(cells) > 2 else None
                if value is None:
                    continue
                utc = dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S") - dt.timedelta(hours=1)
                if start <= utc <= end:
                    rows.append(["de", sid, formula, utc.strftime("%Y-%m-%d %H:%M:%S"), value])
        time.sleep(1)
    if not rows:
        print(f"UBA {season}: no rows, from {start} to {end}", file=sys.stderr)
    series = len({(r[1], r[2]) for r in rows})
    say(f"| Umweltbundesamt | {season} | {len(rows):,} | {series} series from {len(de)} stations |")
    return rows


def fetch_wind(season: int) -> list[list]:
    start, end = window(season)
    # KNMI hours are 1..24 UT, hour 1 = 00:00-01:00. Ask whole days.
    form = urllib.parse.urlencode(
        {
            "stns": "ALL",
            "vars": "DD:FF",
            "start": start.strftime("%Y%m%d") + "01",
            "end": last_day(end).strftime("%Y%m%d") + "24",
        }
    ).encode()
    text = (get(KNMI, data=form) or b"").decode("latin-1")
    rows, columns = [], None
    for line in text.splitlines():
        if "YYYYMMDD" in line:
            columns = [c.strip().lstrip("#").strip() for c in line.split(",")]
            continue
        if columns is None or not line.strip() or line.startswith("#"):
            continue
        cells = dict(zip(columns, [c.strip() for c in line.split(",")], strict=False))
        day, hour = cells.get("YYYYMMDD", ""), cells.get("HH", "")
        if not (day.isdigit() and hour.isdigit()):
            continue
        # Hour HH covers (HH-1):00 to HH:00 UT; label it by its start.
        when = dt.datetime.strptime(day, "%Y%m%d") + dt.timedelta(hours=int(hour) - 1)
        if not start <= when <= end:
            continue
        ff = cells.get("FF", "")
        rows.append(
            [
                cells.get("STN", ""),
                f"{when:%Y-%m-%d %H:%M:%S}",
                cells.get("DD", ""),
                "" if ff == "" else round(int(ff) / 10, 1),
            ]
        )
    if not rows:
        probe = urllib.parse.urlencode(
            {
                "stns": "260",
                "vars": "DD:FF",
                "start": (start - dt.timedelta(days=10)).strftime("%Y%m%d") + "01",
                "end": NOW.strftime("%Y%m%d") + "24",
            }
        ).encode()
        tail = [
            ln
            for ln in (get(KNMI, data=probe) or b"").decode("latin-1").splitlines()
            if ln and not ln.startswith("#")
        ][-2:]
        print(f"KNMI latest available (De Bilt): {tail}", file=sys.stderr)
        data_lines = [ln for ln in text.splitlines() if ln and not ln.startswith("#")]
        print(
            f"KNMI {season}: no rows; {len(text)} bytes, {len(data_lines)} non-comment lines:"
            f" {' | '.join(data_lines[:4])[:500]}",
            file=sys.stderr,
        )
    say(f"| KNMI | {season} | {len(rows):,} | {len({r[0] for r in rows})} stations |")
    return rows


def read_rows(path: Path) -> list[list]:
    if not path.exists():
        return []
    with open(path, newline="") as handle:
        return list(csv.reader(handle))[1:]


def write(path: Path, header: list[str], rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(sorted(rows))


def seasons_to_fetch(out: Path) -> list[int]:
    newest = NOW.year if NOW >= window(NOW.year)[0] else NOW.year - 1
    return [
        s
        for s in range(FIRST, newest + 1)
        if s == newest or not (out / "air" / f"{s}.csv").exists()
    ]


def main(out: Path, seasons: list[int]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    seasons = seasons or seasons_to_fetch(out)
    everything = stations()
    nl = [s for s in everything if s["country"] == "nl"]
    de = [s for s in everything if s["country"] == "de"]
    for line in [
        f"Run at {NOW:%Y-%m-%d %H:%M} UTC, seasons {seasons}",
        "",
        "| source | season | rows | coverage |",
        "| --- | --- | --- | --- |",
    ]:
        say(line)
    for season in seasons:
        # Keep Dutch rows that are already complete (the API is slow and rate-limited).
        have = read_rows(out / "air" / f"{season}.csv")
        have_nl = [r for r in have if r[0] == "nl"]
        done = have_nl and max(r[3] for r in have_nl) >= f"{window(season)[1]:%Y-%m-%d %H:%M:%S}"
        if done:
            say(f"| Luchtmeetnet | {season} | {len(have_nl):,} | kept from an earlier run |")
            rows = have_nl
        else:
            rows = fetch_nl(season, nl)
        try:
            rows += fetch_de(season, de)
        except Exception as error:  # noqa: BLE001 - keep the Dutch data if UBA fails
            print(f"UBA failed: {error}", file=sys.stderr)
        if rows:
            write(
                out / "air" / f"{season}.csv",
                ["country", "station", "formula", "time_utc", "value"],
                rows,
            )
        wind = fetch_wind(season)
        if wind:
            write(out / "wind" / f"{season}.csv", ["stn", "time_utc", "dd", "ff"], wind)
    old = (out / "log.md").read_text() if (out / "log.md").exists() else ""
    (out / "log.md").write_text("\n".join(LOG) + "\n\n" + old)


if __name__ == "__main__":
    main(Path(sys.argv[1]), [int(a) for a in sys.argv[2:]])
