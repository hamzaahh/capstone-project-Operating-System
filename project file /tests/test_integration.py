import json
import tempfile
import unittest
from pathlib import Path

from osim import report, simulator, sysinfo, workload


class IntegrationTests(unittest.TestCase):
    def test_default_workload_end_to_end(self):
        res = simulator.run_all(workload.load())
        for key in ("cpu", "memory", "disk", "deadlock", "device", "system"):
            self.assertIn(key, res)
        self.assertEqual(len(report.findings(res)), 7)

    def test_random_workload_is_reproducible(self):
        self.assertEqual(workload.generate(5), workload.generate(5))
        self.assertNotEqual(workload.generate(5), workload.generate(6))

    def test_export_creates_files(self):
        res = simulator.run_all(workload.generate(3))
        with tempfile.TemporaryDirectory() as d:
            files = report.export_all(res, d)
            for f in ("results.json", "summary.md", "cpu_scheduling.csv"):
                self.assertTrue((Path(d) / f).exists(), f)
            json.loads((Path(d) / "results.json").read_text())
            self.assertIn("summary.md", files)

    def test_bash_bridge(self):
        info = sysinfo.collect()
        self.assertIn("os", info)
        self.assertIn(info["source"], ("bash", "python-fallback"))

    def test_many_random_seeds_do_not_crash(self):
        for seed in range(1, 31):
            simulator.run_all(workload.generate(seed), with_sysinfo=False)


if __name__ == "__main__":
    unittest.main()
