"""Two-storey offices, Hadley.
MEASURED  2000 public record. 9.01 m deck, stepped parapet and shallow curved
crown sampled in the plan frame. Roof plant centres from the 2015 scan.
FOUND  Pale membrane and central approach in MassGIS 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 2 is the public front. LoopNet exterior shows brick, bands and glass arch.
MADE UP  Rear and right elevations, door layout, screen depth and unit shapes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall, door_set, landing
from old_campus_common import (W, bx, face, flat_roof,
                               plant, q, turned, uv)

NAME = 'codex_offices'
IDS = ['ma-113614_901621']

BRICK = '#d29369'
SCREEN = '#ccbd9d'
DARK = '#513931'


def crown(m):
    # Profile follows the high returns across the middle of edge 2.
    ends = [-9.65, *range(-5, 6), 9.65]
    def h(x):
        return max(10.36, 11.76-.061*x*x)

    for x, y in zip(ends, ends[1:]):
        for v in (-22.15, -19.86):
            points = [(x, v, 8.94), (y, v, 8.94), (y, v, h(y)), (x, v, h(x))]
            m.poly(points if v < -21 else points[::-1], 'brick', BRICK)
        m.poly([(x, -22.15, h(x)), (y, -22.15, h(y)), (y, -19.86, h(y)),
                (x, -19.86, h(x))], 'metal_panel', DARK)
        m.poly([(x, -22.18, h(x)-.16), (y, -22.18, h(y)-.16),
                (y, -22.18, h(y)), (x, -22.18, h(x))], 'paint', DARK)
    for x in (-9.65, 9.65):
        side = [(x, -22.15, 8.94), (x, -19.86, 8.94),
                (x, -19.86, h(x)), (x, -22.15, h(x))]
        m.poly(side if x > 0 else side[::-1], 'brick', BRICK)
        m.box(min(x, x*1.4), max(x, x*1.4), -22.05, -21, 9.28, 9.8, 'brick', BRICK, 'd')


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    for i, a in enumerate(r):
        def panel(f, length):
            c = length/2
            spans = [(1.45, length-1.45, 21)]
            if i % 2 == 0:
                spans = [(1.45, c-5, 17), (c+5, length-1.45, 17)]
            ops = []
            for left, right, panes in spans:
                for z in (1, 5.14):
                    ops.append(W((left+right)/2, right-left, z, z+1.88,
                                 bars=(panes-1, 0), frame='#241e19', head=None,
                                 glass='#292d2e' if z > 2 else '#615d50', sill=False))
            if i % 2 == 0:
                ops.append(W(c, 5.8, .03, 8.91, bars=(5, 2), frame=DARK,
                             head=None, sill=False, depth=.35))
                if lod:
                    bx(f, c-1.2, c+1.2, -.28, .02, .01, 2.38, DARK, 'paint')
                    for x in (c-1.1, c+.05):
                        q(f, x, x+1.05, .15, 2.24, .04, '#263337', 'glass')
                else:
                    # A framed pair set just ahead of the lobby curtain wall.
                    bronze = '#67544a'
                    landing(f, c, 3.48, 2.36, .075)
                    q(f, c-1.18, c+1.18, .075, 2.28, -.221, '#3b515b', 'glass')
                    door_set(f, c-1.18, c+1.18, .075, 2.28, bronze, depth=.16)
                    bx(f, c-1.29, c+1.29, -.32, -.01, 2.28, 2.42, bronze, 'metal_panel')
                    for side in (-1, 1):
                        x = c+side*1.237
                        bx(f, x-.057, x+.057, -.32, -.012, .075, 3, bronze, 'metal_panel')
                        x = c+side*2.06
                        for z in (.13, 1.04, 2.29):
                            bx(f, x-.76, x+.76, -.307, -.196, z, z+.075, bronze, 'metal_panel')
                        x = c+side*3.27
                        bx(f, x-.34, x+.34, 0, .17, .075, .52, '#806758', 'stone')
                        bx(f, x-.37, x+.37, 0, .21, .52, .6, '#ad9882', 'stone')
            street_wall(f, length, -1.2, 9.28, BRICK, ops, lod)
            if not lod:
                for z in (.85, 2.92, 3.58, 4.27, 4.96, 7.07):
                    for x in (0, length-1.45):
                        q(f, x, x+1.45, z, z+.22, .02, '#9d6850')
                for left, right, _ in spans:
                    for z in (.82, 2.9, 4.94, 7.06):
                        bx(f, left, right, 0, .1, z, z+.16, '#9d6850', 'brick')
            if i == 2:
                # Blank leasing board. Omit identifiers and contact details.
                bx(f, c-13, c-9, .01, .16, 7.6, 8.88, '#efefef', 'paint')
        face(m, a, r[(i+1) % 4], panel)
    flat_roof(m, r, 9.01, 9.28, '#d8d7ce', lod, DARK, skip={2})
    crown(m)
    for x, y in [(-35.95, -9.65), (9.65, 35.96)]:
        m.box(x, y, -22.13, -21.7, 9.1, 9.28, 'metal', DARK, 'd')
    for i in range(12):
        a, b = math.pi*i/12, math.pi*(i+1)/12
        x, y = 2.9*math.cos(b), 2.9*math.cos(a)
        u, v = 8.83+1.48*math.sin(b), 8.83+1.48*math.sin(a)
        m.poly([(x, -22.17, 8.75), (y, -22.17, 8.75),
                (y, -22.17, v), (x, -22.17, u)], 'glass', '#263337')
        m.poly([(x, -22.17, u), (y, -22.17, v),
                (y, -22.17, v+.22), (x, -22.17, u+.22)], 'brick', DARK)
    for x in (-30, -13, 10):
        m.box(x, x+7, -16, -15.8, 9, 10.61, 'metal_panel', SCREEN, 'd')
    for x, y in [(-30, -3), (-29, 0), (-25.5, -8), (-25, 9), (-17, -6), (-17, 9.5),
                 (-6.8, -13), (-4, -5), (-4, 13.5), (4, 9), (4, -9), (15, -13),
                 (17, -6), (17, 8.5), (18, 0), (17, 14), (22, -13), (25, -8),
                 (25, 9), (28, 2), (-29, 14), (-25, 14)]:
        plant(m, x, y, 9.01, 2.52, 1.85 if y != 14 else 3.3, 1.35 if y != 14 else 1.6, lod)
    m.box(1.45, 4.6, -2.4, 3.5, 9, 10.8, 'metal_panel', '#aeaeaa', 'd')


draw.angle = 34.25
build = turned(draw)
