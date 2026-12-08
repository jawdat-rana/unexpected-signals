"""Build the list of government domains to scan from the algorithm register.

Usage: python build_domains.py REGISTER_CSV > domains.csv

Each organisation in the register gets the domain its contact e-mail addresses use most.
Shared or vendor addresses (gmail, a vendor's own domain) are skipped, and so are domains
used by more than one organisation (a regional service, for example), which get one row
under the first organisation instead. comparison.csv adds non-government sites by hand.
"""

import csv
import re
import sys
from collections import Counter, defaultdict

csv.field_size_limit(10**9)
SKIP = {"gmail.com", "hotmail.com", "outlook.com", "live.nl", "zivver.com", "centric.eu"}


def main():
    with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    domains = defaultdict(Counter)
    for r in rows:
        for d in re.findall(r"@([\w.-]+\.[a-z]{2,})", r["contact_email"].lower()):
            if d not in SKIP:
                domains[(r["organization"], r["org_id"])][d] += 1
    seen = set()
    w = csv.writer(sys.stdout)
    w.writerow(["domain", "organisation", "org_id", "group"])
    for (org, org_id), counts in sorted(domains.items()):
        domain = counts.most_common(1)[0][0]
        if domain in seen:
            continue
        seen.add(domain)
        group = (
            "Gemeente"
            if org.startswith("Gemeente")
            else (
                "Provincie"
                if org.startswith("Provincie")
                else (
                    "Waterschap"
                    if "waterschap" in org.lower() or "hoogheemraadschap" in org.lower()
                    else "National / other"
                )
            )
        )
        w.writerow([domain, org, org_id, group])


if __name__ == "__main__":
    main()
