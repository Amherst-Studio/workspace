"""Focused tests for the protected site LiDAR audit."""

import base64
import hashlib
import struct
import unittest
import zlib

import numpy as np

from check_site_10484 import (decode_sample, distance_to_roads, fit_scan,
                              roof_height, site, validate_fit)


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record, cls.home, _ = site()

    def test_anchor_and_protection(self):
        self.assertTrue(self.record["protected"])
        self.assertEqual(self.record["game"], [[self.home["x"], self.home["z"]]])
        self.assertEqual(self.home["styleId"], 1406)
        self.assertNotEqual(self.record["origin"], self.record["game"][0])
        self.assertEqual(len(self.record["decks"]), 1)

    def test_decoder(self):
        raw = struct.pack("<hhhBB", -50, 75, -100, 2, 1)
        packed = base64.b64encode(zlib.compress(raw))
        digest = hashlib.sha256(raw).hexdigest()
        points = decode_sample(packed, digest, 1)
        self.assertEqual(tuple(points[0]), (-50, 75, -100, 2, 1))
        for bad, sha, count in ((packed, "0" * 64, 1), (packed, digest, 2),
                                (packed[:-4], digest, 1),
                                (base64.b64encode(zlib.compress(raw) + b"x"), digest, 1)):
            with self.assertRaises(ValueError):
                decode_sample(bad, sha, count)

    def test_public_centerline_includes_class_zero_and_excludes_paths(self):
        roads = [("", -1, [0, 0, 1, 0]), ("", 0, [0, 3, 1, 3])]
        self.assertEqual(distance_to_roads([[.5, 0]], roads), [3.])

    def test_registration_rejects_missing_or_shifted_ridges(self):
        ridges = [{"height_at_along_zero_m": part[6],
                   "cross_at_along_zero_m": part[5]} for part in self.home["parts"][:2]]
        validate_fit(self.home, {"ridges": ridges})
        for bad in (None, dict(ridges[1], height_at_along_zero_m=0),
                    dict(ridges[1], cross_at_along_zero_m=0)):
            with self.assertRaises(ValueError):
                validate_fit(self.home, {"ridges": [ridges[0], bad]})

    def test_ridge_fit_with_record_offset_and_contamination(self):
        home = self.home
        part = home["parts"][0]
        across = np.r_[np.linspace(-4.6, -1.8, 13), np.linspace(-.8, 3.8, 13)]
        along = np.resize([-1., .5, 1.5], len(across))
        height = roof_height(part, across, along)
        yaw = home["yaw"]
        c, s = np.cos(yaw), np.sin(yaw)
        anchor_offset = np.array([home["x"], home["z"]]) - self.record["origin"]
        xy = np.column_stack((across, along)) @ [[c, s], [-s, c]] + anchor_offset
        scan = np.column_stack((xy * [1, -1], height))
        vegetation = scan[[0]] + [0, 0, 1.5]
        filtered = scan[[0]] + [0, 0, .1]
        ground_xy = np.array([(e, n) for e in range(-3, 4) for n in range(-3, 4)])
        ground = np.column_stack((ground_xy, ground_xy @ [.05, -.02]))
        xyz = np.vstack((scan, vegetation, filtered, ground))
        classes = np.r_[np.ones(27), 5, np.full(len(ground), 2)]
        audit = fit_scan(self.record, home, xyz, classes, np.ones(len(xyz), dtype=bool))
        self.assertAlmostEqual(audit["ground"]["east_grade"], .05)
        self.assertAlmostEqual(audit["ground"]["north_grade"], -.02)
        self.assertAlmostEqual(audit["ridges"][0]["bearing_deg_mod_180"],
                               np.degrees(yaw) % 180)
        self.assertAlmostEqual(audit["ridges"][0]["height_at_along_zero_m"], 7.72)
        for i, slope in enumerate([.96, -.96]):
            result = audit["flanks"][i]
            self.assertEqual(result["n"], 13)
            self.assertEqual(result["candidates"], 14 if i == 0 else 13)
            self.assertAlmostEqual(result["slope"], slope)
            self.assertAlmostEqual(result["refit"]["median_abs_m"], 0)


if __name__ == "__main__":
    unittest.main()
