"""Download Wikimedia "top pageviews by country" for chosen language editions.

    python analysis/wikipedia-languages/fetch_raw.py OUT_DIR

Source: Wikimedia REST API /metrics/pageviews/top-by-country/{project}/all-access/{year}/{month}
(CC0 data; views are rounded up to the nearest 100 and countries with very few
views are left out). Writes OUT_DIR/by_country.csv with
project,year,month,country,views,rank. Re-runs skip months already downloaded.
"""
import csv, json, sys, time, urllib.request, urllib.error
from pathlib import Path

UA = "unexpected-signals/1.0 (https://github.com/jawdat-rana/unexpected-signals)"
EDITIONS = ["en", "ru", "uk", "de", "fr", "es", "pt", "it", "nl", "pl", "tr", "ar", "fa",
            "zh", "ja", "ko", "hi", "id", "vi", "sv", "cs", "he", "el", "hu", "ro", "bg",
            "sr", "be", "kk", "az", "ka", "hy", "uz", "fi", "da", "no", "th"]
# Whole of 2025 for the map; a monthly series for Ukraine's switch.
MONTHS = [(2025, m) for m in range(1, 13)]
SERIES_EDITIONS = ["uk", "ru", "en"]
SERIES = [(y, m) for y in range(2016, 2027) for m in range(1, 13) if (y, m) < (2026, 12)]


def get(url, tries=8):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(5 * (i + 1) if e.code == 429 else 3)
        except Exception:
            time.sleep(3)
    raise SystemExit(f"giving up on {url}")


def main(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    path = out / "by_country.csv"
    rows, done = [], set()
    if path.exists():
        with path.open() as f:
            for r in csv.DictReader(f):
                rows.append(r); done.add((r["project"], int(r["year"]), int(r["month"])))
    todo = [(e, y, m) for e in EDITIONS for y, m in MONTHS]
    todo += [(e, y, m) for e in SERIES_EDITIONS for y, m in SERIES]
    for e, y, m in dict.fromkeys(todo):
        proj = f"{e}.wikipedia"
        if (proj, y, m) in done:
            continue
        d = get(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top-by-country/{proj}/all-access/{y}/{m:02d}")
        for it in (d or {}).get("items", [{}])[0].get("countries", []):
            rows.append(dict(project=proj, year=y, month=m, country=it["country"],
                             views=it["views"].replace(",", "") if isinstance(it["views"], str) else it["views"],
                             rank=it["rank"]))
        done.add((proj, y, m))
        time.sleep(0.5)
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, ["project", "year", "month", "country", "views", "rank"])
        w.writeheader(); w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main(sys.argv[1])
