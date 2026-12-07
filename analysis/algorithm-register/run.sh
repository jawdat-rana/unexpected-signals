#!/usr/bin/env bash
# Rebuild every output from a raw download: bash run.sh RAW_DIR
# RAW_DIR holds register.csv and site-data.json (see README, "Reproduce the numbers").
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
raw="$(cd "${1:?usage: bash run.sh RAW_DIR}" && pwd)"
cd "$here"
python3 build_model.py "$raw" output
python3 simple_export.py output
python3 story_export.py "$raw" output
