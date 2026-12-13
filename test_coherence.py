import unittest

from coherence import Store
from reproduce import example, metrics, trial


class Checks(unittest.TestCase):
    def setUp(self):
        self.store = s = Store()
        s.observe("city", "Seattle")
        s.observe("unit", "km")
        s.derive("summary", ["city"], str.upper)
        s.derive("note", ["summary", "unit"], lambda x, y: x + ":" + y)
        s.derive("units", ["unit"], str.upper)

    def test_worked_example(self):
        self.assertEqual(list(example()), [
            ("before", 2, 2, 0, 0, 0, 0, 1, 0),
            ("after", 2, 0, 2, 2, 0, 0, 0, 1)])

    def test_old_cache_and_lineage(self):
        s = self.store
        v = s.read("note")
        s.move("note", "cloud")
        self.assertIs(s.read("note"), v)
        s.change("city", "Portland")
        self.assertIsNone(s.read("note", v.number))
        self.assertEqual(s.read("note").value, "PORTLAND:km")
        self.assertEqual(s.read("note").sources, (("summary", 2), ("unit", 1)))
        self.assertEqual(s.read("units").number, 1)
        self.assertEqual(s.tier["note"], "cloud")
        self.assertEqual(v.value, "SEATTLE:km")

    def test_delayed_repair(self):
        s = self.store
        work = s.change("city", "Portland", "lazy")
        self.assertEqual(work, {"summary", "note"})
        self.assertIsNone(s.read("note"))
        s.change("city", "Denver", "lazy")
        s.repair(work)
        self.assertEqual(s.read("note").value, "DENVER:km")
        self.assertEqual(s.read("note").epoch, 2)

    def test_revocation(self):
        s = self.store
        s.change("city", None)
        for key in ("city", "summary", "note"):
            self.assertIsNone(s.read(key))
        self.assertEqual(s.read("units").value, "KM")

    def test_unsafe_control(self):
        s = self.store
        s.change("city", "Denver", "direct")
        self.assertIsNone(s.read("summary"))
        self.assertEqual(s.read("note").value, "SEATTLE:km")

    def test_invalid_graph(self):
        with self.assertRaises(ValueError):
            self.store.derive("city", ["note"], str.upper)
        with self.assertRaises(ValueError):
            self.store.derive("missing", ["x"], str.upper)
        self.assertEqual(metrics(self.store, {}, set())[-2:], (None, None))

    def test_failed_rebuild(self):
        s = self.store
        s.derive("id", ["city"], {"Seattle": "SEA"}.__getitem__)
        with self.assertRaises(KeyError):
            s.change("city", "Portland")
        self.assertIsNone(s.read("id"))

    def test_complete_graph(self):
        for seed in range(12):
            for event in ("correct", "revoke"):
                for mode in ("lazy", "eager"):
                    n, stale, closed, repaired, withheld, lost, _, _ = trial(seed, 8, 4, event, mode)
                    self.assertEqual((stale, closed, lost), (0, n, 0))
                    self.assertEqual(repaired, n if event == "correct" and mode == "eager" else 0)
                    self.assertEqual(repaired + withheld, n)
