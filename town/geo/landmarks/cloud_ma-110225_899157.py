"""Pool ranch. Survey sections in metres. Designed openings per out/research/ma-110225_899157.md."""

NAME = "Pool ranch"
IDS = ["ma-110225_899157"]
siding, wall, trim, accent, cover, roof = (
    "clapboard",
    "#b5c4c8",
    "#fcf4df",
    "#863b28",
    "roof_asphalt",
    "#68696d",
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
        # Horizontal lights
        for v in (1.39, 1.62):
            f(c, 0.7, z + v, 0.047, 0.221)
        for s in [-1, 1]:
            f(c + s * 0.195, 0.34, z + 0.16, 0.78, 0.19, accent)
        f(c + 0.39, 0.07, z + 0.91, 0.16, 0.215, "#584638", "metal")
        f(c + 0.34, 0.16, z + 0.99, 0.045, 0.265, "#c29a61", "metal", 0.2)
        f(c - 0.79, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c - 0.79, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    span(-6.41, 13.92, [(-3.83, 2.45), (0.49, 5.11), (4.11, 3.12)], True)
    span(-13.29, -6.41, [(-4.76, 2.01), (0.46, 4.63), (4.1, 2.69)], True)
    box(-4.76, -3.83, -6.41, -5.49, -1.2, 1.97, siding, wall)
    front = face("E", 4.11)
    entry(front, -1.1, 0.374)
    for y in (-4.27, 6.56, 9.14, 11.82):
        light(front, y, 1.49, 1.06, 1.12, 2, 1)
    light(front, 2.22, 3.69, 0.6, 1.84, 3, 1)
    front(2.22, 4.13, 0.34, 0.21, 0.34, accent)
    front(-1.1, 2.17, 2.61, 0.18, 1.26, trim)
    front(-1.1, 2.31, 2.79, 0.084, 1.34, accent, "metal")
    drive = face("E", 4.1)
    for y in (-11.49, -8.22):
        drive(y, 2.94, 0.02, 2.28, 0.13)
        drive(y, 2.72, 0.05, 2.12, 0.15, "#675043")
        if not lod:
            for k in range(4):
                drive(y, 2.68, 0.14 + k * 0.49, 0.41, 0.19, "#866650")
                for s in (-1, 1):
                    drive(y + 0.64 * s, 1.14, 0.19 + k * 0.49, 0.31, 0.21, "#785a46")
    for x in (-2.29, 2.31):
        light(face("N", 13.92), x, 1.44, 1.09, 1.15, 2, 1)
    light(face("N", 13.92), 0.46, 1.04, 3.13, 0.52, 3, 1)
    for x in (-2.76, 0.17, 2.51):
        light(face("S", -13.29), x, 1.1, 1.23, 0.67, 2, 1)
    back = face("W", -3.83)
    for y in (-3.62, 5.44, 7.92, 11.62):
        light(back, y, 1.77, 0.88, 1.11, 2, 1)
    light(back, 0.72, 3.48, 0.32, 1.76, 4, 1)
    back(0.72, 4.32, -0.31, 0.50, 1.49, stone, "concrete")
    for y in (-11.35, -8.31):
        light(face("W", -4.76), y, 1.89, 1.11, 0.59, 3, 1)
    if not lod:
        for y in (-5.88, 13.51):
            front(y, 0.095, 0.13, 2.86, 0.16, trim, "metal")
        drive(-6.68, 0.28, 1.21, 0.43, 0.23, "#92948a", "metal")
        for y in (-1.86, -0.34):
            house.tube(
                (4.2, y, 2.14), (5.25, y, 2.62), 0.045, slot="metal", color=accent
            )
        for y in (0.61, 2.22, 3.83):
            front(y, 0.135, 0.17, 0.18, 0.27, accent)
    m.add(house, yaw=-0.028)
