"""Turn the Dutch Algorithm Register into an ArchiMate model.

Reads the raw download (see fetch.sh) and writes, into OUT_DIR:

  algorithm-register.xml   ArchiMate 3.1 Open Exchange Format (Unify, Archi, BiZZdesign,
                           Sparx and most EA tools import this)
  archi-csv/               Archi's CSV import format: elements.csv, relations.csv,
                           properties.csv. Also readable in Excel.
  algorithms.csv           one row per algorithm, English column names and derived
                           flags, for people without an EA tool
  summary.md               counts behind the headline numbers

Usage: python build_model.py RAW_DIR OUT_DIR
RAW_DIR holds register.csv and site-data.json from the raw-algorithm-register branch.

Mapping (see README.md for the reasoning):
  organisation            -> BusinessActor
  ministry it falls under -> BusinessActor, Aggregation ministry -> organisation
  algorithm               -> ApplicationComponent, Serving algorithm -> organisation
  vendor (provider text)  -> BusinessActor, Association vendor -> algorithm ("supplies")
  law (lawful basis)      -> Constraint, Association algorithm -> law ("based on")
  impact assessment type  -> Assessment, Association algorithm -> assessment ("assessed with")
  policy area             -> Grouping, Aggregation area -> algorithm
"""

import csv
import hashlib
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
csv.field_size_limit(10**9)

HIGH = {"Hoog-risico AI-systeem", "Impactvolle algoritmes"}
EN_CATEGORY = {
    "Hoog-risico AI-systeem": "High-risk AI system",
    "Impactvolle algoritmes": "Impactful",
    "Overige algoritmes": "Other",
}
EN_STATUS = {
    "In gebruik": "In use",
    "In ontwikkeling": "In development",
    "Buiten gebruik": "Retired",
}

# Impact assessment types, matched in order on the structured field
ASSESSMENTS = [
    ("iama", r"iama|mensenrechten", "IAMA (human rights and algorithms impact assessment)"),
    ("fria", r"\bfria\b|grondrechten", "FRIA (fundamental rights impact assessment, AI Act)"),
    ("deda", r"\bdeda\b|ethische data assistent", "DEDA (data ethics decision aid)"),
    ("uthiek", r"uthiek", "Utrecht Uthiek assessment"),
    ("prescan", r"pre-?scan|quick ?scan|privacyscan", "Privacy pre-scan / quickscan"),
    (
        "dpia",
        r"dpia|data protection impact|gegevensbeschermingseffect",
        "DPIA (data protection impact assessment)",
    ),
    ("other", r".", "Other assessment"),
]
IN_HOUSE = re.compile(
    r"intern ontwikkeld|zelf ontwikkeld|zelf gemaakt|intern onderhouden|eigen beheer|"
    r"eigen ontwikkeling|door medewerkers|ontwikkeld door (de )?gemeente|in-house",
    re.I,
)


def clean(text):
    """HTML to plain text, collapsed whitespace."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "x"


def split_items(grouping):
    """'1: Name, url. 2: Name, url' -> ['Name, url', 'Name, url']"""
    parts = re.split(r"(?:^|\.\s+)\d+:\s+", grouping or "")
    return [p.strip().rstrip(".") for p in parts if p.strip()]


class Model:
    def __init__(self):
        self.elements = {}  # id -> dict(type, name, doc, props, folder)
        self.relations = {}  # id -> dict(type, name, source, target)

    def element(self, ident, etype, name, folder, doc="", props=None):
        if ident not in self.elements:
            self.elements[ident] = dict(
                type=etype, name=name, doc=doc, props=props or {}, folder=folder
            )
        return ident

    def relate(self, rtype, source, target, name=""):
        ident = "id-rel-" + hashlib.sha1(f"{rtype}|{source}|{target}".encode()).hexdigest()[:16]
        self.relations[ident] = dict(type=rtype, name=name, source=source, target=target)


def load_vendors():
    with open(HERE / "vendors.csv", newline="", encoding="utf-8") as f:
        return [
            (re.compile(r"\b" + re.escape(r["pattern"]) + r"\b", re.I), r["vendor"])
            for r in csv.DictReader(f)
        ]


def build(raw):
    with open(raw / "register.csv", newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    site = json.loads((raw / "site-data.json").read_text(encoding="utf-8"))
    orgs = {o["org_id"]: o for o in site["organisation_details"]}
    vendor_patterns = load_vendors()

    m = Model()
    flat = []

    # Organisations, and the ministries they fall under
    ministries = {o["name"]: oid for oid, o in orgs.items() if o["type"] == "ministerie"}

    def org_element(oid):
        o = orgs[oid]
        ident = m.element(
            f"id-org-{slug(oid)}",
            "BusinessActor",
            o["name"],
            "Organisations",
            props={
                "Organisation type": o.get("roo_type") or o.get("type") or "",
                "Organisation code": o.get("organisation_code") or oid,
                "KvK number": o.get("kvk_number") or "",
                "TOOI URI": o.get("tooi_uri") or "",
            },
        )
        ministry = o.get("relation_with_ministry")
        if ministry:
            match = [n for n in ministries if ministry.lower() in n.lower()]
            mname = match[0] if match else f"Ministerie van {ministry}"
            if mname in ministries:
                mid = f"id-org-{slug(ministries[mname])}"
            else:
                mid = f"id-org-min-{slug(ministry)}"
            props = {"Organisation type": "Ministerie"}
            m.element(mid, "BusinessActor", mname, "Organisations", props=props)
            m.relate("Aggregation", mid, ident, "falls under")
        return ident

    note = "Register entries describe it as 'Xxllnc Anonimiseren, previously known as DataMask'."
    m.element("id-vendor-datamask", "BusinessActor", "DataMask", "Vendors", doc=note)
    m.element("id-vendor-xxllnc", "BusinessActor", "Xxllnc", "Vendors")
    m.relate("Aggregation", "id-vendor-xxllnc", "id-vendor-datamask", "now part of")

    for r in rows:
        aid = f"id-alg-{slug(r['algorithm_id'])}"
        oid = org_element(r["org_id"])

        # Impact assessments (structured field only; free text is kept as a flag)
        kinds = []
        for item in split_items(r["impacttoetsen_grouping"]):
            for key, pattern, _label in ASSESSMENTS:
                if re.search(pattern, item, re.I):
                    if key not in kinds:
                        kinds.append(key)
                    break
        free_text = clean(r["impacttoetsen"])
        listed = bool(kinds) or bool(free_text)

        # Vendors
        provider = clean(r["provider"])
        vendors = sorted({v for p, v in vendor_patterns if p.search(provider)})
        if vendors:
            sourcing = "Vendor"
        elif not provider:
            sourcing = "Not stated"
        elif IN_HOUSE.search(provider):
            sourcing = "In-house"
        else:
            sourcing = "Other (see provider text)"

        # Laws
        laws = []
        for item in split_items(r["lawful_basis_grouping"]):
            name = re.split(r",?\s*https?://", item)[0].strip(" ,") or item
            bwb = re.search(r"BWBR\d{7}|CELEX:\w+", item)
            key = bwb.group(0) if bwb else slug(name)
            laws.append((key, name[:200]))

        areas = [a.strip() for a in r["category"].split(", ") if a.strip()]

        props = {
            "Register ID": r["algorithm_id"],
            "Status": EN_STATUS.get(r["status"], r["status"]),
            "Risk category": EN_CATEGORY.get(r["publication_category"], r["publication_category"]),
            "Policy area": "; ".join(areas),
            "Impact assessment listed": "yes" if listed else "no",
            "Assessment types": "; ".join(kinds),
            "IAMA listed": "yes" if "iama" in kinds else "no",
            "Sourcing": sourcing,
            "Provider (as published)": provider[:500],
            "Lawful basis listed": "yes" if laws or clean(r["lawful_basis"]) else "no",
            "Human intervention": clean(r["human_intervention"])[:500],
            "Begin date": r["begin_date"],
            "End date": r["end_date"],
            "Last published": r["publication_dt"][:10],
            "Organisation's page": r["url"],
        }
        m.element(
            aid,
            "ApplicationComponent",
            clean(r["name"]),
            "Algorithms",
            doc=clean(r["description_short"]),
            props=props,
        )
        m.relate("Serving", aid, oid, "used by")

        for key in kinds:
            label = next(lbl for k, _, lbl in ASSESSMENTS if k == key)
            m.element(f"id-ia-{key}", "Assessment", label, "Impact assessments")
            m.relate("Association", aid, f"id-ia-{key}", "assessed with")
        for v in vendors:
            vid = m.element(f"id-vendor-{slug(v)}", "BusinessActor", v, "Vendors")
            m.relate("Association", vid, aid, "supplies")
        for key, name in laws:
            lid = m.element(f"id-law-{slug(key)}", "Constraint", name, "Laws")
            m.relate("Association", aid, lid, "based on")
        for a in areas:
            gid = m.element(f"id-area-{slug(a)}", "Grouping", a, "Policy areas")
            m.relate("Aggregation", gid, aid, "includes")

        o = orgs[r["org_id"]]
        flat.append(
            {
                "algorithm_id": r["algorithm_id"],
                "name": clean(r["name"]),
                "organisation": o["name"],
                "organisation_type": o.get("roo_type") or o.get("type") or "",
                "ministry": o.get("relation_with_ministry") or "",
                "status": props["Status"],
                "risk_category": props["Risk category"],
                "high_or_impactful": "yes" if r["publication_category"] in HIGH else "no",
                "policy_area": props["Policy area"],
                "impact_assessment_listed": props["Impact assessment listed"],
                "assessment_types": props["Assessment types"],
                "iama_listed": props["IAMA listed"],
                "sourcing": sourcing,
                "vendors": "; ".join(vendors),
                "provider_as_published": provider[:500],
                "laws": "; ".join(n for _, n in laws),
                "begin_date": r["begin_date"],
                "end_date": r["end_date"],
                "last_published": props["Last published"],
                "description": clean(r["description_short"]),
                "organisation_page": r["url"],
            }
        )
    return m, flat


NS = "http://www.opengroup.org/xsd/archimate/3.0/"
XSI = "http://www.w3.org/2001/XMLSchema-instance"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"


def write_exchange(m, path, fetched_at):
    ET.register_namespace("", NS)
    ET.register_namespace("xsi", XSI)

    def q(tag):
        return f"{{{NS}}}{tag}"

    root = ET.Element(
        q("model"),
        {
            "identifier": "id-algorithm-register",
            f"{{{XSI}}}schemaLocation": f"{NS} http://www.opengroup.org/xsd/archimate/3.1/archimate3_Diagram.xsd",
        },
    )

    def text(parent, tag, value, lang="en"):
        el = ET.SubElement(parent, q(tag), {XML_LANG: lang} if lang else {})
        el.text = value
        return el

    text(root, "name", "Dutch Algorithm Register (algoritmes.overheid.nl)")
    text(
        root,
        "documentation",
        f"Built from the public download of algoritmes.overheid.nl, fetched {fetched_at}. "
        "Source: Algoritmeregister, Ministerie van BZK. Model by unexpected-signals "
        "(github.com/jawdat-rana/unexpected-signals, analysis/algorithm-register).",
    )

    keys = sorted({k for e in m.elements.values() for k in e["props"]})
    pdef = {k: f"pd-{i}" for i, k in enumerate(keys, 1)}

    els = ET.SubElement(root, q("elements"))
    for ident, e in m.elements.items():
        el = ET.SubElement(els, q("element"), {"identifier": ident, f"{{{XSI}}}type": e["type"]})
        text(el, "name", e["name"] or "(unnamed)", "nl")
        if e["doc"]:
            text(el, "documentation", e["doc"], "nl")
        props = [(k, v) for k, v in e["props"].items() if v]
        if props:
            ps = ET.SubElement(el, q("properties"))
            for k, v in props:
                p = ET.SubElement(ps, q("property"), {"propertyDefinitionRef": pdef[k]})
                text(p, "value", v, "nl")

    rels = ET.SubElement(root, q("relationships"))
    for ident, r in m.relations.items():
        el = ET.SubElement(
            rels,
            q("relationship"),
            {
                "identifier": ident,
                "source": r["source"],
                "target": r["target"],
                f"{{{XSI}}}type": r["type"],
            },
        )
        if r["name"]:
            text(el, "name", r["name"])

    orgs = ET.SubElement(root, q("organizations"))
    top = ET.SubElement(orgs, q("item"))
    folders = defaultdict(list)
    for ident, e in m.elements.items():
        folders[e["folder"]].append(ident)
    for folder in sorted(folders):
        f = ET.SubElement(top, q("item"))
        text(f, "label", folder)
        for ident in folders[folder]:
            ET.SubElement(f, q("item"), {"identifierRef": ident})
    f = ET.SubElement(top, q("item"))
    text(f, "label", "Relations")
    for ident in m.relations:
        ET.SubElement(f, q("item"), {"identifierRef": ident})

    defs = ET.SubElement(root, q("propertyDefinitions"))
    for k, ident in pdef.items():
        d = ET.SubElement(defs, q("propertyDefinition"), {"identifier": ident, "type": "string"})
        text(d, "name", k)

    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


ARCHI_REL = {
    "Serving": "ServingRelationship",
    "Association": "AssociationRelationship",
    "Aggregation": "AggregationRelationship",
}


def write_archi_csv(m, out, fetched_at):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "elements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Type", "Name", "Documentation", "Specialization"])
        w.writerow(
            [
                "id-algorithm-register",
                "ArchimateModel",
                "Dutch Algorithm Register",
                f"Built from algoritmes.overheid.nl, fetched {fetched_at}",
                "",
            ]
        )
        for ident, e in m.elements.items():
            w.writerow([ident, e["type"], e["name"], e["doc"], ""])
    with open(out / "relations.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Type", "Name", "Documentation", "Source", "Target", "Specialization"])
        for ident, r in m.relations.items():
            w.writerow([ident, ARCHI_REL[r["type"]], r["name"], "", r["source"], r["target"], ""])
    with open(out / "properties.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ID", "Key", "Value"])
        for ident, e in m.elements.items():
            for k, v in e["props"].items():
                if v:
                    w.writerow([ident, k, v])


def summary(flat, m):
    inuse = [r for r in flat if r["status"] == "In use"]
    hi = [r for r in inuse if r["high_or_impactful"] == "yes"]
    none = [r for r in hi if r["impact_assessment_listed"] == "no"]
    by_org = Counter(r["organisation"] for r in none)
    tot_org = Counter(r["organisation"] for r in hi)
    vend = defaultdict(set)
    vend_n = Counter()
    for r in flat:
        for v in filter(None, r["vendors"].split("; ")):
            vend[v].add(r["organisation"])
            vend_n[v] += 1
    n_orgs = len({r["organisation"] for r in flat})
    n_iama = sum(r["iama_listed"] == "yes" for r in hi)
    sourcing = dict(Counter(r["sourcing"] for r in hi).most_common())
    lines = (
        [
            "# Algorithm register: summary",
            "",
            f"- Algorithms: {len(flat)} from {n_orgs} organisations",
            f"- Model: {len(m.elements)} elements, {len(m.relations)} relations",
            f"- In use: {len(inuse)}; of which high-risk AI or impactful: {len(hi)}",
            f"- High-risk/impactful in use with no impact assessment listed: {len(none)} "
            f"({len(none) / len(hi):.0%})",
            f"- High-risk/impactful in use with an IAMA listed: {n_iama}",
            f"- Sourcing of high-risk/impactful in use: {sourcing}",
            "",
            "## Most high-risk/impactful algorithms in use without an assessment listed",
            "",
            "| Organisation | None listed | High-risk/impactful in use |",
            "|---|---:|---:|",
        ]
        + [f"| {o} | {n} | {tot_org[o]} |" for o, n in by_org.most_common(15)]
        + [
            "",
            "## Vendors by number of organisations using their algorithms",
            "",
            "| Vendor | Organisations | Algorithms |",
            "|---|---:|---:|",
        ]
        + [
            f"| {v} | {len(vend[v])} | {vend_n[v]} |"
            for v in sorted(vend, key=lambda v: -len(vend[v]))[:15]
        ]
    )
    return "\n".join(lines) + "\n"


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    fetched_at = (
        (raw / "fetched_at.txt").read_text().strip()
        if (raw / "fetched_at.txt").exists()
        else "unknown"
    )
    m, flat = build(raw)
    write_exchange(m, out / "algorithm-register.xml", fetched_at)
    write_archi_csv(m, out / "archi-csv", fetched_at)
    with open(out / "algorithms.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(flat[0]))
        w.writeheader()
        w.writerows(flat)
    s = summary(flat, m)
    (out / "summary.md").write_text(s, encoding="utf-8")
    print(s)


if __name__ == "__main__":
    main()
