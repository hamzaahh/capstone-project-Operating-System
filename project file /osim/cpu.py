"""CPU (process) scheduling: FCFS, SJF, SRTF, Round Robin, Priority."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0  # lower number = higher priority


def _merge(slices):
    out: List[list] = []
    for pid, s, e in slices:
        if out and out[-1][0] == pid and out[-1][2] == s:
            out[-1][2] = e
        else:
            out.append([pid, s, e])
    return out


def _summarise(name, procs, completion, first_start, slices, extra=None):
    per: Dict[str, dict] = {}
    for p in procs:
        tat = completion[p.pid] - p.arrival
        per[p.pid] = {
            "arrival": p.arrival,
            "burst": p.burst,
            "completion": completion[p.pid],
            "turnaround": tat,
            "waiting": tat - p.burst,
            "response": first_start[p.pid] - p.arrival,
        }
    n = len(procs)
    total_time = max(completion.values())
    busy = sum(p.burst for p in procs)
    res = {
        "algorithm": name,
        "avg_waiting": round(sum(v["waiting"] for v in per.values()) / n, 2),
        "avg_turnaround": round(sum(v["turnaround"] for v in per.values()) / n, 2),
        "avg_response": round(sum(v["response"] for v in per.values()) / n, 2),
        "cpu_utilization": round(100.0 * busy / total_time, 2),
        "throughput": round(n / total_time, 4),
        "context_switches": max(len(slices) - 1, 0),
        "gantt": _merge(slices),
        "per_process": per,
    }
    if extra:
        res.update(extra)
    return res


def fcfs(procs):
    t, slices, comp, first = 0, [], {}, {}
    for p in sorted(procs, key=lambda p: (p.arrival, p.pid)):
        t = max(t, p.arrival)
        first[p.pid] = t
        slices.append((p.pid, t, t + p.burst))
        t += p.burst
        comp[p.pid] = t
    return _summarise("FCFS", procs, comp, first, _merge(slices))


def _nonpreemptive(name, procs, key):
    remaining = sorted(procs, key=lambda p: (p.arrival, p.pid))
    t, slices, comp, first = 0, [], {}, {}
    while remaining:
        ready = [p for p in remaining if p.arrival <= t]
        if not ready:
            t = min(p.arrival for p in remaining)
            continue
        p = min(ready, key=lambda p: key(p) + (p.arrival, p.pid))
        remaining.remove(p)
        first[p.pid] = t
        slices.append((p.pid, t, t + p.burst))
        t += p.burst
        comp[p.pid] = t
    return _summarise(name, procs, comp, first, _merge(slices))


def sjf(procs):
    """Shortest Job First (non-preemptive)."""
    return _nonpreemptive("SJF", procs, lambda p: (p.burst,))


def priority(procs):
    """Priority scheduling (non-preemptive, lower number = higher priority)."""
    return _nonpreemptive("Priority", procs, lambda p: (p.priority,))


def srtf(procs):
    """Shortest Remaining Time First (preemptive SJF)."""
    rem = {p.pid: p.burst for p in procs}
    t, done, slices, comp, first = 0, 0, [], {}, {}
    while done < len(procs):
        ready = [p for p in procs if p.arrival <= t and rem[p.pid] > 0]
        if not ready:
            t = min(p.arrival for p in procs if rem[p.pid] > 0)
            continue
        p = min(ready, key=lambda p: (rem[p.pid], p.arrival, p.pid))
        first.setdefault(p.pid, t)
        slices.append((p.pid, t, t + 1))
        rem[p.pid] -= 1
        t += 1
        if rem[p.pid] == 0:
            comp[p.pid] = t
            done += 1
    return _summarise("SRTF", procs, comp, first, _merge(slices))


def round_robin(procs, quantum=3):
    order = sorted(procs, key=lambda p: (p.arrival, p.pid))
    rem = {p.pid: p.burst for p in procs}
    q, i, t, done = deque(), 0, 0, 0
    slices, comp, first = [], {}, {}
    while done < len(procs):
        while i < len(order) and order[i].arrival <= t:
            q.append(order[i]); i += 1
        if not q:
            t = order[i].arrival
            continue
        p = q.popleft()
        first.setdefault(p.pid, t)
        run = min(quantum, rem[p.pid])
        slices.append((p.pid, t, t + run))
        t += run
        rem[p.pid] -= run
        while i < len(order) and order[i].arrival <= t:  # arrivals during the slice queue first
            q.append(order[i]); i += 1
        if rem[p.pid] > 0:
            q.append(p)
        else:
            comp[p.pid] = t
            done += 1
    return _summarise(f"RR(q={quantum})", procs, comp, first, _merge(slices), {"quantum": quantum})


def run_all(procs, quantum=3):
    results = [fcfs(procs), sjf(procs), srtf(procs), round_robin(procs, quantum), priority(procs)]
    return {r["algorithm"]: r for r in results}
