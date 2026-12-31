"""Synthetic metre fixtures only. Run python -B test_poles.py."""
import copy
import unittest

import poles


BAR = [0, 0, 1, 0, 1, 3, 1, 0, 0, 10, 12, 0, 2]
ROADS = [["", 0, [-10, 0, 10, 0]]]


def run_match(points, bars=None):
    return poles.match(bars or [BAR], points, {10: [6, 0], 11: [7, 0]}, [99], ROADS)


class Poles(unittest.TestCase):
    def test_rotation_and_preservation(self):
        bars = [[0, 0, 0, 1, 1, 3, 1, 0, 0, 10, 12, 0, 2]]
        before = copy.deepcopy(bars)
        result = poles.match(bars, {8: [-5, 12]}, {10: [0, 6]}, [99],
                             [["", 0, [0, 10, 0, -10]]])
        row, = result["candidates"]
        self.assertEqual((row["old"], row["new"], row["delta_m"]), ([-2, 12], [-5, 12], 3))
        self.assertEqual(bars, before)

    def test_side_control_and_limits(self):
        for p, reason in [([12, -1], "unmatched"), ([12, 1], "unmatched"),
                          ([6, 2], "unmatched"), ([21, 2], "unmatched"),
                          ([16.001, 2], "excessive displacement")]:
            with self.subTest(p=p):
                result = run_match({1: p})
                self.assertEqual(result["quarantine"][0]["reason"], reason)
                self.assertEqual(result["unused_fids"], [1])
        self.assertEqual(len(run_match({1: [16, 2]})["candidates"]), 1)

    def test_ambiguity(self):
        points = {3: [12, 2], 2: [13, 2]}
        result = run_match(points)
        self.assertEqual(result["quarantine"][0]["reason"], "ambiguous poles")
        self.assertEqual(result, run_match(dict(reversed(points.items()))))
        for group, reason in [(1, "ambiguous approaches"), (2, "competing groups")]:
            other = BAR.copy()
            other[6], other[9] = group, 11
            result = run_match({1: [12, 2]}, [BAR, other])
            self.assertEqual([r["reason"] for r in result["quarantine"]], [reason]*2)
            self.assertFalse(result["candidates"])

    def test_special_and_non_signals(self):
        pair = BAR + [12, 2]
        pair[10] = 25
        bars = [BAR[:5]+[kind]+BAR[6:] for kind in (1, 2)] + [pair, BAR]
        result = run_match({1: [12, 2]}, bars)
        self.assertEqual([r["index"] for r in result["quarantine"]], [2, 3])
        self.assertFalse(result["candidates"])

    def test_missing_context(self):
        for index, value in [(0, 30), (6, 0), (8, -1), (9, 12)]:
            bar = BAR.copy()
            bar[index] = value
            self.assertFalse(run_match({1: [bar[0]+12, 2]}, [bar])["candidates"])

    def test_digest(self):
        with self.assertRaises(ValueError):
            poles.landbase(b"", {})


if __name__ == "__main__":
    unittest.main()
