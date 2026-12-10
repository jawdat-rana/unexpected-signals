"""Download daily Google Trends interest in the Netherlands for holiday searches.

For each search term and each holiday season (15 November to 10 January), ask
Google Trends for the daily series in the Netherlands, one term per request, so
each series is scaled to its own peak (100 = the busiest day of that term in
that season). That shows *when* people search, not how many.

Google Trends has no official API. This uses the same two calls the website
makes (explore, then widgetdata/multiline). Google samples its data, so a
repeat download can differ by a point or two; peak days rarely move.

Standard library only. Runs in GitHub Actions (Google Trends is not reachable
from every environment). Resumable: files already in OUT_DIR are skipped, so a
run that hits Google's rate limit can simply be run again.

    raw/<term-slug>/<season>.json   the multiline response, as returned
    raw/terms.csv                   slug,term
    raw/compare/<name>.json         several terms in one request, so they share
                                    one scale (re-fetched every run)

    python analysis/holiday-searches/fetch_raw.py OUT_DIR
"""

from __future__ import annotations

import datetime as dt
import http.cookiejar
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

GEO = "NL"
TZ = "-60"  # minutes west of UTC, as Google writes it: Amsterdam winter time
FIRST_SEASON = 2016  # season 2016 = 15 Nov 2016 to 10 Jan 2017

# Search terms, as typed in Dutch. Kept lower case, as Trends matches loosely.
TERMS = [
    "sinterklaasgedicht",
    "surprise maken",
    "pakjesavond",
    "kerstcadeau",
    "cadeau ideeën",
    "kerstpakket",
    "kerstboom",
    "kerstdiner",
    "gourmetten",
    "tweede kerstdag",
    "oliebollen recept",
    "vuurwerk",
    "vuurwerkverbod",
    "nieuwjaarsduik",
    "goede voornemens",
    "ikpas",
]

# Terms compared on one scale. "{today}" is replaced by yesterday's date.
# Google gives monthly points for spans over five years, weekly under five.
COMPARE = {
    "gifts-monthly": (["sinterklaas cadeau", "kerstcadeau"], "2016-01-01 {today}"),
    # Spelling variants, to check the gift comparison doesn't hinge on one spelling.
    "gift-spellings-monthly": (
        ["sinterklaas cadeau", "sinterklaascadeau", "kerstcadeau", "kerst cadeau", "kerstcadeaus"],
        "2016-01-01 {today}",
    ),
    "feasts-monthly": (["sinterklaas", "kerst"], "2016-01-01 {today}"),
    "vuurwerk-weekly": (["vuurwerk", "vuurwerk kopen", "vuurwerkverbod"], "2021-12-12 {today}"),
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8",
}

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def slug(term: str) -> str:
    plain = term.replace("ë", "e").replace("é", "e")
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


def get(url: str, tries: int = 6) -> str:
    wait = 30
    for attempt in range(tries):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with opener.open(req, timeout=60) as resp:
                return resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            if err.code in (429, 500, 502, 503) and attempt < tries - 1:
                print(f"  HTTP {err.code}, waiting {wait}s", flush=True)
                time.sleep(wait)
                wait = min(wait * 2, 600)
                if err.code == 429:
                    warm_up()
                continue
            raise
    raise RuntimeError("unreachable")


def warm_up() -> None:
    """Visit the site once so Google sets the cookie the API wants."""
    try:
        get_plain = urllib.request.Request(
            f"https://trends.google.com/trends/explore?geo={GEO}", headers=HEADERS
        )
        opener.open(get_plain, timeout=60).read()
    except urllib.error.HTTPError as err:
        print(f"  warm-up HTTP {err.code}", flush=True)


def strip(text: str) -> dict:
    return json.loads(text[text.index("{") :])


def fetch(
    term: str | list[str],
    start: dt.date | None = None,
    end: dt.date | None = None,
    time_range: str = "",
) -> dict:
    time_range = time_range or f"{start.isoformat()} {end.isoformat()}"
    terms = [term] if isinstance(term, str) else term
    req = {
        "comparisonItem": [{"keyword": t, "geo": GEO, "time": time_range} for t in terms],
        "category": 0,
        "property": "",
    }
    query = urllib.parse.urlencode({"hl": "nl", "tz": TZ, "req": json.dumps(req)})
    explore = strip(get(f"https://trends.google.com/trends/api/explore?{query}"))
    widget = next(w for w in explore["widgets"] if w["id"] == "TIMESERIES")
    query = urllib.parse.urlencode(
        {"hl": "nl", "tz": TZ, "req": json.dumps(widget["request"]), "token": widget["token"]}
    )
    data = strip(get(f"https://trends.google.com/trends/api/widgetdata/multiline?{query}"))
    data["_request"] = {
        "term": term,
        "geo": GEO,
        "time": time_range,
        "tz": TZ,
        "fetched": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
    }
    return data


def main(out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    (out / "terms.csv").write_text(
        "slug,term\n" + "".join(f"{slug(t)},{t}\n" for t in TERMS), encoding="utf-8"
    )
    today = dt.date.today()
    last = today.year if today >= dt.date(today.year, 11, 16) else today.year - 1
    warm_up()
    done = failed = 0
    yesterday = (today - dt.timedelta(days=1)).isoformat()
    for name, (terms, span) in COMPARE.items():
        path = out / "compare" / f"{name}.json"
        try:
            data = fetch(terms, time_range=span.format(today=yesterday))
        except Exception as err:
            print(f"FAILED compare {name}: {err}", flush=True)
            failed += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        print(f"ok compare {name}: {len(data['default']['timelineData'])} points", flush=True)
        done += 1
        time.sleep(6)
    for season in range(last, FIRST_SEASON - 1, -1):  # newest first
        start = dt.date(season, 11, 15)
        end = min(dt.date(season + 1, 1, 10), today - dt.timedelta(days=1))
        partial = end < dt.date(season + 1, 1, 10)
        for term in TERMS:
            path = out / slug(term) / f"{season}.json"
            # The running season is re-fetched every run; past seasons once.
            if path.exists() and not partial:
                continue
            try:
                data = fetch(term, start, end)
            except Exception as err:  # keep going; a re-run fills the gaps
                print(f"FAILED {term} {season}: {err}", flush=True)
                failed += 1
                if failed >= 8:
                    print("Too many failures, stopping; run again later.")
                    return 0
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            points = len(data.get("default", {}).get("timelineData", []))
            print(f"ok {term} {season}: {points} days", flush=True)
            done += 1
            time.sleep(6)
    print(f"Fetched {done}, failed {failed}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "raw")))
