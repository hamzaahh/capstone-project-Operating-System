"""Load the default workload (data/workload.json) or generate a seeded random one."""
from __future__ import annotations

import json
import random
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "workload.json"


def load(path=None):
    with open(path or DEFAULT_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def generate(seed: int):
    """Random workload; same seed -> same workload (reproducible experiments)."""
    rnd = random.Random(seed)
    w = load()  # keep deadlock + translation config from the default workload
    n = rnd.randint(5, 8)
    w["cpu"]["processes"] = [
        {"pid": f"P{i + 1}", "arrival": rnd.randint(0, 8), "burst": rnd.randint(2, 12), "priority": rnd.randint(1, 5)}
        for i in range(n)
    ]
    w["cpu"]["quantum"] = rnd.choice([2, 3, 4])
    w["memory"]["reference_string"] = [rnd.randint(0, 9) for _ in range(rnd.randint(20, 30))]
    w["memory"]["frames"] = rnd.choice([3, 4])
    parts = [100, 200, 300, 400, 500, 600]
    rnd.shuffle(parts)
    w["memory"]["partitions"] = parts
    w["memory"]["processes"] = [[f"P{i + 1}", rnd.randint(50, 450)] for i in range(rnd.randint(4, 6))]
    w["disk"] = {"requests": [rnd.randint(0, 199) for _ in range(rnd.randint(8, 12))],
                 "head": rnd.randint(0, 199), "size": 200, "direction": rnd.choice(["up", "down"])}
    devs = ["printer", "disk", "scanner"]
    w["device"]["requests"] = [
        {"id": f"R{i + 1}", "device": rnd.choice(devs), "arrival": rnd.randint(0, 10), "service": rnd.randint(1, 9)}
        for i in range(rnd.randint(10, 16))
    ]
    return w
