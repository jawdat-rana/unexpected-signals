"""What Botlekbrug openings cost drivers, for the botlekbrug-cost story.

The Botlekbrug carries the A15's parallel carriageway (two lanes each way)
and a freight railway over the Oude Maas; the A15 main lanes go under the
river through the Botlektunnel. Since 27 November 2026 the collector keeps
the two traffic sensors on the bridge lanes, one per carriageway. This script
lines them up with NDW's live openings of the bridge and estimates how many
vehicles each opening stops and how much time they lose.

    git fetch origin data
    git worktree add data-branch origin/data
    python analysis/ndw-bridges/botlek.py data-branch/data 2026-11-28 2026-12-17

Method, in short:

- Normal traffic is the mean flow on the bridge lanes per hour of the day
  (weekdays and weekends apart), from snapshots well away from any opening.
- How long the road is shut comes from the sensors themselves: during the
  day, the 1-minute flow on the bridge lanes reads zero while the barriers are
  down, so 5 minutes for every zero snapshot around an opening adds up to the
  closure, on average.
- Each opening stops normal traffic times closure length vehicles. If they all
  wait, the queue loses normal traffic x closure^2 / 2 vehicle-hours (a driver
  arriving halfway through waits half the closure). That leaves out the extra
  minutes to clear the queue (which adds to it) and drivers who turn back to
  the tunnel (which takes from it).

NDW's live feed missed openings for about a day from 14 December 2026 (the
sensors show the road shut with no opening in the feed). Days like that are
found from the sensors and left out of the per-day numbers.
"""

from __future__ import annotations

import csv
import statistics
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "stories" / "botlekbrug-cost" / "data"
AMS = ZoneInfo("Europe/Amsterdam")

BOTLEKBRUG = "NLRTM001110888700281"
# The two bridge-lane sensors (one per carriageway) and the A15 main lanes
# at the same hectometre, which run through the Botlektunnel.
BRIDGE = ("RWS01_MONIBAS_0150vwx0468ra", "RWS01_MONIBAS_0150vwy0469ra")
TUNNEL = ("RWS01_MONIBAS_0151hrl0466ra", "RWS01_MONIBAS_0151hrr0466ra")
# Records seen open for longer than this are stuck (see replay.py).
MAX_OPEN = timedelta(minutes=60)
# Snapshots this close to an opening don't count towards normal traffic:
# NDW reports an opening a few minutes before the barriers drop, and the queue
# takes up to 20 minutes to clear.
QUIET_BEFORE = timedelta(minutes=10)
QUIET_AFTER = timedelta(minutes=30)
# "Daytime": hours when normal flow on the carriageway that drops to zero is
# at least this high, so a zero reading means the road is shut.
BUSY = 500
RUSH_HOURS = {7, 8, 16, 17}
# Value of travel time, 2022 prices incl. VAT (Rijkswaterstaat/KiM kengetallen).
CAR_EUR_H = 10.42
LORRY_EUR_H = 63.10
STEP_MIN = 5


def utc(stamp: str) -> datetime | None:
    if not stamp:
        return None
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")[:19] + "+00:00")


def daytype(t: datetime) -> str:
    return "weekend" if t.astimezone(AMS).weekday() >= 5 else "weekday"


def load_openings(data: Path, first: date, last: date) -> list[tuple[datetime, datetime]]:
    found: dict[str, tuple[datetime, datetime]] = {}
    day = first - timedelta(days=1)
    while day <= last + timedelta(days=1):
        path = data / "bridges" / f"{day:%Y}" / f"{day:%m}" / f"{day:%Y-%m-%d}.csv"
        day += timedelta(days=1)
        if not path.exists():
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["probability"] != "certain" or BOTLEKBRUG not in row["situation_id"]:
                    continue
                start, seen = utc(row["start_time"]), utc(row["last_seen"])
                if not start or not seen:
                    continue
                sid = row["situation_id"]
                if sid not in found or seen > found[sid][1]:
                    found[sid] = (start, max(start, seen))
    spans = sorted(found.values())
    stuck = [s for s in spans if s[1] - s[0] > MAX_OPEN]
    for s, e in stuck:
        print(f"left out a stuck record seen open {s:%d %b %H:%M}Z to {e:%d %b %H:%M}Z")
    return [s for s in spans if s[1] - s[0] <= MAX_OPEN]


def load_snapshots(data: Path, first: date, last: date) -> list[dict]:
    wanted = {*BRIDGE, *TUNNEL}
    snaps: dict[datetime, dict[str, float]] = defaultdict(dict)
    day = first - timedelta(days=1)
    while day <= last:
        path = data / "traffic_sites" / f"{day:%Y}" / f"{day:%m}" / f"{day:%Y-%m-%d}.csv"
        day += timedelta(days=1)
        if not path.exists():
            continue
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row["site_id"] in wanted and row["flow_veh_h"] != "":
                    snaps[utc(row["fetched_at"])][row["site_id"]] = float(row["flow_veh_h"])
    out = []
    for t in sorted(snaps):
        local = t.astimezone(AMS)
        s = snaps[t]
        if not first <= local.date() <= last or not all(k in s for k in wanted):
            continue
        out.append(
            {
                "t": t,
                "day": local.date(),
                "hour": local.hour,
                "type": daytype(t),
                "a": s[BRIDGE[0]],
                "b": s[BRIDGE[1]],
                "bridge": s[BRIDGE[0]] + s[BRIDGE[1]],
                "tunnel": s[TUNNEL[0]] + s[TUNNEL[1]],
            }
        )
    return out


def daytype_of(d: date) -> str:
    return "weekend" if d.weekday() >= 5 else "weekday"


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def write_csv(name: str, rows: list[dict]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows to {OUT / name}")


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    data = Path(argv[0])
    first, last = date.fromisoformat(argv[1]), date.fromisoformat(argv[2])
    spans = load_openings(data, first, last)
    snaps = load_snapshots(data, first, last)
    times = [s["t"] for s in snaps]
    starts = [s for s, _ in spans]

    def near_opening(t: datetime) -> bool:
        i = bisect_right(starts, t + QUIET_BEFORE)
        return any(s - QUIET_BEFORE <= t <= e + QUIET_AFTER for s, e in spans[max(0, i - 3) : i])

    # Normal traffic, first pass, then find days when the feed missed openings:
    # daytime zeros on carriageway "a" with no opening anywhere near.
    def baseline(rows):
        groups = defaultdict(list)
        for r in rows:
            if not near_opening(r["t"]):
                groups[(r["type"], r["hour"])].append(r)
        return {
            k: {c: mean(r[c] for r in v) for c in ("a", "b", "bridge", "tunnel")}
            for k, v in groups.items()
        }

    base = baseline(snaps)
    unexplained = Counter(
        r["day"]
        for r in snaps
        if base[(r["type"], r["hour"])]["a"] >= BUSY and r["a"] == 0 and not near_opening(r["t"])
    )
    gap_days = {d for d, n in unexplained.items() if n >= 3}
    for d in sorted(gap_days):
        print(
            f"{d}: {unexplained[d]} daytime zero readings with no opening in the feed, day left out"
        )
    good = [r for r in snaps if r["day"] not in gap_days]
    base = baseline(good)
    days = sorted({r["day"] for r in good})
    n_days = len(days)
    weekdays = [d for d in days if d.weekday() < 5]
    good_spans = [(s, e) for s, e in spans if s.astimezone(AMS).date() in set(days)]

    # How long the road is shut: zeros on carriageway "a" around daytime openings.
    closures = []
    for s, e in good_spans:
        lo, hi = bisect_left(times, s), bisect_right(times, e + timedelta(minutes=10))
        window = snaps[lo:hi]
        if not window or any(base[(r["type"], r["hour"])]["a"] < BUSY for r in window):
            continue
        closures.append(STEP_MIN * sum(1 for r in window if r["a"] == 0))
    closure_min = statistics.mean(closures)
    print(
        f"closure from the sensors: {closure_min:.1f} min mean, "
        f"{statistics.median(closures)} median, over {len(closures)} daytime openings"
    )

    # An average daytime opening, as seen by the sensors (event study).
    bins = defaultdict(lambda: [0.0, 0.0, 0.0, 0.0, 0])
    for s, _ in good_spans:
        lo = bisect_left(times, s - timedelta(minutes=15))
        hi = bisect_right(times, s + timedelta(minutes=40))
        window = snaps[lo:hi]
        if not window or min(base[(r["type"], r["hour"])]["a"] for r in window) < BUSY:
            continue
        for r in window:
            k = int(((r["t"] - s).total_seconds() / 60 + 15) // 2.5) * 2.5 - 15
            b = base[(r["type"], r["hour"])]
            acc = bins[k]
            acc[0] += r["bridge"]
            acc[1] += b["bridge"]
            acc[2] += r["tunnel"]
            acc[3] += b["tunnel"]
            acc[4] += 1
    write_csv(
        "opening.csv",
        [
            {
                "minute": k + 1.25,
                "bridge_pct": round(100 * v[0] / v[1]),
                "tunnel_pct": round(100 * v[2] / v[3]),
                "snapshots": v[4],
            }
            for k, v in sorted(bins.items())
            if -15 <= k < 40
        ],
    )

    # Per opening: vehicles stopped and vehicle-hours lost, at normal traffic.
    d_h = closure_min / 60
    per_open = []
    for s, _ in good_spans:
        local = s.astimezone(AMS)
        q = base[(daytype(s), local.hour)]["bridge"]
        per_open.append({"start": local, "q": q, "stopped": q * d_h, "veh_h": q * d_h * d_h / 2})

    # Measured check: vehicles missing on the bridge lanes while an opening is
    # in the feed, and the extra vehicles in the 20 minutes after.
    missing = extra = tunnel_during = tunnel_after = 0.0
    for r in good:
        b = base[(r["type"], r["hour"])]
        i = bisect_right(starts, r["t"] + timedelta(minutes=1))
        open_now = any(
            s - timedelta(minutes=1) <= r["t"] <= e + timedelta(minutes=1)
            for s, e in spans[max(0, i - 3) : i]
        )
        after = (not open_now) and any(
            e + timedelta(minutes=1) < r["t"] <= e + timedelta(minutes=21)
            for s, e in spans[max(0, i - 3) : i]
        )
        if open_now:
            missing += (b["bridge"] - r["bridge"]) * STEP_MIN / 60
            tunnel_during += (r["tunnel"] - b["tunnel"]) * STEP_MIN / 60
        elif after:
            extra += (r["bridge"] - b["bridge"]) * STEP_MIN / 60
            tunnel_after += (r["tunnel"] - b["tunnel"]) * STEP_MIN / 60

    # Per hour of the day.
    hours = []
    for h in range(24):
        here = [p for p in per_open if p["start"].hour == h]
        hours.append(
            {
                "hour": h,
                "openings_per_day": round(len(here) / n_days, 2),
                "weekday_traffic": round(base[("weekday", h)]["bridge"]),
                "weekend_traffic": round(base[("weekend", h)]["bridge"]),
                "vehicles_stopped_per_day": round(sum(p["stopped"] for p in here) / n_days),
                "vehicle_hours_per_day": round(sum(p["veh_h"] for p in here) / n_days, 1),
            }
        )
    write_csv("hours.csv", hours)

    per_day = []
    for d in days:
        here = [p for p in per_open if p["start"].date() == d]
        per_day.append(
            {
                "day": d.isoformat(),
                "openings": len(here),
                "hours_shut": round(len(here) * d_h, 1),
                "vehicles_stopped": round(sum(p["stopped"] for p in here)),
                "vehicle_hours": round(sum(p["veh_h"] for p in here)),
            }
        )
    write_csv("days.csv", per_day)

    opens_day = len(per_open) / n_days
    rush = [p for p in per_open if p["start"].date() in weekdays and p["start"].hour in RUSH_HOURS]
    stopped_day = sum(p["stopped"] for p in per_open) / n_days
    vh_day = sum(p["veh_h"] for p in per_open) / n_days
    traffic_day = mean(sum(base[(daytype_of(d), h)]["bridge"] for h in range(24)) for d in days)
    busiest = max(per_open, key=lambda p: p["veh_h"])
    summary = {
        "first_day": days[0].isoformat(),
        "last_day": days[-1].isoformat(),
        "days": n_days,
        "days_left_out": ";".join(str(d) for d in sorted(gap_days)),
        "openings": len(per_open),
        "openings_per_day": round(opens_day, 1),
        "closure_minutes_mean": round(closure_min, 1),
        "closure_minutes_median": statistics.median(closures),
        "closures_measured": len(closures),
        "hours_shut_per_day": round(opens_day * d_h, 1),
        "share_of_day_shut_pct": round(100 * opens_day * d_h / 24, 1),
        "rush_hour_openings_per_weekday": round(len(rush) / len(weekdays), 1),
        "weekday_peak_traffic_bridge": round(
            max(base[("weekday", h)]["bridge"] for h in range(24))
        ),
        "weekday_peak_traffic_tunnel": round(
            max(base[("weekday", h)]["tunnel"] for h in range(24))
        ),
        "bridge_share_of_daily_traffic_pct": round(
            100
            * sum(base[("weekday", h)]["bridge"] for h in range(24))
            / sum(
                base[("weekday", h)]["bridge"] + base[("weekday", h)]["tunnel"] for h in range(24)
            )
        ),
        "vehicles_stopped_per_day": round(stopped_day),
        "vehicles_missing_measured_per_day": round(missing / n_days),
        "vehicles_extra_after_per_day": round(extra / n_days),
        "tunnel_extra_during_per_day": round(tunnel_during / n_days),
        "tunnel_extra_after_per_day": round(tunnel_after / n_days),
        "bridge_traffic_per_day": round(traffic_day),
        "chance_of_stop_pct": round(100 * stopped_day / traffic_day, 1),
        "vehicle_hours_per_day": round(vh_day),
        "vehicle_hours_per_year": round(vh_day * 365),
        "eur_per_day_car_rate": round(vh_day * CAR_EUR_H),
        "eur_per_year_car_rate": round(vh_day * 365 * CAR_EUR_H),
        "eur_per_year_lorry_rate": round(vh_day * 365 * LORRY_EUR_H),
        "busiest_opening": f"{busiest['start']:%a %d %b %H:%M}",
        "busiest_opening_vehicles": round(busiest["stopped"]),
        "busiest_opening_vehicle_hours": round(busiest["veh_h"], 1),
        "average_daytime_wait_min": round(closure_min / 2, 1),
    }
    write_csv("summary.csv", [{"key": k, "value": v} for k, v in summary.items()])
    for k, v in summary.items():
        print(f"{k:40} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
