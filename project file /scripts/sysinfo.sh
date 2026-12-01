#!/usr/bin/env bash
# Prints host resource information as key=value lines (parsed by osim/sysinfo.py).
# Works on Linux and macOS. Uses only standard tools.
set -u
os=$(uname -s)
echo "os=$os"
echo "kernel=$(uname -r)"
echo "arch=$(uname -m)"
echo "page_size_bytes=$(getconf PAGESIZE 2>/dev/null || echo unknown)"

if [ "$os" = "Linux" ]; then
  echo "cpus=$(nproc 2>/dev/null || echo unknown)"
  echo "mem_total_mb=$(awk '/MemTotal/ {printf "%d", $2/1024}' /proc/meminfo 2>/dev/null)"
  echo "mem_available_mb=$(awk '/MemAvailable/ {printf "%d", $2/1024}' /proc/meminfo 2>/dev/null)"
  echo "swap_total_mb=$(awk '/SwapTotal/ {printf "%d", $2/1024}' /proc/meminfo 2>/dev/null)"
elif [ "$os" = "Darwin" ]; then
  echo "cpus=$(sysctl -n hw.ncpu 2>/dev/null || echo unknown)"
  echo "mem_total_mb=$(( $(sysctl -n hw.memsize 2>/dev/null || echo 0) / 1024 / 1024 ))"
  echo "mem_available_mb=unknown"
  echo "swap_total_mb=unknown"
else
  echo "cpus=unknown"
fi

read -r dtotal dused <<<"$(df -k / 2>/dev/null | awk 'NR==2 {print int($2/1024), int($3/1024)}')"
echo "disk_total_mb=${dtotal:-unknown}"
echo "disk_used_mb=${dused:-unknown}"
echo "load_avg=$(uptime 2>/dev/null | sed -E 's/.*load averages?: *//' | tr -d ',' | awk '{print $1" "$2" "$3}')"
echo "running_processes=$(ps -e 2>/dev/null | tail -n +2 | wc -l | tr -d ' ')"
echo "collected_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
