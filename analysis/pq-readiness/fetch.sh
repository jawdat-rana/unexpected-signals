#!/usr/bin/env bash
# Scans the domains in domains.csv and comparison.csv for post-quantum key exchange.
# Writes into $1 (the raw-pq-readiness branch worktree): results.csv, summary.md, scanned_at.txt.
# Needs Go 1.24 or later (downloads it if the runner has an older one).
set -euo pipefail
out="${1:-raw}"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$out"
if ! go version 2>/dev/null | grep -Eq 'go1\.(2[4-9]|[3-9][0-9])'; then
  curl -sSL --retry 3 https://go.dev/dl/go1.24.7.linux-amd64.tar.gz | tar -xz -C "${RUNNER_TEMP:-/tmp}"
  export PATH="${RUNNER_TEMP:-/tmp}/go/bin:$PATH"
fi
go version
(cd "$here/scan" && go build -o "${RUNNER_TEMP:-/tmp}/pqscan" .)
"${RUNNER_TEMP:-/tmp}/pqscan" "$here/domains.csv" "$here/comparison.csv" > "$out/results.csv"
date -u +%Y-%m-%dT%H:%M:%SZ > "$out/scanned_at.txt"
python3 "$here/summarise.py" "$out/results.csv" > "$out/summary.md"
echo "- results.csv: $(($(wc -l < "$out/results.csv") - 1)) hosts"
