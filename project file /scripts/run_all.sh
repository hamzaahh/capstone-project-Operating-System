#!/usr/bin/env bash
# Runs the whole project: checks environment -> unit tests -> simulation -> exports report.
# Usage: ./scripts/run_all.sh [output_dir]   (default: results/)
set -euo pipefail
cd "$(dirname "$0")/.."

OUT="${1:-results}"
PY="${PYTHON:-python3}"

command -v "$PY" >/dev/null 2>&1 || { echo "ERROR: python3 not found" >&2; exit 1; }
echo "[1/4] Environment"
"$PY" --version
bash scripts/sysinfo.sh | sed 's/^/      /'

echo "[2/4] Unit tests"
"$PY" -m unittest discover -s tests -q

echo "[3/4] Simulation (default workload)"
"$PY" main.py all --out "$OUT"

echo "[4/4] Done. Open $OUT/summary.md for the full analytical report."
