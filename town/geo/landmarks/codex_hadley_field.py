"""Federal record, Hadley. Exterior only. Use beyond the record label unverified.
MEASURED  Surviving long gable and east return. Ridge heights 7.82 and 5.68 m.
FOUND  South range still visible in 2019
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/USGS_Orthos_2019/MapServer
Gone in 2023 and still absent in the 2025 MassGIS aerial
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  West approach. Light lean-to along part of edge 3. Roof tint relative to this canopy.
MADE UP  Wall materials, openings, bays, eave trim and canopy height.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_field'
IDS = ['ma-112183_899469']

WALL = '#b2a792'
ROOF = '#836856'
TRIM = '#584d47'


def cover(m, p, color):
    m.poly(p, 'roof_seam', color)
    m.poly([(x, y, z-.16) for x, y, z in reversed(p)], 'paint', '#a69785')
    for a, b in zip(p, p[1:]+p[:1]):
        m.poly([(*a[:2], a[2]-.16), (*b[:2], b[2]-.16), b, a], 'metal', TRIM)


def draw(m, b, lod, pieces):
    # No roof over the former cross range. The standing gable ends at the drive.
    x0, xc, x1 = -13.1, -.5, 11.85
    y0, y1, y2 = -14, 34.9, 48.1
    east = 24.2

    def side(a, b, kind):
        def panel(f, length):
            count = max(1, round(length/5.74))
            ops = []
            for k, x in enumerate(bays(length, count)):
                if kind == 'west' and k in (5, 9) or kind == 'end' and k == 1:
                    ops.append(W(x, 1.1, .12, 2.22, door=True, leaf=TRIM))
                elif kind == 'west' and k in (6, 7, 8):
                    bx(f, x-2.28, x+2.28, 0, .13, .06, 3.69, TRIM, 'metal')
                    q(f, x-2.12, x+2.12, .1, 3.55, .15, '#857e72', 'metal_panel')
                    if not lod:
                        for dx in (-2.19, 2.19):
                            bx(f, x+dx-.062, x+dx+.062, .13, .247, .03, 3.62, TRIM, 'metal')
                        bx(f, x-2.12, x+2.12, .15, .22, .015, .113, '#363536', 'metal_panel')
                        for dx in (-1.5, 1.5):
                            for end in (-.14, .14):
                                t = x+dx+end
                                bx(f, t-.025, t+.025, .15, .24, .53, .57, TRIM, 'metal')
                            bx(f, x+dx-.16, x+dx+.16, .24, .27, .525, .575, TRIM, 'metal')
                        for j in range(1, 10):
                            q(f, x-2.12, x+2.12, .1+.34*j, .13+.34*j, .17, TRIM, 'metal')
                elif kind in ('long', 'west') and k % 3 != 1:
                    ops.append(W(x, 2.32, 1.96, 3.29, bars=(2, 0), head=None,
                                 frame='#cdc6b5', sill=False))
                if not lod and k:
                    t = length*k/count
                    bx(f, t-.084, t+.084, 0, .14, -.58, 3.91, '#847567', 'metal_panel')
            top = 4.75 if kind != 'return' else 4.06
            street_wall(f, length, -1.2, top, shade(WALL, .97 if kind == 'long' else 1), ops, lod,
                 'metal_panel')
            if not lod:
                bx(f, 0, length, 0, .05, 3.76, 3.88, TRIM, 'metal', 'blr')
                if kind in ('west', 'long'):
                    downpipe(f, .28, 4.06)
                for o in ops:
                    if o.get('door'):
                        x = (o['x0']+o['x1'])/2
                        lamp(f, x, 2.68)
                        bx(f, x-1.12, x+1.12, 0, 1.34, -.32, .12, '#a69f93', 'concrete', 'bd')
                        f.extrude([(-1.34, .12), (-2.96, -.01), (-2.96, -.24), (-1.34, -.24)],
                                  x-1.12, x+1.12, 'concrete', '#a69f93')
                        for dx in (-.62, .62):
                            bx(f, x+dx-.055, x+dx+.055, 0, .1, .12, 2.37, TRIM, 'metal_panel')
                        bx(f, x-.74, x+.74, 0, .21, 2.34, 2.41, TRIM, 'metal')
                        bx(f, x-.74, x+.74, .21, .24, 2.3, 2.41, '#70645a', 'metal_panel')
                        if kind == 'west':
                            for dx in (-.91, .91):
                                bx(f, x+dx-.05, x+dx+.05, 0, .1, .18, .64, TRIM, 'metal_panel')
        face(m, a, b, panel)

    side((x0, y2), (x0, y0), 'west')
    side((x0, y0), (x1, y0), 'end')
    side((x1, y0), (x1, y1), 'long')
    side((x1, y1), (east, y1), 'return')
    side((east, y1), (east, y2), 'return')
    side((east, y2), (x1, y2), 'return')
    side((x1, y2), (x0, y2), 'end')

    for y in (y0, y2):
        tri = [(x0, y, 4.75), (x1, y, 4.75), (xc, y, 7.75)]
        m.poly(tri if y == y0 else tri[::-1], 'metal_panel', WALL)
    # A low cross gable intersects the long roof, forming two valley lines.
    for a, c, z, h in [(x0-.28, xc, 4.72, 7.82), (xc, x1+.28, 7.82, 4.72)]:
        cover(m, [(a, y0-.32, z), (c, y0-.32, h), (c, y2+.32, h), (a, y2+.32, z)], ROOF)
    center = (y1+y2)/2
    for a, c, z, h in [(y1-.23, center, 4.04, 5.68), (center, y2+.23, 5.68, 4.04)]:
        cover(m, [(8, a, z), (east+.32, a, z), (east+.32, c, h), (8, c, h)], '#906e59')
    m.poly([(east, y1, 4.06), (east, y2, 4.06), (east, center, 5.59)], 'metal_panel', WALL)
    # Close the wall above the return below the main eave.
    for a, c in [(y1, y1+3.4), (y2, y2-3.4)]:
        tri = [(x1, a, 3.96), (x1, c, 4.73), (x1, a, 4.73)]
        m.poly(tri if a < c else tri[::-1], 'metal_panel', WALL)
    # Light shed roof visible along the west wall in the newer aerials.
    cover(m, [(-17.6, -13.8, 3.25), (x0, -13.8, 3.81), (x0, 3.1, 3.81),
              (-17.6, 3.1, 3.25)], '#c4b694')
    for y in (-13.45, -8, -2.6, 2.75):
        m.box(-17.36, -17.16, y-.1, y+.1, -.41, 3.16, 'metal', TRIM, 'du')
        if not lod:
            m.box(-17.46, -17.06, y-.2, y+.2, -.35, .18, 'concrete', '#a79d8f', 'd')
            m.box(-17.4, -17.12, y-.14, y+.14, .18, .27, 'metal', TRIM, 'd')
    if not lod:
        m.box(-17.39, -17.13, -13.7, 3, 2.9, 3.14, 'metal', TRIM, 'u')
        m.box(xc-.11, xc+.11, y0-.33, y2+.33, 7.73, 7.87, 'metal', TRIM, 'd')


draw.angle = 9.013
build = turned(draw)
