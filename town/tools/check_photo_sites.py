"""Read back the five shoreline/campus landmarks at both distances after packing.

Run with Python 3 and numpy, passing the staged StreamingAssets/Amherst folder.
The other two sites use tools' check-house.mjs and check-district.mjs.
"""
import argparse
import json
from pathlib import Path
import struct

import numpy as np

from check_terrain_pack import CELL, inflate, triangles

MODELS = Path(__file__).resolve().parents[1]/'geo/out/landmarks'
IDS = ('toa-3587', 'toa-3592', 'toa-3606', 'toa-3610', 'atkins-gatehouse')


def check(stream):
    targets = {}
    for name in IDS:
        with np.load(MODELS/(name+'.npz')) as model:
            meta = json.loads(str(model['meta']))
            targets[tuple(round(x, 2) for x in meta['origin'])] = (
                name, np.array(meta['ring'])*[1, -1],
                tuple(len(model['pos'+str(i)])//3 for i in (0, 1)))
    with (stream/'fabric.bin').open('rb') as f:
        magic, version, colors = struct.unpack('<4sII', f.read(12))
        if magic != b'FAB1' or version != 1:
            raise ValueError('Wrong building format')
        f.seek(colors*3, 1)
        for _ in range(f.read(1)[0]):
            f.seek(f.read(1)[0]+4, 1)
        f.seek(96, 1)
        n, cells, packed, size = struct.unpack('<4I', f.read(16))
        data = inflate(f, packed, size)
        at, pending = 0, {}
        for i in range(n):
            x, z, count = struct.unpack_from('<ffH', data, at)
            at += 10
            ring = np.frombuffer(data, '<f4', count*2, at).reshape(-1, 2)
            at += count*8
            anchors = data[at]
            at += 1+anchors*8
            key = round(x, 2), round(z, 2)
            if key in targets:
                name, expected, sizes = targets[key]
                if not np.array_equal(ring, expected.astype('<f4')):
                    raise ValueError('Wrong footprint for '+name)
                if name == 'atkins-gatehouse' and anchors:
                    raise ValueError('Gatehouse must not suppress an existing model')
                pending[i] = name, sizes
        if len(pending) != len(IDS) or {v[0] for v in pending.values()} != set(IDS):
            raise ValueError('Missing or duplicate landmark')
        for _, _, first, count, *blobs in CELL.iter_unpack(data[at:at+cells*CELL.size]):
            for i in list(pending):
                if first <= i < first+count:
                    name, sizes = pending.pop(i)
                    actual = tuple(triangles(f, *blobs[k:k+3], i-first) for k in (0, 3))
                    if sizes != actual:
                        raise ValueError(f'{name} expected {sizes}, found {actual}')
                    print(name, actual)
        if pending:
            raise ValueError('Unassigned landmark')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stream', type=Path)
    check(parser.parse_args().stream)
