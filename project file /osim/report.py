"""Reporting: console tables, JSON/CSV/Markdown export, optional matplotlib charts."""
from __future__ import annotations

import csv
import json
from pathlib import Path


def table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(str(h)), *(len(r[i]) for r in rows)) if rows else len(str(h)) for i, h in enumerate(headers)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    fmt = lambda r: "|" + "|".join(f" {str(c).ljust(w)} " for c, w in zip(r, widths)) + "|"
    return "\n".join([line, fmt(headers), line, *(fmt(r) for r in rows), line])


def md_table(headers, rows):
    out = ["| " + " | ".join(map(str, headers)) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    return "\n".join(out)


def bar(value, max_value, width=30):
    n = 0 if not max_value else round(width * value / max_value)
    return "#" * n


# ----- row builders (shared by console and markdown output) ----------------- #
def cpu_rows(res):
    return [[a, r["avg_waiting"], r["avg_turnaround"], r["avg_response"], r["cpu_utilization"], r["context_switches"]]
            for a, r in res["cpu"].items()]


CPU_HEAD = ["Algorithm", "Avg wait", "Avg TAT", "Avg resp", "CPU util %", "Ctx switches"]


def pr_rows(res):
    pr = res["memory"]["page_replacement"]
    return [[a, pr[a]["faults"], pr[a]["hits"], pr[a]["hit_ratio"]] for a in ("FIFO", "LRU", "OPT", "Clock")]


PR_HEAD = ["Algorithm", "Faults", "Hits", "Hit ratio"]


def alloc_rows(res):
    return [[s, len(r["placement"]), ",".join(r["unallocated"]) or "-", r["internal_fragmentation"], r["utilization_pct"]]
            for s, r in res["memory"]["allocation"].items()]


ALLOC_HEAD = ["Strategy", "Placed", "Unallocated", "Internal frag", "Utilization %"]


def disk_rows(res):
    return [[a, r["total_movement"], r["avg_seek"], " ".join(map(str, r["order"]))] for a, r in res["disk"].items()]


DISK_HEAD = ["Algorithm", "Total movement", "Avg seek", "Service order"]


def device_rows(res):
    rows = []
    for pol, r in res["device"].items():
        for dev, d in r["devices"].items():
            rows.append([pol.upper(), dev, d["requests"], d["utilization_pct"], d["avg_wait"], d["avg_turnaround"],
                         d["max_queue_length"]])
    return rows


DEVICE_HEAD = ["Policy", "Device", "Reqs", "Util %", "Avg wait", "Avg TAT", "Max queue"]


def findings(res):
    out = []
    best = min(res["cpu"].values(), key=lambda r: r["avg_waiting"])
    worst = max(res["cpu"].values(), key=lambda r: r["avg_waiting"])
    out.append(f"**CPU scheduling:** {best['algorithm']} gives the lowest average waiting time "
               f"({best['avg_waiting']}); {worst['algorithm']} is the worst ({worst['avg_waiting']}).")
    pr = res["memory"]["page_replacement"]
    ranked = sorted(("FIFO", "LRU", "OPT", "Clock"), key=lambda a: pr[a]["faults"])
    out.append(f"**Page replacement ({pr['frames']} frames):** best to worst = "
               + ", ".join(f"{a} ({pr[a]['faults']})" for a in ranked)
               + ". OPT is the theoretical lower bound.")
    b = res["memory"]["page_replacement"]["belady_anomaly"]
    out.append("**Belady's anomaly:** " + (
        "observed for FIFO - " + "; ".join(f"{x['frames_from']}->{x['frames_to']} frames raised faults "
                                           f"{x['faults_from']}->{x['faults_to']}" for x in b)
        if b else "not observed for FIFO on this reference string."))
    al = res["memory"]["allocation"]
    bestal = max(al.values(), key=lambda r: (len(r["placement"]), -r["internal_fragmentation"]))
    out.append(f"**Contiguous allocation:** {bestal['strategy']} placed the most processes "
               f"({len(bestal['placement'])}) with internal fragmentation {bestal['internal_fragmentation']}.")
    bd = min(res["disk"].values(), key=lambda r: r["total_movement"])
    wd = max(res["disk"].values(), key=lambda r: r["total_movement"])
    out.append(f"**Disk scheduling:** {bd['algorithm']} needs the least head movement ({bd['total_movement']} cylinders); "
               f"{wd['algorithm']} the most ({wd['total_movement']}).")
    dl = res["deadlock"]["safety"]
    out.append("**Deadlock avoidance:** initial state is " + (
        "SAFE, safe sequence " + " -> ".join(dl["safe_sequence"]) if dl["safe"] else "UNSAFE") + ".")
    dv = res["device"]
    out.append(f"**Device management:** SJF queue average wait {dv['sjf']['overall_avg_wait']} vs "
               f"FIFO {dv['fifo']['overall_avg_wait']}.")
    return out


# ----- console -------------------------------------------------------------- #
def print_cpu(res):
    print("\n=== CPU SCHEDULING ===")
    print(table(CPU_HEAD, cpu_rows(res)))
    for a, r in res["cpu"].items():
        print(f"  {a:<9} Gantt: " + " ".join(f"[{p} {s}-{e}]" for p, s, e in r["gantt"]))


def print_memory(res):
    pr = res["memory"]["page_replacement"]
    print(f"\n=== PAGE REPLACEMENT ({pr['frames']} frames) ===")
    print("Reference string:", " ".join(map(str, pr["reference_string"])))
    print(table(PR_HEAD, pr_rows(res)))
    sweep = pr["frame_sweep"]
    print("\nPage faults vs. number of frames:")
    print(table(["Frames", *sweep["frames"]], [[a, *sweep[a]] for a in ("FIFO", "LRU", "OPT", "Clock")]))
    print("\n=== CONTIGUOUS ALLOCATION ===")
    print(table(ALLOC_HEAD, alloc_rows(res)))
    tr = res["memory"]["translation"]
    print(f"\n=== ADDRESS TRANSLATION (page size {tr['page_size']}) ===")
    print(table(["Logical", "Page", "Offset", "Physical", "Status"],
                [[p["logical"], p["page"], p["offset"], p["physical"], p["status"]] for p in tr["paging"]]))
    print(table(["Segment", "Offset", "Physical", "Status"],
                [[s["segment"], s["offset"], s["physical"], s["status"]] for s in tr["segmentation"]]))


def print_disk(res):
    print("\n=== DISK SCHEDULING ===")
    print(table(DISK_HEAD, disk_rows(res)))
    mx = max(r["total_movement"] for r in res["disk"].values())
    for a, r in res["disk"].items():
        print(f"  {a:<7} {bar(r['total_movement'], mx)} {r['total_movement']}")


def print_deadlock(res):
    d = res["deadlock"]
    print("\n=== DEADLOCK AVOIDANCE (Banker's algorithm) ===")
    s = d["safety"]
    print("Need matrix:", s["need"])
    print("State:", "SAFE" if s["safe"] else "UNSAFE", "->", " -> ".join(s["safe_sequence"]) or f"stuck: {s['stuck']}")
    print(table(["Process", "Request", "Granted", "Reason"],
                [[r["process"], r["request"], r["granted"], r["reason"]] for r in d["requests"]]))


def print_device(res):
    print("\n=== DEVICE MANAGEMENT ===")
    print(table(DEVICE_HEAD, device_rows(res)))


def print_system(res):
    print("\n=== HOST SYSTEM (collected by Bash) ===")
    for k, v in res.get("system", {}).items():
        print(f"  {k:<18} {v}")


PRINTERS = {"cpu": print_cpu, "memory": print_memory, "disk": print_disk, "deadlock": print_deadlock,
            "device": print_device, "system": print_system}


def print_all(res):
    for k in ("system", "cpu", "memory", "disk", "deadlock", "device"):
        if k in res:
            PRINTERS[k](res)
    if all(k in res for k in ("cpu", "memory", "disk", "deadlock", "device")):
        print("\n=== KEY FINDINGS ===")
        for f in findings(res):
            print(" -", f.replace("**", ""))


# ----- files ---------------------------------------------------------------- #
def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)


def write_markdown(res, path):
    L = ["# OS Resource Management - Analysis Report", ""]
    if "system" in res:
        L += ["## Host system (collected by Bash)", "", md_table(["Property", "Value"], list(res["system"].items())), ""]
    L += ["## 1. CPU scheduling", "", md_table(CPU_HEAD, cpu_rows(res)), ""]
    pr = res["memory"]["page_replacement"]
    sw = pr["frame_sweep"]
    L += [f"## 2. Page replacement ({pr['frames']} frames)", "",
          "Reference string: `" + " ".join(map(str, pr["reference_string"])) + "`", "",
          md_table(PR_HEAD, pr_rows(res)), "", "Faults vs. frame count:", "",
          md_table(["Algorithm", *[f"{f}f" for f in sw["frames"]]], [[a, *sw[a]] for a in ("FIFO", "LRU", "OPT", "Clock")]), ""]
    L += ["## 3. Contiguous memory allocation", "", md_table(ALLOC_HEAD, alloc_rows(res)), ""]
    tr = res["memory"]["translation"]
    L += ["## 4. Paging and segmentation", "",
          md_table(["Logical", "Page", "Offset", "Physical", "Status"],
                   [[p["logical"], p["page"], p["offset"], p["physical"], p["status"]] for p in tr["paging"]]), "",
          md_table(["Segment", "Offset", "Physical", "Status"],
                   [[s["segment"], s["offset"], s["physical"], s["status"]] for s in tr["segmentation"]]), ""]
    L += ["## 5. Disk scheduling", "", md_table(DISK_HEAD, disk_rows(res)), ""]
    d = res["deadlock"]
    L += ["## 6. Deadlock avoidance (Banker's algorithm)", "",
          "Safe sequence: " + (" -> ".join(d["safety"]["safe_sequence"]) or "none (UNSAFE)"), "",
          md_table(["Process", "Request", "Granted", "Reason"],
                   [[r["process"], r["request"], r["granted"], r["reason"]] for r in d["requests"]]), ""]
    L += ["## 7. Device management", "", md_table(DEVICE_HEAD, device_rows(res)), ""]
    L += ["## Key findings", "", *[f"- {f}" for f in findings(res)], ""]
    Path(path).write_text("\n".join(L), encoding="utf-8")


def write_charts(res, outdir):
    """Optional PNG charts (needs matplotlib). Returns list of files written."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return []
    out = Path(outdir)
    files = []

    def save(fig, name):
        fig.tight_layout()
        fig.savefig(out / name, dpi=130)
        plt.close(fig)
        files.append(name)

    fig, ax = plt.subplots(figsize=(7, 4))
    algs = list(res["cpu"])
    x = range(len(algs))
    w = 0.38
    ax.bar([i - w / 2 for i in x], [res["cpu"][a]["avg_waiting"] for a in algs], w, label="Avg waiting")
    ax.bar([i + w / 2 for i in x], [res["cpu"][a]["avg_turnaround"] for a in algs], w, label="Avg turnaround")
    ax.set_xticks(list(x)); ax.set_xticklabels(algs); ax.set_ylabel("Time units")
    ax.set_title("CPU scheduling comparison"); ax.legend()
    save(fig, "cpu_scheduling.png")

    sw = res["memory"]["page_replacement"]["frame_sweep"]
    fig, ax = plt.subplots(figsize=(7, 4))
    for a in ("FIFO", "LRU", "OPT", "Clock"):
        ax.plot(sw["frames"], sw[a], marker="o", label=a)
    ax.set_xlabel("Number of frames"); ax.set_ylabel("Page faults")
    ax.set_title("Page faults vs. frames"); ax.legend()
    save(fig, "page_faults.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    algs = list(res["disk"])
    ax.bar(algs, [res["disk"][a]["total_movement"] for a in algs], color="tab:green")
    ax.set_ylabel("Cylinders moved"); ax.set_title("Disk scheduling: total head movement")
    save(fig, "disk_scheduling.png")

    fig, ax = plt.subplots(figsize=(7, 4))
    al = res["memory"]["allocation"]
    ax.bar(list(al), [r["utilization_pct"] for r in al.values()], color="tab:purple")
    ax.set_ylabel("Memory utilization %"); ax.set_title("Contiguous allocation strategies")
    save(fig, "allocation.png")
    return files


def export_all(res, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    write_csv(out / "cpu_scheduling.csv", CPU_HEAD, cpu_rows(res))
    write_csv(out / "page_replacement.csv", PR_HEAD, pr_rows(res))
    write_csv(out / "allocation.csv", ALLOC_HEAD, alloc_rows(res))
    write_csv(out / "disk_scheduling.csv", DISK_HEAD, disk_rows(res))
    write_csv(out / "device_management.csv", DEVICE_HEAD, device_rows(res))
    write_markdown(res, out / "summary.md")
    return ["results.json", "cpu_scheduling.csv", "page_replacement.csv", "allocation.csv",
            "disk_scheduling.csv", "device_management.csv", "summary.md", *write_charts(res, out)]
