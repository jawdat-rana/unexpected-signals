"""Build the list of government websites to scan from the government almanac.

Usage: python build_domains.py exportOO.xml > domains.csv

exportOO.xml is the Register van Overheidsorganisaties (organisaties.overheid.nl, CC-0),
fetched to the raw-gov-almanac branch by the `fetch` workflow (name "gov-almanac").
Each current organisation of the types below gets the host of its first listed website,
without a leading "www."; the scanner tries both that domain and its www. variant.
Organisations that share a website (agencies on rijksoverheid.nl, for example) each keep
their own row, so shares are per organisation.
"""

import csv
import datetime
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urlparse

NS = "{https://organisaties.overheid.nl/static/schema/oo/export/2.6.13}"
GROUPS = {
    "Gemeente": "Municipality",
    "Provincie": "Province",
    "Waterschap": "Water board",
    "Ministerie": "Central government",
    "Agentschap": "Central government",
    "Inspectie": "Central government",
    "Hoog College van Staat": "Central government",
    "Kabinet van de Koning": "Central government",
    "Politie": "Central government",
    "Rechtspraak": "Central government",
    "Zelfstandig bestuursorgaan": "Independent agency (ZBO)",
    "Regionaal samenwerkingsorgaan": "Regional body",
    "Caribisch openbaar lichaam": "Municipality",
}


def main():
    today = datetime.date.today().isoformat()
    root = ET.parse(sys.argv[1]).getroot()
    w = csv.writer(sys.stdout)
    w.writerow(["domain", "organisation", "org_id", "group", "type"])
    for o in root.find(NS + "organisaties"):
        kind = o.findtext(f"{NS}types/{NS}type") or ""
        end = o.findtext(NS + "eindDatum")
        if kind not in GROUPS or (end and end <= today):
            continue
        path = f"{NS}contact/{NS}internetadressen/{NS}internetadres/{NS}url"
        urls = [u.text for u in o.iterfind(path) if u.text]
        if not urls:
            continue
        url = urls[0].strip()
        host = (urlparse(url if "://" in url else "https://" + url).hostname or "").lower()
        if not host:
            continue
        domain = host[4:] if host.startswith("www.") else host
        org_id = o.get(NS + "resourceIdentifierTOOI", "").rsplit("/", 1)[-1]
        w.writerow([domain, o.findtext(NS + "naam"), org_id, GROUPS[kind], kind])


if __name__ == "__main__":
    main()
