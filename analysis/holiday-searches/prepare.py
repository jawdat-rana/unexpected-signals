"""Turn the Google Trends downloads into the holiday-searches story's data.

Reads the files fetch_raw.py keeps on the `raw-holiday-searches` branch and
writes into stories/dutch-holidays-according-to-google/data/:

    calendar.csv    term,season,day,value   one row per search, season and
                    day; day 0 = 15 November; value 0-100, scaled per season
    peaks.csv       term,season,date,weekday     the busiest day of each season
    gifts.csv       year,sinterklaas,christmas,ratio   gift searches in November
                    and December, on one shared scale (all spellings summed)
    fireworks.csv   season,day,start,value       weekly "vuurwerk" searches from
                    early November to New Year, on one shared scale; day =
                    days from 1 November to the week's Sunday

    git fetch origin raw-holiday-searches
    git worktree add /tmp/hs FETCH_HEAD
    python analysis/holiday-searches/prepare.py /tmp/hs

Prints the numbers the story quotes.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stories" / "dutch-holidays-according-to-google" / "data"
SEASONS = range(2016, 2026)  # complete seasons: 15 Nov 2016 - 10 Jan 2026
RUNNING = 2026  # the season under way when the data was last fetched

# In calendar order. Terms with too few searches for daily data
# ("cadeau ideeën", "ikpas") and "vuurwerkverbod" are fetched but not drawn.
CALENDAR = [
    "surprise-maken",
    "sinterklaasgedicht",
    "pakjesavond",
    "kerstboom",
    "kerstpakket",
    "kerstcadeau",
    "kerstdiner",
    "gourmetten",
    "tweede-kerstdag",
    "oliebollen-recept",
    "vuurwerk",
    "nieuwjaarsduik",
    "goede-voornemens",
]
SINT = ["sinterklaas cadeau", "sinterklaascadeau"]
KERST = ["kerstcadeau", "kerst cadeau", "kerstcadeaus"]


def series(path: Path) -> list[tuple[dt.date, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))["default"]["timelineData"]
    return [(dt.datetime.fromtimestamp(int(p["time"]), dt.UTC).date(), p["value"]) for p in data]


def write(name: str, header: list[str], rows: list) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main(raw: Path) -> None:
    terms = dict(csv.reader((raw / "terms.csv").open(encoding="utf-8")))
    cal, peaks = [], []
    for slug in CALENDAR:
        for season in [*SEASONS, RUNNING]:
            path = raw / slug / f"{season}.json"
            if not path.exists():
                continue
            points = series(path)
            if not points or max(v[0] for _, v in points) == 0:
                continue
            start = dt.date(season, 11, 15)
            for day, v in points:
                cal.append([terms[slug], season, (day - start).days, v[0]])
            if season != RUNNING:
                top = max(v[0] for _, v in points)
                # Ties: the first day that reaches 100.
                day = next(d for d, v in points if v[0] == top)
                peaks.append([terms[slug], season, day.isoformat(), day.strftime("%a")])
    write("calendar.csv", ["term", "season", "day", "value"], cal)
    write("peaks.csv", ["term", "season", "date", "weekday"], peaks)

    print("Peak days, 2016-2025 seasons:")
    by_term = defaultdict(list)
    for term, _season, day, weekday in peaks:
        by_term[term].append((day[5:], weekday))
    for term, days in by_term.items():
        common = Counter(d for d, _ in days).most_common(1)[0]
        weekdays = Counter(w for _, w in days)
        print(
            f"  {term:20s} most often {common[0]} ({common[1]}/{len(days)})"
            f"  weekdays {dict(weekdays)}"
        )

    # Gifts: monthly, one scale. Months are counted whole, so the running
    # season (December not over) is left out.
    names = SINT + KERST
    data = json.loads((raw / "compare" / "gift-spellings-monthly.json").read_text(encoding="utf-8"))
    sums = defaultdict(lambda: [0] * len(names))
    for p in data["default"]["timelineData"]:
        month = dt.datetime.fromtimestamp(int(p["time"]), dt.UTC).date()
        if month.month in (11, 12) and month.year in SEASONS:
            for i, v in enumerate(p["value"]):
                sums[month.year][i] += v
    gifts = []
    for year in SEASONS:
        s = sum(sums[year][: len(SINT)])
        k = sum(sums[year][len(SINT) :])
        gifts.append([year, s, k, round(s / k, 3)])
    write("gifts.csv", ["year", "sinterklaas", "christmas", "ratio"], gifts)
    print(
        "\nGift searches, Nov + Dec (one scale): year, Sinterklaas, Christmas, Sint per Christmas"
    )
    for row in gifts:
        print("  ", *row)

    # Fireworks: weekly, one scale. Google's weeks run Sunday to Saturday, so
    # each week is placed by the day its Sunday falls on (day 0 = 1 November).
    # The comparison uses the weeks starting 1 November to 5 December: exactly
    # five whole weeks in every season.
    data = json.loads((raw / "compare" / "vuurwerk-weekly.json").read_text(encoding="utf-8"))
    fw = []
    for p in data["default"]["timelineData"]:
        start = dt.datetime.fromtimestamp(int(p["time"]), dt.UTC).date()
        season = start.year if start.month >= 7 else start.year - 1
        day = (start - dt.date(season, 11, 1)).days
        # Google marks the week still under way as partial: left out.
        if 0 <= day <= 70 and not p.get("isPartial"):
            fw.append([season, day, start.isoformat(), p["value"][0]])
    # Only seasons that start in the download (the 2021 season starts mid-way).
    whole = {r[0] for r in fw if r[1] < 7}
    fw = [r for r in fw if r[0] in whole]
    write("fireworks.csv", ["season", "day", "start", "value"], fw)
    print("\nFireworks: weeks starting 1 Nov to 5 Dec, sum of weekly index")
    totals = {}
    for season in sorted(whole):
        rows = [r for r in fw if r[0] == season and r[1] < 35]
        if len(rows) == 5:
            totals[season] = sum(r[3] for r in rows)
            print(f"  {season}: {totals[season]}  ({', '.join(str(r[3]) for r in rows)})")
    before = [v for s, v in totals.items() if s != RUNNING]
    if RUNNING in totals and before:
        avg = sum(before) / len(before)
        print(
            f"  {RUNNING} vs average of {len(before)} earlier seasons: {totals[RUNNING] / avg:.0%}"
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
