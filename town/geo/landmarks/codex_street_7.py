"""Two measured houses with uneven roof sections at street junctions.

MEASURED  Local frames, roof sections and porches from the town survey,
MassGIS outlines, and the 2015 USGS returns. See out/research for fit.
INFERRED  Low wing junctions, chimney and eave construction.
MADE UP   Fenestration, door finish, trim and wall colours. LOOKS UNPROVEN.
"""
from math import pi
from mesh import Mesh

NAME = "Street junction houses"
IDS = ["toa-5209", "toa-9620"]
TRIM = "#e0ded1"
SLATE = "#4c5052"


def build(b, lod, m, pieces):
    corner = b["id"] == "toa-5209"
    house = Mesh()
    wall = "#dbd8cb" if corner else "#aeb8b6"

    def section(x0, x1, y0, y1, profile):
        # Traverse a west-east roof section, extruding along local north.
        house.box(x0, x1, y0, y1, -1.16, .34, "stone", "#847e72")
        for (a, h), (c, k) in zip(profile, profile[1:]):
            for y, flip in ((y0, False), (y1, True)):
                face = [(a, y, .34), (c, y, .34), (c, y, k), (a, y, h)]
                house.poly(face[::-1] if flip else face, "clapboard", wall)
            lo = a - (.24 if a == x0 else 0)
            hi = c + (.24 if c == x1 else 0)
            slope = (k - h) / (c - a)
            left, right = h + (lo - a)*slope, k + (hi - c)*slope
            top = [(lo, y0-.23, left), (hi, y0-.23, right),
                   (hi, y1+.23, right), (lo, y1+.23, left)]
            bottom = [(x, y, z-.14) for x, y, z in top]
            house.poly(top, "roof_asphalt", SLATE)
            house.poly(bottom[::-1], "paint", TRIM)
            for j in range(4):
                house.poly([bottom[j-1], bottom[j], top[j], top[j-1]], "paint", TRIM)
        for i, edge in ((0, x0), (-1, x1)):
            height = profile[i][1]
            face = [(edge, y0, .34), (edge, y1, .34), (edge, y1, height), (edge, y0, height)]
            house.poly(face if i else face[::-1], "clapboard", wall)
            if not lod:
                for y in (y0+.045, y1-.045):
                    house.box(edge-.045, edge+.045, y-.08, y+.08, .342, height-.36, "paint", TRIM)
                house.box(edge-.055, edge+.055, y0-.04, y1+.04, height-.35, height-.17, "paint", TRIM)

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

    def landing(x0, x1, y0, y1, z, steps, direction):
        house.box(x0, x1, y0, y1, -.12, z, "concrete", "#969288")
        for j in range(steps):
            x = x1 + j*.3 if direction == 1 else x0 - (j+1)*.3
            house.box(x, x+.3, y0, y1, -.14, z*(steps-j)/(steps+1), "concrete", "#99958e")
        if not lod:
            y = y0+.05 if y0 < 0 else y1-.05
            for x in (x0+.04, x1-.04):
                house.box(x-.03, x+.03, y-.03, y+.03, z, z+.92, "metal", "#4e5451")
            house.box(x0, x1, y-.035, y+.035, z+.89, z+.95, "metal", "#4e5451")

    if corner:
        # The east extension has a separate, much lower roof. A single
        # ridge over the whole footprint more than doubles its height.
        section(-7.36, 2.72, -5.6, 7.21, [(-7.36, 6.52), (-1.51, 9.74), (2.72, 6.65)])
        section(2.72, 8.81, -5.4, 6.36, [(2.72, 4.26), (8.81, 3.23)])
        section(-6.08, -.83, -9.36, -5.61, [(-6.08, 3.62), (-.83, 3.69)])
        section(-8.85, -7.37, -.76, 2.67, [(-8.85, 3.32), (-7.37, 3.61)])
        house.box(-2.68, -1.86, -3.6, -2.84, 8.45, 10.68, "brick", "#885848")
        house.box(-2.75, -1.79, -3.67, -2.77, 10.61, 10.78, "stone", "#766963")
        for z in (1.09, 4.02):
            for y in (-4.21, -1.83, 1.01, 3.82, 6.01):
                if z > 2 or abs(y-1) > 1:
                    opening(-7.36, y, -pi/2, z)
            for x in (-5.96, -3.64, -1.28, 1.27):
                if z > 2 or x > 0:
                    opening(x, -5.6, 0, z)
                if z > 2 or x < -2 or x > 1:
                    opening(x, 7.21, pi, z)
        for y in (-4.2, -1.55, 1.4, 4.85):
            opening(8.81, y, pi/2, 1.04)
        for y, angle in ((-5.4, 0), (6.36, pi)):
            for x in (4.32, 7.12):
                opening(x, y, angle, 1.05)
        for x in (-4.91, -2.12):
            opening(x, -9.36, 0, 1.04)
        for y in (.02, 1.84):
            opening(-8.85, y, -pi/2, 1.08)
        opening(-1.55, -5.6, 0, 7.12, attic=True)
        opening(-1.55, 7.21, pi, 7.12, attic=True)
        opening(.02, -5.6, 0, .49, door=True)
        opening(.05, 7.21, pi, .49, door=True)
        landing(-.81, 2.68, -6.58, -5.6, .49, 2, 1)
        landing(-.75, 1.54, 7.21, 8.18, .49, 2, 1)
        m.add(house, yaw=.16485)
    else:
        section(-4.4, 4.4, -5.55, 5.55, [(-4.4, 6.21), (0, 7.52), (4.4, 3.31)])
        for y in (-4.02, -2.05, 0, 2.05, 4.02):
            opening(4.4, y, pi/2, .43 if y == 0 else 1, door=y == 0)
            for z in (1, 3.97):
                deck_entry = y == 4.02 and z == 1
                opening(-4.4, y, -pi/2, .38 if deck_entry else z, door=deck_entry)
        for y, angle in ((-5.55, 0), (5.55, pi)):
            for x in (-2.91, -.82, 1.08, 2.98):
                opening(x, y, angle, 1.03)
                if x < 1.0:
                    opening(x, y, angle, 3.9)
        house.box(4.4, 5.28, -.72, .72, -.1, .43, "concrete", "#9b978f")
        house.box(5.28, 5.6, -.72, .72, -.1, .21, "concrete", "#9b978f")
        house.box(-6.51, -4.4, 2.03, 5.04, -.09, .38, "wood", "#806d59")
        # Two local ridges run across the steep east pitch. Continue the
        # cheek inside the main slope so the roof seam stays closed.
        for y in (-2.52, 3.01):
            gable = Mesh()
            gable.box(-1.14, 1.14, -3.44, -1.45, 3.94, 6.03, "clapboard", wall)
            gable.poly([(-1.14, -3.44, 6.03), (1.14, -3.44, 6.03), (0, -3.44, 6.98)],
                       "clapboard", wall)
            for sign in (-1, 1):
                face = [(0, -3.61, 7.04), (1.3*sign, -3.61, 5.96),
                        (1.3*sign, -.43, 5.96), (0, -.43, 7.04)]
                gable.poly(face if sign > 0 else face[::-1], "roof_asphalt", SLATE)
                gable.box(min(1.29*sign, 1.18*sign), max(1.29*sign, 1.18*sign),
                          -3.61, -1.49, 5.88, 6.01, "paint", TRIM)
                if not lod:
                    gable.tube((0, -3.6, 6.99), (1.3*sign, -3.6, 5.92),
                               .065, n=6, color=TRIM)
            house.add(gable, (0, y, 0), yaw=pi/2)
            opening(3.44, y-.54, pi/2, 4.59, attic=True)
            opening(3.44, y+.54, pi/2, 4.59, attic=True)
        m.add(house, yaw=-.031)
