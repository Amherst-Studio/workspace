"""Hadley public school.
MEASURED  1954 record, courtyard, stepped 4.05 / 4.55 / 7.58 / 9.24 m decks,
shallow two-plane roof over the south hall.
FOUND  District photo shows brick, cream panels and sash ribbons, blue posts
https://www.hadleyschools.org/
White roofs, dark hall, entry walk in the 2025 aerial
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  East entrance at the north return of the low annex.
MADE UP  Unseen walls, bay counts, court windows, service doors and unit details.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_academy'
IDS = ['ma-110071_899522']

RED = '#c68462'
TRIM = '#f5eddd'
BLUE = '#245189'
ROOF = '#d6d4c9'


def draw(m, b, lod, pieces):
    # Joined roofs, with exposed wall sections only above their neighbours.
    def section(plan, deck, sides, high=False):
        for i, (a, kind) in enumerate(zip(plan, sides, strict=True)):
            if kind == '-':
                continue

            def elevation(f, length):
                ops = []
                count = max(1, round(length/4.12))
                base = 4.42 if kind == 'u' else -1.2
                if kind == 'p':
                    # Blue double doors and three deep blue panels facing the lot.
                    ops = [W(length*.48, 1.94, .02, 3.72, door=True, leaf=BLUE)]
                    for j in range(3):
                        x = length-6.1+2*j
                        bx(f, x, x+1.9, 0, .09, .66, 3.97, BLUE, 'metal_panel')
                        bx(f, x-.08, x, 0, .1, .6, 3.98, TRIM, 'paint')
                elif kind == 'r':
                    ops = [W(length*.5, 4.5, 4.92, 6.72, bars=(3, 0), head=None)]
                elif kind == 't':
                    ops = [W(length*.54, length*.85, 1.53, 3.67, bars=(15, 1),
                             frame=TRIM, glass='#455958', head=None)]
                elif kind == 'b':
                    # Solid brick return by the blue posts.
                    ops = []
                elif kind in ('s', 'u'):
                    if not lod and length > 8:
                        for x in bays(length, 2):
                            louvre(f, x, 1.6, deck-2, deck-1)
                else:
                    for k, x in enumerate(bays(length, count)):
                        entry = (kind == 'd' and k == count//2) or (kind == 'n' and k == 0)
                        for j in range(int(kind == 'h'), 2 if high else 1):
                            if entry and j == 0:
                                ops.append(W(x, 2.08, .12, 2.22, door=True, leaf=BLUE, glass='#667f88'))
                            else:
                                w = length/count - (.19 if high else .7)
                                if (kind == 'e' and k == 7) or (kind == 'h' and i == 4 and k == 0):
                                    w = 1.36
                                z = .91+j*3.64
                                ops.append(W(x, w, z, z+1.98, bars=(max(1, round(w)-1), 1),
                                             frame='#f4f3eb', glass='#455958', head=None, sill=False))
                if kind == 'n' and not lod:
                    mid = length/(2*count)
                    ops.append(W(mid, 2.08, 2.32, 2.9, bars=(1, 0),
                                 glass='#65818a', frame=TRIM, head=None, sill=False))
                    for dx in (-1.49, 1.49):
                        ops.append(W(mid+dx, .7, .19, 2.9, bars=(0, 2), glass='#526a72',
                                     frame=BLUE, head=None, sill=False))
                    for x in (mid-1.09, mid+1.09):
                        bx(f, x-.05, x+.05, 0, .1, .12, 2.91, BLUE, 'metal_panel')
                    bx(f, mid-1.91, mid+1.91, 0, .11, 2.22, 2.305, BLUE, 'metal_panel')
                    bx(f, mid-1.18, mid+1.18, .1, 1.26, .12, .14, '#484c4f', 'metal_panel', 'd')
                street_wall(f, length, 4 if kind == 'h' else base, deck+.15,
                     shade(RED, .97+.015*(i%3)), ops, lod)
                if kind == 's' and deck > 9:
                    bx(f, 0, length, 0, .14, 6.6, 6.87, TRIM, 'stone', 'blr')
                    if not lod:
                        for x in bays(length, 5):
                            bx(f, x-.26, x+.26, 0, .2, -.8, 6.6, '#91523f', 'brick')
                if high and kind not in ('u', 's', 'r'):
                    for z in (3.02, 6.68):
                        if kind != 'h' or z > 4:
                            bx(f, 0, length, 0, .085, z, z+.6, TRIM, 'metal_panel', 'blr')
                    if kind != 'h':
                        bx(f, 0, length, 0, .24, 3.63, 3.78, TRIM, 'metal', 'blr')
                if not lod and high and kind in ('n', 'h', 'e'):
                    for op in ops:
                        if op.get('door') or (kind == 'n' and op['z0'] < 4 and op['x0'] < length/count):
                            continue
                        for x in (op['x0'], op['x1']):
                            bx(f, x-.1, x+.1, 0, .1, op['z0']-.04, op['z1']+.09,
                               '#f4f3eb', 'paint')
                if lod:
                    return
                for op in ops:
                    if op.get('door'):
                        x = (op['x1']+op['x0'])/2
                        if kind != 'n':
                            bx(f, x-1.55, x+1.55, 0, 1.6, -.55, .12, '#a7a49a', 'concrete')
                        if kind not in ('n', 'p'):
                            lamp(f, x, 2.63)
                if kind == 'd' and length > 10:
                    downpipe(f, .13, deck-.34)
            face(m, a, plan[(i+1) % len(plan)], elevation)
        flat_roof(m, plan, deck, deck+.15, ROOF, lod, '#8d8b80')

    # East classroom bar. The court between it and the west bar is open sky.
    section([(0, -9), (10, -9), (10, -14), (22.2, -14), (22.2, 19.2),
             (22.2, 35.8), (22.2, 52.8), (0, 52.8), (0, 22.9), (0, 17.8)],
            7.58, 'huuehnrwhw', True)
    section([(-8.4, 17.8), (0, 17.8), (0, 22.9), (-8.4, 22.9)], 4.04, 'w-w-')
    section([(22.2, 19.2), (31.3, 19.2), (31.3, 10.1), (47.7, 10.1),
             (47.7, 19.4), (48.9, 19.4), (48.9, 35.8), (22.2, 35.8)],
            4.13, 'dwtsspb-')
    # West bar returns across the north of the tall gym.
    section([(-43.8, -9), (-8.4, -9), (-8.4, 17.8), (-8.4, 22.9),
             (-8.4, 35), (-21.8, 35), (-21.8, -1), (-43.8, -1)],
            4.59, '-w-wwdws')
    section([(-43.8, -34.5), (-11.6, -34.5), (-11.6, -9), (-43.8, -9)],
            9.24, 'uuus')
    section([(-43.8, -42.5), (-1.1, -42.5), (-1.1, -32.3), (-11.6, -32.3),
             (-11.6, -34.5), (-43.8, -34.5)], 4.57, 'dw---s')
    section([(-11.6, -32.3), (-7.6, -32.3), (-7.6, -14), (10, -14),
             (10, -9), (0, -9), (-8.4, -9), (-11.6, -9)], 4.51, '-----w--')
    section([(20.6, -34.7), (30.2, -34.7), (30.2, -13.5), (22.2, -13.5),
             (22.2, -14), (20.6, -14)], 4.56, 'btw---')

    # Two measured planes, ridge running north. The low walls close each end.
    south, north = -32.3, -14
    for x0, x1, z0, z1 in [(-7.6, 6.5, 5.38, 7.42), (6.5, 20.6, 7.42, 5.38)]:
        m.poly([(x0, south, z0), (x1, south, z1), (x1, north, z1), (x0, north, z0)],
               'roof_seam', '#89867a')
        for y, foot in [(south, -1.2 if x0 > 0 else 4.53), (north, 4.49)]:
            p = [(x0, y, foot), (x1, y, foot), (x1, y, z1), (x0, y, z0)]
            if y == south:
                m.poly(p, 'brick', RED)
            elif x1 < 10:
                m.poly(p[::-1], 'brick', RED)
            else:
                m.poly([(x0, y, foot), (10, y, foot), (10, y, 6.91), (x0, y, z0)][::-1],
                       'brick', RED)
    face(m, (-1.1, south), (6.5, south),
         lambda f, length: street_wall(f, length, -1.2, 4.53, RED,
                                [], lod))
    for x, a, c in [(-7.6, north, south), (20.6, south, north)]:
        face(m, (x, a), (x, c), lambda f, length: street_wall(f, length, 4.54, 5.38, RED, (), lod))

    # Thin canopy over the north side of the annex, with a shallow landing.
    m.box(22.18, 49, 35.78, 40.1, 3.15, 3.39, 'metal_panel', '#494945')
    for k in range(4):
        m.box(22.2, 37.5+.34*k, 35.8, 39.6+.34*k, -.56 if k == 3 else -.02-.14*k, .12-.14*k,
              'concrete', '#a7a49a', 'd')

    for x in (23.8, 35.1, 48.3):
        m.tube((x, 39.6, -.48), (x, 39.6, 3.15), .111, n=8, slot='paint', color=BLUE)
        if not lod:
            m.box(x-.19, x+.19, 39.41, 39.79, .02, .25, 'paint', BLUE, 'd')
            m.box(x-.22, x+.22, 39.38, 39.82, .01, .065, 'metal', '#57595d', 'd')
    if not lod:
        # Return the handrail into the landing beside the stair.
        for y in (36.06, 39.19):
            for x in (35.9, 37.46):
                m.tube((x, y, .12), (x, y, 1.01), .029, n=8, slot='metal', color=BLUE)
                m.box(x-.08, x+.08, y-.08, y+.08, .122, .16, 'metal', BLUE, 'd')
            m.tube((35.88, y, 1.01), (37.47, y, 1.01), .036, n=8, slot='metal', color=BLUE)
            m.tube((37.47, y, 1.01), (38.45, y, .61), .036, n=8, slot='metal', color=BLUE)
            m.tube((38.45, y, -.35), (38.45, y, .61), .029, n=8, slot='metal', color=BLUE)
        for k in range(4):
            x, z = 37.5+.34*k, .12-.14*k
            m.box(x-.062, x+.01, 35.84, 39.54, z-.028, z+.007, 'metal', '#958d72')
    # The freestanding-looking stack rises through the low east roof.
    m.box(44.8, 46.4, 29.8, 31.4, 4.12, 15.16, 'brick', RED, 'd')
    m.box(44.73, 46.47, 29.73, 31.47, 14.98, 15.08, 'metal', '#605851', 'du')
    m.box(44.93, 46.27, 29.93, 31.27, 15.16, 15.4, 'concrete', TRIM, 'd')
    for x in (-.48, 3.13):
        m.box(x, x+2.86, south-.09, south-.01, .81, 5.06, 'glass', '#445458')
        for j in range(1, 4):
            m.box(x, x+2.86, south-.13, south-.09, .8+j, .9+j, 'paint', TRIM)
    for x, y, deck in [(14, 15, 7.58), (14, 12, 7.58), (9, 22, 7.58),
                       (12, 22, 7.58), (10, 40, 7.58), (-15, 4, 4.59), (-16, 27, 4.59),
                       (41, 14, 4.13), (38, 27, 4.13), (-15, -30, 9.24)]:
        plant(m, x, y, deck, 2.05, 1.34, .91, lod)


draw.angle = 4.19
build = turned(draw)
