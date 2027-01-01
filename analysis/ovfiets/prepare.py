"""Turn the OV-fiets snapshots into the Christmas story's data.

The collector on the `data` branch checks openOV's mirror of the NS places API
every 10 minutes and stores a row for every pick-up point whose bike count (or
open/closed state) changed. This script rebuilds the full picture on a
10-minute grid and writes:

    stories/christmas-ov-fiets/data/racks.csv     bikes in racks nationwide, every hour
    stories/christmas-ov-fiets/data/daily.csv     per day: bikes in racks at 04:00 and
                                                  at the day's low, and how many
                                                  bigger pick-up points ran dry
    stories/christmas-ov-fiets/data/profile.csv   bikes in racks through the day for
                                                  a normal weekday, a normal
                                                  Saturday and the holiday days
    stories/christmas-ov-fiets/data/places.csv    per pick-up point: size and
                                                  share of the day it stood
                                                  empty, before and during the
                                                  holidays

    git fetch origin data && git worktree add /tmp/data FETCH_HEAD
    python analysis/ovfiets/prepare.py /tmp/data [last day, e.g. 2027-01-01]

Rules, so every number can be traced:

- Times are Dutch local time. A day's "daytime" is 07:00-20:00.
- A reading carries forward until the next change. Where the collector saw no
  change at all for more than an hour (the openOV mirror froze from 14 Dec
  11:22 to 17 Dec 13:25 UTC), the grid is left empty, not carried forward.
- A pick-up point marked closed counts as unknown, not as empty, and so does an
  unknown bike count.
- "Bigger pick-up points" normally hold 20 or more bikes: the 95th percentile of
  their count before the holidays is at least 20. "Ran dry" means 0 bikes for
  at least 30 minutes of daytime.
- Nationwide totals use a median over three 10-minute steps to drop one-off spikes.
- "Holiday" dry shares cover 19-30 December; New Year's Eve is its own column.
- "Bikes in racks" is the sum over all pick-up points, counted only when at
  least 90% of the bigger points report. Bikes NS staff move between points
  stay in the total; bikes in repair or taken home overnight are not in it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "stories" / "christmas-ov-fiets" / "data"
TZ = "Europe/Amsterdam"
STEP = "10min"
# The collector started late on 23 November; the first full day is the 24th.
START = pd.Timestamp("2026-11-24T00:00", tz=TZ)
# School Christmas holidays, all regions: 19 December 2026 to 3 January 2027.
HOLIDAY = (pd.Timestamp("2026-12-19").date(), pd.Timestamp("2027-01-03").date())
SPECIAL = {
    "2026-12-24": "Christmas Eve",
    "2026-12-25": "Christmas Day",
    "2026-12-26": "Boxing Day",
    "2026-12-31": "New Year's Eve",
    "2027-01-01": "New Year's Day",
}
BIG = 20  # bikes a "bigger" pick-up point normally holds
DRY_STEPS = 3  # 3 x 10 minutes = 30 minutes at zero
MAX_GAP = pd.Timedelta("60min")
DAY_HOURS = (7, 20)


def load(data_dir: Path, last_day: str | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    files = sorted((data_dir / "data" / "ovfiets").glob("*/*/*.csv"))
    frames = [pd.read_csv(f, dtype={"location": str}) for f in files]
    raw = pd.concat([f for f in frames if len(f)], ignore_index=True)
    raw["location"] = raw["location"].str.strip().str.lower()
    raw = raw[raw["location"].ne("") & raw["location"].notna()]
    raw["t"] = pd.to_datetime(raw["fetched_at"], utc=True).dt.floor(STEP)
    # Closed or unknown counts become missing values, then carry forward like any reading.
    raw.loc[raw["open"].eq("No"), "bikes"] = float("nan")

    wide = raw.pivot_table(
        index="t", columns="location", values="bikes", aggfunc="last", dropna=False
    )
    seen = raw.drop_duplicates("t")["t"].sort_values()
    grid = pd.date_range(seen.min(), seen.max(), freq=STEP)
    wide = wide.reindex(grid).ffill()
    # Blank out stretches with no snapshot change for more than an hour.
    nxt = pd.Series(seen.to_numpy(), index=pd.DatetimeIndex(seen))
    prev = nxt.reindex(grid, method="ffill")
    after = nxt.reindex(grid, method="bfill")
    blind = ((after - prev) > MAX_GAP).to_numpy()
    wide.loc[blind] = float("nan")

    wide.index = wide.index.tz_convert(TZ)
    wide = wide[wide.index >= START]
    if last_day:
        wide = wide[wide.index.date <= pd.Timestamp(last_day).date()]

    cat = pd.read_csv(data_dir / "data" / "ovfiets_catalogue.csv", dtype={"location": str})
    cat["location"] = cat["location"].str.strip().str.lower()
    cat = cat.dropna(subset=["location"]).drop_duplicates("location").set_index("location")
    return wide, cat


def kind(day) -> str:
    if HOLIDAY[0] <= day <= HOLIDAY[1]:
        return "holiday"
    return "weekend" if day.weekday() >= 5 else "weekday"


def main(data_dir: Path, last_day: str | None) -> None:
    wide, cat = load(data_dir, last_day)
    days = pd.Series(wide.index.date, index=wide.index)
    before = wide[days.map(lambda d: d < HOLIDAY[0]).values]
    size = before.quantile(0.95)
    big = size[size >= BIG].index

    total = wide.sum(axis=1, min_count=1)
    # A step only counts when at least 90% of the bigger points report.
    complete = wide[big].notna().mean(axis=1) >= 0.9
    total[~complete] = float("nan")

    # One reading in a row is sometimes off (a snapshot where a few big points drop out
    # or repeat): a median over 3 steps (30 minutes) removes those single spikes.
    total = total.rolling(3, center=True, min_periods=2).median().round()
    hourly = total[total.index.minute == 0]
    daytime = (wide.index.hour >= DAY_HOURS[0]) & (wide.index.hour < DAY_HOURS[1])
    rows, profiles = [], []
    for day, idx in wide.groupby(days.values).groups.items():
        t = total.loc[idx]
        dt = daytime[wide.index.isin(idx)]
        if (
            t[dt].notna().sum() < 0.8 * 6 * (DAY_HOURS[1] - DAY_HOURS[0])
            or t[t.index.hour == 4].isna().all()
        ):
            continue
        zero = (wide.loc[idx, big][dt] == 0).sum()
        rows.append(
            {
                "date": day.isoformat(),
                "weekday": pd.Timestamp(day).day_name(),
                "kind": kind(day),
                "label": SPECIAL.get(day.isoformat(), ""),
                "racks_0400": int(t[t.index.hour == 4].mean()),
                "racks_low": int(t[dt].min()),
                "dry_points": int((zero >= DRY_STEPS).sum()),
            }
        )
        minutes = t.index.hour * 60 + t.index.minute
        profiles.append(
            pd.DataFrame(
                {
                    "date": day.isoformat(),
                    "kind": kind(day),
                    "weekday": day.weekday(),
                    "minute": minutes,
                    "racks": t.values,
                }
            )
        )

    daily = pd.DataFrame(rows)
    prof = pd.concat(profiles)
    series = {
        "Normal weekday": prof[(prof.kind == "weekday")],
        "Normal Saturday": prof[(prof.kind == "weekend") & (prof.weekday == 5)],
        "Holiday weekday": prof[
            (prof.kind == "holiday") & (prof.weekday < 5) & ~prof.date.isin(SPECIAL)
        ],
    }
    for day, name in SPECIAL.items():
        series[name] = prof[prof.date == day]
    curves = []
    for name, part in series.items():
        if part.empty:
            continue
        c = part.groupby("minute")["racks"].mean().round().reset_index()
        c["series"] = name
        c["days"] = part["date"].nunique()
        curves.append(c)
    profile = pd.concat(curves)[["series", "days", "minute", "racks"]]

    nye = pd.Timestamp("2026-12-31").date()
    # New Year's Eve is shown on its own; New Year's Day is still unfolding when the
    # refresh runs, so the holiday share covers 19-30 December.
    hol = wide[days.map(lambda d: HOLIDAY[0] <= d < nye).values]
    eve = wide[days.map(lambda d: d == nye).values]
    wd = before[(before.index.dayofweek < 5)]

    def dry_share(frame):
        dt = (frame.index.hour >= DAY_HOURS[0]) & (frame.index.hour < DAY_HOURS[1])
        part = frame[dt]
        return (part == 0).sum() / part.notna().sum()

    places = pd.DataFrame(
        {
            "size": size.round(),
            "dry_normal_weekday": dry_share(wd).round(3),
            "dry_holiday": dry_share(hol).round(3) if len(hol) else float("nan"),
            "dry_nye": dry_share(eve).round(3) if len(eve) else float("nan"),
        }
    ).join(cat[["name", "city", "latitude", "longitude"]])
    places = places[places["size"] >= BIG].dropna(subset=["latitude"])
    places.index.name = "location"
    places["name"] = places["name"].str.strip().str.replace(r"^OV-fiets\s+", "", regex=True)

    OUT.mkdir(parents=True, exist_ok=True)
    daily.to_csv(OUT / "daily.csv", index=False)
    profile.to_csv(OUT / "profile.csv", index=False)
    places.sort_values("dry_normal_weekday", ascending=False).to_csv(OUT / "places.csv")
    pd.DataFrame({"t": hourly.index.strftime("%Y-%m-%dT%H:%M"), "racks": hourly.values}).to_csv(
        OUT / "racks.csv", index=False
    )
    print(daily.to_string(index=False))
    print(f"\n{len(big)} bigger pick-up points; places.csv has {len(places)}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
