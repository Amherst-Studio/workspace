from pathlib import Path
import struct
import tempfile
import unittest
from world_release import compare, REQUIRED, ROAD_FILES


class PackedWorld(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.staged,self.player,self.roads = (root/p for p in ('source','player','roads'))
        for folder, names in ((self.staged,REQUIRED),(self.player,REQUIRED),(self.roads,ROAD_FILES)):
            for name in names:
                f = folder/name
                f.parent.mkdir(parents=True,exist_ok=True)
                f.write_text(name)
        for folder in (self.staged,self.player):
            (folder/'groundedge.bin').write_bytes(struct.pack('<qq',len('fabric.bin'),len('ground.bin')))
        self.expected = root/'expected'
        self.expected.write_text('rural.json')

    def verify(self):
        return compare(self.staged,self.player,self.expected,self.roads)

    def test_stream(self):
        (self.staged/'world.bin.meta').write_text('editor')
        self.assertEqual(set(self.verify()),set(REQUIRED))
        (self.player/'world.bin').write_text('changed')
        with self.assertRaisesRegex(ValueError,'bytes differ'):
            self.verify()

    def test_reference(self):
        self.expected.write_text('wrong')
        with self.assertRaisesRegex(ValueError,'rural revision'):
            self.verify()

    def test_stale_stage(self):
        (self.roads/'paintfix.bin').write_text('wrong')
        with self.assertRaisesRegex(ValueError,'road stage'):
            self.verify()

    def test_missing(self):
        (self.player/'fabric.bin').unlink()
        with self.assertRaisesRegex(ValueError,'Incomplete'):
            self.verify()

    def test_stale_edges_in_both_folders(self):
        for name in ('fabric.bin','ground.bin'):
            for folder in (self.staged,self.player):
                (folder/name).write_text('old')
            with self.assertRaisesRegex(ValueError,name):
                self.verify()
            for folder in (self.staged,self.player):
                (folder/name).write_text(name)

    def test_alias(self):
        with self.assertRaisesRegex(ValueError,'distinct'):
            compare(self.staged,self.staged,self.expected)
