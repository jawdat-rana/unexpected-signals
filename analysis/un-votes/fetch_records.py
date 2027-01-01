"""Download English verbatim records (A/..PV.. and A/C.1/..PV..) from the UN Digital Library.

Usage: python fetch_records.py A/74/PV.43 A/C.1/78/PV.29 ...   (needs pdftotext)
Writes <symbol>.pdf and <symbol>.txt in the current directory. Explanations of vote for
the "lone no" story were read from these; the press.un.org meeting coverage blocks scripts.
"""

import re
import subprocess
import sys
import urllib.parse
import urllib.request


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unexpected-signals research"})
    return urllib.request.urlopen(req, timeout=90).read()


for sym in sys.argv[1:]:
    q = urllib.parse.quote('"' + sym + '"')
    xml = get(f"https://digitallibrary.un.org/search?ln=en&p={q}&of=xm&rg=100").decode()
    hit = next(
        (
            r
            for r in xml.split("<record>")[1:]
            if (m := re.search(r'tag="191".*?code="a">([^<]*)', r, re.S)) and m.group(1) == sym
        ),
        None,
    )
    if not hit:
        print(sym, "not in the Digital Library yet")
        continue
    rid = re.search(r'tag="001">(\d+)', hit).group(1)
    f = re.search(r'files/([^"<]*?-EN\.pdf)', hit)
    if not f:
        print(sym, "no English file", rid)
        continue
    name = sym.replace("/", "_")
    open(name + ".pdf", "wb").write(
        get(f"https://digitallibrary.un.org/record/{rid}/files/{f.group(1)}")
    )
    subprocess.run(["pdftotext", name + ".pdf", name + ".txt"], check=False)
    print(sym, rid)
