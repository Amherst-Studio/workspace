"""Field Cape. Survey gables, long shed dormer and lower ell.
Town photo for the entry and flanking sash. Other elevations designed.
"""
from math import atan2, pi
from mesh import Mesh

NAME = 'Field Cape'
IDS = ['toa-16892']
WALL, TRIM, ROOF = '#e1e3dc', '#f5f2e8', '#696765'
IRON, BASE, GLASS = '#373d40', '#595959', '#384850'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    # Profiles run west to east. Extrude towards the back, then turn into
    # the survey frame. The thin white lower layer forms the soffit and rakes.
    def run(profile, back, front, material, colour):
        part = Mesh()
        part.extrude(profile, -front, -back, material, colour)
        house.add(part, yaw=-pi/2)

    def cover(line, back, front):
        for a, c in zip(line, line[1:]):
            for top, bottom, slot, colour in [(0, .065, 'roof_asphalt', ROOF),
                                               (.065, .195, 'paint', TRIM)]:
                run([(x, z-d) for (x, z), d in
                     [(a, top), (c, top), (c, bottom), (a, bottom)]],
                    back+top*.2, front-top*.2, slot, colour)

    def gable(left, peak, right, back, front, base, slope):
        l, r = left, right
        x, z = peak
        box(l, r, back, front, -1.2, base, 'stone', BASE)
        run([(l, base), (r, base), (r, z-slope*(r-x)-.13),
             (x, z-.13), (l, z-slope*(x-l)-.13)], back, front, 'clapboard', WALL)
        cover([(l-.22, z-slope*(x-l+.22)), peak,
               (r+.22, z-slope*(r-x+.22))], back-.19, front+.19)
        if not lod:
            for u in [l, r-.13]:
                for v in [back, front-.13]:
                    box(u-.025, u+.155, v-.025, v+.155, base-.045,
                        z-slope*abs(u+.065-x)-.244, 'paint', TRIM)

    gable(-6.06, (-.03, 7.33), 5.78, -2.12, 6.04, .65, .66)
    gable(.62, (3.05, 5.31), 5.77, 5.9, 7.44, .66, .635)
    gable(-3.03, (-.24, 5.34), 2.41, -9.61, -2, .71, .65)
    # The west shed dies into the main slope at x = -2.
    run([(-5.83, 3.37), (-5.83, 5.58), (-1.86, 5.93), (-1.86, 5.62)],
        -1.24, 4.86, 'clapboard', '#d9ddd8')
    cover([(-6.04, 5.73), (-1.84, 6.115)], -1.38, 5.01)

    def opening(x, y, angle, z=1.42, w=.81, h=1.39, door=False):
        frame = Mesh()
        def strip(a, c, low, high, depth, colour=TRIM, slot='paint'):
            frame.box(a, c, -depth, -.008 if depth < .05 else -.03 if depth < .06 else -.05, low, high, slot, colour, skip='b')
        r = w/2
        strip(-r-.085, r+.085, -.08, h+.1, .039)
        strip(-r, r, 0, h, .054, '#57463e' if door else GLASS,
              'wood' if door else 'glass')
        if not lod:
            for u in [-r-.075, r-.02]:
                strip(u, u+.093, .007, h-.006, .125)
            strip(-r-.115, r+.115, h, h+.11, .145)
            strip(-r-.12, r+.12, -.075, 0, .185, '#c0bdb1')
            if door:
                strip(-r+.07, r-.07, .47, h-.09, .072, '#313b40', 'glass')
                strip(-r+.065, r-.065, .1, .42, .08, '#928779')
                strip(-r+.01, r-.01, 1.12, 1.18, .087, '#735448')
                strip(r-.08, r-.035, .91, 1.12, .115, IRON, 'metal')
                frame.box(r-.19, r-.04, -.18, -.105, 1, 1.038, 'metal', '#ba935c')
            else:
                strip(-r+.01, r-.01, h*.5-.035, h*.5+.035, .103)
                for u in [-r/3, r/3]:
                    strip(u-.012, u+.012, .02, h-.02, .077)
                for v in [.25*h, .75*h]:
                    strip(-r+.025, r-.025, v-.012, v+.012, .08)
        house.add(frame, (x, y, z), angle)

    # Looking southeast from the lawn, positive x reads on the left.
    for x in (4.01, 4.99):
        opening(x, 7.44, pi)
    for x in (-5.02, -4.02, -1.68):
        opening(x, 6.04, pi, 1.43 if x < -2 else 1.64, .83,
                1.38 if x < -2 else 1.17)
    opening(-.77, 6.04, pi, 4.16, .78, 1.3)
    opening(1.97, 7.44, pi, .775, .95, 2.18, True)
    cover([(.76, 3.34), (1.97, 4.02), (3.18, 3.34)], 7.32, 8.64)
    run([(.85, 3.13), (3.09, 3.13), (1.97, 3.84)], 8.45, 8.54, 'paint', WALL)
    for x in (.99, 2.95):
        box(x-.06, x+.06, 8.31, 8.43, -.4, 3.32, 'paint', TRIM)
    for i in range(6):
        t = .76-.17*i
        end = 8.45+.29*i
        box(1.16, 2.78, 7.44 if not i else end-.29, end, -.69-i*.01, t, 'concrete', '#99968d')
        if not lod:
            box(1.13, 2.81, end-.27, end+.032, t-.055, t+.012, 'stone', '#c9c6b9')

    for y in (-.95, .13, 2.8, 4.93, 6.65):
        opening(5.78 if y < 6 else 5.77, y, pi/2)
    for y in (-.42, 1.76, 3.89):
        opening(-5.83, y, -pi/2, 4.03, .78, 1.14)
    for y in (2.55, 4.47, 5.42):
        opening(-6.06, y, -pi/2)
    opening(-6.06, .39, -pi/2, .81, .9, 2.06, True)
    box(-7.92, -6.06, -1.49, 1.74, .56, .8, 'wood', '#947961')
    for x in (-7.8, -6.24):
        for y in (-1.39, 1.63):
            box(x-.07, x+.07, y-.07, y+.07, -.85, 1.69, 'wood', TRIM)
    for i in range(6):
        box(-9.6+i*.28, -9.32+i*.28, -.98, .32, -.8-i*.01, -.16+i*.16, 'wood', '#927b62')
    for x in (-4.62, 3.62, 4.65):
        opening(x, -2.12, 0)
    for x in (-1.44, 1.26):
        opening(x, -2.12, 0, 5.17, .56, .72)
    for y in (-3.7, -6.09, -8.4):
        opening(2.41, y, pi/2, 1.57, .77, 1.18)
    for y in (-5.78, -7.69):
        opening(-3.03, y, -pi/2)
    for x in (-1.79, -.83, 1.25):
        opening(x, -9.61, 0)
    opening(-.24, -9.61, 0, 3.68, .59, .8)
    # Rails stop either side of the flight on the surveyed west landing.
    for y in (-1.39, 1.63):
        box(-7.88, -6.07, y-.055, y+.055, 1.67, 1.76, 'wood', TRIM)
        if not lod:
            for i in range(10):
                x = -7.65+i*.14
                box(x, x+.045, y-.024, y+.024, .79, 1.68, 'wood', TRIM)
    for a, c in [(-1.39, -.99), (.34, 1.63)]:
        box(-7.86, -7.74, a, c, 1.68, 1.77, 'wood', '#ebe7dc')
        y = c if a < 0 else a
        box(-7.85, -7.75, y-.05, y+.05, .76, 1.695, 'wood', TRIM)
        if not lod and a > 0:
            for i in range(8):
                y = .48+i*.14
                box(-7.82, -7.78, y, y+.047, .79, 1.69, 'wood', TRIM)

    if not lod:
        # Extend the west handrails to the downhill foot of the steps.
        for y in (-.99, .34):
            box(-9.51, -9.42, y-.045, y+.045, -.63, .8, 'wood', TRIM)
            house.tube((-9.49, y, .77), (-7.8, y, 1.73), .056,
                       n=8, slot='wood', color=TRIM)
            for i in range(1, 6):
                x = -9.47 + i*.28
                box(x-.025, x+.025, y-.026, y+.026,
                    -.19+i*.16, .77+i*.16, 'wood', TRIM)
        # Porch beam, post feet, dark lantern and letter box.
        box(.87, 3.07, 8.27, 8.47, 3.055, 3.2, 'wood', TRIM)
        for x in (.99, 2.95):
            box(x-.095, x+.095, 8.28, 8.46, -.34, .38, 'stone', BASE)
            box(x-.084, x+.084, 8.29, 8.45, .37, .51, 'wood', TRIM)
            box(x-.086, x+.086, 8.285, 8.455, 2.92, 3.08, 'wood', TRIM)
        box(.95, 1.34, 7.43, 7.57, 1.73, 1.99, 'metal', '#686764')
        box(.93, 1.36, 7.42, 7.6, 1.98, 2.03, 'metal', IRON)
        box(1.08, 1.21, 7.43, 7.63, 2.63, 2.7, 'metal', IRON)
        box(1.065, 1.225, 7.56, 7.72, 2.44, 2.64, 'glass', '#f8d697')
        for h in (2.41, 2.64):
            box(1.04, 1.25, 7.53, 7.75, h, h+.04, 'metal', IRON)
        for x, y, high, side in [(.73, 7.53, 3.49, -1), (5.64, -2.21, 3.25, 1),
                                 (-2.89, -9.7, 3.27, -1)]:
            path = [(x+.34*side, y, high), (x, y, high-.28),
                    (x, y, .53), (x, y+.22*(1 if y > 0 else -1), .41)]
            for start, end in zip(path, path[1:]):
                house.tube(start, end, .052, n=8, slot='metal', color=TRIM)
        for x, y0, y1, h in [(6, -2.28, 6.19, 3.22), (-6.28, -2.28, 6.19, 3.1),
                             (-3.25, -9.78, -2.14, 3.3), (2.63, -9.78, -2.14, 3.37)]:
            box(x-.072, x+.072, y0, y1, h, h+.125, 'metal', TRIM)
        # Meter and conduit on the service side.
        box(-3.19, -3.02, -4.21, -3.88, 1.54, 1.96, 'metal', '#878b84')
        house.tube((-3.18, -4.05, 1.77), (-3.27, -4.05, 1.77),
                   .105, slot='glass', color=GLASS)
        box(-3.115, -3.06, -4.08, -4.02, -.23, 1.58, 'metal', IRON)
    m.add(house, yaw=atan2(.569, .822))
