"""Split algorithms.csv into one file per object type and per relation, for tools
(common in EA and portfolio tools) that import objects and relations type by type instead of
reading an ArchiMate exchange file.

Usage: python simple_export.py OUTPUT_DIR
Reads OUTPUT_DIR/algorithms.csv (made by build_model.py) and writes OUTPUT_DIR/by-type/:

  1-organizations       government organisations, ministries and vendors
  2-applications        one per algorithm. Many tools give an Application only fixed attributes,
                        so the register fields go into the description as a facts line,
                        plus Risk profile (mapped, see RISK_PROFILE), Ownership, and the
                        register's own risk category, status and "impact assessment listed"
                        as AI Risk, Lifecycle and Impact (values mapped during import).
  3-relations-org-depends-on-application
  4-relations-vendor-enables-application

Each is written as .csv, and as .xlsx too when openpyxl is installed. Relation files
over PART_ROWS rows are also split into by-type/parts/*-partN.xlsx, because some tools
fail on large relation imports.
Algorithm names repeat across organisations ("Zivver", "Anonimiseren"), so each
application is named "<algorithm> (<organisation>)" to keep names unique.
"""

import csv
import sys
from pathlib import Path

# Many tools have a fixed "Risk profile" enum. This mapping is ours, not the
# register's: the register's own category is kept in the description.
MAX_TEXT = 900  # some tools reject text over 1,000 characters; keep a margin
PART_ROWS = 400  # rows per relation part file
RISK_PROFILE = {"High-risk AI system": "Very high", "Impactful": "High", "Other": "Low"}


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
    if "relations" in path.stem and len(rows) > PART_ROWS:
        parts = path.parent / "parts"
        parts.mkdir(exist_ok=True)
        for old in parts.glob(f"{path.stem}-part*.xlsx"):
            old.unlink()
        for i in range(0, len(rows), PART_ROWS):
            wb = Workbook()
            ws = wb.active
            ws.title = f"part{i // PART_ROWS + 1}"
            ws.append(header)
            for row in rows[i : i + PART_ROWS]:
                ws.append(row)
            wb.save(parts / f"{path.stem}-part{i // PART_ROWS + 1}.xlsx")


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

    def org_description(name, role, kind, ministry):
        text = f"{role}. Type: {kind}." if kind else f"{role}."
        return text + (f" Falls under: Ministerie van {ministry}." if ministry else "")

    write(
        dest / "1-organizations",
        ["Name", "Description"],
        [[n, org_description(n, *v)] for n, v in sorted(orgs.items())],
    )

    def facts(r):
        """Facts first, then the register's text, cut to a 1,000-character limit."""
        text = _facts(r)
        return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 1].rstrip() + "…"

    def _facts(r):
        laws = r["laws"] if len(r["laws"]) <= 200 else r["laws"][:199].rstrip() + "…"
        sourcing = r["sourcing"] + (f" ({r['vendors']})" if r["vendors"] else "")
        return (
            f"Status: {r['status']}. Risk category: {r['risk_category']}. "
            f"Impact assessment listed: {r['impact_assessment_listed']}. "
            f"Assessment types: {r['assessment_types'] or 'none'}. "
            f"IAMA listed: {r['iama_listed']}. Sourcing: {sourcing}. "
            f"Policy area: {r['policy_area'] or 'not stated'}. "
            f"Laws: {laws or 'not stated'}. Register ID: {r['algorithm_id']}. Description: "
            + r["description"]
        )

    write(
        dest / "2-applications",
        ["Name", "Description", "Risk profile", "Ownership", "AI Risk", "Lifecycle", "Impact"],
        [
            [
                names[r["algorithm_id"]],
                facts(r),
                RISK_PROFILE[r["risk_category"]],
                r["organisation"],
                r["risk_category"],
                r["status"],
                r["impact_assessment_listed"],
            ]
            for r in rows
        ],
    )
    write(
        dest / "3-relations-org-depends-on-application",
        ["Source (Organization)", "Relation", "Target (Application)"],
        [[r["organisation"], "Depends on", names[r["algorithm_id"]]] for r in rows],
    )
    write(
        dest / "4-relations-vendor-enables-application",
        ["Source (Organization)", "Relation", "Target (Application)"],
        [
            [v, "Enables", names[r["algorithm_id"]]]
            for r in rows
            for v in r["vendors"].split("; ")
            if v
        ],
    )
    for p in sorted(dest.glob("*.csv")):
        print(p.name, sum(1 for _ in open(p, encoding="utf-8-sig")) - 1, "rows")


if __name__ == "__main__":
    main()
