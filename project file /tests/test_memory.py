import unittest

from osim import memory

REFS = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]


class PageReplacementTests(unittest.TestCase):
    def test_textbook_values(self):
        self.assertEqual(memory.fifo(REFS, 3)["faults"], 15)
        self.assertEqual(memory.lru(REFS, 3)["faults"], 12)
        self.assertEqual(memory.optimal(REFS, 3)["faults"], 9)

    def test_optimal_is_lower_bound(self):
        for f in range(1, 6):
            opt = memory.optimal(REFS, f)["faults"]
            for fn in (memory.fifo, memory.lru, memory.clock):
                self.assertGreaterEqual(fn(REFS, f)["faults"], opt)

    def test_belady_anomaly(self):
        self.assertEqual(memory.fifo(BELADY, 3)["faults"], 9)
        self.assertEqual(memory.fifo(BELADY, 4)["faults"], 10)
        self.assertTrue(memory.run_page_replacement(BELADY, 3)["belady_anomaly"])

    def test_lru_has_no_anomaly(self):
        self.assertLessEqual(memory.lru(BELADY, 4)["faults"], memory.lru(BELADY, 3)["faults"])


class AllocationTests(unittest.TestCase):
    BLOCKS = [100, 500, 200, 300, 600]
    PROCS = [("P1", 212), ("P2", 417), ("P3", 112), ("P4", 426)]

    def test_first_fit_leaves_p4(self):
        self.assertEqual(memory.allocate("first_fit", self.BLOCKS, self.PROCS)["unallocated"], ["P4"])

    def test_best_fit_places_all(self):
        r = memory.allocate("best_fit", self.BLOCKS, self.PROCS)
        self.assertEqual(r["unallocated"], [])
        self.assertEqual({p["process"]: p["block_size"] for p in r["placement"]},
                         {"P1": 300, "P2": 500, "P3": 200, "P4": 600})

    def test_bad_strategy(self):
        with self.assertRaises(ValueError):
            memory.allocate("nope", self.BLOCKS, self.PROCS)


class TranslationTests(unittest.TestCase):
    def test_paging(self):
        self.assertEqual(memory.paging_translate(1500, 1024, [5, 2]), 2 * 1024 + 476)
        with self.assertRaises(memory.PageFault):
            memory.paging_translate(5000, 1024, [5, 2])

    def test_segmentation(self):
        table = [(1400, 1000), (6300, 400)]
        self.assertEqual(memory.segment_translate(1, 399, table), 6699)
        with self.assertRaises(memory.SegmentationFault):
            memory.segment_translate(1, 400, table)


if __name__ == "__main__":
    unittest.main()
