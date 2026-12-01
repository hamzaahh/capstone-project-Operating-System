#!/usr/bin/env bash
# Runs the simulator on N reproducible random workloads and aggregates the statistics.
# Usage: ./scripts/benchmark.sh [N_RUNS=20] [output_dir=results/benchmark]
set -euo pipefail
cd "$(dirname "$0")/.."

N="${1:-20}"
OUT="${2:-results/benchmark}"
PY="${PYTHON:-python3}"

[[ "$N" =~ ^[0-9]+$ ]] && [ "$N" -ge 1 ] || { echo "N must be a positive integer" >&2; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT"

for seed in $(seq 1 "$N"); do
  printf "\r  running seed %d/%d" "$seed" "$N"
  "$PY" main.py all --random --seed "$seed" --quiet --out "$OUT/seed_$seed" >/dev/null
done
echo
"$PY" main.py aggregate --dir "$OUT"
echo
cat "$OUT/benchmark_summary.md"
