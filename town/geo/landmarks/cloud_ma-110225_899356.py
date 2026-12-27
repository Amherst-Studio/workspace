"""Raised ranch. Survey sections in metres. Designed openings per out/research/ma-110225_899356.md."""

NAME = "Raised ranch"
IDS = ["ma-110225_899356"]
siding, wall, trim, accent, cover, roof = (
    "wall_shingle",
    "#849791",
    "#f6eace",
    "#693e30",
    "roof_asphalt",
    "#626469",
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
        # Unbroken storm glass
        # Plain pane
        for s in [-1, 1]:
            f(c + s * 0.195, 0.34, z + 0.16, 0.78, 0.19, accent)
        f(c + 0.39, 0.07, z + 0.91, 0.16, 0.215, "#584638", "metal")
        f(c + 0.34, 0.16, z + 0.99, 0.045, 0.265, "#c29a61", "metal", 0.2)
        f(c - 0.79, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c - 0.79, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    span(-7.11, 6.21, [(0.18, 4.07), (4.59, 5.61), (9.18, 4.15)])
    span(-12.41, 0.18, [(-0.56, 2.4), (1.88, 3.33), (4.1, 2.49)], True)
    span(-4.15, 0.55, [(-12.41, 2.41), (-9.22, 3.31), (-6.38, 2.54)])
    front = face("E", 6.21)
    entry(front, 2.02, 0.315)
    front(2.02, 2.45, 2.76, 0.15, 1.15, accent)
    light(front, 6.13, 3.74, 1.04, 1.72, 4, 1)
    for y in (4.6, 5.67, 6.74, 7.81):
        light(front, y, 0.86, 3.32, 0.57, 1, 1)
    for x in (-5, -1.91, 1.97, 4.45):
        light(face("N", 9.18), x, 1.62, 1.27, 1.42)
    for y in (1.61, 4.55, 7.65):
        light(face("W", -7.11), y, 1.45, 1.13, 1.58, 1)
    light(face("W", -7.11), 4.55, 1.13, 3.69, 0.91)
    for x in (-5.33, -2.3, 5.19):
        light(face("S", 0.18), x, 1.31, 1.25, 1.44)
    wing = face("E", 4.1)
    for y in (-2.02, -5.01):
        light(wing, y, 1.79, 1.06, 0.91, 2, 1)
    wing(-9.56, 3.45, 0.02, 2.19, 0.14)
    wing(-9.56, 3.21, 0.04, 2.06, 0.16, accent)
    if not lod:
        for k in range(1, 5):
            wing(-9.56, 3.2, 0.42 * k, 0.035, 0.18, "#394343")
        for k in range(4):
            wing(-10.7 + k * 0.76, 0.62, 1.43, 0.26, 0.19, glass, "glass")
    for x in (-2.42, 0.21, 2.8):
        light(face("S", -12.41), x, 1.29, 1.24, 0.72, 2, 1)
    light(face("W", -4.15), -9.34, 2.24, 1.09, 0.82, 3, 1)
    light(face("W", -0.56), -3.55, 1.74, 1.21, 0.78)
    light(face("N", -6.38), -2.4, 1.33, 1.15, 0.7)
    if not lod:
        for y in (1.1, 2.88):
            house.tube(
                (6.3, y, 2.21), (7.21, y, 2.77), 0.044, slot="metal", color=accent
            )
    if not lod:
        for y in (0.54, 8.84):
            front(y, 0.105, 0.15, 3.76, 0.17, trim, "metal")
        front(6.13, 4.35, 0.69, 0.22, 0.29, accent)
        for y in (4.46, 7.79):
            front(y, 0.14, 0.42, 0.27, 0.25, accent)
        wing(-7.12, 0.31, 1.14, 0.42, 0.21, "#a19e90", "metal")
        front(2.02, 2.05, -0.49, 0.508, 1.56, stone, "concrete")
    m.add(house, yaw=0.013)
