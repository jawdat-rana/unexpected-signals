"""Download the raw data for the Groningen quakes replay.

Two open sources:

1. KNMI earthquake catalogue for the Netherlands and its surroundings, from
   KNMI's FDSN event service (rdsa.knmi.nl, CC BY 4.0). One line per event,
   induced and tectonic, from 1986 on.
2. NLOG (TNO, Geological Survey of the Netherlands): monthly gas production per
   well since January 2003, from the REST API behind the NLOG Datacenter, plus
   the well, field and facility layers from NLOG's WFS service. NLOG allows
   copying and redistribution "provided NLOG.NL is quoted as the source"
   (https://www.nlog.nl/en/disclaimer).

Standard library only. Runs in GitHub Actions (these hosts aren't reachable
from every environment) and writes into OUT_DIR:

    quakes.txt                 FDSN text format, as served
    production/gas-<y0>-<y1>.json   NLOG monthly gas production per well, onshore
    wfs/wells.json             NLOG wells (GeoJSON, WGS84)
    wfs/fields.json            NLOG gas and oil fields (GeoJSON, WGS84)
    wfs/facilities.json        NLOG mining facilities (GeoJSON, WGS84)
    log.md                     what happened, for the run summary

    python analysis/groningen-quakes/fetch_raw.py OUT_DIR
"""

from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "unexpected-signals (github.com/jawdat-rana/unexpected-signals)"
FDSN = "https://rdsa.knmi.nl/fdsnws/event/1/query"
PROD = "https://www.nlog.nl/nlog-mapviewer-api/rest/prodfigures/well"
WFS = "https://www.gdngeoservices.nl/geoserver/nlog/ows"
LAYERS = {
    "wells": "nlog:gdw_ng_wll_all_utm",
    "fields": "nlog:gdw_ng_field_utm",
    "facilities": "nlog:GDW_NG_FACILITY_UTM",
}

log: list[str] = []


def say(msg: str) -> None:
    print(msg, flush=True)
    log.append(f"- {msg}")


def fetch(url: str, body: dict | None = None, tries: int = 4, timeout: int = 180) -> bytes:
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": UA, "Accept": "*/*"}
    if body is not None:
        headers["Content-Type"] = "application/json"
        headers["Accept"] = "application/json"
    last: Exception | None = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 204:  # FDSN: no events
                return b""
            if e.code < 500 and e.code != 429:
                break
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"{url}: {last}")


def quakes(out: Path) -> None:
    end = dt.date.today() + dt.timedelta(days=1)
    q = urllib.parse.urlencode(
        {
            "starttime": "1986-01-01",
            "endtime": end.isoformat(),
            "minlatitude": 50.5,
            "maxlatitude": 54.0,
            "minlongitude": 2.5,
            "maxlongitude": 7.5,
            "format": "text",
        }
    )
    raw = fetch(f"{FDSN}?{q}")
    (out / "quakes.txt").write_bytes(raw)
    text = raw.decode("utf-8", "replace")
    lines = [line for line in text.splitlines() if line and not line.startswith("#")]
    say(f"KNMI: {len(lines)} events, {len(raw):,} bytes")


def production(out: Path) -> None:
    d = out / "production"
    d.mkdir(exist_ok=True)
    this_year = dt.date.today().year
    for y0 in range(2003, this_year + 1, 6):
        y1 = min(y0 + 5, this_year)
        body = {
            "yearStart": y0,
            "yearEnd": y1,
            "product": "Gas",
            "production": "Produced",
            "location": "L",
        }
        try:
            raw = fetch(PROD, body)
        except RuntimeError as e:
            say(f"NLOG production {y0}-{y1}: FAILED {e}")
            continue
        rows = json.loads(raw)
        (d / f"gas-{y0}-{y1}.json").write_bytes(raw)
        gron = [r for r in rows if str(r.get("fieldNm", "")).strip().upper() == "GRONINGEN"]
        say(f"NLOG production {y0}-{y1}: {len(rows)} well-years, {len(gron)} in Groningen field")


def wfs(out: Path) -> None:
    d = out / "wfs"
    d.mkdir(exist_ok=True)
    for name, layer in LAYERS.items():
        q = urllib.parse.urlencode(
            {
                "service": "WFS",
                "version": "1.1.0",
                "request": "GetFeature",
                "typeName": layer,
                "outputFormat": "application/json",
                "srsName": "EPSG:4326",
            }
        )
        try:
            raw = fetch(f"{WFS}?{q}")
        except RuntimeError as e:
            say(f"NLOG WFS {name}: FAILED {e}")
            continue
        (d / f"{name}.json").write_bytes(raw)
        try:
            n = len(json.loads(raw).get("features", []))
        except ValueError:
            n = -1
        say(f"NLOG WFS {name}: {n} features, {len(raw):,} bytes")


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    for step in (quakes, production, wfs):
        try:
            step(out)
        except Exception as e:  # noqa: BLE001
            failed = True
            say(f"{step.__name__}: FAILED {e}")
    (out / "log.md").write_text("# Groningen fetch\n\n" + "\n".join(log) + "\n")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
