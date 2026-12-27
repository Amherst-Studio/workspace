"""Converted North Amherst house with a long uphill-to-downhill sequence.

MEASURED: east main house with two cross-gables, center ridge, low link and gabled west wing.
FOUND: the 2025 aerial shows the standing masses and the southeast paved approach.
INFERRED: warm clapboard, contrasting wood trim and double-hung windows.
MADE UP: exact sash layout, door colors and service fittings.
"""
import math
import sys
from pathlib import Path

from shapely import box, orient_polygons
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import keep_below, panel, shell
from old_campus_common import Mesh, W, bays, bx, face, uv, wall

NAME = 'cloud_survey_34_toa_5077'
IDS = ['toa-5077']
PALE = '#c5bca9'
ANNEX = '#a6a797'
TRIM = '#e2ddd0'
ROOF = '#797a72'
STONE = '#91897a'


def facade(model, start, end, h0, h1, lod):
    xmid = (start[0]+end[0])/2
    south = end[0]-start[0] > 2*abs(end[1]-start[1])
    east = min(start[0], end[0]) > 17.7
    color = PALE if xmid > -.3 else ANNEX
    grade = -.15 if xmid > 0 else -.68 if xmid > -9 else -1.20

    def draw(m, length):
        eave = min(h0, h1)
        ops, doors = [], []
        if east and length > 4.0:
            doors.append(length*.46)
        if south and length > 4.0 and -5 < xmid < 14:
            doors.append(length*.43)
        for x in doors:
            ops.append(W(x, 1.03, grade+.22, grade+2.32, door=True,
                         leaf='#686b56', frame=TRIM, depth=.21, head=None))
        if length > 2.2:
            count = max(1, round(length/2.9))
            for x in bays(length, count, .22):
                if eave > grade+2.54 and all(abs(x-d) > 1.19 for d in doors):
                    ops.append(W(x, .96, grade+.94, grade+2.28, frame=TRIM,
                                 depth=.14, head=None, bars=(0, 1)))
                if eave > 4.95 and not east:
                    ops.append(W(x, .93, 3.40, 4.78, frame=TRIM,
                                 depth=.14, head=None, bars=(0, 1)))
        plinth = min(grade+.19, -.07)
        wall(m, length, -1.46, plinth, STONE, lod=lod, slot='stone')
        wall(m, length, plinth, eave, color, ops, lod, 'clapboard')
        panel(m, [(0, 0, eave), (length, 0, eave), (length, 0, h1), (0, 0, h0)],
              'clapboard', color)
        if length > 3.0 and abs(h0-h1) < .12:
            m.poly([(0, -.34, h0-.15), (length, -.34, h1-.15),
                    (length, 0, h1), (0, 0, h0)], 'roof_asphalt', ROOF)
            bx(m, 0, length, .30, .34, eave-.28, eave-.15, TRIM, 'wood', '')
        if not lod:
            for x in doors:
                base = grade+.22
                bx(m, x-.76, x+.76, 0, .57, grade-.10, base, STONE, 'stone', '')
                bx(m, x-.79, x+.79, .55, .82, grade-.12, base-.14, STONE, 'stone', '')
                a, b = x-.77, x+.77
                m.poly([(a, -.72, base+2.23), (b, -.72, base+2.23),
                        (b, 0, base+2.49), (a, 0, base+2.49)], 'roof_asphalt', ROOF)
                bx(m, a, b, .68, .72, base+2.10, base+2.23, TRIM, 'wood', '')

    face(model, start, end, draw)


def build(record, lod, mesh, pieces):
    angle = 11.6
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    model = Mesh()
    main = box(5.55, -14, 16.6, 12)
    main_planes = [(0, .54, 7.81), (0, -.44, 10.40)]
    cross_planes = [(.66, 0, 2.88), (-.64, 0, 13.75)]
    ridge = (10.40 - 7.81) / .98
    cross = []
    for lo, hi in ((-4, 2.25), (3.85, 7.75)):
        for plane, slab in zip(main_planes, (box(5.55, -14, 16.6, ridge),
                                              box(5.55, ridge, 16.6, 12))):
            area = box(5.72, lo, 11.19, hi).intersection(slab)
            for a, b, c in cross_planes:
                area = keep_below(area, plane[0]-a, plane[1]-b, plane[2]-c)
            if not area.is_empty:
                cross.append(area)
    cross_gables = unary_union(cross)
    cells = [
        (box(-22, -14, -4.4, .57), [(0, .68, 10.18), (0, -.65, 4.72)]),
        (box(-22, .57, -4.4, 12), [(0, .44, 4.35), (0, -.40, 7.11)]),
        (box(-4.4, -14, 5.55, 12), [(0, .55, 6.92), (0, -.39, 9.89)]),
        (main.difference(cross_gables), main_planes),
        (cross_gables, cross_planes),
        (box(16.6, -14, 24, 12), [(0, .015, 4.55)]),
    ]
    shell(model, ring, cells, facade, ROOF, PALE, lod, exact_walls=True)
    mesh.add(model, yaw=math.radians(angle))
