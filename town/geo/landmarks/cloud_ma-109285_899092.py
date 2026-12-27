"""Pale roof and stepped south skirt from 3DEP and MassGIS. Loft use inferred.
Survey sections in ridge coordinates. All fenestration and trim designed.
"""
from math import pi
from mesh import Mesh

NAME = 'yard_bank_barn'
IDS = ['ma-109285_899092']
siding, wall = 'board_batten', '#994e3e'
roof, cap = 'roof_seam', '#b7b7ae'
trim, dark, accent, glass = '#e4d8b9', '#47372d', '#586251', '#3c5054'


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
        start = left if left == -3.58 else left-.21
        end = right if right == -3.58 else right+.21
        q.extrude(profile, start, end, roof, cap, caps=False)
        for x in (start-.03, end):
            if -3.63 < x < -3.55:
                continue
            q.extrude(profile, x, x+.03, 'paint', trim)
        for y, h in path[::len(path)-1]:
            q.box(start, end, y-.04, y+.04, h-.18, h-.05, 'metal', trim)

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
            if lod and kind == 'slide':
                box(a-.09, b+.09, -.06, .01, low-.07, high+.12, 'wood', trim)
                box(a, b, -.09, -.05, low, high, 'wood', accent)
                box(a+.1, b-.1, -.105, -.08, high-.78, high-.15, 'glass', glass)
                box(u-.04, u+.04, -.13, -.09, low+.01, high-.01, 'wood', trim)
                continue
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
                for i in range(round(width)):
                    l = a+i*width/round(width)
                    r = l+width/round(width)
                    box(l+.09, r-.09, -.08, -.045, low+1, high-.13, 'glass', glass)
                    box(l+.14, r-.14, -.07, -.04, low+.17, low+.79, 'wood', dark)
                    box(r-.16, r-.12, -.16, -.046, low+.84, low+1.08, 'metal', '#c89e61')
                    box(l+.07, r-.07, -.11, -.07, high-.56, high-.52, 'wood', trim)
                continue
            if kind == 'slide':
                box(a, b, -.064, .025, low, high, 'wood', accent)
                box(a-.35, b+.35, -.21, -.16, high+.02, high+.1, 'metal', dark)
                for l, r in ((a, u), (u, b)):
                    for z in (low+.06, high-.15, high-.85):
                        box(l, r, -.107, -.078, z, z+.09, 'wood', trim)
                    for t in (l+.05, r-.05):
                        box(t-.045, t+.045, -.12, -.074, low+.02, high-.02, 'wood', trim, skip='du')
                    for i in range(3):
                        t = l+.14+i*(r-l-.2)/3
                        box(t, t+(r-l-.36)/3, -.085, -.06, high-.73, high-.19, 'glass', glass)
                    foot, head = (l+.08, r-.08) if l == a else (r-.08, l+.08)
                    w.tube((foot, -.12, low+.13), (head, -.12, high-.84), .065, n=6, color=trim)
                for t in (u-.16, u+.16):
                    box(t-.03, t+.03, -.175, -.08, 1, 1.29, 'metal', dark)
            else:
                box(a+.028, b-.028, -.04, .022, low, high, 'glass', glass)
                for j in range(1, 4):
                    t = a+j*width/4
                    box(t-.02, t+.02, -.095, -.04, low, high, 'wood', trim, skip='du')
                z = (low+high)/2
                box(a+.04, b-.04, -.098, -.046, z-.02, z+.02, 'wood', trim)
        if not lod:
            for j in range(1, int(length/.32)):
                t = j*.317
                box(t-.021, t+.021, -.026, .032, .13, height, siding, '#894030')
        q.add(w, (x, y, 0), yaw=angle)

    run(-13.19, -3.58, [(-5.55, 3.65), (-4, 4.44), (.08, 6.73), (4.48, 4.17)])
    run(-3.58, 14.4, [(-3.8, 4.56), (.08, 6.73), (4.48, 4.17)])
    # Rake over the exposed return at the south step.
    q.extrude([(-5.79, 3.53), (-4.25, 4.32), (-4.25, 4.18), (-5.79, 3.39)],
              -3.58, -3.54, 'paint', trim)
    face(-13.19, -5.55, 0, 9.61, 3.52, [
        (1.54, 1.44, 1.21, 2.3, 'light'), (4.84, 3.55, .09, 3.04, 'slide'),
        (8.11, 1.05, .14, 2.26, 'door')])
    face(-3.58, -3.8, 0, 17.98, 4.4, [
        (2.7, 4.1, .12, 3.64, 'slide'), (7.05, 1.64, 1.52, 2.56, 'light'),
        (10.4, 1.64, 1.52, 2.56, 'light'), (14.9, 3.9, .12, 3.64, 'slide')])
    face(14.4, 4.48, pi, 27.59, 4, [
        (u, 1.75, 2.04, 3.02, 'light') for u in (2.7, 6.5, 12, 15.8, 21.4, 25)])
    face(14.4, -3.8, pi/2, 8.28, 4, [
        (1.52, 1, .12, 2.24, 'door'), (5, 3.55, .07, 3.35, 'slide'),
        (3.88, 1.34, 4.36, 5.43, 'light')])
    face(-13.19, 4.48, -pi/2, 10.03, 3.5, [
        (2.2, 1.5, 1.35, 2.56, 'light'), (4.4, 1.52, 4.11, 5.36, 'light'),
        (7.64, 1.5, 1.35, 2.56, 'light')])
    m.add(q, yaw=-.057)
