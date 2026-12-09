"""Snapshot the national grid capacity map (capaciteitskaart).

Netbeheer Nederland's map shows, per postcode and per supply area
(voedingsgebied), whether there is room on the electricity grid or a waiting
list, for taking power (afname) and feeding it in (teruglevering). The map is a
"momentopname": it only ever shows now. Grid operators refresh it monthly to
quarterly, so the grid-snapshot workflow runs this weekly and we keep a copy
whenever a file changed.

Writes into OUT_DIR (the raw-grid-capacity branch, kept between runs):

    latest/<file>                  the newest copy of each file
    snapshots/YYYY-MM-DD/<file>    a copy, only for files that changed that day
    manifest.csv                   date,file,sha256,bytes,rows  (one row per change)
    summary.md                     what changed in this run

The per-postcode file is large, so it is stored gzipped. Standard library only.

    python analysis/data-centres/snapshot_grid.py OUT_DIR
"""

from __future__ import annotations

import csv
import datetime as dt
import gzip
import hashlib
import shutil
import sys
import time
import urllib.request
from pathlib import Path

BASE = "https://capaciteitskaart.netbeheernederland.nl/api/download/"
FILES = [
    "voedingsgebieden.csv",
    "voedingsgebieden_year_granularity.csv",
    "tennetgebieden.csv",
    "tennetcongestie.csv",
    "projecten.csv",
    "brondata_documentatie.txt",
    "congestie_pc6.csv",
]
GZIP = {"congestie_pc6.csv"}
HEADERS = {"User-Agent": "unexpected-signals (github.com/jawdat-rana/unexpected-signals)"}


def get(url: str, tries: int = 4) -> bytes:
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=180) as resp:
                return resp.read()
        except Exception as exc:  # noqa: BLE001
            print(f"  {url}: {exc} (try {attempt + 1})")
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"could not download {url}")


def main(out: Path) -> int:
    today = dt.date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    latest = out / "latest"
    latest.mkdir(exist_ok=True)
    manifest = out / "manifest.csv"
    new_manifest = not manifest.exists()
    lines, failed = [], []
    with manifest.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if new_manifest:
            writer.writerow(["date", "file", "sha256", "bytes", "rows"])
        for name in FILES:
            try:
                body = get(BASE + name)
            except RuntimeError as exc:
                failed.append(name)
                lines.append(f"- {name}: FAILED ({exc})")
                continue
            sha = hashlib.sha256(body).hexdigest()
            stored = name + (".gz" if name in GZIP else "")
            target = latest / stored
            old = None
            if target.exists():
                raw = target.read_bytes()
                old = hashlib.sha256(gzip.decompress(raw) if name in GZIP else raw).hexdigest()
            rows = body.count(b"\n")
            if old == sha:
                lines.append(f"- {name}: unchanged ({rows:,} lines)")
                continue
            data = gzip.compress(body, mtime=0) if name in GZIP else body
            target.write_bytes(data)
            snap = out / "snapshots" / today
            snap.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(target, snap / stored)
            writer.writerow([today, name, sha, len(body), rows])
            state = "new" if old is None else "CHANGED"
            lines.append(f"- {name}: {state} ({rows:,} lines, {len(body):,} bytes)")
    summary = f"### Grid capacity map, {today}\n\n" + "\n".join(lines) + "\n"
    (out / "summary.md").write_text(summary, encoding="utf-8")
    print(summary)
    # Fail only when nothing at all came back, so one flaky file doesn't lose the rest.
    return 1 if len(failed) == len(FILES) else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "raw")))
