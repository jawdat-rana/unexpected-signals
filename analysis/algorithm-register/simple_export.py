"""Split algorithms.csv into one file per object type and per relation, for tools
(like Bizzdesign Unify) that import objects and relations type by type instead of
reading an ArchiMate exchange file.

Usage: python simple_export.py OUTPUT_DIR
Reads OUTPUT_DIR/algorithms.csv (made by build_model.py) and writes OUTPUT_DIR/by-type/:

  1-organizations       government organisations, ministries and vendors
  2-applications        one per algorithm, with its register fields as attributes
  3-relations-org-uses-application
  4-relations-vendor-supplies-application
  5-relations-ministry-owns-organization

Each is written as .csv, and as .xlsx too when openpyxl is installed.
Algorithm names repeat across organisations ("Zivver", "Anonimiseren"), so each
application is named "<algorithm> (<organisation>)" to keep names unique.
"""

import csv
import sys
from pathlib import Path


def unique_names(rows):
    names, seen = {}, set()
    for r in rows:
        name = f"{r['name']} ({r['organisation']})"
        if name in seen:
            name = f"{name} #{r['algorithm_id']}"
        seen.add(name)
        names[r["algorithm_id"]] = name
    return names


def write(path, header, rows):
    with open(path.with_suffix(".csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    try:
        from openpyxl import Workbook
    except ImportError:
        return
    wb = Workbook()
    ws = wb.active
    ws.title = path.stem[:31]
    ws.append(header)
    for row in rows:
        ws.append(row)
    wb.save(path.with_suffix(".xlsx"))


def main():
    out = Path(sys.argv[1])
    with open(out / "algorithms.csv", newline="", encoding="utf-8") as f:
        rows = [{k: v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
    names = unique_names(rows)
    dest = out / "by-type"
    dest.mkdir(exist_ok=True)

    orgs = {}
    for r in rows:
        orgs.setdefault(r["organisation"], ("Government", r["organisation_type"], r["ministry"]))
    ministries = {}
    for r in rows:
        if r["ministry"]:
            match = [o for o in orgs if o.startswith("Ministerie") and r["ministry"] in o]
            ministries[r["organisation"]] = match[0] if match else f"Ministerie van {r['ministry']}"
    for m in ministries.values():
        orgs.setdefault(m, ("Government", "Ministerie", ""))
    vendors = sorted({v for r in rows for v in r["vendors"].split("; ") if v})
    for v in vendors:
        orgs.setdefault(v, ("Vendor", "Company", ""))

    write(
        dest / "1-organizations",
        ["Name", "Description", "Role", "Organisation type", "Ministry"],
        [
            [n, f"{role}: {kind}", role, kind, ministry]
            for n, (role, kind, ministry) in sorted(orgs.items())
        ],
    )

    attrs = [
        ("Organisation", "organisation"),
        ("Status", "status"),
        ("Risk category", "risk_category"),
        ("High-risk or impactful", "high_or_impactful"),
        ("Policy area", "policy_area"),
        ("Impact assessment listed", "impact_assessment_listed"),
        ("Assessment types", "assessment_types"),
        ("IAMA listed", "iama_listed"),
        ("Sourcing", "sourcing"),
        ("Vendors", "vendors"),
        ("Laws", "laws"),
        ("Begin date", "begin_date"),
        ("End date", "end_date"),
        ("Last published", "last_published"),
        ("Register ID", "algorithm_id"),
        ("Organisation page", "organisation_page"),
    ]
    write(
        dest / "2-applications",
        ["Name", "Description"] + [a for a, _ in attrs],
        [[names[r["algorithm_id"]], r["description"]] + [r[k] for _, k in attrs] for r in rows],
    )
    write(
        dest / "3-relations-org-uses-application",
        ["Source (Organization)", "Relation", "Target (Application)"],
        [[r["organisation"], "uses", names[r["algorithm_id"]]] for r in rows],
    )
    write(
        dest / "4-relations-vendor-supplies-application",
        ["Source (Organization)", "Relation", "Target (Application)"],
        [
            [v, "supplies", names[r["algorithm_id"]]]
            for r in rows
            for v in r["vendors"].split("; ")
            if v
        ],
    )
    write(
        dest / "5-relations-ministry-owns-organization",
        ["Source (Organization)", "Relation", "Target (Organization)"],
        [[m, "owns", o] for o, m in sorted(ministries.items())],
    )
    for p in sorted(dest.glob("*.csv")):
        print(p.name, sum(1 for _ in open(p, encoding="utf-8-sig")) - 1, "rows")


if __name__ == "__main__":
    main()
