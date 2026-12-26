"""T-plan elementary school, Hadley. The municipal use label conflicts with the site.
MEASURED  2015 survey, shallow 1:6 roof planes, two diagonal gables and tall rear block.
FOUND  Brick piers, cream panels, metal roofs and round entrance detail match
the elementary school photograph at https://www.hadleyschools.org/
The T outline and entrance walk persist in 2025
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Edge 5 faces the public approach.
MADE UP  Bay rhythm away from the entry, hidden sides, roof fittings and shades.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_care import street_wall
from old_campus_common import (W, bays, bx, cornice, downpipe, face, flat_roof,
                               lamp, louvre, plant, q, shade, turned, uv)

NAME = 'codex_elementary'
IDS = ['ma-110507_900778']
from mesh import Mesh
from letters import sign

BRICK = '#c88a75'
LIGHT = '#e6daaa'
METAL = '#c8c6be'
DARK = '#494844'


def gable(m, half, start, end, eave, ridge, color, ends=(True, True)):
    # Cross section along x, ridge parallel to y, with folded metal verges.
    for a, b, low, high in [(-half, 0, eave, ridge), (0, half, ridge, eave)]:
        ps = [(a, start, low), (b, start, high), (b, end, high), (a, end, low)]
        m.poly(ps, 'roof_seam' if half < 10 else 'roof_membrane', color)
        if half < 10:
            for k in range(1, int((end-start)/.52)):
                y = start+k*.52
                m.poly([(a, y, low+.018), (b, y, high+.018),
                        (b, y+.034, high+.018), (a, y+.034, low+.018)], 'metal', DARK)
        m.poly([(x, y, z-.155) for x, y, z in reversed(ps)], 'paint', LIGHT)
        for j in (0, 2, 3 if a else 1):
            p, q = ps[j], ps[(j+1) % 4]
            m.poly([(*p[:2], p[2]-.155), (*q[:2], q[2]-.155), q, p], 'metal', DARK)
    for i, y in enumerate((start+.37, end-.37)):
        if ends[i]:
            tri = [(-half, y, eave-.18), (half, y, eave-.18), (0, y, ridge-.08)]
            m.poly(tri if i == 0 else tri[::-1], 'stucco', LIGHT)


def entry(m, lod):
    p = Mesh()
    gable(p, 3.83, -.37, 6.45, 4.42, 6.1, '#bfb7a6', (True, False))
    gable(p, 5.98, 5.81, 22.1, 6.04, 8.56, '#c8c1b0')
    for x in (-3.26, 3.26):
        for y in (.45, 5.21):
            p.box(x-.32, x+.32, y-.32, y+.32, -.56, 3.96, 'brick', BRICK, 'du')
        p.box(x-.3, x+.3, .1, 6.21, 3.21, 4.31, 'stucco', LIGHT)
        p.box(x-.33, x+.33, .07, 6.25, 2.95, 3.21, 'brick', BRICK)
    p.box(-3.6, 3.6, 0, .62, 2.78, 3.28, 'brick', BRICK)
    p.box(-3.55, 3.55, .03, .6, 3.28, 4.27, 'stucco', LIGHT, 'd')
    p.box(-2.95, 2.95, -.09, .05, 3.26, 3.71, 'paint', '#e6e2d8')
    sign(p, 'ELEMENTARY SCHOOL', 0, -.1, 3.32, .28, color='#847468', lod=lod)
    for x in (-3.26, 3.26):
        p.box(x-.31, x+.31, 2.5, 3.05, 0, 4.23, 'brick', BRICK, 'du')
        p.box(x-.335, x+.335, 2.45, 3.09, 1.71, 2.28, 'paint', '#f1f1ef')
    p.tube((0, .03, 4.41), (0, -.1, 4.41), .58, n=16, slot='metal', color=DARK)
    for x in (-5.71, 5.71):
        p.box(x-.16, x+.16, 6.52, 21.86, 4, 5.96, 'brick', BRICK)
    p.box(-5.93, 5.93, 6.18, 6.65, 3.28, 5.94, 'stucco', LIGHT)
    for x in (-5.5, -2.87, 2.87, 5.5):
        p.box(x-.19, x+.19, 6.1, 6.4, 3.22, 8.39-.42*abs(x), 'brick', BRICK)
    def lobby(f, length):
        ops = [W(4.61, 2.15, .12, 2.22, door=True, leaf=DARK, glass='#627680'),
               W(2, 2.58, .61, 2.72, head=None), W(7.22, 2.58, .61, 2.72, head=None)]
        if not lod:
            ops.append(W(4.61, 2.15, 2.31, 2.72, head=None, sill=False,
                         frame=DARK, bars=(1, 0), glass='#526574'))
            bx(f, 3.35, 5.87, 0, .12, 2.72, 2.84, '#b9af9d', 'stone')
            for x in (3.42, 5.8):
                bx(f, x-.082, x+.082, 0, .13, .12, 2.72, '#645950', 'metal_panel')
        street_wall(f, length, -1.2, 3.47, BRICK, ops, lod)

    face(p, (-4.61, 5.94), (4.61, 5.94), lobby)
    if not lod:
        for x in (-3.26, 3.26):
            for y in (.45, 2.78, 5.21):
                p.box(x-.36, x+.36, y-.36, y+.36, .12, .36, 'concrete', '#a99c90', 'd')
                p.box(x-.38, x+.38, y-.38, y+.38, .36, .43, 'stone', '#cbbfaf', 'd')
        p.extrude([(-.34, .12), (-2, -.01), (-2, -.18), (-.34, -.18)],
                  -2.82, 2.82, 'concrete', '#b1ab9d')
        p.box(-1.33, 1.33, 4.45, 5.83, .12, .135, 'metal_panel', '#464443', 'd')
        for x in bays(2.62, 22):
            p.box(x-1.32, x-1.3, 4.46, 5.82, .135, .14, 'metal', '#737475', 'dfb')
        for y in (1.3, 3.65):
            p.box(-3.54, 3.54, y, y+.018, .12, .125, 'concrete', '#6f6861', 'd')
    p.box(-3.56, 3.56, -.34, 6, -.6, .12, 'concrete', '#b1ab9d', 'd')
    m.add(p, at=(-21.55, -11.8, 0), yaw=-math.pi/4)


def draw(m, b, lod, pieces):
    # Two crossing classroom bars. The taller diagonal entrance bridges them.
    bar = Mesh()
    gable(bar, 13.06, -78.17, 71.87, 4.01, 6.18, METAL)
    m.add(bar, at=(0, 7.55, 0), yaw=math.pi/2)
    leg = Mesh()
    gable(leg, 13, -68.67, 7.56, 4.02, 6.19, METAL, (True, False))
    m.add(leg, at=(-2.02, 0, 0))
    entry(m, lod)
    if not lod:
        for x, y in [(-50, 7.55), (41, 7.55), (-2, -13), (-2, -25),
                     (-2, -33), (-2, -47), (-2, -57)]:
            m.box(x-.29, x+.29, y-.3, y+.3, 6.06, 6.62, 'metal', DARK, 'd')
            m.box(x-.41, x+.41, y-.42, y+.42, 6.62, 6.74, 'metal', METAL, 'd')

    def facade(a, b, service=False, end=False):
        def panel(f, length):
            count = max(1, round(length/4.13))
            ops = []
            for k, x in enumerate(bays(length, count)):
                if (end and k == count//2) or (service and k == 1):
                    ops.append(W(x, 1.97, .12, 2.22, door=True, leaf=DARK))
                elif not service or k % 3:
                    ops.append(W(x, min(3.3, length/count-.8), .86, 3.04, head=None, bars=(2, 1),
                                 glass='#35494b', frame='#71675b', depth=.18))
            street_wall(f, length, -1.2, 4.06, BRICK, ops, lod)
            bx(f, 0, length, 0, .038, 3.08, 3.84, LIGHT, 'stucco', 'blr')
            if lod:
                return
            for op in ops:
                if op.get('door'):
                    x = (op['x0']+op['x1'])/2
                    bx(f, x-1.4, x+1.4, 0, 1.45, -.3, .12, '#b5aea5', 'concrete', 'bd')
            for k in range(1, count):
                x = length*k/count
                bx(f, x-.21, x+.21, 0, .17, -.48, 3.87, shade(BRICK, .96+.03*(k%3)), 'brick')
            if service:
                louvre(f, length/count/2, 1.56, 1.56, 2.41)
                downpipe(f, .14, 3.56)
        face(m, a, b, panel)

    facade((-71.5, -5.3), (-22.15, -5.3))
    facade((-14.8, -12.6), (-14.8, -68.3))
    facade((-14.8, -68.3), (10.5, -68.3), end=True)
    facade((10.5, -68.3), (10.5, -5.3))
    facade((10.5, -5.3), (77.8, -5.3))
    facade((77.8, -5.3), (77.8, 20.4), end=True)
    facade((77.8, 20.4), (20, 20.4), True)
    facade((-32, 20.4), (-71.5, 20.4), True)
    facade((-71.5, 20.4), (-71.5, -5.3), end=True)

    rear = [(-23, 10.6), (20, 10.6), (20, 39.7), (-10, 39.7), (-10, 30), (-23, 30)]
    for i, a in enumerate(rear):
        def panel(f, length):
            z = 4 if i in (0, 3, 4, 5) else -1.2
            street_wall(f, length, z, 9.15, BRICK, [], lod)
            if not lod and i:
                for x in bays(length, max(1, round(length/7))):
                    louvre(f, x, 1.6, 6.66, 7.76)
        face(m, a, rear[(i+1) % len(rear)], panel)
    flat_roof(m, rear, 9, 9.15, '#d7d4cb', lod, DARK)
    low = [(-32, 20.4), (-23, 20.4), (-23, 30), (-10, 30), (-10, 39.7), (-32, 39.7)]
    for i in (3, 4, 5):
        face(m, low[i], low[(i+1) % 6],
             lambda f, length: street_wall(f, length, -1.2, 4.58, BRICK, [], lod))
    flat_roof(m, low, 4.37, 4.58, '#cfcdc2', lod, DARK)
    m.box(-30.5, -23.1, 20.45, 35, 4.35, 5.42, 'metal_panel', '#bdbab3', 'd')
    m.box(-23.1, -10.1, 30.05, 34.91, 4.35, 5.39, 'metal_panel', '#bdbab3', 'ld')
    m.box(-25.1, -23.8, 17.8, 19.22, 4.12, 11.72, 'brick', BRICK, 'd')
    for x in (-13, 9):
        plant(m, x, 24, 9, 2.4, 4.35, 1.44, lod)


draw.angle = -13.596
build = turned(draw)
