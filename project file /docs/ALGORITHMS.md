# Algorithm notes and viva questions

## CPU scheduling
| Algorithm | Idea | Pre-emptive | Weakness |
|---|---|---|---|
| FCFS | run in arrival order | no | convoy effect |
| SJF | shortest burst first | no | starvation of long jobs, needs burst estimates |
| SRTF | shortest *remaining* time first | yes | starvation, many context switches |
| Round Robin | fixed time quantum, circular queue | yes | large average waiting time; quantum choice matters |
| Priority | highest priority (lowest number) first | no (here) | starvation (fix: aging) |

Metrics: turnaround = completion - arrival; waiting = turnaround - burst; response = first run - arrival.

## Page replacement
* **FIFO** - evict the oldest page; can suffer **Belady's anomaly** (more frames -> more faults).
* **LRU** - evict the least recently used page; a stack algorithm, so no anomaly.
* **Optimal** - evict the page used farthest in the future; needs future knowledge, used as a benchmark.
* **Clock** - approximates LRU with a reference bit and a circular hand.

## Contiguous allocation
First Fit (first hole that fits), Best Fit (smallest hole that fits), Worst Fit (largest hole), Next Fit (first fit continuing from the last placement). Internal fragmentation = partition size - process size.

## Address translation
* Paging: `page = logical // page_size`, `offset = logical % page_size`, `physical = frame * page_size + offset`; a missing page-table entry raises a page fault.
* Segmentation: `physical = base + offset` only if `offset < limit`, otherwise a segmentation fault.

## Disk scheduling
FCFS (fair, long seeks), SSTF (shortest seek, may starve), SCAN/elevator (sweep to the end), C-SCAN (one-direction sweep, uniform wait), LOOK / C-LOOK (turn at the last request instead of the disk end).

## Banker's algorithm
`Need = Max - Allocation`. A state is **safe** if some order exists in which every process can finish. A request is granted only if it is <= Need, <= Available, and the resulting state is still safe.

## Likely viva questions
1. Why does Round Robin give a bad average waiting time but a good response time?
2. What is Belady's anomaly and which algorithms are immune to it?
3. Why is Optimal page replacement not implementable in a real OS?
4. Difference between internal and external fragmentation?
5. Why does C-SCAN give a more uniform waiting time than SCAN?
6. Difference between an unsafe state and a deadlock?
7. How does spooling help device management?
8. How are Python and Bash combined in this project and why?
