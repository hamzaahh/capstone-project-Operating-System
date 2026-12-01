"""Memory management: page replacement, contiguous allocation, paging & segmentation."""
from __future__ import annotations

from typing import Dict, List, Sequence


# --------------------------------------------------------------------------- #
# Page replacement
# --------------------------------------------------------------------------- #
def _pr_result(name, refs, frames, faults, trace):
    n = len(refs)
    return {
        "algorithm": name,
        "frames": frames,
        "faults": faults,
        "hits": n - faults,
        "fault_rate": round(faults / n, 4) if n else 0.0,
        "hit_ratio": round((n - faults) / n, 4) if n else 0.0,
        "trace": trace,
    }


def fifo(refs: Sequence[int], frames: int):
    mem: List[int] = []
    faults, trace = 0, []
    for r in refs:
        hit = r in mem
        if not hit:
            faults += 1
            if len(mem) == frames:
                mem.pop(0)
            mem.append(r)
        trace.append({"page": r, "frames": list(mem), "fault": not hit})
    return _pr_result("FIFO", refs, frames, faults, trace)


def lru(refs: Sequence[int], frames: int):
    mem: List[int] = []  # least recently used first
    faults, trace = 0, []
    for r in refs:
        hit = r in mem
        if hit:
            mem.remove(r)
        else:
            faults += 1
            if len(mem) == frames:
                mem.pop(0)
        mem.append(r)
        trace.append({"page": r, "frames": list(mem), "fault": not hit})
    return _pr_result("LRU", refs, frames, faults, trace)


def optimal(refs: Sequence[int], frames: int):
    mem: List[int] = []
    faults, trace = 0, []
    for i, r in enumerate(refs):
        hit = r in mem
        if not hit:
            faults += 1
            if len(mem) == frames:
                def next_use(p):
                    try:
                        return refs.index(p, i + 1)
                    except ValueError:
                        return float("inf")
                mem.remove(max(mem, key=next_use))
            mem.append(r)
        trace.append({"page": r, "frames": list(mem), "fault": not hit})
    return _pr_result("OPT", refs, frames, faults, trace)


def clock(refs: Sequence[int], frames: int):
    """Second-chance (clock) algorithm."""
    mem: List = [None] * frames
    bit = [0] * frames
    hand, faults, trace = 0, 0, []
    for r in refs:
        if r in mem:
            bit[mem.index(r)] = 1
            hit = True
        else:
            hit = False
            faults += 1
            while True:
                if mem[hand] is None or bit[hand] == 0:
                    mem[hand], bit[hand] = r, 1
                    hand = (hand + 1) % frames
                    break
                bit[hand] = 0
                hand = (hand + 1) % frames
        trace.append({"page": r, "frames": [m for m in mem if m is not None], "fault": not hit})
    return _pr_result("Clock", refs, frames, faults, trace)


ALGORITHMS = {"FIFO": fifo, "LRU": lru, "OPT": optimal, "Clock": clock}


def run_page_replacement(refs, frames, max_frames=7):
    out: Dict = {"reference_string": list(refs), "frames": frames}
    for name, fn in ALGORITHMS.items():
        out[name] = fn(refs, frames)
    sweep = {name: [fn(refs, f)["faults"] for f in range(1, max_frames + 1)] for name, fn in ALGORITHMS.items()}
    out["frame_sweep"] = {"frames": list(range(1, max_frames + 1)), **sweep}
    f = sweep["FIFO"]
    out["belady_anomaly"] = [
        {"frames_from": i + 1, "frames_to": i + 2, "faults_from": f[i], "faults_to": f[i + 1]}
        for i in range(len(f) - 1) if f[i + 1] > f[i]
    ]
    return out


# --------------------------------------------------------------------------- #
# Contiguous (fixed-partition) allocation
# --------------------------------------------------------------------------- #
def allocate(strategy: str, blocks: Sequence[int], procs: Sequence[Sequence]):
    """strategy: first_fit | best_fit | worst_fit | next_fit. procs = [(name, size), ...]."""
    used: List = [None] * len(blocks)
    placed, unallocated, last = [], [], 0
    for name, size in procs:
        idx = [i for i in range(len(blocks)) if used[i] is None and blocks[i] >= size]
        if not idx:
            unallocated.append(name)
            continue
        if strategy == "first_fit":
            pick = idx[0]
        elif strategy == "best_fit":
            pick = min(idx, key=lambda i: (blocks[i], i))
        elif strategy == "worst_fit":
            pick = max(idx, key=lambda i: (blocks[i], -i))
        elif strategy == "next_fit":
            pick = min(idx, key=lambda i: (i - last) % len(blocks))
            last = pick
        else:
            raise ValueError(f"unknown strategy {strategy}")
        used[pick] = (name, size)
        placed.append({"process": name, "size": size, "block": pick, "block_size": blocks[pick],
                       "internal_fragmentation": blocks[pick] - size})
    total = sum(blocks)
    allocated = sum(p["size"] for p in placed)
    internal = sum(p["internal_fragmentation"] for p in placed)
    free_blocks = sum(b for i, b in enumerate(blocks) if used[i] is None)
    return {
        "strategy": strategy,
        "placement": placed,
        "unallocated": unallocated,
        "total_memory": total,
        "allocated": allocated,
        "internal_fragmentation": internal,
        "free_unused_blocks": free_blocks,
        "utilization_pct": round(100.0 * allocated / total, 2) if total else 0.0,
    }


def run_allocation(blocks, procs):
    return {s: allocate(s, blocks, procs) for s in ("first_fit", "best_fit", "worst_fit", "next_fit")}


# --------------------------------------------------------------------------- #
# Paging & segmentation address translation
# --------------------------------------------------------------------------- #
class PageFault(Exception):
    pass


class SegmentationFault(Exception):
    pass


def paging_translate(logical: int, page_size: int, page_table: Sequence):
    page, offset = divmod(logical, page_size)
    if page >= len(page_table) or page_table[page] is None:
        raise PageFault(f"page {page} not in memory")
    return page_table[page] * page_size + offset


def segment_translate(seg: int, offset: int, table: Sequence):
    if seg >= len(table):
        raise SegmentationFault(f"invalid segment {seg}")
    base, limit = table[seg]
    if offset >= limit:
        raise SegmentationFault(f"offset {offset} exceeds limit {limit} of segment {seg}")
    return base + offset


def run_translation(cfg):
    out = {"paging": [], "segmentation": []}
    pt, ps = cfg["page_table"], cfg["page_size"]
    for la in cfg["logical_addresses"]:
        try:
            out["paging"].append({"logical": la, "page": la // ps, "offset": la % ps,
                                  "physical": paging_translate(la, ps, pt), "status": "ok"})
        except PageFault as e:
            out["paging"].append({"logical": la, "page": la // ps, "offset": la % ps,
                                  "physical": None, "status": f"PAGE FAULT ({e})"})
    for seg, off in cfg["segment_accesses"]:
        try:
            out["segmentation"].append({"segment": seg, "offset": off,
                                        "physical": segment_translate(seg, off, cfg["segment_table"]), "status": "ok"})
        except SegmentationFault as e:
            out["segmentation"].append({"segment": seg, "offset": off, "physical": None,
                                        "status": f"SEGFAULT ({e})"})
    out["page_size"], out["page_table"], out["segment_table"] = ps, pt, cfg["segment_table"]
    return out
