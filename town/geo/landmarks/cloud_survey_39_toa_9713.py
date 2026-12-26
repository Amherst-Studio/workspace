"""Cross-gabled office near Main Street, with wings measured independently.

The north parking and south pedestrian routes come from MassGIS 2025.
White at the south gable edge and the gray roof are visible from above.
Opening rhythm and materials below the gable remain inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, wall

NAME = 'cloud_survey_39_toa_9713'
IDS = ['toa-9713']
ANGLE = -2.82
ROOF = '#7e7a73'
WALL = '#c6c0b3'
TRIM = '#dfddd5'
STONE = '#9e988e'
FRAME = '#716e65'


def edge(m, start, end, eave, lod, ops=(), peak=None):
    def draw_wall(f, length):
        wall(f, length, -.53, .03, STONE, lod=lod, slot='concrete')
        wall(f, length, .03, eave, WALL, ops, lod, 'clapboard')
        if peak:
            position, ridge = peak
            f.poly([(0, 0, eave), (length, 0, eave), (position, 0, ridge)],
                   'clapboard', WALL)
            profile = [(0, eave), peak, (length, eave)]
        else:
            profile = [(0, eave), (length, eave)]
        for (x, z), (u, v) in zip(profile, profile[1:]):
            f.poly([(x, -.03, z-.16), (u, -.03, v-.16), (u, -.03, v),
                    (x, -.03, z)], 'wood', TRIM)
        if not lod:
            for opening in ops:
                if opening.get('door'):
                    a, b = opening['x0'], opening['x1']
                    bx(f, a-.18, b+.18, 0, .45, -.20, .08, STONE, 'concrete', '')
                    bx(f, b+.12, b+.23, 0, .09, 1.91, 2.09, FRAME, 'metal', '')
    face(m, start, end, draw_wall)


def window(x, z0=.91, z1=2.33, width=1.42):
    return W(x, width, z0, z1, bars=(1, 0), head=None,
             depth=.17, frame=FRAME, glass='#394447')


def entry(x, width):
    return W(x, width, .08, 2.28, door=True, frame=FRAME,
             depth=.26, leaf=FRAME)


def main(m, lod):
    west, east, south, north = -6.80, 4.00, -7.69, 8.21
    middle, eave, ridge = -1.13, 5.89, 9.22
    m.poly([(west, south, eave), (middle, south, ridge),
            (middle, north, ridge), (west, north, eave)], 'roof_asphalt', ROOF)
    m.poly([(middle, south, ridge), (east, south, eave),
            (east, north, eave), (middle, north, ridge)], 'roof_asphalt', ROOF)
    for p, q, peak in [((west, south), (east, south), middle-west),
                       ((east, north), (west, north), east-middle)]:
        ops = [window(2.25), entry(5.4, 1.75), window(8.6)]
        ops.extend(window(x, 3.40, 4.78, 1.3) for x in (2.25, 5.4, 8.6))
        edge(m, p, q, eave, lod, ops, (peak, ridge))
    edge(m, (west, north), (west, south), eave, lod, [window(2.0), window(2.0, 3.40, 4.78)])
    edge(m, (east, south), (east, north), eave, lod, [window(1.42), window(8.0, 3.40, 4.78)])


def wing(m, lod, x0, x1, y0, y1, mid, eave, peak, west):
    m.poly([(x0, y0, eave), (x1, y0, eave), (x1, mid, peak),
            (x0, mid, peak)], 'roof_asphalt', ROOF)
    m.poly([(x0, mid, peak), (x1, mid, peak), (x1, y1, eave),
            (x0, y1, eave)], 'roof_asphalt', ROOF)
    centers = (1.55, 4.55) if west else (2, 4.9, 7.8)
    ops = [window(x, width=1.19) for x in centers]
    edge(m, (x0, y0), (x1, y0), eave, lod, ops)
    ops = [window(x, width=1.19) for x in centers]
    if not west:
        ops[0] = entry(centers[0], 1.13)
    edge(m, (x1, y1), (x0, y1), eave, lod, ops)
    if west:
        edge(m, (x0, y1), (x0, y0), eave, lod,
             [window(2), window(5.4), window(8.7)], (y1-mid, peak))
    else:
        edge(m, (x1, y0), (x1, y1), eave, lod,
             [window(2.1), window(5.15), window(8.4)], (mid-y0, peak))


def draw(m, record, lod, pieces):
    main(m, lod)
    wing(m, lod, -13.07, -6.80, -6.93, 3.92, -1.50, 2.94, 7.16, True)
    wing(m, lod, 4.00, 13.85, -4.64, 5.80, .65, 2.95, 7.11, False)


draw.angle = ANGLE
build = turned(draw)
