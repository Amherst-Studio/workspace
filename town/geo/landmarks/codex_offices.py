"""Two-storey offices, Hadley.
MEASURED  2000 public record. 9.01 m deck, stepped parapet and shallow curved
crown sampled in the plan frame. Roof plant centres from the 2015 scan.
FOUND  Pale membrane and central approach in MassGIS 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 2 is the public front. No confirmed tenant.
MADE UP  All elevations, brick, window bands, colours, canopy and unit shapes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv, wall)

NAME = 'codex_offices'
IDS = ['ma-113614_901621']

BRICK = '#995941'
CREAM = '#d4c7b0'
DARK = '#424c4b'


def crown(m):
    # Profile follows the high returns across the middle of edge 2.
    ends = [-9.65, *range(-5, 6), 9.65]
    def h(x):
        return max(10.36, 11.76-.061*x*x)

    for x, y in zip(ends, ends[1:]):
        for v in (-22.15, -19.86):
            points = [(x, v, 8.94), (y, v, 8.94), (y, v, h(y)), (x, v, h(x))]
            m.poly(points if v < -21 else points[::-1], 'stucco', CREAM)
        m.poly([(x, -22.15, h(x)), (y, -22.15, h(y)), (y, -19.86, h(y)),
                (x, -19.86, h(x))], 'metal_panel', DARK)
        m.poly([(x, -22.18, h(x)-.16), (y, -22.18, h(y)-.16),
                (y, -22.18, h(y)), (x, -22.18, h(x))], 'paint', DARK)
    for x in (-9.65, 9.65):
        side = [(x, -22.15, 8.94), (x, -19.86, 8.94),
                (x, -19.86, h(x)), (x, -22.15, h(x))]
        m.poly(side if x > 0 else side[::-1], 'stucco', CREAM)
        m.box(min(x, x*1.4), max(x, x*1.4), -22.12, -21, 8.98, 9.8, 'stucco', CREAM, 'd')


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    for i, a in enumerate(r):
        def panel(f, length):
            count = 15 if i % 2 == 0 else 9
            step = length/count
            ops = []
            for k, x in enumerate(bays(length, count)):
                lobby = i == 2 and abs(k-7) <= 1
                entry = (i == 2 and k == 7) or (i == 0 and k in (2, 12))
                if entry:
                    ops.append(W(x, 2.15 if lobby else 1.15, .11, 2.21, door=True, leaf=DARK))
                    if lobby:
                        ops.append(W(x, 2.15, 2.4, 3.68, bars=(1, 0), head=None, sill=False))
                elif i or k not in (1, 13):
                    ops.append(W(x, 3.65 if lobby else 3.26, .4 if lobby else 1, 3.55,
                                 bars=(2, 1), frame=DARK, head=None))
                ops.append(W(x, 3.65 if lobby else 3.26, 4.81 if lobby else 5.21, 7.79,
                             bars=(2, 1), frame=DARK, head=None))
                if lod:
                    continue
                if k:
                    t = k*step
                    wide = i == 2 and k in (6, 7, 8, 9)
                    w = .41 if wide else .24
                    bx(f, t-w, t+w, 0, .31 if wide else .12, -.5, 8.7,
                       CREAM if wide else shade(BRICK, .94+.04*(k%3)), 'stone' if wide else 'brick')
                if entry:
                    lamp(f, x-1.51, 2.55)
                    lamp(f, x+1.51, 2.55)
                    bx(f, x-2, x+2, 0, 2, -.5, .11, '#ada595', 'concrete')
            wall(f, length, -1.2, 9.28, BRICK, ops, lod)
            if i == 2:
                c = length/2
                bx(f, c-7.6, c+7.6, 0, .24, 8.02, 9, CREAM, 'stone')
                bx(f, c-3.6, c+3.6, 0, 2.48, 3.78, 4.09, '#496258', 'metal_panel')
                for t in (c-3.1, c+3.1):
                    bx(f, t-.18, t+.18, 1.85, 2.21, -.75, 3.78, CREAM, 'stone', 'du')
            if not lod and i == 0:
                for x in (1.5*step, 13.5*step):
                    louvre(f, x, 2, 1.36, 2.66)
                    downpipe(f, x-1.65, 8.41)
        face(m, a, r[(i+1) % 4], panel)
    for z in (4.26, 8.74):
        cornice(m, r, z, z+.18, .18, CREAM)
    flat_roof(m, r, 9.01, 9.28, '#d8d7ce', lod, DARK)
    crown(m)
    for x, y in [(-30, -3), (-29, 0), (-25.5, -8), (-25, 9), (-17, -6), (-17, 9.5),
                 (-6.8, -13), (-4, -5), (-4, 13.5), (4, 9), (4, -9), (15, -13),
                 (17, -6), (17, 8.5), (18, 0), (17, 14), (22, -13), (25, -8),
                 (25, 9), (28, 2), (-29, 14), (-25, 14)]:
        plant(m, x, y, 9.01, 2.52, 1.85 if y != 14 else 3.3, 1.35 if y != 14 else 1.6, lod)
    m.box(1.45, 4.6, -2.4, 3.5, 9, 10.8, 'metal_panel', '#aeaeaa', 'd')


draw.angle = 34.25
build = turned(draw)
