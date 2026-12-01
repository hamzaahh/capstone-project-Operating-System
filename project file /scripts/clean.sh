#!/usr/bin/env bash
# Removes generated results and Python caches.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf results/* results/.[!.]* 2>/dev/null || true
find . -name "__pycache__" -type d -prune -exec rm -rf {} +
touch results/.gitkeep
echo "cleaned."
