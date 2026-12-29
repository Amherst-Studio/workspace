"""Small tests for the read-only farm audit."""
import unittest

from field_review import WEST, NORTH, decision, layer, nearby, observations


class FieldReview(unittest.TestCase):
    def test_no_ambiguous_readings(self):
        row = dict(parcel='0',visual='R',bearing='0',edge='H')
        self.assertEqual(observations([row],1),{0:('R','0','H')})
        for bad in (dict(parcel='1'),dict(visual='U'),dict(bearing='180'),dict(edge='')):
            with self.assertRaises(ValueError):
                observations([dict(row,**bad)],1)
        with self.assertRaises(ValueError):
            observations([row,row],1)

    def test_masks_and_map_boundary(self):
        self.assertEqual(layer((184,162,80,6)),'cultivated')
        self.assertEqual(layer((184,162,80,8)),'pasture')
        self.assertEqual(layer((183,162,80,6)),'other')
        self.assertEqual(layer((146,155,80,12)),'other')
        def cover(x,z):
            self.assertGreaterEqual(x,WEST)
            self.assertGreaterEqual(z,NORTH)
            return 146,155,80,10
        self.assertEqual(nearby(cover,0,0),('woodland',317,317))
        self.assertEqual(nearby(cover,WEST,NORTH),('woodland',90,90))

    def test_candidate_preserves_prior_and_conflicts(self):
        base = dict(prior='',accepted='',visual='O',proposed='0')
        def check(**changes):
            return decision(dict(base,**changes),('R','179','N'),'cultivated',90,0)
        self.assertEqual(check()[1],'0')
        self.assertEqual(check(prior='90')[1],'')
        self.assertEqual(check(accepted='90')[1],'')
        self.assertEqual(check(visual='T')[1],'')
        self.assertEqual(check(proposed='20')[1],'')
        self.assertEqual(decision(base,('R','0','N'),'pasture',90,0)[1],'')

    def test_no_false_confirmations(self):
        row = dict(prior='0',accepted='',visual='R',proposed='')
        def check(*reading):
            return decision(row,reading,'cultivated',0,0)[2]
        self.assertEqual(check('R','179','N'),'keep')
        self.assertEqual(check('R','90','H'),'recheck-direction|inspect-woodland-gap')
        self.assertEqual(check('','',''),'await-review')
        self.assertEqual(check('U','','U'),'uncertain|uncertain-edge')
        self.assertEqual(check('R','0','U'),'uncertain-edge')


if __name__ == '__main__':
    unittest.main()
