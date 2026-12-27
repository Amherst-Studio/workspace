"""Yard barn. Survey sections in metres. Designed openings per out/research/ma-110202_899292.md."""

NAME = "Yard barn"
IDS = ["ma-110202_899292"]
siding, wall, trim, accent, cover, roof = (
    "board_batten",
    "#884539",
    "#e0d1b5",
    "#43483f",
    "roof_seam",
    "#99978d",
)
from math import pi
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    glass = "#344955"
    stone = "#958e81"

    def span(start, end, profile, across=False, over=0.18, plinth=0.23):
        # Sections are expressed west-east for a north ridge, south-north otherwise.
        part = Mesh()
        if across:
            start, end = -end, -start
        a, z = profile[0]
        d, h = profile[-1]
        part.box(start, end, a, d, -1 - plinth, plinth, "concrete", stone)
        part.extrude(
            [(a, plinth), (d, plinth)] + [(x, y - 0.08) for x, y in reversed(profile)],
            start,
            end,
            siding,
            wall,
        )
        for (x, y), (u, v) in zip(profile, profile[1:]):
            slope = (v - y) / (u - x)
            if x == a:
                x -= over
                y -= over * slope
            if u == d:
                u += over
                v += over * slope
            part.extrude(
                [(x, y), (u, v), (u, v - 0.13), (x, y - 0.13)],
                start - over,
                end + over,
                cover,
                roof,
            )
            if not lod:
                for t in [start - over, end + over - 0.045]:
                    part.extrude(
                        [
                            (x + 0.01, y - 0.04),
                            (u - 0.01, v - 0.04),
                            (u - 0.01, v - 0.2),
                            (x + 0.01, y - 0.2),
                        ],
                        t - 0.012,
                        t + 0.057,
                        "wood",
                        trim,
                    )
        house.add(part, yaw=-pi / 2 if across else 0)

    def face(side, line):
        def panel(c, w, z, h, depth=0.12, color=trim, slot="wood", base=0):
            a, d = c - w / 2, c + w / 2
            lo, hi = sorted((line + base * sign, line + depth * sign))
            if side in "EW":
                box(
                    lo,
                    hi,
                    a,
                    d,
                    z,
                    z + h,
                    slot,
                    color,
                    skip={"N": "f", "S": "b", "E": "l", "W": "r"}[side]
                    if base == 0
                    else "",
                )
            else:
                box(
                    a,
                    d,
                    lo,
                    hi,
                    z,
                    z + h,
                    slot,
                    color,
                    skip={"N": "f", "S": "b", "E": "l", "W": "r"}[side]
                    if base == 0
                    else "",
                )

        sign = 1 if side in "EN" else -1
        return panel

    def light(f, c, w=1, z=0.9, h=1.32, n=2, rows=2):
        f(c, w + 0.17, z - 0.08, h + 0.16, 0.09, trim)
        f(c, w, z, h, 0.104, glass, "glass", 0.085)
        if lod:
            return
        for s in [-1, 1]:
            f(c + s * (w + 0.09) / 2, 0.09, z - 0.06, h + 0.13, 0.164)
        f(c, w + 0.27, z - 0.105, 0.09, 0.225)
        f(c, w + 0.22, z + h + 0.008, 0.095, 0.18)
        for k in range(1, n):
            f(
                c - w / 2 + k * w / n,
                0.046 if w > 1.5 else 0.026,
                z + 0.008,
                h - 0.016,
                0.143,
                trim,
                "wood",
                0.1,
            )
        for k in range(1, rows):
            f(c, w - 0.014, z + h * k / rows - 0.021, 0.042, 0.148, trim, "wood", 0.109)

    def entry(f, c, z=0.3):
        f(c, 1.22, z, 2.19, 0.15)
        f(c, 0.99, z + 0.01, 2.07, 0.164, accent)
        f(c, 1.39, z + 2.18, 0.105, 0.24)
        f(c, 1.62, -0.35, z + 0.343, 0.91, stone, "concrete")
        if lod:
            return
        f(c, 1.92, -0.41, z + 0.24, 1.23, stone, "concrete")
        f(c, 0.76, z + 1.12, 0.78, 0.19)
        f(c, 0.67, z + 1.17, 0.68, 0.204, glass, "glass")
        for u in (-0.22, 0.22):
            f(c + u, 0.03, z + 1.16, 0.71, 0.225)
        f(c, 0.7, z + 1.49, 0.035, 0.221)
        for s in [-1, 1]:
            f(c + s * 0.195, 0.34, z + 0.16, 0.78, 0.19, accent)
        f(c + 0.39, 0.07, z + 0.91, 0.16, 0.215, "#584638", "metal")
        f(c + 0.34, 0.16, z + 0.99, 0.045, 0.265, "#c29a61", "metal", 0.2)
        f(c - 0.79, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c - 0.79, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    span(-5.84, 6.73, [(-8.9, 4.67), (-4.28, 7.31), (0.03, 4.93)], True)
    span(-13.74, -5.84, [(-8.9, 3.1), (-4.15, 5.77), (0.02, 3.29)], True)
    span(-0.46, 13.23, [(2.77, 4.49), (5.55, 6.11), (9.36, 3.76)])
    span(2.77, 9.36, [(13.23, 3.71), (15.65, 3.29)], True)
    east = face("E", 0.03)
    yard = face("S", 2.77)
    entry(yard, 11.64, 0.72)
    for f, c, w, h in [
        (east, -1.72, 4.9, 3.88),
        (yard, 3.08, 4.16, 3.52),
        (yard, 8.12, 3.65, 3.38),
    ]:
        f(c, w + 0.29, 0.02, h + 0.18, 0.14, trim)
        f(c, w, 0.04, h, 0.18, "#70352d")
        if not lod:
            f(c, w + 0.65, h + 0.23, 0.1, 0.24, "#373733", "metal")
            for k in range(1, 20):
                f(c - w / 2 + w * k / 20, 0.034, 0.05, h - 0.02, 0.21, "#925448")
            for k in (-1, 1):
                x = c + k * w / 4
                for y in (0.2, h - 0.24):
                    f(x, w / 2 - 0.16, y, 0.135, 0.24)
                for u in (-1, 1):
                    f(x + u * (w / 4 - 0.12), 0.11, 0.21, h - 0.32, 0.25)
                f(c + k * 0.17, 0.064, 1.2, 0.34, 0.3, "#252a27", "metal")
    for y in (-12, -9, -4.7, 1.65, 4.9):
        light(face("W", -8.9), y, 1.28, 1.58, 0.86, 3)
    for y in (-11.86, -8.3):
        light(face("E", 0.02), y, 1.35, 1.27, 0.94, 3)
    for x in (1.3, 4.4, 7.5, 10.6, 14.58):
        light(face("N", 9.36), x, 1.27, 1.61, 0.85, 3)
    for f, c, z in [(face("N", 6.73), -4.28, 4.68), (face("S", -13.74), -4.15, 3.48)]:
        f(c, 1.55, z, 1.43, 0.12)
        f(c, 1.32, z + 0.11, 1.21, 0.14, "#433b32")
        if not lod:
            for k in range(8):
                f(c, 1.34, z + 0.18 + k * 0.14, 0.058, 0.21, wall)
        for s in (-1, 1):
            light(f, c + 2.35 * s, 1.16, 1.37, 1.04, 3)
    for y in (4.2, 7.78):
        light(face("E", 15.65), y, 1.56, 1.42, 1, 3)
    light(face("W", -0.46), 8.07, 1.12, 1.6, 1.04, 3)
    if not lod:
        for k in range(34):
            face("W", -8.9)(-5.6 + k * 0.36, 0.045, 2.61, 1.88, 0.05, "#723c33")
        light(yard, 14.42, 1.32, 1.23, 0.9, 3)
        face("W", -8.9)(0.31, 12.18, 2.56, 0.095, 0.09, wall)
        for k in range(3):
            yard(
                11.64,
                2.04 + 0.11 * k,
                -0.53 - 0.02 * k,
                1.059 - 0.13 * k,
                1.54 + 0.31 * k,
                stone,
                "concrete",
            )
        for x in (10.73, 12.55):
            for y, z in ((1.67, 1.46), (0.79, 1.04)):
                box(
                    x - 0.035, x + 0.035, y - 0.035, y + 0.035, 0.05, z, "metal", accent
                )
            house.tube(
                (x, 1.67, 1.46), (x, 0.79, 1.04), 0.039, slot="metal", color=accent
            )
    m.add(house, yaw=0.0045)
