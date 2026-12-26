"""Staples, Hadley.
MEASURED  1994 store ring, deck near 6.36 m, raised NW corner and rooftop units.
FOUND  Map label and https://stores.staples.com/ma/hadley support the shop.
White roof, west parking, south truck apron in the 2025 aerial
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Customer front on edge 3, loading on edge 6.
MADE UP  All elevations, lettering size and position, colours, door and dock details.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv, wall)

NAME = 'codex_store'
IDS = ['ma-114079_901680']
from letters import sign

TAN = '#c9b99e'
RED = '#a72e30'
FRAME = '#525457'


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    for i, a in enumerate(r):
        def panel(f, length):
            x = length/2
            ops = []
            if i == 3:
                for dx in (-5.96, -2.1, 2.1, 5.96):
                    if abs(dx) < 3:
                        ops.extend([W(x+dx, 2.2, .1, 2.2, door=True, leaf=FRAME),
                                    W(x+dx, 2.2, 2.35, 3.55, bars=(1, 0), head=None, sill=False)])
                    else:
                        ops.append(W(x+dx, 4.45, .36, 3.55, bars=(3, 1), frame=FRAME,
                                     sill=False, head=None))
            elif i in (1, 5):
                ops = [W(c, 3.3, .73, 3.45, bars=(2, 1), head=None, frame=FRAME)
                       for c in bays(length, 3, .6)]
            elif i in (0, 6, 9, 10):
                ops = [W(3, 1.1, .12, 2.22, door=True, leaf=FRAME)]
            wall(f, length, -1.2, 6.65, shade(TAN, .98+.015*(i%3)), ops, lod, 'block')
            if i == 3:
                bx(f, .1, length-.1, 0, .22, 3.88, 6.51, '#e0d6c3', 'stucco')
                bx(f, .2, length-.2, 0, 1.38, 3.6, 3.87, RED, 'metal_panel')
                sign(f, 'STAPLES', x, -.25, 4.38, 1.56, color=RED, lod=lod)
                if not lod:
                    for j in (-4, -1, 1, 4):
                        f.tube((x+j, -1.65, -.3), (x+j, -1.65, .92), .1, n=8,
                               color='#bf943e', slot='metal')
            if i == 6:
                for c in (25, 30):
                    bx(f, c-1.74, c+1.74, 0, .16, .1, 4.22, '#383735', 'metal')
                    q(f, c-1.49, c+1.49, .16, 3.98, .18, '#99958e', 'metal_panel')
                    if not lod:
                        for k in range(1, 13):
                            q(f, c-1.49, c+1.49, .16+.29*k, .2+.29*k, .2, FRAME, 'metal')
                        for t in (-1.96, 1.96):
                            bx(f, c+t-.09, c+t+.09, .18, .44, -.4, 1.15, '#cca743', 'metal', '')
                bx(f, 22, 33, 0, 1.42, 4.32, 4.54, FRAME, 'metal')
            if lod:
                return
            if length > 12 and i != 3:
                for c in bays(length, round(length/7)):
                    if i == 6 and c > 20:
                        continue
                    bx(f, c-.13, c+.13, 0, .09, 3.69, 6.19, '#b6a48a', 'block')
                downpipe(f, .36, 6.16)
                louvre(f, length-2.5, 1.55, 4.23, 5.13)
            if ops and i not in (1, 3, 5):
                lamp(f, 3, 2.68)
        face(m, a, r[(i+1) % len(r)], panel)

    flat_roof(m, r, 6.36, 6.65, '#d6d5cb', lod, FRAME)
    cornice(m, r, 6.22, 6.37, .08, RED, 'metal_panel', skip={3})
    m.box(-23, -19.4, 20.55, 23.92, 6.34, 9.31, 'block', TAN, 'd')
    m.box(-23.08, -19.32, 20.47, 24, 9.31, 9.43, 'metal', FRAME, 'd')
    m.box(-23.2, -10.4, -23.29, -22.69, 6.33, 7.48, 'stucco', TAN, 'd')
    for u, v in [(-15.8, 17.2), (-12.8, -18), (-12.5, -9.5), (-12.8, 14.2),
                 (-1.8, -9.2), (-2, 14.2), (15, -17.5), (14.8, -9.8), (14.5, 13.8)]:
        plant(m, u, v, 6.36, 2.35, 1.97, 1.47 if u < -13 or v < -17.8 else 1.74, lod)
    if not lod:
        for u, v in [(7.8, -19.8), (11.2, -17.5), (17, 13.5), (18, -19.8)]:
            m.tube((u, v, 6.34), (u, v, 7.32), .32, slot='metal', color=FRAME)


draw.angle = 34.08
build = turned(draw)
