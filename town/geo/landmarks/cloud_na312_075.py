"""South court long range with a projecting central entry.
MEASURED USGS 18TXN699702, six offset ridges and five changes of depth.
FOUND Complex exterior palette and paired doors https://www.thesocialamherst.com/gallery/
INFERRED Court side entries. MADE UP fenestration, pipes, rear doors and lights.
"""
import math
from pathlib import Path
from kit import module
from mesh import Mesh

detail = module(str(Path(__file__).with_name('cloud_na312_065.py')))
NAME = 'cloud_na312_075'
IDS = ['na312-075']
BRICK = '#865b42'
SIDING = '#a3acaf'
SLATE = '#626867'
LIGHT = '#b6b7ae'


def hood(w, x, lod, colour):
    """Paired recessed blue leaves under a three-sided skirt as in the gallery."""
    a, b = x-1.48, x+1.48
    h = 2.48
    w.box(a, b, -1.13, .015, h-.14, h, 'metal', '#51473d')
    p, q = (a, -1.13, h), (b, -1.13, h)
    u, v = (x-.83, 0, 4.45), (x+.83, 0, 4.45)
    w.poly([p, q, v, u], 'roof_asphalt', colour)
    w.poly([(a, 0, h), p, u], 'roof_asphalt', colour)
    w.poly([q, (b, 0, h), v], 'roof_asphalt', colour)
    if not lod:
        for dx in (-1.26, 1.26):
            w.box(x+dx-.07, x+dx+.07, -.22, .01, 1.8, 2.14, 'metal', '#483c32')
            w.box(x+dx-.05, x+dx+.05, -.23, -.21, 1.88, 2.06, 'paint', '#f2dbb2')
        for dx in (-.55, .55):
            for z in (.62, 1.61):
                w.box(x+dx-.3, x+dx+.3, .09, .145, z-.31, z+.31, 'wood', '#354861')


def elevation(m, lod, finish, windows=(), pairs=(), garden=(), service=False, roof=LIGHT):
    def wall(a, b, high):
        length = math.dist(a, b)
        w = Mesh()
        holes = []
        for x in windows:
            for z in (.82, min(3.41, high-1.24)):
                holes.append((x-.85, x+.85, z, z+1.07, '#435259'))
        for x in pairs:
            for dx in (-.55, .55):
                holes.append((x+dx-.47, x+dx+.47, .13, 2.23, '#2b405d'))
            hood(w, x, lod, roof)
        for x in garden:
            holes.append((x-.5, x+.5, .12, 2.22, '#584b40'))
            holes.append((x-.59, x+.59, 3.39, 4.41, '#48575b'))
        detail.pierce(w, length, high, 'clapboard' if finish == SIDING else 'brick',
                      finish, holes, lod)
        if not lod and length > 3:
            w.box(.09, .18, -.105, .01, .16, high, 'metal', '#60564b')
            w.box(0, length, -.106, .026, high-.075, high+.024, 'metal', '#554c41')
            if service:
                w.box(.33, .7, -.19, 0, .92, 1.42, 'metal', '#767770')
                w.box(.46, .53, -.11, -.02, .05, .92, 'metal', '#65645e')
        m.add(w, (*a, 0), math.atan2(*(b-a)[::-1]))
    return wall


def pitch(m, lod, ring, indices, ridge, drift, height, roof, facades):
    pts = [ring[i] for i in indices]
    walls = dict(trim=SIDING, fascia='#564939')
    for j, i in enumerate(indices):
        end = indices[(j+1) % len(indices)]
        # At a shorter end ridge a seam meets an extra point on a long wall.
        if end == (i+1) % len(ring) or (i, end) in facades.get("split", ()):
            walls[j] = facades.get(i, elevation(m, lod, BRICK))
    detail.gable(m, pts, lambda p: p[1]-ridge-drift*p[0], height, .41, roof, walls, lod)


def build(b, lod, m, pieces):
    r = detail.frame(b, 12.8)
    r = list(r)
    r.append(r[0]+(r[1]-r[0]) * .237)  # short end ridge
    h = Mesh()
    def side(material, windows=(), doors=(), rear=()):
        return elevation(h, lod, material, windows, doors, rear, bool(rear), SLATE)

    faces = {
        "split": [(26, 1), (0, 26), (25, 0)], 0: side(SIDING, doors=[1.7]),
        26: side(BRICK, [2, 5.6], [9.5]), 2: side(SIDING, [2.1, 5.4], [8.3]),
        4: side(BRICK, [2, 5.7]), 6: side(SIDING, doors=[2.1]),
        8: side(BRICK, [2.4, 6.6]), 10: side(SIDING, [4.1, 6.7], [1.63]),
        12: side(BRICK, [4.6, 8.2, 15.9], [1.8, 12.8]), 13: side(SIDING, [3, 8]),
        14: side(BRICK, [2, 6, 10], rear=[4, 12.7]),
        16: side(SIDING, [2, 5.8, 9.4], rear=[3.9, 7.7]),
        18: side(BRICK, [2, 6, 10, 14, 18], rear=[4, 8, 12, 16]),
        20: side(SIDING, [2.2, 5.4, 9], rear=[3.8, 7.2]),
        22: side(BRICK, [2, 5.8, 9.3], rear=[3.8, 7.6]),
        25: side(SIDING, [2.5, 6.7])}
    for wing, ridge, z in [
            ([14,15,12,13], -.78, 7.4), ([15,16,17,18,9,10,11,12], -2.7, 7.37),
            ([18,19,4,5,6,7,8,9], -.9, 7.4), ([19,20,21,22,1,2,3,4], -2.75, 7.38),
            ([22,23,24,26,1], -1.04, 7.36), ([24,25,0,26], -.1, 7.0)]:
        pitch(h, lod, r, wing, ridge+.72, .016, z, SLATE, faces)
    m.add(h, yaw=math.radians(12.8))
