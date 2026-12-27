"""Two-storey Colonial inferred from parcel. Brown roof, lower ell and rear shed surveyed.
Survey sections in ridge coordinates. All fenestration and trim designed.
"""
from math import pi
from mesh import Mesh

NAME = 'orchard_colonial'
IDS = ['ma-109316_899070']
siding, wall = 'clapboard', '#dfd9bd'
roof, cap = 'roof_asphalt', '#775e50'
trim, dark, accent, glass = '#faf1dc', '#29453e', '#974634', '#394954'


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
                lamp = -.36 if width == 1.1 else -.17
                box(b+.14, b+.26, lamp, .01, 1.68, 2.04, 'metal', dark)
                box(b+.15, b+.25, lamp-.06, lamp, 1.74, 1.96, 'lit_glass', '#ffdfa9')
                for i in range(round(width)):
                    l = a+i*width/round(width)
                    r = l+width/round(width)
                    box(l+.09, r-.09, -.08, -.045, low+1, high-.13, 'glass', glass)
                    box(l+.14, r-.14, -.07, -.04, low+.17, low+.79, 'wood', dark)
                    box(r-.16, r-.12, -.16, -.046, low+.84, low+1.08, 'metal', '#c89e61')
                    box(l+.07, r-.07, -.11, -.07, high-.56, high-.52, 'wood', trim)
                continue
            box(a+.02, b-.02, -.042, .02, low, high, 'glass', glass)
            for j in (1, 2):
                t = a+width*j/3
                box(t-.014, t+.014, -.087, -.034, low+.02, high-.02, 'wood', trim)
            for j in (1, 2, 3):
                t = low+(high-low)*j/4
                r = .034 if j == 2 else .014
                box(a+.03, b-.03, -.105, -.05, t-r, t+r, 'wood', trim)
            if kind == 'shutter':
                for t in (a-.26, b+.26):
                    box(t-.18, t+.18, -.081, .015, low, high, 'wood', dark)
                    for j in range(16):
                        z = low+.075+j*(high-low-.15)/16
                        box(t-.14, t+.14, -.102, -.075, z, z+.034, 'wood', '#40584b')
        q.add(w, (x, y, 0), yaw=angle)

    run(-10.15, 1.07, [(-5.23, 5.96), (-1.21, 7.76), (3.7, 5.72)])
    run(1.07, 4.28, [(-2.42, 5.98), (.09, 7.09), (3.69, 5.68)])
    run(4.28, 12.29, [(-4.04, 3.05), (-.64, 4.71), (3.66, 2.68)])
    run(-10.13, -5.96, [(3.70, 4.17), (7.89, 3.28)])
    q.box(1.07, 4.28, -5.22, -2.41, -1.13, 3.21, siding, wall)
    q.extrude([(-5.22, 3.19), (-2.42, 3.19), (-2.42, 4.86), (-5.22, 3.31)],
              1.07, 4.28, siding, wall)
    q.extrude([(-5.44, 3.14), (-2.4, 4.8), (-2.4, 4.94), (-5.44, 3.28)],
              1.04, 4.36, roof, cap)
    q.box(-9.88, -9.08, -1.87, -.97, 7.28, 8.68, 'brick', '#975746')
    q.box(-9.94, -9.02, -1.93, -.91, 8.68, 8.83, 'stone', '#948779')

    upper = [(u, .94, 3.76, 5.13, 'shutter') for u in (1.52, 5.61, 9.7)]
    face(-10.15, -5.23, 0, 11.22, 5.81, upper+[
        (1.52, 1, .91, 2.39, 'shutter'), (3.57, 1, .91, 2.39, 'shutter'),
        (5.61, 1.1, .15, 2.31, 'door'), (7.65, 1, .91, 2.39, 'shutter'),
        (9.7, 1, .91, 2.39, 'shutter')])
    # Broken-out entry surround and shallow pediment.
    for x in (-5.29, -3.79):
        q.box(x-.09, x+.09, -5.51, -5.26, .11, 2.52, 'paint', trim)
        q.box(x-.13, x+.13, -5.56, -5.24, 2.41, 2.57, 'paint', trim)
    hood = Mesh()
    hood.extrude([(3.4, 2.56), (4.54, 3.05), (5.68, 2.56)], -5.98, -5.19, 'paint', trim)
    q.add(hood, yaw=pi/2)
    face(1.11, -5.22, 0, 3.14, 3.08, [(1.57, 1.81, .88, 2.32, 'pair')])
    face(4.33, -4.04, 0, 7.96, 2.9, [
        (1.28, 1, .14, 2.24, 'door'), (4.11, 1.2, .95, 2.28, 'plain'),
        (6.3, 1.2, .95, 2.28, 'plain')])
    face(12.29, -4.04, pi/2, 7.7, 2.52, [
        (2, 1, .92, 2.32, 'shutter'), (5.45, 1, .92, 2.32, 'shutter'),
        (3.4, .72, 3, 3.77, 'plain')])
    face(-10.15, 3.7, -pi/2, 8.93, 5.59, [
        (u, .96, z, z+1.38, 'plain') for u in (2.24, 6.73) for z in (.94, 3.69)]
        + [(4.91, .79, 5.95, 6.81, 'plain')])
    face(-5.96, 7.89, pi, 4.17, 3.14, [
        (1.02, 1, .15, 2.24, 'door'), (2.97, 1.08, .96, 2.27, 'plain')])
    face(-5.96, 3.76, pi/2, 4.13, 3, [(2, 1.6, 1.1, 2.24, 'pair')])
    face(-10.13, 7.89, -pi/2, 4.13, 3, [(2, .94, 1.1, 2.24, 'plain')])
    face(4.25, 3.7, pi, 10.18, 5.5, [
        (u, 1, z, z+1.29, 'plain') for u in (1.65, 4.75, 8.3) for z in (1, 3.72)])
    face(12.29, 3.66, pi, 7.94, 2.5, [(u, 1.2, 1.17, 2.23, 'plain') for u in (2, 4, 6)])
    # Small louvred vent above the ell.
    for j in range(9):
        z = 4.95+j*.075
        q.box(4.29, 4.38, -.36, .53, z, z+.053, 'wood', dark)
    m.add(q, yaw=-.184)
