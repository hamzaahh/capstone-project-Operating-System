import unittest

from osim import deadlock, device, disk

REQ, HEAD, SIZE = [98, 183, 37, 122, 14, 124, 65, 67], 53, 200


class DiskTests(unittest.TestCase):
    def test_textbook_totals(self):
        r = disk.run_all(REQ, HEAD, SIZE)
        self.assertEqual({k: v["total_movement"] for k, v in r.items()},
                         {"FCFS": 640, "SSTF": 236, "SCAN": 331, "C-SCAN": 382, "LOOK": 299, "C-LOOK": 322})

    def test_every_request_served_once(self):
        for d in ("up", "down"):
            for r in disk.run_all(REQ, HEAD, SIZE, d).values():
                self.assertEqual(sorted(r["order"]), sorted(REQ))

    def test_look_never_worse_than_scan(self):
        for d in ("up", "down"):
            r = disk.run_all(REQ, HEAD, SIZE, d)
            self.assertLessEqual(r["LOOK"]["total_movement"], r["SCAN"]["total_movement"])


class DeadlockTests(unittest.TestCase):
    ALLOC = [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]]
    MAX = [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]]

    def test_safe_state(self):
        r = deadlock.is_safe([3, 3, 2], self.ALLOC, self.MAX)
        self.assertTrue(r["safe"])
        self.assertEqual(sorted(r["safe_sequence"]), ["P0", "P1", "P2", "P3", "P4"])

    def test_unsafe_state(self):
        r = deadlock.is_safe([0, 0, 0], self.ALLOC, self.MAX)
        self.assertFalse(r["safe"])

    def test_requests(self):
        args = ([3, 3, 2], self.ALLOC, self.MAX)
        self.assertTrue(deadlock.request_resources(1, [1, 0, 2], *args)["granted"])
        self.assertFalse(deadlock.request_resources(4, [3, 3, 0], *args)["granted"])
        self.assertFalse(deadlock.request_resources(1, [9, 9, 9], *args)["granted"])


class DeviceTests(unittest.TestCase):
    REQS = [{"id": "a", "device": "d", "arrival": 0, "service": 8},
            {"id": "b", "device": "d", "arrival": 1, "service": 2},
            {"id": "c", "device": "d", "arrival": 2, "service": 1}]

    def test_sjf_reduces_wait(self):
        r = device.run(self.REQS)
        self.assertLess(r["sjf"]["overall_avg_wait"], r["fifo"]["overall_avg_wait"])

    def test_all_requests_complete(self):
        self.assertEqual(len(device.simulate(self.REQS)["completed"]), 3)


if __name__ == "__main__":
    unittest.main()
