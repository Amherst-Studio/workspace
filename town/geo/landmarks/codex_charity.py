"""Hadley charity store.
MEASURED  1988 record. Shallow falls and five unit groups on a 4.8 to 5.4 m roof.
FOUND  Salvation Army label on the project map. Dark roof with east entrance
projection and north parking in 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Entry on edge 10 facing the walk. Edge 11 addresses the lot.
MADE UP  All facades, door positions, sign treatment and service fittings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv, wall)

NAME = 'codex_charity'
IDS = ['ma-112705_900956']
from letters import sign

BUFF = '#baaa92'
OXIDE = '#98383b'
TRIM = '#494a47'


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    # The old projection at the north was gone in the newer aerial.
    plan = r[2:12]
    for i, a in enumerate(plan, 2):
        def panel(f, length):
            c = length/2
            ops = []
            if i == 10:
                ops = [W(c, 2.14, .12, 2.22, door=True, leaf=TRIM),
                       W(c, 2.14, 2.36, 3.24, bars=(1, 0), head=None, sill=False)]
                for dx in (-2.53, 2.53):
                    ops.append(W(c+dx, 2.38, .38, 3.24, bars=(1, 1), frame=TRIM, head=None))
            if i == 11:
                for k, x in enumerate(bays(length, 9, .6)):
                    if k < 5:
                        ops.append(W(x, 4.62, .54, 3.26, bars=(3, 1), frame=TRIM, head=None))
                    elif k == 7:
                        ops.append(W(x, 1.9, .12, 2.22, door=True, leaf=TRIM))
            if i == 8:
                ops = [W(length-3.4-k*4.1, 3.65, .62, 3.28, bars=(2, 1),
                         frame=TRIM, head=None) for k in range(4)]
            if i in (4, 7):
                ops = [W(4.4, 1.09, .12, 2.22, door=True, leaf=TRIM)]
            wall(f, length, -1.2, 5.53, shade(BUFF, .96+.02*(i%4)), ops, lod, 'block')
            if i in (7, 11):
                x = c if i == 7 else 13.8
                bx(f, x-9.4, x+9.4, 0, .18, 3.64, 5.29, '#d5cbbb', 'paint')
                sign(f, 'SALVATION ARMY', x, -.2, 3.94, 1.03, color=OXIDE, lod=lod)
            if i == 10:
                bx(f, 0, length, 0, 1.38, 3.42, 3.66, OXIDE, 'metal_panel')
                bx(f, .12, length-.12, 0, 2.3, -.47, .12, '#a29d93', 'concrete')
            if i == 4:
                bx(f, 9, 13, 0, .15, .1, 3.76, TRIM, 'metal')
                q(f, 9.23, 12.77, .14, 3.56, .16, '#878781', 'metal_panel')
                if not lod:
                    for k in range(12):
                        q(f, 9.23, 12.77, .2+.27*k, .24+.27*k, .18, TRIM, 'metal')
                    louvre(f, 17, 2.2, 2.2, 3.2)
            if lod:
                return
            if i in (4, 7, 8, 11):
                downpipe(f, .31, 5.04)
                for t in bays(length, round(length/7)):
                    if i in (4, 8) or (i == 7 and t < 6):
                        lamp(f, t, 3.91 if i in (4, 8) else 3.18)
            if i == 11:
                bx(f, 37, 47, 0, 2.1, 2.87, 3.11, TRIM, 'metal_panel')
                for t in (37.4, 46.6):
                    bx(f, t-.11, t+.11, 1.59, 1.81, -.42, 2.87, TRIM, 'metal', 'du')
        face(m, a, plan[(i-1) % len(plan)], panel)
    cornice(m, plan, 5.34, 5.54, .1, TRIM, 'metal')
    # Shallow crossfall to the west, with a second drainage plane on the south.
    from old_campus_common import offset
    inner = offset(plan, -.24)
    def deck(x, y):
        return 5.07+.009*x if y >= -13.55 else 5.3
    def roof(points, z):
        m.poly([(*p, z(*p)) for p in points], 'roof_membrane', '#414348')
    cut = (inner[6][0], inner[3][1])
    roof(inner[:4]+[cut]+inner[7:], lambda x, y: 5.07+.009*x)
    roof(inner[4:7]+[cut], lambda x, y: 5.3)
    a, b = inner[4], cut
    m.poly([(*b, 5.07+.009*b[0]), (*a, 5.07+.009*a[0]), (*a, 5.3), (*b, 5.3)],
           'metal', TRIM)
    for i, a in enumerate(inner):
        j = (i+1) % len(inner)
        b = inner[j]
        m.poly([(*b, 4.7), (*a, 4.7), (*a, 5.53), (*b, 5.53)], 'block', TRIM)
        m.poly([(*plan[i], 5.53), (*plan[j], 5.53), (*b, 5.53), (*a, 5.53)], 'metal', TRIM)
    m.box(19.55, 22.9, 15, 23, 5.31, 6.36, 'metal_panel', OXIDE, 'd')
    for x, y, h in [(-10, -8, 6.27), (-10.5, 5.5, 6.71), (4.8, -20, 6.78),
                    (15.2, -7.2, 6.44), (15.2, 6, 6.63)]:
        z = deck(x, y)
        plant(m, x, y, z-.04, 3.3 if y < -15 else 2.27, 2, h-z-.14, lod)


draw.angle = 7.49
build = turned(draw)
