"""Nursing home, Hadley.

MEASURED  1995 record ring. Scan decks near 4.0 and 7.55 m, split at v=-26.1,
low end projection, service shed and two stages of the hexagonal lobby.
FOUND  White roofs, east loop and west service yard in MassGIS 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 56 covers the approach. The lobby glazing sits behind it.
FOUND  CareScout exterior photo shows red brick, white coping and balustrade,
round columns, divided lobby window and room air conditioners.
MADE UP  Unseen walls, room counts, flashing and plant details.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv, wall)

NAME = 'codex_care'
IDS = ['ma-113290_901759']

BRICK = '#8d5243'
CAP = '#e4e3df'
ROOF = '#d1d0c7'
SASH = '#e3e1de'
GREEN = '#42615a'


def draw(m, b, lod, pieces):
    r = uv(b['ring'], draw.angle)
    west = (-9.8, -26.1)
    east = (6, -26.1)
    # Divide the footprint at the roof steps. Indices below refer to the
    # original perimeter even where a roof has an internal closing edge.
    def block(points, edges, deck, bottom=-1.2):
        for j, edge in enumerate(edges):
            if edge is None:
                continue

            def panel(f, length):
                openings = []
                if edge == 54:
                    c = length/2
                    openings = [W(c, 2.12, .12, 2.22, door=True, leaf=SASH, glass='#879596'),
                                W(c, 2.12, 2.32, 4.09, bars=(1, 0), head=None, sill=False)]
                    for sign in (-1, 1):
                        openings.append(W(c+sign*2.37, 2.42, .15, 4.09, bars=(1, 1),
                                          frame=SASH, head=None, sill=False, glass='#849391'))
                elif edge in (53, 59):
                    c = length*.53
                    openings = [W(c, 3.2, .89, 2.51, bars=(4, 0), head=None, frame=SASH)]
                    if not lod:
                        for j in range(10):
                            a, b = (j-5)*.31, (j-4)*.31
                            f.poly([(c+a, -.05, 2.51), (c+b, -.05, 2.51),
                                    (c+b, -.05, 3.11-.23*b*b), (c+a, -.05, 3.11-.23*a*a)],
                                   'paint', '#c6c2b7')
                elif edge in (15, 16, 17, 48, 49, 50):
                    if length > 4:
                        openings.append(W(length/2, 1.3, .12, 2.22, door=True, leaf=GREEN))
                elif edge == 100:  # clerestory of the stair over the link
                    openings = [W(x, 1.3, 5, 6.5, bars=(1, 1), head=None)
                                for x in bays(length, 4)]
                elif length > 2.8 and (edge != 101 or deck > 7):
                    entry = edge in (4, 14, 24, 31, 40, 54, 68, 75)
                    count = max(1, round(length / (3.3 if edge in (60,) else 3.63)))
                    if entry and count % 2 == 0:
                        count += 1
                    for k, x in enumerate(bays(length, count)):
                        for level in range(int(edge == 101), 2 if deck > 7 else 1):
                            if entry and k == count//2 and not level:
                                openings.append(W(x, 2 if edge == 54 else 1.1, .12, 2.22,
                                                  door=True, leaf=GREEN, depth=.32))
                            else:
                                foyer = edge in (60,)
                                w = min(length/count-.65, 2.45 if foyer else 2.13)
                                sill = (.42 if foyer else 1.00) + 3.52*level
                                openings.append(W(x, w, sill, 3.15 if foyer else sill+1.47,
                                                  bars=(2, 0), frame=SASH,
                                                  glass=('#364a51', '#415359')[k % 2], head=None))
                color = shade(BRICK, (.97, 1, 1.02)[edge % 3])
                wall(f, length, 4 if edge == 100 or (edge == 101 and deck == 4.76) else bottom, deck+.18, color, openings, lod)
                if lod:
                    return
                if deck > 3 and edge != 54:
                    bx(f, 0, length, 0, .075, deck-.66, deck-.05, CAP, 'paint', 'blr')
                for o in openings:
                    if not o.get('door') and edge not in (53, 54, 59, 60, 100):
                        c = (o['x0']+o['x1'])/2
                        z = o['z0']-.71
                        bx(f, c-.52, c+.52, 0, .22, z, z+.46, '#d3cac0', 'metal_panel')
                        for j in range(4):
                            q(f, c-.45, c+.45, z+.09*j+.06, z+.09*j+.083, .23, '#958d86', 'metal')
                if deck > 7 and edge != 100:
                    bx(f, 0, length, 0, .06, 3.36, 3.54, CAP, 'concrete', 'blr')
                if edge in (13, 18, 19, 51, 63):
                    downpipe(f, .22, deck-.28)
                if edge in (15, 17, 48):
                    louvre(f, .85, 1, .75, 1.63)
                for o in openings:
                    if o.get('door') and edge != 54:
                        x = (o['x0']+o['x1'])/2
                        bx(f, x-1.16, x+1.16, 0, 1.35, -.45, .12, '#a6a299', 'concrete')
                        lamp(f, x, 2.57)
                        if edge not in (54, 15, 16, 17):
                            bx(f, x-1.34, x+1.34, 0, 1.52, 2.98, 3.16, GREEN, 'metal_panel')
            face(m, points[j], points[(j+1) % len(points)], panel)
        flat_roof(m, points, deck, deck+.18, ROOF, lod, CAP)

    # West shed and the east stair sit below their respective parapets.
    lower = r[:16] + [(-33.2, -7.1)] + r[18:21] + [west, east] + r[47:53] + r[61:]
    block(lower, [*range(15), 101, 17, 18, 19, 20, None, 46, *range(47, 52),
                  None, *range(61, 76)], 4.04)
    upper = [west] + r[21:40] + r[42:47] + [east]
    block(upper, [20, *range(21, 39), 101, *range(42, 47), 100], 7.56)
    block(r[39:43], [39, 40, 41, None], 3.82)
    block([r[15], r[16], r[17], (-33.2, -7.1)], [15, 16, 17, None], 2.5)
    block(r[52:55] + r[59:62], [52, 53, 54, 59, 60, 101], 4.76)
    lantern = [(25.4+5.25*math.sin(t*math.pi/3), 3.7-5.25*math.cos(t*math.pi/3))
               for t in range(6)]
    for a, c in zip(lantern, lantern[1:]+lantern[:1]):
        def lights(f, length):
            wall(f, length, 4.73, 6.38, GREEN,
                 [W(length/2, length-.42, 5.03, 6.04, bars=(4, 0), head=None,
                    sill=False, frame=SASH)], lod, 'metal_panel')
        face(m, a, c, lights)
    flat_roof(m, lantern, 6.26, 6.38, ROOF, lod, CAP)
    m.box(33.26, 38.8, -.08, 7.42, 4.13, 4.79, 'paint', CAP)
    for y in (.26, 7.09):
        for x in (33.68, 38.42):
            m.tube((x, y, -.35), (x, y, 4.13), .205, n=12, color=CAP)
            if not lod:
                for z in (.02, 3.95):
                    m.box(x-.26, x+.26, y-.26, y+.26, z, z+.15, 'paint', CAP)
    # Wrap the coping and open railing around the lobby and drop-off.
    outline = [r[52], r[53], r[54], (33.6, 0), (38.7, 0), (38.7, 7.36),
               (33.4, 7.36), r[59], r[60], r[61]]
    def rail(f, length):
        for z in (4.91, 5.72):
            bx(f, 0, length, -.06, .06, z, z+.11, CAP, 'paint', 'lr')
        count = math.ceil(length/2.65)
        for x in range(count):
            t = length*x/count
            bx(f, t-.1, t+.1, -.1, .1, 4.74, 5.96, CAP, 'paint', 'd')
            if not lod:
                for j in range(1, 10):
                    u = t+length*j/(10*count)
                    bx(f, u-.022, u+.022, -.03, .03, 5.02, 5.72, CAP, 'paint', 'du')
    for a, c in zip(outline, outline[1:]):
        face(m, a, c, rail)
    # Equipment centres in the plan frame, including the raised duct elbow.
    for x, y, w, d, h in [
            (-30, -.8, 2.3, 2.25, 1), (-26.5, 4.5, 1, 2, 1.22),
            (-24, -.8, 1.1, 3.5, 1), (-18.2, -11.8, 2.6, 2.3, .9),
            (-10.5, 3.2, 2, 1.5, .96), (-5.5, -9.8, 2.8, 2.5, 1),
            (-5.5, 41.5, 2.8, 2, 1.23), (-5.2, -18, 1.45, 2, .88),
            (-1.8, 49.8, 1.65, 1.4, .85), (2.8, -16.5, 1.6, 2, .88),
            (29.2, 51, 1.6, 2, .94), (30.8, 39.5, 1.35, 1.9, .92),
            (-4.8, -38.5, 3.5, 4.6, 1.12), (-1.2, -49, 3.2, 3.2, 1.5),
            (-3, -52.2, 1.85, 1.55, .9), (0, -52.2, 1.2, 1.45, .85),
            (25.8, -48.2, 1.5, 1.6, .95)]:
        plant(m, x, y, 7.56 if y < -26 else 4.04, w, d, h, lod)
    m.box(-1.7, -.6, -47.5, -41.3, 7.54, 8.96, 'metal_panel', '#aeaead', 'd')
    m.box(-.6, 4, -42.4, -41.3, 7.54, 8.94, 'metal_panel', '#aeaaa6', 'ld')
    if not lod:
        m.tube((-20.8, 12.5, 4), (-20.8, 12.5, 6.65), .33, slot='metal', color='#817d76')


draw.angle = -4.5
build = turned(draw)
