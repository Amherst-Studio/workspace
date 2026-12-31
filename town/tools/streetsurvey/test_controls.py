"""Synthetic fixtures only. Run python -B test_controls.py."""
import unittest

from controls import audit


class Controls(unittest.TestCase):
    def setUp(self):
        self.roads = [["A", 1, [-10, 0, 0, 0, 10, 0]], ["B", 1, [0, 10, 0, 0]]]
        self.tag = dict(highway="stop", direction="forward")
        self.s = dict(origin="fixture", controlsDate=None, tags={"2": {"oneway": "-1"}},
                      wayIds=[1, 2], points=[[7, 0, 0, self.tag]])
        self.bar = [-4, 0, 1, 0, 3, 1, 0, 0, 0, 7, 2, 0, 4]
        self.rules = dict(bars=[self.bar], signs=[[1, 0, 1, 0, 0, 1, "A", "C"]])
        self.geo = dict(type="FeatureCollection", features=[])

    def report(self):
        return audit(self.roads, self.s, [[5, -2, 4]], self.rules, self.geo)

    def test_direction_and_oneway(self):
        r = self.report()
        self.assertEqual(r["counts"]["actions"], {"matched": 1})
        self.assertEqual(r["counts"]["labelReviews"], 1)
        self.assertEqual(r["modeledHardware"][0]["postOffsetM"], 0)
        self.bar[2] = -1
        r = self.report()
        self.assertIn("check road/direction", r["bars"][0]["review"])
        self.assertEqual(r["approaches"][0]["action"], "check missing")

    def test_yield(self):
        self.tag["highway"] = "give_way"
        self.assertEqual(self.report()["approaches"][0]["action"], "check replacement")
        self.bar[5] = 2
        self.bar.extend([1, -4])
        self.assertEqual(self.report()["modeledHardware"][1]["role"], "secondary")

    def test_unknown(self):
        del self.tag["direction"]
        self.assertEqual(self.report()["counts"]["actions"], {"unresolved": 2})
        self.s["points"].clear()
        self.assertFalse(self.report()["approaches"])

    def test_wrong_source(self):
        self.bar[9] = 99
        r = self.report()
        self.assertEqual(r["approaches"][0]["action"], "check source/cluster")
        self.assertIn("unknown source", r["bars"][0]["review"])

    def test_allway(self):
        self.tag["stop"] = "all"
        self.assertIn("missing all-way plaque", self.report()["bars"][0]["review"])

    def test_sites(self):
        self.geo["features"].append(dict(id=8, properties={},
                                         geometry=dict(type="Point", coordinates=[-72.515, 42.39])))
        self.assertTrue(self.report()["massdot"][0]["review"])
        self.tag.update(highway="traffic_signals", traffic_signals="cyclist_crossing")
        self.bar[5:7] = [3, 1]
        self.bar.extend([3, 4])
        r = self.report()
        self.assertEqual(r["massdot"][0]["barOffsetM"], 4)
        self.assertEqual(r["approaches"][0]["action"], "unresolved")
        self.assertEqual(r["modeledHardware"][1]["role"], "mesh anchor")

    def test_internal(self):
        self.roads[0][2] = [-10, 0, 0, 0]
        self.tag.update(highway="traffic_signals")
        self.s["points"].append([8, -10, 0, self.tag])
        self.bar[5:7] = [3, 1]
        self.bar.extend([3, 4])
        self.rules["bars"].append(self.bar[:9]+[8]+self.bar[10:])
        self.assertEqual(self.report()["approaches"][0]["action"], "check internal bar")


if __name__ == "__main__":
    unittest.main()
