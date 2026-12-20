"""Sum Wikimedia's differentially-private country x project x page pageviews.

    python analysis/wikipedia-languages/fetch_raw.py OUT_DIR

Source: analytics.wikimedia.org/published/datasets/country_project_page (Feb 2023 on)
and country_project_page_historical (Feb 2017 - Feb 2023). One day per month
(the 15th). Each daily file is streamed and summed per country and project, so
only a small CSV is kept: day,country,project,views.
The counts are noisy and only cover each visitor's first 10 pageviews of a day on
pages with 150+ views, so use shares and ranks, never totals.
"""
import csv, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

UA = "unexpected-signals/1.0 (https://github.com/jawdat-rana/unexpected-signals)"
BASE = "https://analytics.wikimedia.org/published/datasets/"


def days():
    y, m = 2017, 3
    while (y, m) < (2026, 12):
        yield date(y, m, 15)
        m += 1
        if m == 13:
            y, m = y + 1, 1


def fetch(d):
    sets = ["country_project_page_historical", "country_project_page"]
    if d >= date(2023, 2, 7):
        sets.reverse()
    for s in sets:
        url = f"{BASE}{s}/{d.isoformat()}.tsv"
        for i in range(4):
            try:
                c = Counter()
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=120) as r:
                    for line in r:
                        p = line.decode("utf-8", "replace").rstrip("\n").split("\t")
                        if len(p) < 7 or not p[2].endswith(".wikipedia"):
                            continue
                        try:
                            c[(p[1], p[2])] += float(p[-1])
                        except ValueError:
                            pass
                if c:
                    return c
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                time.sleep(5 * (i + 1))
            except Exception:
                time.sleep(5)
    return None


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for d in days():
        c = fetch(d)
        print(d, "ok" if c else "MISSING", flush=True)
        for (iso, proj), v in (c or {}).items():
            rows.append((d.isoformat(), iso, proj, round(v)))
    with (out / "country_project_days.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["day", "country", "project", "views"]); w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
