"""Wheeler Hall, UMass Amherst.

MEASURED: three flat decks with the long middle deck 2.7 m above the two ends.
FOUND: east approach, red brick, pale stone bands and entry surround, cream
sash, round upper window, and low stone cheeks at the entry (UMass directory).
INFERRED: facade rhythm beyond the photograph, ground transitions.
INVENTED: other elevations' openings and service fittings.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bays, bikes, bx, face, lamp, q, wall

NAME = 'cloud_survey_16_toa_10708'
IDS = ['toa-10708']
BRICK = '#9f7067'
STONE = '#b7b5a5'
SASH = '#c3b688'
GLASS = '#495158'
MEMBRANE = '#deded6'
COPING = '#41464a'


def point(a, b, fraction):
    return tuple(x + (y - x) * fraction for x, y in zip(a, b))


def round_window(mesh, center, height):
    radius = .65
    angles = [i * math.tau / 24 for i in range(24)]

    def ring(r, depth):
        return [(center + r * math.cos(t), -depth, height + r * math.sin(t))
                for t in angles]

    outer, inner = ring(radius, .09), ring(radius - .13, .09)
    mesh.poly(inner, 'glass', GLASS)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        mesh.poly([outer[i], outer[j], inner[j], inner[i]], 'stone', STONE)
    q(mesh, center - .023, center + .023, height - .50, height + .50, .095, SASH, 'wood')
    q(mesh, center - .50, center + .50, height - .023, height + .023, .096, SASH, 'wood')


def facade(mesh, a, b, height, side, zone, lod):
    def draw(f, length):
        east = side == 'east'
        west = side == 'west'
        central = zone == 1
        ground = .95 if east else -.95 if west else 0
        centers = bays(length, 12 if central else 2, .3)
        openings = []
        door = centers[7] if east and central else None
        for center in centers:
            for floor in range(4 if central or west else 3):
                z = ground + .60 + floor * 2.87
                if z + 1.68 > height - .35:
                    continue
                if center == door and floor == 3:
                    continue
                if center == door and floor == 0:
                    openings.append(W(center, 1.48, ground, ground + 3.06,
                                      door=True, sill=False, frame=SASH, leaf='#484641', glass=GLASS))
                else:
                    openings.append(W(center, 1.29, z, z + 1.68, bars=(3, 3),
                                      head=None, frame=SASH, glass=GLASS, depth=.16))
        wall(f, length, -1.4, height, BRICK, openings, lod)
        bx(f, 0, length, 0, .07, height - .10, height + .02, COPING, 'metal')
        for z in (ground + 3.6, ground + 9.15):
            if z < height - .25:
                cursor = 0
                cuts = sorted((o['x0'], o['x1']) for o in openings
                              if o['z0'] < z + .23 and o['z1'] > z)
                for left, right in cuts + [(length, length)]:
                    q(f, cursor, left, z, z + .23, .012, STONE, 'stone')
                    cursor = max(cursor, right)
        if door is not None:
            if not lod:
                for x in (door - 1.13, door + .77):
                    bx(f, x, x + .36, 0, .13, ground, ground + 3.06, STONE)
                bx(f, door - 1.13, door + 1.13, 0, .13, ground + 3.06, ground + 3.55, STONE)
                for x in (door - 1.50, door + 1.10):
                    bx(f, x, x + .4, .05, 1.7, -1.1, ground + .37, '#86827a', 'stone')
                bx(f, door - 1.1, door + 1.1, 0, 1.7, -1.1, ground, STONE, 'concrete')
                lamp(f, door - 1.52, ground + 2.55)
                bikes(f, door - 7.0, 4, .62, z=ground - .05)
            round_window(f, door, ground + 10.2)
    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    nw, sw, se, ne = record['ring']
    fractions = (0, .143, .857, 1)
    west = [point(sw, nw, t) for t in fractions]
    east = [point(se, ne, t) for t in fractions]
    heights = (11.28, 13.97, 11.28)
    for i, height in enumerate(heights):
        roof = (west[i], east[i], east[i + 1], west[i + 1])
        mesh.poly([(*p, height) for p in roof], 'roof_membrane', MEMBRANE)
        facade(mesh, west[i + 1], west[i], height, 'west', i, lod)
        facade(mesh, east[i], east[i + 1], height, 'east', i, lod)
    facade(mesh, sw, se, heights[0], 'south', 0, lod)
    facade(mesh, ne, nw, heights[2], 'north', 2, lod)
    for a, b in ((west[1], east[1]), (east[2], west[2])):
        mesh.poly([(*a, heights[0]), (*b, heights[0]), (*b, heights[1]), (*a, heights[1])],
                  'brick', BRICK)
    for x, y in ((-2.4, -13.5), (1.6, 3.8), (-2.8, 11.1), (1.1, 16.4)):
        mesh.box(x - .45, x + .45, y - .55, y + .55, 13.97, 14.37,
                 'metal_panel', '#858986', 'd')
