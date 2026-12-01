"""I/O device management: per-device request queues served by FIFO or SJF policies."""
from __future__ import annotations

from collections import defaultdict
from typing import Dict, List


def _simulate_one(reqs: List[dict], policy: str):
    pending = sorted(reqs, key=lambda r: (r["arrival"], r["id"]))
    t, done, max_q, busy = 0, [], 0, 0
    while pending:
        ready = [r for r in pending if r["arrival"] <= t]
        if not ready:
            t = min(r["arrival"] for r in pending)
            continue
        max_q = max(max_q, len(ready))
        pick = ready[0] if policy == "fifo" else min(ready, key=lambda r: (r["service"], r["arrival"], r["id"]))
        pending.remove(pick)
        start, end = t, t + pick["service"]
        done.append({**pick, "start": start, "end": end, "wait": start - pick["arrival"],
                     "turnaround": end - pick["arrival"]})
        busy += pick["service"]
        t = end
    return done, busy, max_q


def simulate(requests: List[dict], policy: str = "fifo") -> Dict:
    by_dev = defaultdict(list)
    for r in requests:
        by_dev[r["device"]].append(r)
    devices, all_done = {}, []
    for dev, rs in sorted(by_dev.items()):
        done, busy, max_q = _simulate_one(rs, policy)
        span = max(d["end"] for d in done) - min(d["arrival"] for d in done)
        devices[dev] = {
            "requests": len(done),
            "utilization_pct": round(100.0 * busy / span, 2) if span else 100.0,
            "avg_wait": round(sum(d["wait"] for d in done) / len(done), 2),
            "avg_turnaround": round(sum(d["turnaround"] for d in done) / len(done), 2),
            "max_queue_length": max_q,
            "throughput": round(len(done) / span, 4) if span else float(len(done)),
        }
        all_done += done
    return {
        "policy": policy,
        "devices": devices,
        "overall_avg_wait": round(sum(d["wait"] for d in all_done) / len(all_done), 2),
        "overall_avg_turnaround": round(sum(d["turnaround"] for d in all_done) / len(all_done), 2),
        "completed": sorted(all_done, key=lambda d: (d["end"], d["id"])),
    }


def run(requests):
    return {"fifo": simulate(requests, "fifo"), "sjf": simulate(requests, "sjf")}
