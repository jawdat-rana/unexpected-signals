"""Christmas songs in the Apple Music and Shazam charts, for the Christmas songs story.

Reads the Apple Music and Shazam snapshots the collector stores on the `data`
branch and writes small chart CSVs to stories/christmas-waits-for-sinterklaas/data/.

    git fetch origin data
    git worktree add data-branch origin/data
    python analysis/christmas-charts/prepare.py data-branch/data

Apple Music: Apple's top 100 most-played songs per country (NL, BE, DE, GB, US),
saved every 3 hours. Apple refreshes the list several times a day, so each
snapshot is a picture of what was being played in the hours before it.

Shazam: the top 200 songs people identified with Shazam per country, saved
daily. Each chart covers the past 7 days, so it moves slowly.

A song counts as a Christmas song when its title says so (Christmas, Santa,
snow, sleigh, mistletoe, ...) or it is on a short hand-made list of Christmas
songs whose title doesn't (Fairytale of New York, Stop the Cavalry, ...).
Sinterklaas and Sankt Nikolaus songs are counted on their own. Every song the
rules picked is written to christmas-songs.csv so anyone can check them.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "stories" / "christmas-waits-for-sinterklaas" / "data"

FIRST = "2026-11-23"  # first whole day of both feeds
LAST = "2026-12-21"  # last whole day used in the story (UTC)
# The snapshot the age and Shazam comparisons use: the last one of LAST.
COUNTRIES = {
    "nl": "Netherlands",
    "be": "Belgium",
    "de": "Germany",
    "gb": "United Kingdom",
    "us": "United States",
}
SHAZAM = {
    "netherlands": "nl",
    "belgium": "be",
    "germany": "de",
    "united-kingdom": "gb",
    "united-states": "us",
}
CET = timezone(timedelta(hours=1))  # Amsterdam in winter

# Titles that make a song a Christmas song, plus Christmas songs whose title
# has none of those words.
CHRISTMAS = re.compile(
    r"christmas|xmas|navidad|santa|snowman|let it snow|jingle|sleigh|mistletoe|winter wonderland|"
    r"weihnacht|kerst mis|holly jolly|rudolph|reindeer|silent night|carol of the bells|"
    r"bells of christmas|ring out the bells|holiday|frosty|drummer|feliz|saint nick|"
    r"fairytale of new york|stop the cavalry|one more sleep|2000 miles|my only wish|grinch|"
    r"deck the|mele kalikimaka|wonderful time of the year|cold outside|wonderful dream|"
    r"mary's boy child|spaceman came travelling|winterkinder|winter song|warm this winter|"
    r"it's december|linus and lucy|buy me presents|silver bells|up on the house ?top|"
    r"es schneit|candy cane lane",
    re.I,
)
# Artists whose song matched a word above by accident ("Backstreet" has "tree"
# in it, "Holly Humberstone", "Snow Patrol") or isn't about Christmas.
NOT_CHRISTMAS = re.compile(
    r"^(backstreet boys|holly humberstone|snow patrol|emmanuel cortes|morgan seatree|kevin olusola|"
    r"holidays in united states|not a toy|kerstin ott)",
    re.I,
)
ST_NICHOLAS = re.compile(r"sinterklaas|sint kids|pieten|nikolaus", re.I)


def kind(artist: str, title: str) -> str:
    """'stnicholas', 'christmas' or '' for any other song."""
    if NOT_CHRISTMAS.search(artist):
        return ""
    if ST_NICHOLAS.search(artist) or ST_NICHOLAS.search(title):
        return "stnicholas"
    if CHRISTMAS.search(title):
        return "christmas"
    return ""


def song_key(artist: str, title: str) -> tuple[str, str]:
    """One key for the same recording across stores: first artist word, title without (…)."""
    a = re.sub(r"\W", "", artist.lower())[:10]
    t = re.sub(r"\s*[\(\[].*", "", title.lower()).strip()
    return a, t


def read(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {name}: {len(rows)} rows")


def local(stamp: str) -> str:
    t = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(CET)
    return t.strftime("%Y-%m-%dT%H:%M")


def main(data: Path) -> None:
    # --- Apple Music --------------------------------------------------------
    snaps: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for path in sorted((data / "apple_charts").glob("*/*/*.csv")):
        if not FIRST <= path.stem <= LAST:
            continue
        for r in read(path):
            if r["chart"] == "songs" and r["country"] in COUNTRIES:
                snaps[(r["country"], r["fetched_at"])].append(r)
    snaps = {k: sorted(v, key=lambda r: int(r["rank"])) for k, v in snaps.items() if len(v) == 100}

    picked: dict[tuple[str, str], dict] = {}

    timeline, number_one = [], []
    for (c, t), rows in sorted(snaps.items()):
        kinds = Counter(kind(r["artist"], r["name"]) for r in rows)
        for r in rows:
            k = kind(r["artist"], r["name"])
            if k:
                p = picked.setdefault(
                    (r["artist"], r["name"]),
                    {"artist": r["artist"], "title": r["name"], "kind": k, "charts": set()},
                )
                p["charts"].add("Apple Music " + c.upper())
        timeline.append(
            {
                "country": COUNTRIES[c],
                "time": local(t),
                "christmas": kinds["christmas"],
                "stnicholas": kinds["stnicholas"],
            }
        )
        top = rows[0]
        if kind(top["artist"], top["name"]) == "christmas":
            who = (
                "Mariah Carey"
                if top["artist"].startswith("Mariah Carey")
                else "Wham!"
                if top["artist"].startswith("Wham!")
                else "Other Christmas song"
            )
        else:
            who = "Not a Christmas song"
        number_one.append(
            {
                "country": COUNTRIES[c],
                "time": local(t),
                "number_one": who,
                "song": top["name"],
                "artist": top["artist"],
            }
        )
    write("timeline.csv", timeline)
    write("number-one.csv", number_one)

    # Release dates: Apple's date is the date of the release in the store,
    # which for reissues and compilations is later than the song's first
    # release. "Before 2000" is therefore a lower bound.
    age = []
    last_snap = {}
    for c, t in snaps:
        if t[:10] == LAST and t > last_snap.get(c, ""):
            last_snap[c] = t
    for c in COUNTRIES:
        rows = snaps[(c, last_snap[c])]
        xs = [r for r in rows if kind(r["artist"], r["name"]) == "christmas"]
        years = [int(r["released"][:4]) for r in xs]
        age.append(
            {
                "country": COUNTRIES[c],
                "snapshot": local(last_snap[c]),
                "christmas_songs": len(xs),
                "released_before_2000": sum(y < 2000 for y in years),
                "released_2000_2019": sum(2000 <= y < 2020 for y in years),
                "released_since_2020": sum(y >= 2020 for y in years),
                "newest": max(xs, key=lambda r: r["released"])["name"]
                + " ("
                + max(xs, key=lambda r: r["released"])["artist"]
                + ")",
            }
        )
    write("age.csv", age)

    # Christmas songs in only one country's top 100, in December.
    where: dict[tuple[str, str], set] = defaultdict(set)
    for (c, t), rows in snaps.items():
        if t >= "2026-12-01":
            for r in rows:
                if kind(r["artist"], r["name"]) == "christmas":
                    where[song_key(r["artist"], r["name"])].add(c)
    only = Counter(next(iter(s)) for s in where.values() if len(s) == 1)
    shared = [
        {
            "country": COUNTRIES[c],
            "christmas_songs_in_december": sum(c in s for s in where.values()),
            "only_in_this_country": only[c],
        }
        for c in COUNTRIES
    ]
    shared.append(
        {
            "country": "All five",
            "christmas_songs_in_december": sum(len(s) == 5 for s in where.values()),
            "only_in_this_country": "",
        }
    )
    write("shared.csv", shared)

    # --- Shazam -------------------------------------------------------------
    shazam: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for path in sorted((data / "shazam").glob("*/*/*.csv")):
        for r in read(path):
            if r["chart"] in SHAZAM and FIRST <= r["chart_date"] <= LAST:
                shazam[(SHAZAM[r["chart"]], r["chart_date"])].append(r)
    shazam_days = []
    for (c, d), rows in sorted(shazam.items()):
        for r in rows:
            k = kind(r["artist"], r["title"])
            if k:
                p = picked.setdefault(
                    (r["artist"], r["title"]),
                    {"artist": r["artist"], "title": r["title"], "kind": k, "charts": set()},
                )
                p["charts"].add("Shazam " + c.upper())
        shazam_days.append(
            {
                "country": COUNTRIES[c],
                "day": d,
                "christmas_in_top_200": sum(
                    kind(r["artist"], r["title"]) == "christmas" for r in rows
                ),
            }
        )
    write("shazam-days.csv", shazam_days)

    # Streamed vs Shazamed: the highest Christmas song in each chart on LAST.
    compare = []
    for c in COUNTRIES:
        apple = [r for r in snaps[(c, last_snap[c])] if kind(r["artist"], r["name"]) == "christmas"]
        sz = sorted(
            (r for r in shazam[(c, LAST)] if kind(r["artist"], r["title"]) == "christmas"),
            key=lambda r: int(r["rank"]),
        )
        sz_rank = {song_key(r["artist"], r["title"]): int(r["rank"]) for r in sz}
        ap_rank = {song_key(r["artist"], r["name"]): int(r["rank"]) for r in apple}
        compare.append(
            {
                "country": COUNTRIES[c],
                "most_played": f"{apple[0]['name']} ({apple[0]['artist']})",
                "most_played_shazam_rank": sz_rank.get(
                    song_key(apple[0]["artist"], apple[0]["name"]), ""
                ),
                "most_shazamed": f"{sz[0]['title']} ({sz[0]['artist']})",
                "most_shazamed_rank": int(sz[0]["rank"]),
                "most_shazamed_apple_rank": ap_rank.get(
                    song_key(sz[0]["artist"], sz[0]["title"]), ""
                ),
            }
        )
    write("streamed-vs-shazamed.csv", compare)

    write(
        "christmas-songs.csv",
        [
            {
                "artist": p["artist"],
                "title": p["title"],
                "kind": p["kind"],
                "charts": " ".join(sorted(p["charts"])),
            }
            for p in sorted(
                picked.values(), key=lambda p: (p["kind"], p["artist"].lower(), p["title"].lower())
            )
        ],
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data-branch/data"))
