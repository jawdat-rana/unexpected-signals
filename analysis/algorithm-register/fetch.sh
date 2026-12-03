#!/usr/bin/env bash
# Downloads the Dutch government's Algorithm Register (algoritmes.overheid.nl)
# into $1 (the raw-algorithm-register branch worktree).
# Endpoints come from the register's open-source backend:
# https://github.com/MinBZK/algoritmeregister (backend/app/routers/public/downloads.py)
set -euo pipefail
out="${1:-raw}"
mkdir -p "$out"
base="https://algoritmes.overheid.nl/api/downloads"
get() { curl -sS -L --fail --retry 3 --max-time 300 -A "unexpected-signals-fetch" -o "$out/$2" "$1"; echo "- $2: $(wc -c < "$out/$2") bytes"; }
get "$base/NLD?filetype=csv" register.csv
get "$base/history/NLD?filetype=csv" register-history.csv
get "$base/site-data/json" site-data.json
date -u +%Y-%m-%dT%H:%M:%SZ > "$out/fetched_at.txt"
python3 - "$out" <<'PY'
import csv, sys
csv.field_size_limit(10**9)
p = sys.argv[1]
with open(f"{p}/register.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
print(f"- register.csv: {len(rows)} algorithms, {len({r['organization'] for r in rows})} organisations")
PY
