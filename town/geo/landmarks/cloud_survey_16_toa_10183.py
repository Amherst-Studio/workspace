"""Fearing Street commercial block with Campus Pizza.

MEASURED: broad sloping main deck, northwestern and south low roofs, rooftop
unit and changes in grade around the recorded footprint.
FOUND: light roof and eastern paved court in MassGIS 2025; public map locates
Campus Pizza in this block.
INVENTED: exact tenant bays, cladding, storefront and service door details.
"""

import os
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bx, face, lamp, turned, uv, wall

NAME = 'cloud_survey_16_toa_10183'
IDS = ['toa-10183']
ANGLE = 18.72
WALL = '#a19581'
CANOPY = '#5e5041'
FRAME = '#59554d'
ROOF = '#e2ded6'


def main_height(u, v):
    return 6.80 - .041 * u + .003 * v


def low_height(u, v):
    return 3.83 if v < -13 else 3.51


def draw(mesh, record, lod, pieces):
    outline = Polygon(uv(record['ring'], ANGLE))
    high = outline.intersection(box(-80, -16.62, 80, 80))
    high = high.difference(box(-80, 5.45, -1.42, 80))
    south = outline.intersection(box(-80, -80, 80, -16.62))
    northwest = outline.intersection(box(-80, 5.45, -1.42, 80))
    for part, height, is_high in ((high, main_height, True),
                                  (south, low_height, False),
                                  (northwest, low_height, False)):
        pts = list(orient(part).exterior.coords)[:-1]
        mesh.poly([(x, y, height(x, y)) for x, y in pts], 'roof_membrane', ROOF)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            outer = outline.boundary.distance(mid) < .015
            if not outer and not is_high:
                continue
            za, zb = height(*a), height(*b)
            z = min(za, zb)
            foot = -1.32 if outer else low_height(mid.x, mid.y)
            east = a[1] < b[1] and mid.x > 0
            west = a[1] > b[1] and mid.x < 0

            def elevation(f, length):
                openings = []
                ground = max(1.10, min(1.96, 1.62 - .031 * mid.y)) if east else .08
                if outer and east and length > 7 and z > ground + 2.15:
                    count = max(1, round(length / 6))
                    for i, x in enumerate(bays(length, count, .16)):
                        if i % 2 == 0:
                            openings.append(W(x - 1.4, 1.12, ground, ground + 2.1,
                                              door=True, sill=False, frame=FRAME,
                                              leaf='#494640', head=None))
                            if not lod:
                                bx(f, x - 2.08, x - .72, 0, .76, ground - .42, ground,
                                   '#a7a298', 'concrete', 'b')
                            openings.append(W(x + .95, 2.50, ground + .52, ground + 2.1,
                                              bars=(1, 0), frame=FRAME, head=None))
                        else:
                            openings.append(W(x, 3.8, ground + .55, ground + 2.1,
                                              bars=(2, 0), frame=FRAME, head=None))
                    if not lod and z > ground + 2.6:
                        bx(f, .14, length - .14, 0, .62, ground + 2.33, ground + 2.59,
                           CANOPY, 'metal_panel')
                if outer and west and length > 7:
                    for x in bays(length, max(1, round(length / 8)), .3):
                        openings.append(W(x, 1.23, .98, 2.54, bars=(1, 1),
                                          frame=FRAME, head=None))
                if outer and length > 6 and not east and not west and z > 3:
                    openings.append(W(length * .65, 1.15, .05, 2.15,
                                      door=True, head=None, frame=FRAME))
                    if not lod:
                        lamp(f, length * .65 + .62, 2.46)
                wall(f, length, foot, z, WALL, openings, lod, 'block')
                if abs(za - zb) > .005:
                    top = (0, 0, za) if za > zb else (length, 0, zb)
                    f.poly([(0, 0, z), (length, 0, z), top], 'block', WALL)

            face(mesh, a, b, elevation)
    for x, y, w, d, top in ((.15, 1.1, 2.30, 6.92, 9.05),
                             (-4.6, -15.55, 1.70, 1.04, 8.55)):
        mesh.box(x-w/2, x+w/2, y-d/2, y+d/2, 6.64, top,
                 'metal_panel', '#a7a7a0', 'd')


draw.angle = ANGLE
build = turned(draw)
