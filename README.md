# OS Resource Manager

**An integrated Python + Bash application that simulates the major resource-management functions of an operating system and presents clear analytical results.**

*Capstone project - Operating Systems*
*Author: Anish Tanwar - Roll No. 2401010244*

![Python](https://img.shields.io/badge/python-3.8%2B-blue) ![Bash](https://img.shields.io/badge/bash-scripts-green) ![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## 1. What this project does

| OS function | What is simulated | Algorithms |
|---|---|---|
| **Process / CPU management** | Scheduling of processes with arrival time, burst time and priority | FCFS, SJF, SRTF, Round Robin, Priority |
| **Memory management** | Virtual-memory page replacement, contiguous allocation, address translation | FIFO, LRU, Optimal, Clock (second chance); First/Best/Worst/Next Fit; Paging & Segmentation |
| **Disk (secondary storage) management** | Disk-head scheduling | FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK |
| **Deadlock handling** | Deadlock avoidance | Banker's algorithm (safety check + resource-request) |
| **Device (I/O) management** | Per-device request queues for printer / disk / scanner | FIFO vs SJF queue policy |

For every function the program computes **performance metrics**, compares the algorithms, and writes an **analytical report** (console tables, CSV, JSON, Markdown and PNG charts) with automatically generated key findings.

### How Python and Bash are integrated

```
                 +-------------------------------+
  Bash           |  scripts/run_all.sh           |  orchestrates: env check -> tests -> simulation -> report
                 |  scripts/benchmark.sh         |  loops N seeded random workloads, then aggregates
                 |  scripts/sysinfo.sh           |  collects REAL host data (CPUs, RAM, page size, disk, load)
                 +---------------+---------------+
                                 |  subprocess / CLI
                 +---------------v---------------+
  Python         |  main.py  ->  osim/           |  cpu, memory, disk, deadlock, device,
                 |                               |  report (tables/CSV/JSON/MD/charts), aggregate
                 +-------------------------------+
```

* **Bash -> Python:** `run_all.sh` and `benchmark.sh` call `main.py` (tests, single run, many seeded runs).
* **Python -> Bash:** `osim/sysinfo.py` runs `scripts/sysinfo.sh` and parses its output; the host's real page size, RAM, CPU count etc. appear in the report next to the simulated results (with a pure-Python fallback if Bash is unavailable).

---

## 2. Project structure

```
os-resource-manager/
├── main.py                  # CLI entry point (all | cpu | memory | disk | deadlock | device | sysinfo | menu | aggregate)
├── osim/
│   ├── cpu.py               # CPU scheduling algorithms
│   ├── memory.py            # page replacement, contiguous allocation, paging/segmentation
│   ├── disk.py              # disk-head scheduling
│   ├── deadlock.py          # Banker's algorithm
│   ├── device.py            # I/O device queues
│   ├── sysinfo.py           # Python <-> Bash bridge
│   ├── simulator.py         # runs every subsystem on a workload
│   ├── workload.py          # default / seeded-random workload generator
│   ├── report.py            # console tables, CSV/JSON/Markdown export, charts, key findings
│   └── aggregate.py         # statistics over many runs
├── scripts/
│   ├── run_all.sh           # one-command full run
│   ├── benchmark.sh         # N random workloads + aggregate statistics
│   ├── sysinfo.sh           # host information in key=value form
│   └── clean.sh
├── data/
│   ├── workload.json        # default (textbook) workload
│   └── belady_workload.json # reference string that demonstrates Belady's anomaly
├── tests/                   # 28 unit + integration tests (unittest)
├── results/                 # sample generated output (summary.md, CSVs, PNG charts)
├── docs/ALGORITHMS.md       # theory notes + viva questions
└── .github/workflows/ci.yml # runs the tests on every push
```

---

## 3. Requirements and installation

* Python **3.8+** (standard library only)
* Bash (Linux, macOS, or WSL / Git-Bash on Windows)
* *Optional:* `matplotlib` for PNG charts (`pip install -r requirements.txt`). Everything else works without it.

```bash
git clone https://github.com/<your-username>/os-resource-manager.git
cd os-resource-manager
pip install -r requirements.txt        # optional (charts)
chmod +x scripts/*.sh
```

---

## 4. Usage

### One command (recommended)
```bash
./scripts/run_all.sh            # checks env, runs tests, runs simulation, writes results/
```

### Individual subsystems
```bash
python3 main.py all                      # everything, default workload
python3 main.py cpu                      # CPU scheduling only
python3 main.py memory                   # page replacement + allocation + paging/segmentation
python3 main.py disk
python3 main.py deadlock
python3 main.py device
python3 main.py sysinfo                  # host info gathered by Bash
python3 main.py menu                     # interactive menu
```

### Options
```bash
python3 main.py all --out results                      # export JSON, CSV, summary.md, PNG charts
python3 main.py all --random --seed 7                  # reproducible random workload
python3 main.py all --workload data/belady_workload.json   # custom workload (see Belady's anomaly)
```

### Benchmark many random workloads
```bash
./scripts/benchmark.sh 20        # 20 seeded runs -> results/benchmark/benchmark_summary.md
```

### Run tests
```bash
python3 -m unittest discover -s tests -v
```

### Custom workload
Copy `data/workload.json`, edit processes / reference string / disk requests / Banker's matrices / device requests, and pass it with `--workload`.

---

## 5. Sample results (default workload)

### CPU scheduling (processes P1-P5, RR quantum = 3)

| Algorithm | Avg wait | Avg turnaround | Avg response | Context switches |
|---|---|---|---|---|
| FCFS | 11.0 | 16.6 | 11.0 | 4 |
| SJF | 7.8 | 13.4 | 7.8 | 4 |
| **SRTF** | **6.4** | **12.0** | 3.8 | 6 |
| RR (q=3) | 14.2 | 19.8 | **4.2** | 10 |
| Priority | 10.2 | 15.8 | 10.2 | 4 |

SRTF minimises waiting time; Round Robin has the worst waiting time but a good response time - the classic fairness-vs-throughput trade-off.

### Page replacement (3 frames, 20 references)

| Algorithm | Faults | Hit ratio |
|---|---|---|
| FIFO | 15 | 0.25 |
| LRU | 12 | 0.40 |
| Clock | 14 | 0.30 |
| **OPT** | **9** | **0.55** |

Run with `data/belady_workload.json` to see **Belady's anomaly**: FIFO gets *more* faults with 4 frames (10) than with 3 frames (9).

### Contiguous allocation (partitions 100/500/200/300/600 KB; processes 212/417/112/426 KB)

Best Fit places all four processes (68.65 % utilisation); First, Worst and Next Fit leave P4 unallocated.

### Disk scheduling (head = 53, 200 cylinders, queue 98 183 37 122 14 124 65 67)

| Algorithm | Total head movement |
|---|---|
| FCFS | 640 |
| **SSTF** | **236** |
| SCAN | 331 |
| C-SCAN | 382 (includes the return jump) |
| LOOK | 299 |
| C-LOOK | 322 (includes the return jump) |

### Deadlock avoidance (Banker's algorithm)
Initial state is **SAFE** with safe sequence `P1 -> P3 -> P4 -> P0 -> P2`. A request of `[3,3,0]` by P4 is denied (resources unavailable), while `[1,0,2]` by P1 is granted because the state stays safe. (Each request is evaluated independently against the initial state.)

### Device management
SJF-ordered device queues lower the average wait from 4.5 to 3.6 time units compared with FIFO.

The full report with every table is generated in `results/summary.md`, plus charts: `results/cpu_scheduling.png`, `page_faults.png`, `disk_scheduling.png`, `allocation.png`.

---

## 6. Design notes and assumptions

* **Time is discrete** (integer time units). Ties are broken by arrival time, then process id.
* **SRTF** is simulated one time unit at a time; **Round Robin** puts processes that arrive during a slice in the queue *before* the pre-empted process.
* **Contiguous allocation** uses fixed partitions (one process per partition) and reports internal fragmentation and unallocated processes.
* **Disk scheduling:** SCAN / C-SCAN travel to the physical end of the disk; LOOK / C-LOOK only to the last request. The return jump of the circular variants is counted in the total movement.
* **Device management** models each device as a single server with its own queue (FIFO or shortest-service-first).
* Simulated values are deterministic; random workloads are reproducible through `--seed`.

## 7. Testing

28 automated tests verify the implementations against well-known textbook results (e.g. page-fault counts 15/12/9, disk movements 640/236/331/382/299/322, Belady's anomaly 9 -> 10, Banker's safe sequence) and run an end-to-end export, including the Bash bridge. CI runs them on every push.

## 8. Possible extensions

Multilevel feedback queue scheduling, TLB simulation, working-set model, RAID/file-allocation simulation, a web dashboard for the results.

## 9. License

MIT - see [LICENSE](LICENSE).
