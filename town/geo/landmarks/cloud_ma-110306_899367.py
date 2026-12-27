"""Georgian ell. Survey sections in metres. Designed openings per out/research/ma-110306_899367.md."""

NAME = "Georgian ell"
IDS = ["ma-110306_899367"]
siding, wall, trim, accent, cover, roof = (
    "clapboard",
    "#c6bfa9",
    "#faf0d6",
    "#4d3629",
    "roof_asphalt",
    "#686460",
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
        for u in (-0.115, 0.115):
            f(c + u, 0.03, z + 1.16, 0.71, 0.225)
        for v in (1.4, 1.63):
            f(c, 0.7, z + v, 0.03, 0.221)
        for s in [-1, 1]:
            f(c + s * 0.195, 0.34, z + 0.16, 0.78, 0.19, accent)
        f(c + 0.39, 0.07, z + 0.91, 0.16, 0.215, "#584638", "metal")
        f(c + 0.34, 0.16, z + 0.99, 0.045, 0.265, "#c29a61", "metal", 0.2)
        f(c - 1.08, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c - 1.08, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    span(-5.49, 5.31, [(-10.21, 4.94), (-5.68, 7.59), (-1.68, 4.94)], True)
    span(-1.68, 0.24, [(-5.49, 2.67), (-0.07, 5.17), (0.64, 4.83)])
    span(0.24, 10.12, [(-4.1, 3.59), (0.09, 6.01), (3.29, 5.86), (4.54, 3.07)])
    span(10.12, 11.7, [(-2.09, 2.63), (0.04, 3.81), (4.54, 2.19)])
    west = face("W", -10.21)
    entry(west, -0.09, 0.24)
    for y in (-4.21, -2.31, -0.09, 2.13, 4.03):
        if y != -0.09:
            light(west, y, 0.96, 0.77, 1.53, 3, 4)
        light(west, y, 0.91, 3.28, 1.21, 3, 4)
    for y in (-0.83, 0.65):
        west(y, 0.19, 0.24, 2.33, 0.245)
        west(y, 0.28, 2.48, 0.13, 0.29)
    west(-0.09, 2.08, 2.61, 0.17, 0.35)
    west(-0.09, 2.25, 2.78, 0.09, 0.41)
    west(-0.09, 10.87, 4.57, 0.16, 0.23)
    for f in (face("N", 5.31), face("S", -5.49)):
        for x in (-8.79, -6.03, -3.38):
            light(f, x, 0.98, 0.82, 1.47, 3, 4)
            light(f, x, 0.94, 3.26, 1.19, 3, 4)
        light(f, -5.71, 0.79, 5.46, 1.01, 3, 3)
    for y in (1.81, 4.06):
        light(face("E", -1.68), y, 1, 0.91, 1.39, 3, 4)
    entry(face("S", -4.1), 2.01, 0.38)
    for x in (4.48, 6.63, 8.76):
        light(face("S", -4.1), x, 1.08, 0.9, 1.39, 3, 4)
    for x in (1.65, 4.24, 7.89, 10.71):
        light(face("N", 4.54), x, 0.95, 0.87, 1.24, 2, 3)
    for y in (-0.55, 2.57):
        light(face("E", 11.7), y, 1.2, 0.84, 1.21, 2, 3)
    light(face("E", 10.12), -3.13, 0.7, 1.31, 0.74)
    box(-6.23, -5.19, -0.64, 0.48, 6.48, 8.32, "brick", "#91533f")
    box(-6.3, -5.12, -0.71, 0.55, 8.32, 8.5, "brick", "#724232")
    for y in (0.29, 2.18):
        light(face("E", 10.12), y, 0.77, 4.22, 1.11, 2, 3)
    light(face("S", -5.49), -1.12, 0.57, 1.04, 1.05, 2, 3)
    if not lod:
        for y in (-5.37, 5.19):
            west(y, 0.16, 0.25, 4.29, 0.115)
        for x in (0.52, 9.9):
            face("S", -4.1)(x, 0.09, 0.12, 3.31, 0.17, trim, "metal")
    m.add(house, yaw=0.034)
