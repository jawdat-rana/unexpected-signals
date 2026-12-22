"""Morning freshness check for the snapshot feeds on the data branch.

Flags a feed when its newest *source* timestamp (not just our fetch time) is
older than its limit, or when the last few snapshots are identical (frozen
feed that still answers). Run from the repo:  python freshness.py [ref]
"""

import csv
import io
import subprocess
import sys
from datetime import UTC, datetime, timedelta

REF = sys.argv[1] if len(sys.argv) > 1 else "origin/data"
NOW = datetime.now(UTC)
# feed: (source time column, limit, columns that should change between snapshots)
FEEDS = {
    "ovfiets": ("feed_time", 6, ["location", "bikes"]),
    "parking": ("last_updated", 6, ["facility_id", "vacant"]),
    "apple_charts": ("fetched_at", 9, None),
    "shazam": ("fetched_at", 18, None),
    "google_trending": ("last_seen", 4, None),
    "bridges": ("last_seen", 2, None),
    "traffic_summary": ("fetched_at", 2, None),
}


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout


def ts(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


problems = []
for feed, (col, limit, change_cols) in FEEDS.items():
    listing = git("ls-tree", "-r", "--name-only", REF, f"data/{feed}/").split()
    files = [f for f in listing if f.endswith(".csv")]
    rows = []
    for f in files[-2:]:
        rows += list(csv.DictReader(io.StringIO(git("show", f"{REF}:{f}"))))
    times = [t for t in (ts(r.get(col, "")) for r in rows) if t and t <= NOW + timedelta(hours=1)]
    newest = max(times) if times else None
    age = (NOW - newest) if newest else None
    status = "ok"
    if not newest or age > timedelta(hours=limit):
        status = f"STALE ({col} newest {newest:%d %b %H:%M} UTC)" if newest else "NO DATA"
    elif change_cols and "fetched_at" in rows[0]:
        snaps = {}
        for r in rows:
            snaps.setdefault(r["fetched_at"], set()).add(tuple(r[c] for c in change_cols))
        last = [snaps[k] for k in sorted(snaps)[-12:]]
        if len(last) >= 6 and all(s == last[0] for s in last):
            status = f"FROZEN (last {len(last)} snapshots identical)"
    print(f"{feed:16} {status}")
    if status != "ok":
        problems.append(feed)
sys.exit(1 if problems else 0)
