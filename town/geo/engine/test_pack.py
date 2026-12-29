"""Regression checks for the wall bases seen above downhill terrain."""
import unittest
from unittest.mock import patch

import numpy as np

import pack


def course(z, material, normal=-1):
    return dict(pos=np.array([[1, 2, z], [1, 2, z], [2, 1, z+.16], [3, 0, 4.]]),
                nrm=np.array([[1, 0, 0], [0, 0, normal], [1, 0, 0], [1, 0, 0]]),
                uv=np.zeros((4, 2)), slot=np.full(4, pack.SLOTS.index(material)))


class StreetBases(unittest.TestCase):
    def seat(self, key, lods, protected=None):
        meta = dict(seat=1., pieces=[['door', 2, 3, .25, 0]])
        with patch.object(pack, 'seat', return_value=dict(low=-1.35)):
            pack.raise_to_street(dict(id=key, protected=protected), meta, lods, None)
        self.assertEqual(meta['pieces'], [['door', 2, 3, 1.25, 0]])

    def test_only_bottom_moves_and_wall_texture_continues(self):
        for key, (z, material) in pack.SHALLOW_BASES.items():
            with self.subTest(key=key):
                lods = [course(z, material) for _ in range(2)]
                self.seat(key, lods)
                for lod in lods:
                    np.testing.assert_allclose(lod['pos'][:, 2], [-1.65, -1.65, z+1.16, 5])
                    np.testing.assert_array_equal(lod['pos'][:, :2], [[1, 2], [1, 2], [2, 1], [3, 0]])
                    np.testing.assert_allclose(lod['uv'][:, 1], [-2.65-z, 0, 0, 0])

    def test_unreviewed_or_changed_base_keeps_its_shape(self):
        key = 'toa-15398'
        for name, protected, lod in [
            ('other', None, course(-.45, 'concrete')),
            (key, 'original', course(-.45, 'concrete')),
            (key, None, course(-.35, 'concrete')),
            (key, None, course(-.45, 'wood')),
            (key, None, course(-.45, 'concrete', 1)),
        ]:
            expected = lod['pos'] + [0, 0, 1]
            self.seat(name, [lod], protected)
            np.testing.assert_allclose(lod['pos'], expected)
            np.testing.assert_array_equal(lod['uv'], 0)

    def test_deep_foundation_retains_original_band(self):
        lod = course(-1.2, 'concrete')
        self.seat('other', [lod])
        np.testing.assert_allclose(lod['pos'][:, 2], [-1.65, -1.65, -1.65, 5])


if __name__ == '__main__':
    unittest.main()
