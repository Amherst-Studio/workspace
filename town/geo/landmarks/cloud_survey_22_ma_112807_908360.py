"""Eastern Bayberry Lane residence. LOOKS UNPROVEN.

MEASURED: west garage gable, main gable, three roof projections and low links.
FOUND: the aerial shows a road-side drive, gray roofing and projecting bays.
INFERRED: cream clapboard, green shutters and exact window and door positions.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, pitched, q, turned, wall

NAME = 'cloud_survey_22_ma_112807_908360'
IDS = ['ma-112807_908360']
ANGLE = -6.53
CLAP = '#d4c6a4'
TRIM = '#ebe8dd'
SHUTTER = '#5d7167'
ROOF = '#68645c'


def facade(mesh, a, b, za, zb, lod, use, edges):
    def finish(frame, length):
        top = min(za, zb) - .035
        openings = []
        if use == 'garage':
            openings = [W(length * f, 2.69, -.02, 2.16, head=None, sill=False,
                          depth=.18, glass='#a5a49b', frame=TRIM)
                        for f in (.25, .75)]
        elif use == 'front':
            openings = [W(length * .43, 1.02, .21, 2.31, door=True, head=None,
                          sill=False, depth=.2, frame=TRIM, leaf=SHUTTER)]
            for t in (.11, .25, .65, .84):
                openings.append(W(length * t, 1.04, .92, 2.41, bars=(0, 1),
                                  head=None, sill=False, depth=.15, frame=TRIM))
        elif use == 'dormer':
            openings = [W(length / 2, .73, top - .93, top - .13,
                          bars=(0, 1), frame=TRIM, head=None, sill=False, depth=.10)]
        elif use != 'blind' and length > 3:
            for f in ((.5,) if length < 6 else (.24, .72)):
                openings.append(W(length * f, .98, .95, min(2.44, top - .10),
                                  bars=(0, 1), head=None, sill=False, frame=TRIM))
        wall(frame, length, -.72, top, CLAP, openings, lod, 'clapboard')
        if abs(za - zb) > .002:
            frame.poly([(0, 0, top), (length, 0, top),
                        (length, 0, zb), (0, 0, za)], 'clapboard', CLAP)
        else:
            q(frame, 0, length, top, za, 0, CLAP, 'clapboard')
        if lod:
            return
        for o in openings:
            left, right, low, high = (o[k] for k in ('x0','x1','z0','z1'))
            for x in (left - .068, right):
                bx(frame, x, x + .068, 0, .05, low, high, TRIM, 'wood', 'bdu')
            bx(frame, left - .068, right + .068, 0, .05, high, high + .070, TRIM, 'wood', 'bd')
            if use == 'garage':
                for i in range(1, 5):
                    z = i * .42
                    q(frame, left + .055, right - .055, z, z + .025, -.12, '#8d9085', 'metal_panel')
            elif not o.get('door'):
                bx(frame, left - .077, right + .077, 0, .065, low - .06, low, TRIM, 'wood', 'bu')
                if use == 'front':
                    for x in (left - .41, right + .09):
                        bx(frame, x, x + .30, 0, .036, low, high, SHUTTER, 'wood', 'b')
            else:
                x = (left + right) / 2
                bx(frame, x - .79, x + .79, 0, .70, -.16, .09, '#a3a094', 'concrete', 'b')
                bx(frame, x - .67, x + .67, 0, .36, .09, low, '#b5b0a0', 'concrete', 'b')
                frame.poly([(x - .86, -.75, 2.56), (x + .86, -.75, 2.56),
                        (x + .86, 0, 2.84), (x - .86, 0, 2.84)], 'roof_asphalt', ROOF)
                bx(frame, x - .86, x + .86, .72, .77, 2.46, 2.56, TRIM, 'wood', 'b')
        for x in edges:
            bx(frame, x, x+.065, 0, .044, -.28, top, TRIM, 'wood', 'b')
    face(mesh, a, b, finish)


def block(mesh, lod, bounds, eave, pitch, axis, front, blind=()):
    l, r, n, s = bounds
    points = [(l,n),(r,n),(r,s),(l,s)]
    for i, (a, b) in enumerate(zip(points, points[1:]+points[:1])):
        facade(mesh, a, b, eave, eave, lod, 'dormer' if front == 'dormer' and i == 2 else 'blind' if i in blind else front if i == 0 else '',
               (0.02,) if lod == 0 else ())
    pitched(mesh, l, r, n, s, eave, pitch, axis=axis, over=.34,
            color=ROOF, gable=CLAP, lod=lod)


def shed(mesh, lod, bounds, high, low, along_x=False, blind=()):
    l, r, n, s = bounds
    def height(u, v):
        t = (u - l) / (r - l) if along_x else (v - n) / (s - n)
        return high + (low - high) * t
    points = [(l,n),(r,n),(r,s),(l,s)]
    roof = [(l-.3,n-.3),(r+.3,n-.3),(r+.3,s+.3),(l-.3,s+.3)]
    mesh.poly([(*p, height(*p)) for p in roof], 'roof_asphalt', ROOF)
    if not lod:
        mesh.poly([(*p, height(*p) - .12) for p in reversed(roof)], 'wood', TRIM)
        for a,b in zip(roof, roof[1:] + roof[:1]):
            mesh.poly([(*a,height(*a)-.12),(*b,height(*b)-.12),
                       (*b,height(*b)),(*a,height(*a))], 'wood', TRIM)
    for i, (a, b) in enumerate(zip(points, points[1:] + points[:1])):
        facade(mesh, a, b, height(*a), height(*b), lod, 'blind' if i in blind else '', ())


def draw(mesh, record, lod, pieces):
    block(mesh, lod, (-14.58,-6.30,-8.98,3.27), 3.30, 44.0, 'v', 'garage')
    block(mesh, lod, (-6.48,-2.44,-5.18,.42), 3.50, 21.8, 'u', '', (1,))
    block(mesh, lod, (-2.53,11.55,-5.18,5.77), 4.12, 41.5, 'u', 'front', (1, 2, 3))
    shed(mesh, lod, (11.51,13.70,-5.09,5.65), 4.16, 3.73, True, (3,))
    shed(mesh, lod, (-4.16,13.70,5.66,7.89), 4.19, 3.60, blind=(0,))
    shed(mesh, lod, (-4.20,-2.49,.37,5.69), 3.86, 3.73, blind=(1,))
    for u, peak in ((.35,7.22),(4.85,7.76),(9.10,7.34)):
        width = 1.02
        eave = peak - .77
        block(mesh, lod, (u-width,u+width,1.45,4.22), eave, 37.0, 'v', 'dormer', (0, 1, 3))


draw.angle = ANGLE
build = turned(draw)
