"""The last shopping Saturday replay: every December Saturday, side by side.

Uses the same garages and the same cleaning as the shopping-rush replay
(prepare.py), but keeps only the Saturdays, 07:00 to midnight Amsterdam time,
and adds an average weekday for comparison. Writes:

    replays/last-saturday/data/occupancy.csv   t (UTC, every 10 minutes, Saturdays
                                               only), then one column per garage:
                                               % of spaces taken, empty when unknown
    replays/last-saturday/charts/meta.js       garages, cities in the ranking, the
                                               Saturdays, and the weekday curve

    git fetch origin data && git worktree add /tmp/data FETCH_HEAD
    python analysis/parking-rush/saturdays.py /tmp/data 2026-12-19

It also prints the numbers the story quotes, so they can be checked.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prepare import FULL_AT, ROOT, occupancy, write  # noqa: E402

OUT = ROOT / "replays" / "last-saturday"
TZ = "Europe/Amsterdam"
FIRST_HOUR, LAST_HOUR = 7, 24
LABELS = {
    "2026-11-28": "28 Nov, after Black Friday",
    "2026-12-05": "5 Dec, Sinterklaas",
    "2026-12-12": "12 Dec",
    "2026-12-19": "19 Dec, the last one",
}
# A city's or the country's figure needs garages with this share of its spaces.
MIN_COVER = 0.75


def share(full: pd.DataFrame, spaces: pd.Series) -> pd.Series:
    """Share of spaces taken over a set of garages, counting only those that report."""
    have = full.notna().mul(spaces, axis=1).sum(axis=1)
    taken = (full / 100).mul(spaces, axis=1).sum(axis=1)
    out = taken / have * 100
    return out.where(have / spaces.sum() >= MIN_COVER)


def main(data: Path, last_day: str) -> None:
    full, cat, _ = occupancy(data, last_day)
    local = full.index.tz_convert(TZ)
    in_hours = (local.hour >= FIRST_HOUR) & (local.hour < LAST_HOUR)
    saturdays = sorted({d for d in local[local.dayofweek == 5].strftime("%Y-%m-%d")})
    # Only whole Saturdays: the last one must have data to midnight.
    keep = local.strftime("%Y-%m-%d").isin(saturdays) & in_hours
    out, garages, cities = write(full[keep], cat, OUT)

    # An ordinary weekday (Tuesday to Thursday, not the week of Black Friday),
    # averaged by time of day, for the grey line under the Saturdays.
    spaces = cat.spaces[full.columns]
    national = share(full, spaces)
    from_dec = local >= pd.Timestamp("2026-11-30", tz=TZ)
    weekday = local.dayofweek.isin([1, 2, 3]) & from_dec & in_hours
    slot = local.hour * 60 + local.minute
    weekday_curve = national[weekday].groupby(slot[weekday]).mean().round(1)
    meta = (
        "// Written by analysis/parking-rush/saturdays.py from RDW open parking data.\n"
        f"export const garages = {json.dumps(garages, ensure_ascii=False)};\n"
        f"export const cities = {json.dumps(cities, ensure_ascii=False)};\n"
        "export const saturdays = "
        + json.dumps([{"day": d, "label": LABELS.get(d, d)} for d in saturdays])
        + ";\n"
        "// Average Tuesday to Thursday from 1 December: minutes after midnight -> % taken.\n"
        f"export const weekday = {json.dumps({int(k): v for k, v in weekday_curve.items()})};\n"
    )
    (OUT / "charts" / "meta.js").write_text(meta)

    # The numbers the story quotes.
    print(
        f"{len(garages)} garages, {int(spaces.sum()):,} spaces; Saturdays: {', '.join(saturdays)}"
    )
    is_full = full >= FULL_AT
    by_city = cat.groupby("city").groups
    for d in saturdays:
        day = (local.strftime("%Y-%m-%d") == d) & in_hours
        nat = national[day]
        n_full = is_full[day].sum(axis=1)
        top = nat.idxmax()
        print(
            f"\n{d}: peak {nat.max():.0f}% at {top.tz_convert(TZ):%H:%M}; "
            f"most full at once {n_full.max()} at {n_full.idxmax().tz_convert(TZ):%H:%M}; "
            f"above 60% for {(nat >= 60).sum() * 10 / 60:.1f} h; "
            f"at 17:00 {nat[local[day].strftime('%H:%M') == '17:00'].iloc[0]:.0f}%"
        )
        peaks = {}
        for city in cities:
            ids = list(by_city[city])
            peaks[city] = share(full.loc[day, ids], spaces[ids]).max()
        ranked = sorted(peaks.items(), key=lambda kv: -kv[1])
        print("   cities: " + ", ".join(f"{c} {v:.0f}%" for c, v in ranked))
    print(f"\nordinary weekday peak {weekday_curve.max():.0f}%")


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
