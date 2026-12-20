"""Fetch UN meeting-coverage pages (press.un.org) where a delegate explains a lone no.

Usage: python fetch_explanations.py OUT_DIR
Saves each page as plain text plus manifest.csv (url, status, bytes, challenged).
press.un.org sits behind a JavaScript browser check for some clients; a page
that returns the check is recorded as challenged=yes and not used.
"""
import csv, html, re, sys, time, urllib.request
from pathlib import Path

URLS = """
2019/ga12224 2017/ga11985 2013/ga11466 2009/ga10899 2010/gadis3424 2017/gadis3593
2023/gadis3732 2021/gadis3678 2022/ga12478 2018/ga12099 2016/ga11866 2020/gadis3656
2013/ga11463 2009/ga10898 2014/ga11593 2015/ga11735 2026/ga12813
""".split()

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
rows = []
for u in URLS:
    url = f"https://press.un.org/en/{u}.doc.htm"
    status, body = 0, ""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "unexpected-signals research (github.com/jawdat-rana/unexpected-signals)"})
        with urllib.request.urlopen(req, timeout=60) as r:
            status, body = r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        status = str(e)[:60]
    challenged = "Client Challenge" in body
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<(script|style)[^>]*>.*?</\1>|<[^>]+>", " ", body, flags=re.S)))
    if not challenged and body:
        (out / (u.replace("/", "_") + ".txt")).write_text(text)
    rows.append([url, status, len(body), "yes" if challenged else "no"])
    time.sleep(1)
with open(out / "manifest.csv", "w", newline="") as f:
    csv.writer(f).writerows([["url", "status", "bytes", "challenged"]] + rows)
