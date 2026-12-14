"""Add capabilities and data sources to the per-type files made by simple_export.py.

Usage: python story_export.py RAW_DIR OUTPUT_DIR

Reads RAW_DIR/register.csv and OUTPUT_DIR/algorithms.csv, and writes into
OUTPUT_DIR/by-type/:

  5-capabilities                      about a dozen capabilities (capabilities.csv)
  6-data                              key registers and data sources (data_sources.csv)
  7-relations-application-capability each algorithm to its capability
  8-relations-application-data        each algorithm to the data sources it names

and OUTPUT_DIR/capabilities-summary.md with the counts behind the capability findings.

Capabilities are our classification, not the register's: each algorithm gets the first
capability whose pattern matches its name, or failing that its description. Algorithms
that match nothing are left without a capability. Data sources are matched in the
register's structured and free-text source data fields.
"""

import csv
import html
import re
import sys
from collections import Counter
from pathlib import Path

from simple_export import unique_names, write

HERE = Path(__file__).parent
csv.field_size_limit(10**9)


def patterns(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    key = next(iter(rows[0]))
    return [(r[key], re.compile(r["pattern"], re.I), r["description"]) for r in rows]


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    with open(out / "algorithms.csv", newline="", encoding="utf-8") as f:
        rows = [{k: v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
    with open(raw / "register.csv", newline="", encoding="utf-8-sig") as f:
        source = {
            r["algorithm_id"]: html.unescape(
                r["source_data_grouping"] + " " + re.sub(r"<[^>]+>", " ", r["source_data"])
            )
            for r in csv.DictReader(f)
        }
    names = unique_names(rows)
    caps = patterns("capabilities.csv")
    data = patterns("data_sources.csv")
    dest = out / "by-type"

    links_cap, links_data = [], []
    for r in rows:
        cap = next((n for n, p, _ in caps if p.search(r["name"])), None) or next(
            (n for n, p, _ in caps if p.search(r["name"] + " " + r["description"])), None
        )
        if cap:
            links_cap.append([names[r["algorithm_id"]], "supports", cap])
        text = source.get(r["algorithm_id"], "")
        for n, p, _ in data:
            if p.search(text):
                links_data.append([names[r["algorithm_id"]], "uses", n])

    write(dest / "5-capabilities", ["Name", "Description"], [[n, d] for n, _, d in caps])
    write(dest / "6-data", ["Name", "Description"], [[n, d] for n, _, d in data])
    write(
        dest / "7-relations-application-capability",
        ["Source (Application)", "Relation", "Target (Capability)"],
        links_cap,
    )
    write(
        dest / "8-relations-application-data",
        ["Source (Application)", "Relation", "Target (Data)"],
        links_data,
    )
    summarise(out, rows, names, links_cap, links_data)
    print(f"{len(links_cap)} of {len(rows)} algorithms have a capability")
    print(Counter(c for _, _, c in links_cap).most_common())
    print(f"{len({a for a, _, _ in links_data})} algorithms name at least one data source")
    print(Counter(d for _, _, d in links_data).most_common())


def summarise(out, rows, names, links_cap, links_data):
    """Write capabilities-summary.md: per capability and data source, how many algorithms
    are in use and high-risk or impactful, and how many of those list no assessment."""
    by_name = {names[r["algorithm_id"]]: r for r in rows}

    def flagged(r):
        return r["status"] == "In use" and r["high_or_impactful"] == "yes"

    def gap(rs):
        return sum(flagged(r) and r["impact_assessment_listed"] == "no" for r in rs)

    def table(links, label):
        groups = {}
        for app, _, target in links:
            groups.setdefault(target, []).append(by_name[app])
        lines = [
            f"| {label} | Algorithms | Organisations | In use, high-risk or impactful | "
            "Of those, no assessment listed |",
            "|---|---:|---:|---:|---:|",
        ]
        for target, rs in sorted(groups.items(), key=lambda kv: -gap(kv[1])):
            hit = sum(flagged(r) for r in rs)
            orgs = len({r["organisation"] for r in rs})
            lines.append(f"| {target} | {len(rs)} | {orgs} | {hit} | {gap(rs)} |")
        return "\n".join(lines)

    text = (
        "# Algorithm register: capabilities and data sources\n\n"
        "Capabilities are our keyword classification (capabilities.csv), not the register's. "
        "Data sources are matched in the register's source data fields (data_sources.csv).\n\n"
        f"{len(links_cap)} of {len(rows)} algorithms have a capability; "
        f"{len({a for a, _, _ in links_data})} name at least one data source.\n\n"
        "## By capability\n\n" + table(links_cap, "Capability") + "\n\n"
        "## By data source\n\n" + table(links_data, "Data source") + "\n"
    )
    (out / "capabilities-summary.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
