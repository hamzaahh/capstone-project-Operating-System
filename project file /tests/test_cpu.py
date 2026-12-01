import unittest

from osim import cpu
from osim.cpu import Process

PROCS = [Process("P1", 0, 8, 3), Process("P2", 1, 4, 1), Process("P3", 2, 9, 4),
         Process("P4", 3, 5, 2), Process("P5", 6, 2, 5)]


class CpuTests(unittest.TestCase):
    def test_fcfs(self):
        r = cpu.fcfs(PROCS)
        self.assertEqual(r["avg_waiting"], 11.0)
        self.assertEqual(r["gantt"][0], ["P1", 0, 8])

    def test_sjf_beats_fcfs(self):
        self.assertLess(cpu.sjf(PROCS)["avg_waiting"], cpu.fcfs(PROCS)["avg_waiting"])

    def test_srtf_is_optimal_for_waiting(self):
        best = min(cpu.run_all(PROCS).values(), key=lambda r: r["avg_waiting"])
        self.assertEqual(best["algorithm"], "SRTF")

    def test_round_robin_completes_everything(self):
        r = cpu.round_robin(PROCS, 3)
        self.assertEqual(sum(e - s for _, s, e in r["gantt"]), sum(p.burst for p in PROCS))

    def test_waiting_equals_turnaround_minus_burst(self):
        for r in cpu.run_all(PROCS).values():
            for v in r["per_process"].values():
                self.assertEqual(v["waiting"], v["turnaround"] - v["burst"])

    def test_idle_gap(self):
        r = cpu.fcfs([Process("A", 0, 2), Process("B", 10, 2)])
        self.assertLess(r["cpu_utilization"], 100)


if __name__ == "__main__":
    unittest.main()
