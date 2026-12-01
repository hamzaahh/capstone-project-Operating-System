#!/usr/bin/env python3
"""OS Resource Manager - command line entry point.

Examples:
    python3 main.py all                    # run everything on the default workload
    python3 main.py all --random --seed 7  # reproducible random workload
    python3 main.py disk                   # one subsystem only
    python3 main.py menu                   # interactive menu
    python3 main.py aggregate --dir results/benchmark
"""
from __future__ import annotations

import argparse
import sys

from osim import __version__, aggregate, report, simulator, workload


def build_workload(args):
    if args.workload:
        return workload.load(args.workload)
    if args.random:
        return workload.generate(args.seed)
    return workload.load()


def cmd_run(args):
    w = build_workload(args)
    names = list(simulator.MODULES) if args.command == "all" else [args.command]
    res = {n: simulator.MODULES[n](w) for n in names}
    if args.command in ("all", "sysinfo"):
        res["system"] = __import__("osim.sysinfo", fromlist=["collect"]).collect()
    if not args.quiet:
        report.print_all(res)
    if args.out:
        if args.command != "all":
            print("note: --out exports need the full run; use `all`.", file=sys.stderr)
        else:
            files = report.export_all(res, args.out)
            print(f"\nSaved {len(files)} files to {args.out}/: " + ", ".join(files))
    return 0


def cmd_menu(args):
    w = build_workload(args)
    options = {"1": "cpu", "2": "memory", "3": "disk", "4": "deadlock", "5": "device", "6": "system"}
    while True:
        print("\n--- OS Resource Manager ---")
        print("1) CPU scheduling   2) Memory management   3) Disk scheduling")
        print("4) Deadlock (Banker)  5) Device management   6) Host system info (Bash)")
        print("7) Run everything + export report   0) Exit")
        c = input("Choice: ").strip()
        if c == "0":
            return 0
        if c in options:
            k = options[c]
            res = {k: (simulator.MODULES[k](w) if k != "system" else __import__("osim.sysinfo", fromlist=["x"]).collect())}
            report.PRINTERS[k](res)
        elif c == "7":
            res = simulator.run_all(w)
            report.print_all(res)
            print("Exported:", ", ".join(report.export_all(res, args.out or "results")))
        else:
            print("Invalid choice.")


def cmd_aggregate(args):
    out = aggregate.aggregate(args.dir)
    print(f"Aggregated {out['runs']} runs -> {args.dir}/benchmark_summary.md")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="OS resource-management simulator (Python + Bash)")
    ap.add_argument("command", choices=["all", "cpu", "memory", "disk", "deadlock", "device", "sysinfo", "menu", "aggregate"])
    ap.add_argument("--workload", help="path to a custom workload JSON file")
    ap.add_argument("--random", action="store_true", help="generate a random workload")
    ap.add_argument("--seed", type=int, default=42, help="seed for --random (default 42)")
    ap.add_argument("--out", help="directory to export results (JSON, CSV, Markdown, PNG charts)")
    ap.add_argument("--dir", default="results/benchmark", help="directory for `aggregate`")
    ap.add_argument("--quiet", action="store_true", help="suppress console output")
    ap.add_argument("--version", action="version", version=f"osim {__version__}")
    args = ap.parse_args(argv)
    if args.command == "menu":
        return cmd_menu(args)
    if args.command == "aggregate":
        return cmd_aggregate(args)
    return cmd_run(args)


if __name__ == "__main__":
    sys.exit(main())
