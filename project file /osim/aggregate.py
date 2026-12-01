"""Aggregate many seeded runs (produced by scripts/benchmark.sh) into mean statistics."""
from __future__ import annotations

import json
from pathlib import Path
from statistics import mean, pstdev

from .report import md_table


def aggregate(directory):
    runs = [json.loads(p.read_text()) for p in sorted(Path(directory).glob("seed_*/results.json"))]
    if not runs:
        raise SystemExit(f"no seed_*/results.json found in {directory}")
    cpu, pr, disk = {}, {}, {}
    for r in runs:
        for a, v in r["cpu"].items():
            cpu.setdefault(a.split("(")[0], []).append(v["avg_waiting"])
        for a in ("FIFO", "LRU", "OPT", "Clock"):
            pr.setdefault(a, []).append(r["memory"]["page_replacement"][a]["fault_rate"])
        for a, v in r["disk"].items():
            disk.setdefault(a, []).append(v["avg_seek"])
    stat = lambda d: {k: {"mean": round(mean(v), 3), "stdev": round(pstdev(v), 3)} for k, v in d.items()}
    out = {"runs": len(runs), "cpu_avg_waiting": stat(cpu), "page_fault_rate": stat(pr), "disk_avg_seek": stat(disk)}
    (Path(directory) / "benchmark_summary.json").write_text(json.dumps(out, indent=2))
    lines = [f"# Benchmark summary ({len(runs)} random workloads)", ""]
    for title, key in (("CPU scheduling - mean of average waiting time", "cpu_avg_waiting"),
                       ("Page replacement - mean page-fault rate", "page_fault_rate"),
                       ("Disk scheduling - mean seek distance per request", "disk_avg_seek")):
        rows = sorted(([k, v["mean"], v["stdev"]] for k, v in out[key].items()), key=lambda r: r[1])
        lines += [f"## {title}", "", md_table(["Algorithm", "Mean", "Std dev"], rows), ""]
    (Path(directory) / "benchmark_summary.md").write_text("\n".join(lines))
    return out
