"""Dubai Police road-crash tables (Dubai Data) -> chart CSVs for the story.

Save these four CSVs from https://data.dubai (Dubai Police) into
analysis/dubai-crashes/raw/ with the names in brackets, then run this script:

- Traffic Accidents and Injuries by Reason of Accident [accidents_by_reason.csv]
- Traffic Accidents and Injuries by Type of Accident [accidents_by_type.csv]
- Traffic Accidents and Injuries by Months [accidents_by_month.csv]
- Traffic Violations Registered by Type [violations_by_type.csv]

    python analysis/dubai-crashes/prepare.py

Writes stories/dubai-crashes/data/*.csv. The portal blocks downloads from
servers, so the files have to be saved from a browser.
"""

import csv
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "analysis/dubai-crashes/raw"
OUT = ROOT / "stories/dubai-crashes/data"
OUT.mkdir(parents=True, exist_ok=True)
YEARS = range(2014, 2026)
FOLLOW = {
    "Sudden Turn": "Sudden turn",
    "Not Leaving Sufficient Distance": "Too little distance",
    "Neglect and Lack of Attention": "Inattention",
}


def rows(name):
    with open(RAW / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, header, data):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(data)


reason = rows("accidents_by_reason.csv")
inj = {}  # (year, cause) -> injury crashes
dead = {}  # year -> deaths
for r in reason:
    y, v = int(r["Year"]), float(r["Value"] or 0)
    if r["Description"] == "Injuries" and r["Sub Category"] == "Number of Accidents":
        inj[(y, r["Title"])] = inj.get((y, r["Title"]), 0) + v
    if r["Description"] == "Death":
        dead[y] = dead.get(y, 0) + v

causes = sorted({c for _, c in inj})
total = {y: sum(inj.get((y, c), 0) for c in causes) for y in YEARS}

# 1. which causes drive injury crashes, by year
data = []
for y in YEARS:
    three = sum(inj.get((y, c), 0) for c in FOLLOW)
    row = [y, total[y], round(three / total[y] * 100, 1)]
    for c in FOLLOW:
        row.append(int(inj.get((y, c), 0)))
    row.append(int(inj.get((y, "Speed Excess"), 0)))
    data.append(row)
write(
    "causes_by_year.csv",
    [
        "year",
        "injury_crashes",
        "three_causes_pct",
        "sudden_turn",
        "too_little_distance",
        "inattention",
        "speed_excess",
    ],
    data,
)

# 2. injury crashes and deaths, indexed to 2019 = 100
write(
    "crashes_vs_deaths.csv",
    ["year", "injury_crashes", "deaths", "crashes_index", "deaths_index"],
    [
        [
            y,
            int(total[y]),
            int(dead[y]),
            round(total[y] / total[2014] * 100),
            round(dead[y] / dead[2014] * 100),
        ]
        for y in YEARS
    ],
)

# 3. fines versus recorded causes, 2025
fines = {
    r["Type of Violation"]: float(r["Value"])
    for r in rows("violations_by_type.csv")
    if r["Year"] == "2025"
}
fines_total = sum(fines.values())
write(
    "fines_vs_causes.csv",
    ["measure", "share_pct", "count", "of"],
    [
        [
            "Radar speeding fines",
            round(fines["Exceeding Radar Speed"] / fines_total * 100, 1),
            int(fines["Exceeding Radar Speed"]),
            int(fines_total),
        ],
        [
            "Injury crashes caused by speed",
            round(inj[(2025, "Speed Excess")] / total[2025] * 100, 1),
            int(inj[(2025, "Speed Excess")]),
            int(total[2025]),
        ],
    ],
)

# 4. seat-belt fines
belt = {
    int(r["Year"]): int(r["Value"])
    for r in rows("violations_by_type.csv")
    if r["Type of Violation"] == "Unfasten Seat Belt"
}
radar = {
    int(r["Year"]): int(r["Value"])
    for r in rows("violations_by_type.csv")
    if r["Type of Violation"] == "Exceeding Radar Speed"
}
write(
    "fines_by_year.csv",
    ["year", "radar_speed", "seat_belt"],
    [[y, radar[y], belt[y]] for y in YEARS],
)

print("deaths", dead, "\ncrashes", total)
