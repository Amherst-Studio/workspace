"""Three connected gables and an offset ridge.

MEASURED  Local footprint sections, ridge heights, and slopes from USGS 2015.
FOUND     MassGIS 2023 aerials support the cross gable and projecting entry.
INFERRED  Eave detailing, wing interfaces and chimney profile.
MADE UP   Wall finish, openings, hardware and colours. LOOKS UNPROVEN.
"""
from math import pi
from mesh import Mesh

NAME = "Cross gable and saltbox wings"
IDS = ["toa-15210"]
TRIM = "#ece8da"
SLATE = "#756f68"


def build(b, lod, m, pieces):
    if b["id"] not in IDS or b.get("protected"):
        raise ValueError("Unexpected or protected record")
    house = Mesh()
    wall = "#c6bda4"

    def section(x0, x1, y0, y1, profile, turn=False):
        block = Mesh()
        # Traverse a west-east roof section, extruding along local north.
        block.box(x0, x1, y0, y1, -1.16, .34, "stone", "#847e72")
        for (a, h), (c, k) in zip(profile, profile[1:]):
            for y, flip in ((y0, False), (y1, True)):
                face = [(a, y, .34), (c, y, .34), (c, y, k), (a, y, h)]
                block.poly(face[::-1] if flip else face, "clapboard", wall)
            lo = a - (.24 if a == x0 else 0)
            hi = c + (.24 if c == x1 else 0)
            slope = (k - h) / (c - a)
            left, right = h + (lo - a)*slope, k + (hi - c)*slope
            top = [(lo, y0-.23, left), (hi, y0-.23, right),
                   (hi, y1+.23, right), (lo, y1+.23, left)]
            bottom = [(x, y, z-.14) for x, y, z in top]
            block.poly(top, "roof_asphalt", SLATE)
            block.poly(bottom[::-1], "paint", TRIM)
            for j in range(4):
                block.poly([bottom[j-1], bottom[j], top[j], top[j-1]], "paint", TRIM)
        for i, edge in ((0, x0), (-1, x1)):
            height = profile[i][1]
            face = [(edge, y0, .34), (edge, y1, .34), (edge, y1, height), (edge, y0, height)]
            block.poly(face if i else face[::-1], "clapboard", wall)
            if not lod:
                for y in (y0+.045, y1-.045):
                    block.box(edge-.045, edge+.045, y-.08, y+.08, .34, height-.36, "paint", TRIM, skip="d")
                block.box(edge-.055, edge+.055, y0-.04, y1+.04, height-.35, height-.17, "paint", TRIM)

        house.add(block, yaw=pi/2 if turn else 0)

    def opening(x, y, angle, base, door=False, attic=False):
        unit = Mesh()
        width = .34 if attic else .47
        height = 2.12 if door else (.76 if attic else 1.36)
        def panel(a, c, lo, hi, depth, colour=TRIM, slot="paint"):
            # Seat each layer against the previous one. Repeated flush
            # back faces produce a flickering second surface.
            back = .01 if depth == .048 else (-.045 if depth <= .068 or depth > .14 else -.067)
            unit.box(a, c, -depth, back, lo, hi, slot, colour, skip="b")
        w, h = width, height
        panel(-w-.086, w+.086, -.055, h+.09, .048)
        panel(-w, w, 0, h, .068, "#374841" if door else "#334652", "paint" if door else "glass")
        if not lod:
            if door:
                panel(-w-.19, w+.19, h+.14, h+.24, .23)
                for a in (-w-.15, w+.09):
                    panel(a, a+.06, .015, h+.056, .12)
            panel(-w-.13, w+.13, -.094, -.04, .16)
            panel(-w-.115, w+.115, h+.06, h+.14, .143)
            for a in (-w, w-.038):
                panel(a+.005, a+.033, .01, h-.01, .098)
            if door:
                panel(-w+.11, w-.11, 1.11, 1.92, .08, "#415359", "glass")
                for a in [-.36, .04]:
                    panel(a, a+.32, .14, .94, .09, "#45564d")
                panel(-.41, -.36, .99, 1.06, .127, "#a78a54", "metal")
            else:
                panel(-.015, .015, .01, h-.01, .082)
                panel(-w+.04, w-.04, h*.5-.033, h*.5+.033, .094)
                if not attic:
                    for z in (h*.25, h*.75):
                        panel(-w+.04, w-.04, z-.013, z+.013, .085)
        house.add(unit, (x, y, base), yaw=angle)


    # Local north rises 0.102 radians west of world north. Three
    # independent rooflines replace the single long generated ridge.
    section(-4.61, 2.59, -17.43, -1.99,
            [(-4.61, 3.59), (-1.97, 5.23), (2.59, 2.55)])
    section(-3.68, 4.90, -1.98, 7.33,
            [(-3.68, 5.60), (-.80, 7.44), (4.90, 3.88)])
    # The cross gable's local x-axis runs north. Local y runs west.
    section(7.34, 13.86, -6.20, 5.43,
            [(7.34, 5.49), (10.68, 8.46), (13.86, 5.68)], turn=True)
    section(6.21, 7.60, 8.86, 12.29, [(6.21, 4.17), (7.60, 3.62)])
    section(4.54, 7.33, -6.13, -4.91, [(4.54, 3.71), (7.33, 3.22)], turn=True)
    # The small west projection faces the recorded street edge.
    section(-5.29, -3.69, -1.27, 2.35, [(-5.29, 3.26), (-3.69, 4.20)])
    house.box(-5.98, -5.29, -.31, 1.43, -.18, .37, "stone", "#8b887c")
    house.box(-6.32, -5.98, -.31, 1.43, -.18, .19, "stone", "#858074")
    opening(-5.29, .55, -pi/2, .37, door=True)
    for y in (3.51, 5.95):
        opening(-3.68, y, -pi/2, 1.01)
    for y in (0, 2.72):
        opening(4.90, y, pi/2, 1.01)
    # Keep the upper sash clear of the connecting wing ridge.
    opening(.50, -1.98, 0, 4.56, attic=True)
    opening(3.52, -1.98, 0, 3.43, attic=True)
    opening(7.60, 10.57, pi/2, 1.10)
    for x in (-4.04, -1.25, 1.72, 4.67):
        opening(x, 13.86, pi, .99)
        opening(x, 13.86, pi, 3.65)
    for y in (8.58, 10.59, 12.67):
        opening(-5.43, y, -pi/2, 1.01)
        opening(-5.43, y, -pi/2, 3.64)
        opening(6.20, y, pi/2, 4.43, attic=True)
    for x in (-3.37, -1.03, 1.05):
        opening(x, -17.43, 0, .90)
    opening(-1.93, -17.43, 0, 3.23, attic=True)
    for y in (-15.61, -12.50, -9.42, -6.56, -3.78):
        opening(-4.61, y, -pi/2, .93)
        opening(2.59, y, pi/2, .83)
    house.box(-1.26, -.51, 1.07, 1.88, 6.73, 8.67, "brick", "#8a5f49")
    house.box(-1.31, -.46, 1.02, 1.93, 8.62, 8.79, "stone", "#6d6456")
    m.add(house, yaw=.10237)
