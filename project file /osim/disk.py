"""Disk-head scheduling: FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK."""
from __future__ import annotations

from typing import List, Sequence


def _result(name, head, points):
    """points: list of (cylinder, is_request). Seek distance includes artificial moves
    (travel to disk end for SCAN/C-SCAN and the return jump for circular variants)."""
    path = [c for c, _ in points]
    order = [c for c, is_req in points if is_req]
    seq = [head] + path
    total = sum(abs(seq[i + 1] - seq[i]) for i in range(len(path)))
    return {
        "algorithm": name,
        "head_start": head,
        "order": order,
        "path": path,
        "total_movement": total,
        "avg_seek": round(total / len(order), 2) if order else 0.0,
    }


def _req(xs):
    return [(c, True) for c in xs]


def _art(*xs):
    return [(c, False) for c in xs]


def fcfs(requests: Sequence[int], head: int, size: int = 200, direction: str = "up"):
    return _result("FCFS", head, _req(requests))


def sstf(requests: Sequence[int], head: int, size: int = 200, direction: str = "up"):
    pending, cur, pts = list(requests), head, []
    while pending:
        nxt = min(pending, key=lambda r: (abs(r - cur), r))
        pending.remove(nxt)
        pts.append(nxt)
        cur = nxt
    return _result("SSTF", head, _req(pts))


def _sweep(name, requests, head, size, direction):
    end = size - 1
    if direction == "up":
        a = sorted(r for r in requests if r >= head)      # served on the way up
        b = sorted(r for r in requests if r < head)       # served after turning
        plans = {
            "SCAN": _req(a) + _art(end) + _req(reversed(b)),
            "C-SCAN": _req(a) + _art(end, 0) + _req(b),
            "LOOK": _req(a) + _req(reversed(b)),
            "C-LOOK": _req(a) + _req(b),
        }
    else:
        a = sorted((r for r in requests if r <= head), reverse=True)
        b = sorted(r for r in requests if r > head)
        plans = {
            "SCAN": _req(a) + _art(0) + _req(b),
            "C-SCAN": _req(a) + _art(0, end) + _req(reversed(b)),
            "LOOK": _req(a) + _req(b),
            "C-LOOK": _req(a) + _req(reversed(b)),
        }
    return _result(name, head, plans[name])


def scan(requests, head, size=200, direction="up"):
    return _sweep("SCAN", requests, head, size, direction)


def cscan(requests, head, size=200, direction="up"):
    return _sweep("C-SCAN", requests, head, size, direction)


def look(requests, head, size=200, direction="up"):
    return _sweep("LOOK", requests, head, size, direction)


def clook(requests, head, size=200, direction="up"):
    return _sweep("C-LOOK", requests, head, size, direction)


def run_all(requests, head, size=200, direction="up"):
    fns = [fcfs, sstf, scan, cscan, look, clook]
    return {r["algorithm"]: r for r in (f(requests, head, size, direction) for f in fns)}
