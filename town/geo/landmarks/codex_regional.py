"""Regional wildlife offices, Hadley.
MEASURED  Three floors, 1992 record, 12.9 m decks, angled rooftop block to 15.9 m.
FOUND  Red brick, paired ribbon lights, narrow dark bands, recessed bays,
octagonal opening and gabled portal facing the pond
https://www.fws.gov/office/northeast-region-headquarters
Pale roof with panel arrays, MassGIS 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 9 is the photographed elevation. Panel fields simplified.
MADE UP  Other elevations, glazing divisions, exact setbacks and colours.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall, landing
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_regional'
IDS = ['ma-114246_901465']
from letters import sign

RED = '#af8e7b'
BAND = '#8a7570'
GLASS = '#496671'
BRONZE = '#675752'


def portal(f, c, lod):
    # The outer pediment is a brick screen with a dark octagonal light.
    for d in (.15, 2.9):
        p = [(c-3, -d, 4.33), (c+3, -d, 4.33), (c, -d, 7.35)]
        f.poly(p if d > 1 else p[::-1], 'brick', RED)
    for a, z, b, h in [(-3.15, 4.21, 0, 7.5), (0, 7.5, 3.15, 4.21)]:
        f.poly([(c+a, -3, z), (c+b, -3, h), (c+b, 0, h), (c+a, 0, z)], 'metal', BRONZE)
        f.poly([(c+a, -3, z-.18), (c+b, -3, h-.18), (c+b, -3, h), (c+a, -3, z)],
               'metal', BRONZE)
    for s in (-1, 1):
        x = c+s*2.61
        bx(f, x-.39, x+.39, 1.92, 2.88, -.6, 4.05, RED, 'brick', 'du')
        bx(f, x-.45, x+.45, 1.86, 2.96, 3.47, 3.65, BAND, 'stone', '')
    bx(f, c-3.07, c+3.07, 0, 2.89, 4.06, 4.35, BAND, 'metal_panel')
    bx(f, .18, 2*c-.18, 0, 1.43, 3.16, 3.77, '#938175', 'metal_panel')
    if lod:
        bx(f, c-3.4, c+3.4, 0, 3.45, -.8, .12, '#aea79b', 'concrete')
    else:
        landing(f, c, 3.4, 3.45)
        for x in (c-2.61, c+2.61):
            bx(f, x-.46, x+.46, 1.85, 2.95, .121, .41, '#8f7a69', 'stone', 'd')
            bx(f, x-.49, x+.49, 1.82, 2.98, .41, .49, '#b19b83', 'stone', 'd')
        for x in (c-1.24, c+1.24):
            bx(f, x-.051, x+.051, 0, .12, .12, 3.14, BRONZE, 'metal_panel')
        bx(f, c-2.13, c+2.13, 0, .16, 2.23, 2.34, BRONZE, 'metal_panel')
    for d, rad, color in [(2.97, .77, '#b1a79b'), (3.02, .61, '#273537')]:
        f.tube((c, -d+.06, 5.77), (c, -d, 5.77), rad, n=8, slot='paint', color=color)


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    for i, a in enumerate(r):
        def panel(f, length):
            c = length/2
            ops = []
            for level, z in enumerate((1, 5.22, 9.49)):
                if i == 9:
                    for k, x in enumerate(bays(length, 3)):
                        if level == 0 and k == 1:
                            ops.append(W(x, 2.3, .12, 2.22, door=True, leaf=BRONZE, glass='#67828b'))
                            ops.append(W(x, 2.3, 2.35, 3.11, bars=(1, 0), glass=GLASS,
                                         frame=BRONZE, head=None, sill=False))
                            for dx in (-1.72, 1.72):
                                ops.append(W(x+dx, .82, .23, 3.11, bars=(0, 2),
                                             glass=GLASS, frame=BRONZE, head=None, sill=False))
                        else:
                            ops.append(W(x, 3.24 if k else 3, z if level else .28,
                                         z+2.16 if level == 1 or k == 1 else z+1.61, bars=(2, int(k == 1)),
                                         sill=False, head=None, frame=BRONZE, glass=GLASS))
                elif i == 2 and level == 0:
                    ops.append(W(c, 2.1, .12, 2.22, door=True, leaf=BRONZE))
                else:
                    count = max(1, round(length/5.55))
                    for k, x in enumerate(bays(length, count)):
                        # Double-height setback beneath the corner lettering
                        # and at the matching end of the other wing.
                        if level < 2 and ((i == 7 and k == count-1) or (i == 11 and k == 0)):
                            if level == 0:
                                w = length/count - .72
                                ops.append(W(x, w, .02, 7.04, bars=(2, 0), depth=1.92,
                                             glass=GLASS, frame=BRONZE, head=None, sill=False))
                                for z, h in [(0, 1), (2.6, 5.22), (6.8, 7.04)]:
                                    q(f, x-w/2, x+w/2, z, h, -1.83, RED)
                                bx(f, x-.24, x+.24, -.48, .02, -.2, 7.04, RED, 'brick', 'du')
                            continue
                        if i in (5, 11) and k == 0 and level == 0:
                            ops.append(W(x, 1.14, .12, 2.22, door=True, leaf=BRONZE))
                            continue
                        w = length/count - (.63 if k % 2 == 0 else .39)
                        if i in (8, 10) and level == 1:
                            w *= .6
                        ops.append(W(x, w, z, z+1.58, bars=(2, 0), glass=GLASS, frame=BRONZE,
                                     head=None, sill=False, depth=.18))
            street_wall(f, length, -1.2, 13.18, shade(RED, .97+.015*(i%4)), ops, lod)
            if i == 9:
                portal(f, c, lod)
            if i == 2:
                bx(f, .06, length-.06, 0, 1.24, 3.02, 3.38, '#557a70', 'metal_panel')
            if i == 7 and not lod:
                sign(f, 'U.S. FISH AND', length-5.5, -.08, 8.39, .55, color='#f1f2f1')
                sign(f, 'WILDLIFE SERVICE', length-5.5, -.08, 7.58, .58, color='#f1f2f1')
            if not lod and i in (5, 11):
                lamp(f, length/round(length/5.55)/2, 2.61)
                downpipe(f, .16, 12.48)
        face(m, a, r[(i+1) % len(r)], panel)
    for z in (2.84, 7.08, 11.31):
        cornice(m, r, z, z+.16, .048, BAND, 'brick', skip={9})
    flat_roof(m, r, 12.9, 13.18, '#d0d1cb', lod, BRONZE)
    from mesh import Mesh
    pent = Mesh()
    pent.box(-5, 5, -1.85, 1.85, 12.88, 15.87, 'metal_panel', '#c4bfb1', 'd')
    pent.box(1.1, 4.95, -6.9, -1.85, 12.88, 15.85, 'metal_panel', '#c4bfb1', 'db')
    m.add(pent, at=(-10.9, 5.3, 0), yaw=-math.pi/4)
    for x, y in [(-18, -21), (-16, -17), (-16, -14), (-16, -10), (-3, 10), (-2, 14),
                 (-6, 7.5), (-.4, 10), (-16, 4), (-13, 3),
                 (12, 15), (14, 12), (14, 19.5), (18.5, 15), (18.5, 19.8), (25.5, 15), (25.5, 18)]:
        plant(m, x, y, 12.9, 2.7, 1.8, 1.49, lod)
    # The broad fields read as a single tint at distance.
    for a, b_, y, end in [(-26, -21, -37, 4), (-21, -12, -37, -26),
                          (-10, -3, -31, -5), (-4, 37, 22, 27), (6, 32, 3, 10),
                          (29, 37, 12, 22)]:
        rows = 1 if lod else round((end-y)/1.65)
        for k in range(rows):
            lo = y+(end-y)*k/rows
            hi = y+(end-y)*(k+1)/rows-.21
            if not lod:
                m.box(a+.12, b_-.12, lo+.14, hi-.14, 12.89, 13.07, 'metal', BAND, 'd')
            m.poly([(a, lo, 13.02), (b_, lo, 13.02), (b_, hi, 13.27), (a, hi, 13.27)],
                   'metal_panel', '#586571')


draw.angle = 8.07
build = turned(draw)
