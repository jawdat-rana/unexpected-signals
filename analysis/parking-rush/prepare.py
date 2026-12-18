"""Turn the RDW parking snapshots into the shopping-rush replay's data.

Reads the parking files the collector keeps on the `data` branch and writes:

    replays/parking-rush/data/occupancy.csv   t (UTC, every 10 minutes), then one
                                              column per garage: % of spaces
                                              taken, empty when unknown
    replays/parking-rush/charts/meta.js       garages (name, city, position,
                                              spaces), the cities shown in the
                                              ranking, and the moments to jump to

    git fetch origin data && git worktree add /tmp/data FETCH_HEAD
    python analysis/parking-rush/prepare.py /tmp/data [last day, e.g. 2026-12-14]

Which garages are in: every facility in RDW's open parking data that sends live
counts, except park-and-ride and carpool sites, hospital, campus and stadium
garages (they fill for work, care or matches, not shopping), and feeds that are
stuck (no update within the hour for more than a fifth of the time, or a fill
level that never moves).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "replays" / "parking-rush"
# The collector started late on 23 November; the first full day is the 24th.
START = pd.Timestamp("2026-11-24T00:00", tz="Europe/Amsterdam")
STEP = "10min"
# A reading carries forward for at most this many steps (40 minutes).
MAX_GAP = 4
COMMUTER = re.compile(r"P\s*\+\s*R|P\s*&\s*R|\bP&R\b|Zeeburg|Transferium|carpool", re.I)
# Garages that fill for work, study, care or matches rather than shopping:
# hospitals, university campuses (TU Delft's P1-P9, VU) and the stadium area.
NOT_SHOPPING = re.compile(
    r"UMC|ziekenhuis|VU Campus|Arena|Zuidoost|Olympisch Stadion|"
    r"^P\d - Parkeer",
    re.I,
)
# Places RDW lists under a district name, merged into their town.
TOWN = {
    "Almere Buiten": "Almere",
    "Almere Haven": "Almere",
    "Almere Stad": "Almere",
    "s Hertogenbosch": "Den Bosch",
    "'s-Hertogenbosch": "Den Bosch",
}
CITIES_SHOWN = 12
# A garage counts as full at this share of spaces taken (barriers close early).
FULL_AT = 97
MOMENTS = [
    ("A normal Tuesday", "2026-12-01T07:00"),
    ("Black Friday", "2026-11-27T07:00"),
    ("Saturday after", "2026-11-28T07:00"),
    ("Sinterklaas eve", "2026-12-05T07:00"),
    ("Saturday 12 Dec", "2026-12-12T07:00"),
]


def load(data: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    files = sorted((data / "data" / "parking").glob("*/*/*.csv"))
    snaps = pd.concat(pd.read_csv(f) for f in files)
    snaps["fetched_at"] = pd.to_datetime(snaps.fetched_at, utc=True)
    snaps["last_updated"] = pd.to_datetime(snaps.last_updated, utc=True, errors="coerce")
    catalogue = pd.read_csv(data / "data" / "parking_catalogue.csv").set_index("facility_id")
    return snaps, catalogue


def occupancy(data: Path, last_day: str | None) -> tuple[pd.DataFrame, pd.DataFrame, pd.Timestamp]:
    """% of spaces taken per garage on a 10-minute UTC clock, the garages kept
    (catalogue rows with tidy city and spaces), and the end of the period."""
    snaps, cat = load(data)
    end = (
        pd.Timestamp(last_day, tz="Europe/Amsterdam") + pd.Timedelta(days=1)
        if last_day
        else snaps.fetched_at.max().tz_convert("Europe/Amsterdam").floor("D")
    )
    snaps = snaps[(snaps.fetched_at >= START) & (snaps.fetched_at < end)]

    # 1. Garages whose feed is alive.
    snaps["fresh"] = (snaps.fetched_at - snaps.last_updated) < pd.Timedelta(hours=1)
    alive = snaps.groupby("facility_id").fresh.mean() > 0.8
    cat = cat[cat.index.isin(alive[alive].index)]
    cat = cat[cat.city.notna() & cat.latitude.notna()]
    names = cat.name.fillna("")
    commuter = (
        cat.usage.isin(["P+R", "Carpoolparkeren"])
        | names.str.contains(COMMUTER)
        | names.str.contains(NOT_SHOPPING)
    )
    cat = cat[~commuter]
    snaps = snaps[snaps.facility_id.isin(cat.index)]

    # 2. Spaces: the capacity the feed reports, unless it is absurd; never fewer
    # than the most free spaces it ever reported.
    reported = snaps.groupby("facility_id").capacity.median()
    most_free = snaps.groupby("facility_id").vacant.max()
    spaces = reported.where(reported.between(10, 5000), cat.capacity.reindex(reported.index))
    spaces = pd.concat([spaces, most_free], axis=1).max(axis=1)
    spaces = spaces[spaces.between(10, 5000)]

    # 3. Onto one 10-minute clock.
    snaps["slot"] = snaps.fetched_at.dt.floor(STEP)
    vacant = snaps.pivot_table(index="slot", columns="facility_id", values="vacant", aggfunc="last")
    clock = pd.date_range(
        START.tz_convert("UTC"), end.tz_convert("UTC"), freq=STEP, inclusive="left"
    )
    vacant = vacant.reindex(clock).ffill(limit=MAX_GAP)
    vacant = vacant[[c for c in vacant.columns if c in spaces.index]]
    full = (1 - vacant.clip(lower=0) / spaces[vacant.columns]).clip(0, 1) * 100

    # 4. Drop feeds that never move.
    moving = full.std() >= 2
    full = full.loc[:, moving]
    cat = cat.loc[full.columns]
    cat["city"] = cat.city.replace(TOWN)
    cat["spaces"] = spaces[full.columns].astype(int)
    return full, cat, end


def write(full: pd.DataFrame, cat: pd.DataFrame, out_dir: Path) -> tuple[pd.DataFrame, list, list]:
    """Write data/occupancy.csv for a replay; return it with garages and cities."""
    order = cat.sort_values(["city", "name"]).index
    keys = {fid: f"g{i}" for i, fid in enumerate(order)}
    out = full[order].round().astype("Int64").rename(columns=keys)
    out.index = out.index.strftime("%Y-%m-%dT%H:%MZ")
    out.index.name = "t"
    (out_dir / "data").mkdir(parents=True, exist_ok=True)
    out.to_csv(out_dir / "data" / "occupancy.csv")

    garages = [
        {
            "key": keys[fid],
            "name": tidy(cat.at[fid, "name"]),
            "city": cat.at[fid, "city"],
            "lat": round(float(cat.at[fid, "latitude"]), 5),
            "lon": round(float(cat.at[fid, "longitude"]), 5),
            "spaces": int(cat.at[fid, "spaces"]),
        }
        for fid in order
    ]
    by_city = cat.groupby("city").spaces.sum().sort_values(ascending=False)
    cities = [c for c in by_city.index if (cat.city == c).sum() >= 2][:CITIES_SHOWN]
    return out, garages, cities


def main(data: Path, last_day: str | None) -> None:
    full, cat, end = occupancy(data, last_day)
    out, garages, cities = write(full, cat, OUT)
    moments = [
        {"label": label, "t": pd.Timestamp(t, tz="Europe/Amsterdam").isoformat()}
        for label, t in MOMENTS
        if pd.Timestamp(t, tz="Europe/Amsterdam") < end
    ]
    meta = (
        "// Written by analysis/parking-rush/prepare.py from RDW open parking data.\n"
        f"export const garages = {json.dumps(garages, ensure_ascii=False)};\n"
        f"export const cities = {json.dumps(cities, ensure_ascii=False)};\n"
        f"export const moments = {json.dumps(moments)};\n"
    )
    (OUT / "charts").mkdir(parents=True, exist_ok=True)
    (OUT / "charts" / "meta.js").write_text(meta)
    print(
        f"{len(garages)} garages, {int(cat.spaces.sum()):,} spaces, {len(out)} steps "
        f"({out.index[0]} to {out.index[-1]}); cities: {', '.join(cities)}"
    )


def tidy(name: str) -> str:
    """'GAR036CUY Albert Cuypgarage' -> 'Albert Cuypgarage'; drop '(City)' tails."""
    name = re.sub(r"^GAR\w+\s+", "", str(name))
    return re.sub(r"\s*\([^)]*\)$", "", name).strip()


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
