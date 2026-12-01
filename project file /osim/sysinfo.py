"""Bridge to Bash: runs scripts/sysinfo.sh and parses its key=value output."""
from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "sysinfo.sh"


def collect():
    try:
        out = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, timeout=20, check=True).stdout
        info = dict(line.split("=", 1) for line in out.splitlines() if "=" in line)
        info["source"] = "bash"
        return info
    except (OSError, subprocess.SubprocessError):
        return {"os": platform.system(), "kernel": platform.release(), "arch": platform.machine(),
                "cpus": str(os.cpu_count()), "source": "python-fallback"}
