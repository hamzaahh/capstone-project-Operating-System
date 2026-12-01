"""Deadlock avoidance: Banker's algorithm (safety check + resource-request)."""
from __future__ import annotations

from typing import List, Sequence


def need_matrix(maximum, allocation):
    return [[m - a for m, a in zip(mr, ar)] for mr, ar in zip(maximum, allocation)]


def is_safe(available: Sequence[int], allocation, maximum):
    need = need_matrix(maximum, allocation)
    n = len(allocation)
    work, finish, seq, steps = list(available), [False] * n, [], []
    progress = True
    while progress:
        progress = False
        for i in range(n):
            if not finish[i] and all(nd <= w for nd, w in zip(need[i], work)):
                steps.append({"process": f"P{i}", "work_before": list(work)})
                work = [w + a for w, a in zip(work, allocation[i])]
                finish[i] = True
                seq.append(f"P{i}")
                progress = True
    return {"safe": all(finish), "safe_sequence": seq if all(finish) else [],
            "need": need, "steps": steps, "stuck": [f"P{i}" for i in range(n) if not finish[i]]}


def request_resources(pid: int, request: Sequence[int], available, allocation, maximum):
    need = need_matrix(maximum, allocation)
    if any(r > n for r, n in zip(request, need[pid])):
        return {"granted": False, "reason": "request exceeds the process's declared maximum need"}
    if any(r > a for r, a in zip(request, available)):
        return {"granted": False, "reason": "resources not currently available (process must wait)"}
    new_avail = [a - r for a, r in zip(available, request)]
    new_alloc = [list(row) for row in allocation]
    new_alloc[pid] = [x + r for x, r in zip(new_alloc[pid], request)]
    check = is_safe(new_avail, new_alloc, maximum)
    if check["safe"]:
        return {"granted": True, "reason": "state remains safe", "safe_sequence": check["safe_sequence"]}
    return {"granted": False, "reason": "granting would leave the system in an UNSAFE state"}


def run(cfg):
    out = {"safety": is_safe(cfg["available"], cfg["allocation"], cfg["maximum"]), "requests": []}
    for rq in cfg.get("requests", []):
        r = request_resources(rq["pid"], rq["request"], cfg["available"], cfg["allocation"], cfg["maximum"])
        out["requests"].append({"process": f"P{rq['pid']}", "request": rq["request"], **r})
    out["config"] = {k: cfg[k] for k in ("available", "allocation", "maximum")}
    return out
