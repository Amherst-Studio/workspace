"""The height of the game's ground, as WorldData.Height and FabricBuilding.Datum compute it, so that steps can
reach the yard and wall-foot pieces can sit on it. survey.bin and grading.bin only: the few hand-graded places
(college banks, mill, inlet, reservoir shores) are not read."""
import math, struct
import numpy as np
import ground as GR

_d = None


def _load():
    global _d
    if _d is None:
        survey = np.fromfile(GR.STREAM + 'survey.bin', np.int16).reshape(-1, 5500)
        grading = {}
        with open(GR.STREAM + 'grading.bin', 'rb') as f:
            while head := f.read(4):
                grading[struct.unpack('<i', head)[0]] = np.frombuffer(f.read(48 * 48 * 2), np.int16).reshape(48, 48)
        _d = survey, grading
    return _d


def _vertex(i, j):
    h, grading = _load()
    k, r = i >> 1, j >> 1
    a, b = int(h[r, k]), int(h[r + 1, k])
    if i & 1:
        a, b = a + int(h[r, k + 1]), b + int(h[r + 1, k + 1])
    else:
        a, b = a * 2, b * 2
    patch = grading.get(i // 48 + j // 48 * 256)
    return (a + b if j & 1 else a * 2) * .0125 - 95 + (0 if patch is None else int(patch[j % 48, i % 48]) * .001)


def height(x, south):
    """Metres, at a point of the game map."""
    u = min(max((x + 10800) / 3, 0), 10997.99)
    v = min(max((south + 9300) / 3, 0), 7797.99)
    i, j = int(u), int(v)
    u, v = u - i, v - j
    a, b = _vertex(i + 1, j), _vertex(i, j + 1)
    if u + v <= 1:
        return a * u + b * v + _vertex(i, j) * (1 - u - v)
    return a * (1 - v) + b * (1 - u) + _vertex(i + 1, j + 1) * (u + v - 1)


def datum(origin, ring):
    """The height a building's shell stands on: its z = 0. `ring` in record metres (x east, y north)."""
    pts = [(origin[0] + x, origin[1] - y) for x, y in ring]
    hs = []
    for i, p in enumerate(pts):
        q = pts[i - 1]
        hs += [height(*p), height((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)]
    low, high = min(hs), max(hs)
    mean = sum(hs) / len(hs)
    return min(mean + (high - mean) * .6, low + 1.35)


def around(origin, ring):
    """(x, y north) local to the record -> ground height relative to its datum."""
    z0 = datum(origin, ring)
    return lambda x, y: height(origin[0] + float(x), origin[1] - float(y)) - z0
