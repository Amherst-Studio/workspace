"""Staples, Hadley.
MEASURED  1994 store ring, deck near 6.36 m, raised NW corner and rooftop units.
FOUND  Map label and https://stores.staples.com/ma/hadley support the shop.
White roof, west parking, south truck apron in the 2025 aerial
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Customer front on edge 3, loading on edge 6.
FOUND  Local store cover shows white letters, red ribs, light stone and central sliders.
MADE UP  Other elevations, lettering scale, side doors and dock details.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall, landing
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_store'
IDS = ['ma-114079_901680']
from letters import sign

TAN = '#a5a096'
RED = '#be2834'
FRAME = '#525457'


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    for i, a in enumerate(r):
        def panel(f, length):
            x = length/2
            ops = []
            if i == 3:
                ops = [W(x, 2.1, .1, 2.2, door=True, leaf='#c8c8c5'),
                       W(x, 2.1, 2.33, 3.42, bars=(1, 0), head=None, sill=False)]
                for dx in (-1, 1):
                    ops.append(W(x+dx*1.64, .98, .12, 3.42, bars=(0, 1), head=None, sill=False))
                    ops.append(W(x+dx*4.64, 4.77, .91, 3.42, bars=(3, 0), frame='#623e3a',
                                 head=None, sill=False))
            elif i in (0, 6, 9, 10):
                ops = [W(3, 1.1, .12, 2.22, door=True, leaf=FRAME)]
            street_wall(f, length, -1.2, 6.65, shade(TAN, .98+.015*(i%3)), ops, lod, 'block', mode='slide')
            if not lod and i == 3:
                landing(f, x, 3.2, 1.85, .1)
                for side in (-1, 1):
                    jamb = x+side*1.089
                    bx(f, jamb-.05, jamb+.05, 0, .08, .1, 3.42, '#c8c8c5', 'metal_panel')
                    # Low kick sill beneath each display group.
                    center = x+side*4.64
                    bx(f, center-2.4, center+2.4, 0, .14, .79, .85, FRAME, 'metal')
                for k in range(3):
                    bx(f, x-1.08, x+1.08, .018+k*.022, .028+k*.022, .125, .131,
                       '#797979', 'metal', 'd')
            if i == 3:
                for t in (1, length-1):
                    bx(f, t-.78, t+.78, 0, .59, -.48, 7.41, '#dfd6d4', 'stone')
                bx(f, 1.78, length-1.78, 0, .43, 3.45, 7.28, '#d4d0d0', 'metal_panel')
                bx(f, 2, length-2, .43, .5, 3.72, 7.07, RED, 'metal_panel')
                if not lod:
                    for j in range(1, 16):
                        z = 3.72+.204*j
                        bx(f, 2, length-2, .5, .53, z, z+.027, '#79282b', 'metal_panel', 'blr')
                sign(f, 'STAPLES', x, -.58, 4.61, 1.56, color='#eeeae6', lod=lod)
            if i in (1, 5):
                bx(f, 0, length, 0, .11, 3.44, 6.42, RED, 'metal_panel', 'blr')
                bx(f, 0, length, 0, .14, 3.28, 3.44, '#cecac1', 'metal_panel', 'blr')
            if i == 6:
                for c in (25, 30):
                    bx(f, c-1.74, c+1.74, 0, .16, .1, 4.22, '#383735', 'metal')
                    q(f, c-1.49, c+1.49, .16, 3.98, .18, '#99958e', 'metal_panel')
                    if not lod:
                        for side in (-1, 1):
                            pad = c+side*1.41
                            bx(f, pad-.13, pad+.13, .17, .41, .15, .62, '#363437', 'metal_panel')
                            guard = c+side*1.96
                            for z in (.69, .94):
                                bx(f, guard-.1, guard+.1, .435, .46, z, z+.085, '#333637', 'paint')
                        for k in range(1, 13):
                            q(f, c-1.49, c+1.49, .16+.29*k, .2+.29*k, .2, FRAME, 'metal')
                        for t in (-1.96, 1.96):
                            bx(f, c+t-.09, c+t+.09, .18, .44, -.4, 1.15, '#cca743', 'metal', '')
                bx(f, 22, 33, 0, 1.42, 4.32, 4.54, FRAME, 'metal')
            if lod:
                return
            if length > 12 and i not in (1, 3, 5):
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
