"""Weathered farmhouse. Measured roof sections and two flues from B24.
Found east and south faces in Hadley Historical Commission guide p45 upper pair.
Inferred door leaves, invented north and west sash pattern. See research.
"""
from math import pi
from mesh import Mesh

NAME = 'russet_seams'
IDS = ['ma-109592_899258']


def build(b, lod, m, pieces):
    a = Mesh()
    board, faded, casing = '#706962', '#756e64', '#839685'
    roof, iron, stone = '#b6684c', '#393833', '#827b6c'

    def elevation(x, y, angle, width, plate, bays):
        wall = Mesh()

        def siding(l, r, bottom, top, colour):
            wall.poly([(l, 0, bottom), (r, 0, bottom), (r, 0, top), (l, 0, top)],
                      'clapboard', colour)

        wall.box(0, width, .006, .21, -.47, .27, 'stone', stone)
        last = 0
        for j, (u, door) in enumerate(bays):
            colour = faded if j % 3 == 1 else board
            half = .56 if door else .46
            l, r = u-half, u+half
            siding(last, l, .25, plate, colour)
            foot = .25
            for k in range(2 if plate > 5 else 1):
                entry = door and k == 0
                z, h = (.32, 2.12) if entry else (.94+2.83*k, 1.54)
                siding(l, r, foot, z, colour)
                foot = z+h
                if lod:
                    wall.poly([(l, 0, z), (r, 0, z), (r, 0, foot), (l, 0, foot)],
                              'wood' if entry else 'glass', '#8c5341' if entry else '#728182')
                    continue
                wall.box(l, r, .142, .18, z, foot, 'wood' if entry else 'glass',
                         '#8c5341' if entry else '#728182')
                for v in (l, r):
                    wall.box(v-.052, v+.052, -.053, .152, z-.032, foot+.03,
                             'wood', casing)
                wall.box(l-.07, r+.07, -.096, .153, z-.09, z+.012, 'wood', '#787369')
                wall.box(l-.08, r+.08, -.075, .155, foot-.01, foot+.105, 'wood', casing)
                if lod:
                    continue
                if entry:
                    for v in (l-.088, r+.088):
                        wall.box(v-.052, v+.052, -.09, .065, z-.05, foot+.07, 'wood', '#617867')
                        wall.box(v-.08, v+.08, -.117, .068, foot-.06, foot+.08, 'wood', '#889489')
                    wall.box(l-.17, r+.17, -.12, -.01, foot+.09, foot+.52, 'wood', casing)
                    wall.box(l-.21, r+.21, -.17, .03, foot+.5, foot+.58, 'wood', '#7c8978')
                    wall.box(l+.05, r-.05, -.14, -.11, foot+.15, foot+.39, 'glass', '#403d37')
                    for dx in (-.22, .22):
                        for dz in (.22, 1.04):
                            wall.box(u+dx-.17, u+dx+.17, .105, .145, z+dz, z+dz+.69, 'wood', '#774333')
                    wall.box(r-.17, r-.105, .018, .15, 1.28, 1.37, 'metal', '#b39a66')
                else:
                    for q in range(1, 6):
                        wall.box(l+.025, r-.025, .085, .146, z+q*h/6-.014, z+q*h/6+.014,
                                 'wood', '#958e7d' if q != 3 else '#b3a68f')
                    for v in (u-.13, u+.13):
                        wall.box(v-.012, v+.012, .073, .14, z+.02, foot-.025, 'wood', '#827e70')
            siding(l, r, foot, plate, colour)
            last = r
        siding(last, width, .25, plate, board)
        wall.box(.01, width-.01, -.08, .06, plate-.18, plate-.055, 'wood', '#464239')
        a.add(wall, (x, y, 0), angle)

    elevation(1.7, -5.42, 0, 12.44, 5.92,
              [(1.43, False), (3.57, False), (6.2, True), (8.89, False), (11, False)])
    elevation(14.14, -5.42, pi/2, 9.64, 5.92, [(1.68, False), (4.18, False), (7.25, True)])
    elevation(14.14, 4.22, pi, 12.44, 5.92, [(u, False) for u in (1.8, 4.3, 8.8, 11)])
    elevation(1.7, 4.22, -pi/2, 9.64, 5.92, [(8.6, False)])
    elevation(-16.19, -3.1, 0, 17.89, 2.82,
              [(1.42, False), (3.9, False), (6.5, True), (10.7, False), (13, False), (15.8, False)])
    elevation(1.7, 4.22, pi, 17.89, 2.82, [(u, False) for u in (2, 5, 9.6, 15)])
    elevation(-16.19, 4.22, -pi/2, 7.32, 3.05, [(1.6, False), (4.4, True)])
    # Each addition has its own plate and folded roof.
    for x, end, south, north, centre, peak, plate in [
            (1.7, 14.14, -6.19, 4.36, -1.28, 8.94, 5.92),
            (-7.2, 1.7, -3.55, 4.33, -.09, 4.94, 2.82),
            (-16.19, -7.2, -3.58, 4.35, .02, 5.32, 3.05)]:
        # Follow both undersides into the roof thickness. The southern
        # overhang is much deeper on the principal block than on the ell.
        l = -5.43 if x == 1.7 else -3.115
        r = 4.23
        bottom = (2.73 if x < -8 else 2.74) if x < 0 else plate-.28
        a.extrude([(l, bottom), (r, bottom),
                   (r, plate+(north-r)*(peak-plate)/(north-centre)-.06),
                   (centre, peak-.06),
                   (l, plate+(l-south)*(peak-plate)/(centre-south)-.06)],
                  x+.005, end-.005, 'clapboard', board)
        for v, e in [(south, plate), (north, plate)]:
            a.extrude([(v, e-.11), (centre, peak-.11), (centre, peak), (v, e)],
                      x-.16, end+.16, 'roof_seam', roof)
            if not lod:
                for q in range(int((end-x)/.46)):
                    u = x+.18+.46*q
                    a.tube((u, v, e), (u, centre, peak), .019, n=5, slot='metal', color='#884832')
    a.box(14.12, 14.22, -1.72, -.91, 6.36, 7.59, 'wood', casing)
    a.box(14.21, 14.24, -1.64, -.99, 6.46, 7.51, 'glass', '#333739')
    if not lod:
        for x in (1.78, 14.05):
            a.box(x-.075, x+.075, -5.48, -5.39, .24, 5.87, 'wood', '#4e4a40')
        for x in (-15.95, -7.5):
            a.tube((x, 4.31, .16), (x, 4.31, 3.03), .055, slot='metal', color=iron)
        a.box(14.19, 14.26, -1.69, -.96, 6.93, 6.99, 'wood', casing)
    for x, y, base, top, w in [(8.58, -1.3, 8.25, 10.52, .52), (-2.8, .16, 4.39, 7.12, .32)]:
        a.box(x-w, x+w, y-w, y+w, base, top, 'brick', '#8e5645')
        a.box(x-w-.06, x+w+.06, y-w-.06, y+w+.06, top-.21, top-.08, 'brick', '#764537')
        a.box(x-w-.09, x+w+.09, y-w-.09, y+w+.09, top+.09, top+.15, 'metal', iron)
        a.box(x-w+.06, x+w-.06, y-w+.06, y+w-.06, top-.01, top+.12, 'metal', iron)
    for x, y, t, n in [(14.14, 1.83, pi/2, 2), (7.9, -5.42, 0, 4),
                       (-9.69, -3.1, 0, 3), (-16.19, -.18, -pi/2, 2)]:
        stair = Mesh()
        for j in range(n):
            stair.box(-.86, .86, -.55-.31*j, -.24-.31*j if j else .05,
                      -.42, .3-j*(.155 if x > 14 else .13 if n == 2 else .145), 'stone', stone)
        a.add(stair, (x, y, 0), t)
    m.add(a, yaw=.0649)
