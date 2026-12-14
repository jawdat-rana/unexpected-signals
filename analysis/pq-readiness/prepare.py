"""Turn the pq-readiness scans into chart data for the story.

Usage: python prepare.py RAW_DIR STORY_DATA_DIR

RAW_DIR/scans/ holds one results.csv per scan, named by scan time (see README for how to
pull them from the raw-pq-readiness branch). Only scans of the full almanac list (800+
organisations) are used. The latest scan drives the main charts; all scans together give
the change over time.

Writes:
  groups.csv     share of organisations ready, per group (latest scan)
  hosts.csv      per hosting network with 10+ organisations: ready / reachable (latest scan)
  changes.csv    hosts whose answer changed between the first and the latest full scan
  scans.csv      share ready per group, per scan
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

ORDER = [
    "Bank",
    "Company",
    "Central government",
    "Independent agency (ZBO)",
    "Province",
    "Water board",
    "Regional body",
    "Municipality",
]
COMPARISON = ("Bank", "Company", "Control", "National / other")


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def network_name(as_name):
    """'COMBELL-AS - Combell NV, BE' -> 'Combell NV'."""
    name = as_name.split(" - ", 1)[-1].rsplit(",", 1)[0].strip()
    return name or "Unknown"


def per_org(rows):
    """One entry per organisation: ready if its domain or www. variant offers PQ."""
    orgs = defaultdict(list)
    for r in rows:
        orgs[(r["organisation"], r["org_id"], r["domain"])].append(r)
    out = []
    for (name, _, domain), hosts in orgs.items():
        answers = [h["pq_key_exchange"] for h in hosts]
        if "yes" in answers:
            status = "yes"
        elif "no" in answers:
            status = "no"
        else:
            status = "unreachable"
        reached = [h for h in hosts if h["pq_key_exchange"] != "unreachable"]
        out.append(
            {
                "organisation": name,
                "domain": domain,
                "group": hosts[0]["group"],
                "status": status,
                "network": network_name(reached[0]["as_name"]) if reached else "",
            }
        )
    return out


def shares(orgs):
    by = defaultdict(lambda: [0, 0])
    for o in orgs:
        if o["status"] != "unreachable" and o["group"] in ORDER:
            by[o["group"]][1] += 1
            by[o["group"]][0] += o["status"] == "yes"
    return by


def fill_networks(scans):
    """When the network lookup failed, reuse the network another scan found for the same IP."""
    known = {r["ip"]: r["as_name"] for _, rows in scans for r in rows if r["ip"] and r["as_name"]}
    for _, rows in scans:
        for r in rows:
            if r["ip"] and not r["as_name"]:
                r["as_name"] = known.get(r["ip"], "")


def healthy(name, rows):
    """Skip scans where many hosts timed out or lost their network name (11 Dec 09:02, 09:11)."""
    unreachable = sum(r["pq_key_exchange"] == "unreachable" for r in rows)
    reached = [r for r in rows if r["pq_key_exchange"] != "unreachable"]
    no_network = sum(r["as_name"] == "" for r in reached)
    ok = unreachable <= 0.02 * len(rows) and no_network <= 0.02 * len(reached)
    if not ok:
        print(f"skipping {name}: {unreachable} unreachable, {no_network} without network")
    return ok


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def main():
    raw, dest = Path(sys.argv[1]), Path(sys.argv[2])
    dest.mkdir(parents=True, exist_ok=True)
    scans = [(p.stem, load(p)) for p in sorted((raw / "scans").glob("*.csv"))]
    scans = [(t, rows) for t, rows in scans if len({r["organisation"] for r in rows}) >= 800]
    fill_networks(scans)
    scans = [(t, rows) for t, rows in scans if healthy(t, rows)]
    latest_time, latest = scans[-1]
    orgs = per_org(latest)

    by = shares(orgs)
    write(
        dest / "groups.csv",
        ["group", "ready", "reachable", "share"],
        [[g, *by[g], round(100 * by[g][0] / by[g][1], 1)] for g in ORDER if by[g][1]],
    )

    nets = defaultdict(lambda: [0, 0, 0])
    for o in orgs:
        if o["status"] == "unreachable" or o["group"] in COMPARISON:
            continue
        n = nets[o["network"]]
        n[0] += o["status"] == "yes"
        n[1] += 1
        n[2] += o["group"] == "Municipality"
    write(
        dest / "hosts.csv",
        ["network", "ready", "reachable", "share", "municipalities"],
        [
            [name, ready, total, round(100 * ready / total, 1), munis]
            for name, (ready, total, munis) in sorted(nets.items(), key=lambda kv: -kv[1][1])
            if total >= 10
        ],
    )

    first = {r["host"]: r for r in scans[0][1]}
    changes, seen = [], set()
    for r in latest:
        b = first.get(r["host"])
        if b and r["host"] not in seen and b["pq_key_exchange"] != r["pq_key_exchange"]:
            seen.add(r["host"])
            changes.append(
                [
                    r["host"],
                    r["organisation"],
                    scans[0][0],
                    latest_time,
                    b["pq_key_exchange"],
                    r["pq_key_exchange"],
                ]
            )
    write(
        dest / "changes.csv",
        ["host", "organisation", "first_scan", "latest_scan", "before", "after"],
        changes,
    )

    rows = []
    for t, scan in scans:
        s = shares(per_org(scan))
        rows += [[t, g, *s[g], round(100 * s[g][0] / s[g][1], 1)] for g in ORDER if s[g][1]]
    write(dest / "scans.csv", ["scan", "group", "ready", "reachable", "share"], rows)
    print(f"{len(scans)} full scans, latest {latest_time}: {len(orgs)} organisations")


if __name__ == "__main__":
    main()
