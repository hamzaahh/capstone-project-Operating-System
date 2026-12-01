# OS Resource Management - Analysis Report

## Host system (collected by Bash)

| Property | Value |
|---|---|
| os | Darwin |
| kernel | 25.2.0 |
| arch | arm64 |
| page_size_bytes | 16384 |
| cpus | 10 |
| mem_total_mb | 16384 |
| mem_available_mb | unknown |
| swap_total_mb | unknown |
| disk_total_mb | 233752 |
| disk_used_mb | 11701 |
| load_avg | 1.42 1.77 2.41 |
| running_processes | 708 |
| collected_at | 2026-11-30T20:15:21Z |
| source | bash |

## 1. CPU scheduling

| Algorithm | Avg wait | Avg TAT | Avg resp | CPU util % | Ctx switches |
|---|---|---|---|---|---|
| FCFS | 11.0 | 16.6 | 11.0 | 100.0 | 4 |
| SJF | 7.8 | 13.4 | 7.8 | 100.0 | 4 |
| SRTF | 6.4 | 12.0 | 3.8 | 100.0 | 6 |
| RR(q=3) | 14.2 | 19.8 | 4.2 | 100.0 | 10 |
| Priority | 10.2 | 15.8 | 10.2 | 100.0 | 4 |

## 2. Page replacement (3 frames)

Reference string: `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`

| Algorithm | Faults | Hits | Hit ratio |
|---|---|---|---|
| FIFO | 15 | 5 | 0.25 |
| LRU | 12 | 8 | 0.4 |
| OPT | 9 | 11 | 0.55 |
| Clock | 14 | 6 | 0.3 |

Faults vs. frame count:

| Algorithm | 1f | 2f | 3f | 4f | 5f | 6f | 7f |
|---|---|---|---|---|---|---|---|
| FIFO | 20 | 15 | 15 | 10 | 9 | 6 | 6 |
| LRU | 20 | 17 | 12 | 8 | 7 | 6 | 6 |
| OPT | 20 | 13 | 9 | 8 | 7 | 6 | 6 |
| Clock | 20 | 15 | 14 | 9 | 9 | 6 | 6 |

## 3. Contiguous memory allocation

| Strategy | Placed | Unallocated | Internal frag | Utilization % |
|---|---|---|---|---|
| first_fit | 3 | P4 | 559 | 43.59 |
| best_fit | 4 | - | 433 | 68.65 |
| worst_fit | 3 | P4 | 659 | 43.59 |
| next_fit | 3 | P4 | 559 | 43.59 |

## 4. Paging and segmentation

| Logical | Page | Offset | Physical | Status |
|---|---|---|---|---|
| 100 | 0 | 100 | 5220 | ok |
| 1500 | 1 | 476 | 2524 | ok |
| 2100 | 2 | 52 | 7220 | ok |
| 3200 | 3 | 128 | None | PAGE FAULT (page 3 not in memory) |
| 4200 | 4 | 104 | 1128 | ok |
| 9000 | 8 | 808 | None | PAGE FAULT (page 8 not in memory) |

| Segment | Offset | Physical | Status |
|---|---|---|---|
| 0 | 500 | 1900 | ok |
| 1 | 399 | 6699 | ok |
| 2 | 400 | None | SEGFAULT (offset 400 exceeds limit 400 of segment 2) |
| 3 | 1000 | 4200 | ok |
| 5 | 10 | None | SEGFAULT (invalid segment 5) |

## 5. Disk scheduling

| Algorithm | Total movement | Avg seek | Service order |
|---|---|---|---|
| FCFS | 640 | 80.0 | 98 183 37 122 14 124 65 67 |
| SSTF | 236 | 29.5 | 65 67 37 14 98 122 124 183 |
| SCAN | 331 | 41.38 | 65 67 98 122 124 183 37 14 |
| C-SCAN | 382 | 47.75 | 65 67 98 122 124 183 14 37 |
| LOOK | 299 | 37.38 | 65 67 98 122 124 183 37 14 |
| C-LOOK | 322 | 40.25 | 65 67 98 122 124 183 14 37 |

## 6. Deadlock avoidance (Banker's algorithm)

Safe sequence: P1 -> P3 -> P4 -> P0 -> P2

| Process | Request | Granted | Reason |
|---|---|---|---|
| P1 | [1, 0, 2] | True | state remains safe |
| P4 | [3, 3, 0] | False | granting would leave the system in an UNSAFE state |
| P0 | [0, 2, 0] | True | state remains safe |

## 7. Device management

| Policy | Device | Reqs | Util % | Avg wait | Avg TAT | Max queue |
|---|---|---|---|---|---|---|
| FIFO | disk | 4 | 100.0 | 3.5 | 7.25 | 2 |
| FIFO | printer | 4 | 100.0 | 6.75 | 10.75 | 3 |
| FIFO | scanner | 2 | 100.0 | 2.0 | 7.0 | 1 |
| SJF | disk | 4 | 100.0 | 2.5 | 6.25 | 2 |
| SJF | printer | 4 | 100.0 | 5.5 | 9.5 | 3 |
| SJF | scanner | 2 | 100.0 | 2.0 | 7.0 | 1 |

## Key findings

- **CPU scheduling:** SRTF gives the lowest average waiting time (6.4); RR(q=3) is the worst (14.2).
- **Page replacement (3 frames):** best to worst = OPT (9), LRU (12), Clock (14), FIFO (15). OPT is the theoretical lower bound.
- **Belady's anomaly:** not observed for FIFO on this reference string.
- **Contiguous allocation:** best_fit placed the most processes (4) with internal fragmentation 433.
- **Disk scheduling:** SSTF needs the least head movement (236 cylinders); FCFS the most (640).
- **Deadlock avoidance:** initial state is SAFE, safe sequence P1 -> P3 -> P4 -> P0 -> P2.
- **Device management:** SJF queue average wait 3.6 vs FIFO 4.5.
