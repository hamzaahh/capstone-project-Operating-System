"""Glue: run each subsystem against a workload and collect one results dictionary."""
from __future__ import annotations

from . import cpu, deadlock, device, disk, memory, sysinfo


def run_cpu(w):
    procs = [cpu.Process(**p) for p in w["cpu"]["processes"]]
    return cpu.run_all(procs, w["cpu"].get("quantum", 3))


def run_memory(w):
    m = w["memory"]
    return {
        "page_replacement": memory.run_page_replacement(m["reference_string"], m["frames"], m.get("max_frames", 7)),
        "allocation": memory.run_allocation(m["partitions"], m["processes"]),
        "translation": memory.run_translation(m["translation"]),
    }


def run_disk(w):
    d = w["disk"]
    return disk.run_all(d["requests"], d["head"], d.get("size", 200), d.get("direction", "up"))


def run_deadlock(w):
    return deadlock.run(w["deadlock"])


def run_device(w):
    return device.run(w["device"]["requests"])


MODULES = {"cpu": run_cpu, "memory": run_memory, "disk": run_disk, "deadlock": run_deadlock, "device": run_device}


def run_all(w, with_sysinfo=True):
    res = {name: fn(w) for name, fn in MODULES.items()}
    if with_sysinfo:
        res["system"] = sysinfo.collect()
    return res
