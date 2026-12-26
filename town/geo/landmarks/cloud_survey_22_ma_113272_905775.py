"""Knightly Road building. LOOKS UNPROVEN.

MEASURED: asymmetric main gable, dark small north wing, two roof returns.
FOUND: MassGIS confirms the large blue-gray roof and south road approach.
INFERRED: wall finish and openings; north annex planes have tree interference.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, chimney, face, pitched, turned, wall

NAME = 'cloud_survey_22_ma_113272_905775'
IDS = ['ma-113272_905775']
ANGLE = -.50
RIDGE = -.72
ROOF = '#657680'
CLAP = '#86917c'
TRIM = '#e5ddc7'


def main_height(u, v):
    return 9.65 - .655 * abs(u - RIDGE) + .003 * v


def edge(mesh, a, b, top, lod, part):
    def finish(m, length):
        za, zb = top(*a), top(*b)
        low = min(za, zb) - .07
        openings = []
        if length > 3.2:
            front = part == 'main' and (a[1] + b[1]) / 2 > 12
            if front and a[0] > 2:
                openings.append(W(length * .47, 1.02, .08, 2.18, door=True,
                                  depth=.17, frame=TRIM, leaf='#656a65', head=None, sill=False))
            for x in ([length * .5] if length < 6 else [length * .20, length * .77]):
                if front and a[0] > 2 and abs(x - length * .47) < 1.35:
                    continue
                openings.append(W(x, .95, .85 if part == 'annex' else 1.05, min(2.51, low - .18), bars=(0, 1),
                                  frame=TRIM, head=None, depth=.13, sill=False))
                if part == 'main' and low > 4.65:
                    openings.append(W(x, .82, 3.34, 4.54, bars=(0, 1),
                                      frame=TRIM, head=None, depth=.13, sill=False))
        wall(m, length, -.66, low, CLAP, openings, lod, 'clapboard')
        m.poly([(0, 0, low), (length, 0, low), (length, 0, zb), (0, 0, za)],
               'clapboard', CLAP)
        if lod:
            return
        m.poly([(0, -.048, za - .15), (length, -.048, zb - .15),
                (length, -.048, zb), (0, -.048, za)], 'paint', TRIM)
        for w in openings:
            for x in (w['x0'] - .055, w['x1']):
                bx(m, x, x + .055, 0, .03, w['z0'], w['z1'], TRIM, 'wood', 'b')
            if not w.get('door'):
                for z in (w['z0'] - .055, w['z1']):
                    bx(m, w['x0'] - .055, w['x1'] + .055, 0, .03,
                       z, z + .055, TRIM, 'wood', 'b')
            if w.get('door'):
                x = (w['x0'] + w['x1']) / 2
                bx(m, x - .77, x + .77, 0, .5, -.18, .07, '#a29e92', 'concrete', 'b')
                m.poly([(x - .8, -.64, 2.43), (x + .8, -.64, 2.43),
                        (x + .8, 0, 2.67), (x - .8, 0, 2.67)], 'roof_asphalt', ROOF)
                bx(m, x - .8, x + .8, .61, .65, 2.34, 2.43, TRIM, 'wood', 'b')
                bx(m, x - .85, x - .68, 0, .14, 1.96, 2.25, '#5b5b54', 'metal', 'b')
    face(mesh, a, b, finish)


def slab(mesh, ring, top, lod, omit):
    mesh.poly([(*p, top(*p)) for p in ring], 'roof_asphalt', ROOF)
    if lod:
        return
    mesh.poly([(*p, top(*p) - .14) for p in reversed(ring)], 'wood', TRIM)
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        if i not in omit:
            mesh.poly([(*a, top(*a) - .14), (*b, top(*b) - .14),
                       (*b, top(*b)), (*a, top(*a))], 'wood', TRIM)


def draw(mesh, record, lod, pieces):
    west, east, north, south = -7.01, 9.51, -6.22, 13.34
    for a, b, omit in ((west - .35, RIDGE, (1,)), (RIDGE, east + .35, (3,))):
        slab(mesh, [(a, north - .35), (b, north - .35),
                    (b, south + .35), (a, south + .35)], main_height, lod, omit)
    outline = [(west, north), (RIDGE, north), (east, north),
               (east, south), (RIDGE, south), (west, south)]
    for a, b in zip(outline, outline[1:] + outline[:1]):
        edge(mesh, a, b, main_height, lod, 'main')

    # Rectangular connector runs beneath the north gable.
    connector = [(-7.04, -11.17), (-4.68, -11.17),
                 (-4.68, -6.15), (-7.04, -6.15)]
    def link_height(u, v):
        return 3.36 + .22 * (u + 6)

    slab(mesh, [(-7.38, -11.32), (-4.34, -11.32),
                (-4.34, -6.15), (-7.38, -6.15)], link_height, lod, (2,))
    for a, b in zip(connector, connector[1:] + connector[:1]):
        edge(mesh, a, b, link_height, lod, 'link')
    # The short roof at the tree line is supported by the survey hip fit.
    a, b, c, d = -8.51, -1.79, -20.89, -11.04
    pitched(mesh, a, b, c, d, 2.30, 32.7, axis='v', hip=True,
            over=.33, color='#59646b', lod=lod)
    ring = [(a, c), (b, c), (b, d), (a, d)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        edge(mesh, p, q, lambda u, v: 2.30, lod, 'annex')
    chimney(mesh, -.05, 6.73, main_height(-.05, 6.73) - .16, 10.19,
            w=.47, d=.56, lod=lod)


draw.angle = ANGLE
build = turned(draw)
