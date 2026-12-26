"""Hadley charity store.
MEASURED  1988 record. Shallow falls and five unit groups on a 4.8 to 5.4 m roof.
FOUND  Salvation Army label on the project map. Dark roof with east entrance
projection and north parking in 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Entry on edge 10 facing the walk. Edge 11 addresses the lot.
FOUND  Loc8NearMe Hadley gallery shows white block, blue sign and red fascia.
MADE UP  North and west, door positions, sign dimensions and service fittings.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall, landing
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_charity'
IDS = ['ma-112705_900956']
from letters import sign

BUFF = '#eeeae0'
OXIDE = '#d81c23'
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
                       W(c, 2.14, 2.36, 2.7, bars=(1, 0), head=None, sill=False)]
                for dx in (-2.53, 2.53):
                    ops.append(W(c+dx, 2.38, .77, 2.7, bars=(1, 1), frame=TRIM, head=None))
            if i == 7:
                ops = [W(6, 1, .03, 2.4, door=True, leaf=TRIM),
                       W(length-7.6, 1.1, .05, 2.7, door=True, leaf=TRIM),
                       W(length-3.64, 6.64, .77, 2.7, bars=(5, 0),
                         head=None, frame=TRIM)]
            if i == 8:
                ops = [W(2.55, 4, .77, 2.7, bars=(3, 0), frame=TRIM, head=None),
                       W(length-8, 15, .77, 2.7, bars=(12, 0), frame=TRIM, head=None)]
            if i == 4:
                ops = [W(4.4, 1.09, .12, 2.22, door=True, leaf=TRIM)]
            street_wall(f, length, -1.2, 5.53, shade(BUFF, .96+.02*(i%4)), ops, lod, 'block')
            if i in (7, 8, 10, 11):
                bx(f, 0, length, 0, .06, 3.27, 5.44, '#f4efe4', 'paint')
                bx(f, 0, length, 0, .31, 2.73, 3.28, OXIDE, 'metal_panel')
            if i in (7, 10):
                x = length*.6 if i == 7 else c+.5
                scale = .94 if i == 7 else .77
                label = 'THRIFT STORE' if i == 7 else 'STORE'
                w = sign(f, label, x, -.08, 4, scale, color='#173576', lod=lod)
                if i == 7:
                    sign(f, '& Donation Center', x, -.08, 3.43, .32, color=TRIM, lod=lod)
                shield = x-w/2-.84
                f.poly([(shield+dx, -.16, 4.43+z) for dx, z in
                        [(0, -.73), (.51, -.43), (.6, .53), (0, .42),
                         (-.6, .53), (-.51, -.43)]], 'paint', OXIDE)
            if i == 10:
                if lod:
                    bx(f, .12, length-.12, 0, 2.3, -.47, .12, '#a29d93', 'concrete')
                else:
                    landing(f, c, c-.12, 2.3)
                    for side in (-1, 1):
                        x = c+side*1.21
                        bx(f, x-.08, x+.08, 0, .11, .12, 2.72, TRIM, 'metal_panel')
                        bx(f, x-.11, x+.11, 0, .15, .125, .4, '#8d8780', 'metal')
            if not lod and i in (7, 8, 10):
                # Folded lower edge and standing ribs on the red belt.
                bx(f, 0, length, .31, .36, 2.73, 2.78, '#9c1a21', 'metal_panel')
                for x in bays(length, round(length/.3)):
                    bx(f, x-.012, x+.012, .31, .33, 2.78, 3.27, OXIDE, 'metal_panel', 'bdu')
            if i == 4:
                bx(f, 9, 13, 0, .15, .1, 3.76, TRIM, 'metal')
                q(f, 9.23, 12.77, .14, 3.56, .16, '#878781', 'metal_panel')
                if not lod:
                    for k in range(12):
                        q(f, 9.23, 12.77, .2+.27*k, .24+.27*k, .18, TRIM, 'metal')
                    for x in (9.13, 12.87):
                        bx(f, x-.16, x+.16, .17, .45, .14, .73, '#32302f', 'metal_panel')
                        bx(f, x-.18, x+.18, 0, .17, .13, .76, TRIM, 'metal')
                    bx(f, 9.2, 12.8, .16, .24, .04, .15, TRIM, 'metal')
                    louvre(f, 17, 2.2, 2.2, 3.2)
            if lod:
                return
            if i in (4, 7, 8, 11):
                downpipe(f, .31, 5.04)
                for t in bays(length, round(length/7)):
                    if i == 4:
                        lamp(f, t, 3.91)
        face(m, a, plan[(i-1) % len(plan)], panel)
    cornice(m, plan, 5.44, 5.54, .1, OXIDE, 'metal')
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
