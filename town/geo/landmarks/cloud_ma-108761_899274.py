"""Barn Shops long retail hall. Survey places the gable south of the old polygon.
Survey sections in ridge coordinates. All fenestration and trim designed.
"""
from math import pi
from mesh import Mesh

NAME = 'long_market_hall'
IDS = ['ma-108761_899274']
siding, wall = 'clapboard', '#b89a6c'
roof, cap = 'roof_asphalt', '#514f4d'
trim, dark, accent, glass = '#f2e7cc', '#3c4439', '#34554d', '#354a50'


def build(b, lod, m, pieces):
    q = Mesh()

    def run(left, right, line):
        # Constant section between the two gables. Keep the rake and soffit at distance.
        q.extrude([(line[0][0], -1.2), *[(y, h-.08) for y, h in line],
                   (line[-1][0], -1.2)], left, right, siding, wall)
        a, b = line[:2]
        c, d = line[-2:]
        path = [(a[0]-.24, a[1]-.24*(b[1]-a[1])/(b[0]-a[0])),
                *line[1:-1], (d[0]+.24, d[1]+.24*(d[1]-c[1])/(d[0]-c[0]))]
        profile = path + [(y, h-.14) for y, h in reversed(path)]
        q.extrude(profile, left-.21, right+.21, roof, cap, caps=False)
        for x in (left-.24, right+.21):
            q.extrude(profile, x, x+.03, 'paint', trim)
        for y, h in path[::len(path)-1]:
            q.box(left-.23, right+.23, y-.04, y+.04, h-.18, h-.05, 'metal', trim)

    def face(x, y, angle, length, height, bays):
        w = Mesh()
        box = w.box
        box(.015, length-.015, -.045, -.006, -1.22, .105, 'concrete', '#928b80')
        for edge in (.07, length-.07):
            box(edge-.07, edge+.07, -.066, -.006, .12, height, 'paint', trim)
        if not lod:
            box(.19, .265, -.125, -.04, .14, height, 'metal', trim)
            for z in (.4, height-.38):
                box(.174, .28, -.14, -.035, z, z+.05, 'metal', dark)
        for u, width, low, high, kind in bays:
            a, b = u-width/2, u+width/2
            door = kind == 'door'
            if lod:
                box(a-.08, b+.08, -.055, .01, low-.07, high+.09, 'paint', trim)
                box(a, b, -.08, -.05, low, high, 'wood' if door else 'glass', accent if door else glass)
                continue
            for edge in (a, b):
                box(edge-.055, edge+.055, -.15, -.005, low, high, 'wood', trim, skip='du')
            box(a-.09, b+.09, -.17, .029, high, high+.12, 'paint', trim)
            box(a-.09, b+.09, -.21, .038, low-.08, low, 'paint', trim)
            if door:
                box(a, b, -.05, .021, low, high, 'wood', accent)
                box(a-.26, b+.26, -.84, .02, -.45, low-.03, 'concrete', '#aaa295')
                box(b+.2, b+.36, -.17, .01, 1.68, 2.04, 'metal', dark)
                box(b+.22, b+.34, -.23, -.17, 1.74, 1.96, 'lit_glass', '#ffdfa9')
                if width > 1.5:
                    box(u-.024, u+.024, -.095, -.044, low+.01, high-.01, "wood", dark)
                for i in range(round(width)):
                    l = a+i*width/round(width)
                    r = l+width/round(width)
                    box(l+.09, r-.09, -.08, -.045, low+1, high-.13, 'glass', glass)
                    box(l+.14, r-.14, -.07, -.04, low+.17, low+.79, 'wood', dark)
                    pull = l+.14 if i else r-.14
                    box(pull-.02, pull+.02, -.16, -.046, low+.84, low+1.08, 'metal', '#c89e61')
                    box(l+.07, r-.07, -.11, -.07, high-.56, high-.52, 'wood', trim)
                continue
            box(a+.02, b-.02, -.038, .02, low, high, 'glass', glass)
            for j in range(1, 4):
                t = a+j*width/4
                box(t-.027, t+.027, -.096, -.03, low+.01, high-.01, 'paint', trim)
            box(a+.05, b-.05, -.11, -.04, high-.48, high-.41, 'wood', trim)
            if low < .75:
                box(a, b, -.085, .025, .14, low-.09, 'paint', accent)
                for j in range(3):
                    l = a+j*width/3
                    box(l+.06, l+width/3-.06, -.115, -.08, .2, low-.15, 'wood', dark)
        q.add(w, (x, y, 0), yaw=angle)

    run(-12.14, 11.38, [(-10.39, 3.19), (-4.68, 5.55), (1.18, 3.16)])

    # Paired shop entries under separate plank hoods on the parking side.
    face(11.38, 1.18, pi, 23.52, 3, [
        (2.5, 3.4, .62, 2.43, 'show'), (5.96, 1.84, .15, 2.28, 'door'),
        (9.34, 3.42, .62, 2.43, 'show'), (13.78, 3.54, .62, 2.43, 'show'),
        (17.3, 1.84, .15, 2.28, 'door'), (20.82, 3.6, .62, 2.43, 'show')])
    for x in (5.42, -5.92):
        q.extrude([(1.14, 2.87), (2.28, 2.55), (2.28, 2.43), (1.14, 2.75)],
                  x-1.45, x+1.45, 'roof_seam', accent)
        for t in (x-1.28, x+1.28):
            q.box(t-.065, t+.065, 1.99, 2.12, -.3, 2.55, 'wood', trim)
            q.box(t-.11, t+.11, 1.94, 2.17, -.34, .34, 'stone', '#887762')
    face(-12.14, -10.39, 0, 23.52, 3, [
        (2.45, 2.82, .68, 2.36, 'show'), (5.8, 2.82, .68, 2.36, 'show'),
        (8.52, 1.14, .14, 2.27, 'door'), (12.24, 2.4, 1.26, 2.36, 'high'),
        (16.2, 2.4, 1.26, 2.36, 'high'), (20.48, 1.92, .14, 2.27, 'door')])
    face(-12.14, 1.18, -pi/2, 11.57, 3, [
        (2.54, 2.82, .61, 2.38, 'show'), (5.86, 1.84, .14, 2.29, 'door'),
        (9.1, 2.82, .61, 2.38, 'show'), (5.86, 2.2, 3.4, 4.37, 'high')])
    face(11.38, -10.39, pi/2, 11.57, 3, [
        (1.65, 1.08, .13, 2.26, 'door'), (4.9, 2, 1.21, 2.32, 'high'),
        (8.55, 2, 1.21, 2.32, 'high')])
    for i in range(10):
        z = 3.46+i*.085
        q.box(11.39, 11.51, -5.34, -4.02, z, z+.062, 'metal', dark)
    m.add(q, yaw=.0526)
