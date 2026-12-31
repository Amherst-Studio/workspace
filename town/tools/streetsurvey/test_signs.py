"""Synthetic fixtures for signs.py. No fixture represents a surveyed site."""
import unittest

from signs import audit


class SignTests(unittest.TestCase):
    def setUp(self):
        self.roads = [["A", 1, [0, 0, 50, 0]], ["B", 1, [0, 0, 0, 50]]]
        self.survey = {"wayIds": [101, 102]}
        self.rules = dict(signs=[[6, 6, 1, 0, 0, 1, "A", "B"]],
                          bars=[], marker=[], oneWay=[])
        self.posts = [[7, 7, 6]]
        self.walks = []

    def fit(self, key="signs"):
        return audit(self.rules, self.roads, self.survey, self.posts, self.walks)[key][0]

    def test_corner(self):
        entry = self.fit()
        self.assertEqual(entry["proposed"], [7, 6])
        self.assertEqual(entry["checks"]["wayIds"], [101, 102])
        self.assertEqual(entry["errorM"], 1)
        for field, value in [(7, "C"), (2, 0)]:
            row = self.rules["signs"][0]
            old, row[field] = row[field], value
            self.assertIsNone(self.fit()["proposed"])
            row[field] = old

    def test_preserve_and_reserve(self):
        self.rules["streetSurvey"] = dict(baseCount=0, fits=[[7, 0, 0]])
        self.rules["marker"] = [[9, 6, 1, 0, 30]]
        self.assertEqual(self.fit()["proposed"], [6, 6])
        self.assertIsNone(self.fit("marker")["fid"])
        self.rules["streetSurvey"]["baseCount"] = 1
        with self.assertRaises(ValueError):
            self.fit()

    def test_collisions(self):
        self.posts.append([8, 6, 7])
        self.assertTrue(self.fit()["checks"]["ambiguousPost"])
        self.posts.pop()
        self.rules["marker"] = [[7, 6, 1, 0, 30]]
        self.assertTrue(self.fit()["checks"]["duplicate"])
        self.assertIsNone(self.fit("marker")["proposed"])
        self.posts.clear()
        self.assertEqual(self.fit()["status"], "unknown")

    def test_clearance(self):
        self.walks = [[1, [[6, 5], [8, 5], [8, 7], [6, 7]], []]]
        self.assertTrue(self.fit()["checks"]["sidewalkConflict"])
        self.assertIsNone(self.fit()["proposed"])
        self.posts = [[7, 4, 6]]
        self.assertTrue(self.fit()["checks"]["roadConflict"])

    def test_regulatory(self):
        self.rules["signs"] = []
        row = [0, 8, 1, 0, 2, 1, 0, 0, 0, 88, 7, 0, 2]
        self.rules["bars"] = [row]
        self.posts = [[7, 7, 9]]
        self.assertEqual(self.fit("bars")["original"], [7, 10])
        self.assertEqual(self.fit("bars")["status"], "suggestion")
        row.extend([14, 12])
        for row[5] in (2, 3):
            self.assertEqual(self.fit("bars")["companion"], [14, 12])
            self.assertIsNone(self.fit("bars")["proposed"])

    def test_arrow(self):
        self.rules["signs"] = []
        self.rules["oneWay"] = [[6, 6, 1, 0, 3, 1]]
        self.survey["tags"] = {"102": {"oneway": "yes"}}
        self.assertEqual(self.fit("oneWay")["fid"], 7)
        self.rules["oneWay"][0][4] = 4
        self.assertIsNone(self.fit("oneWay")["proposed"])


if __name__ == "__main__":
    unittest.main()
