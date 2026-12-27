"""Twin cross gables. Survey sections in metres. Designed openings per out/research/ma-110222_899276.md."""

NAME = "Twin cross gables"
IDS = ["ma-110222_899276"]
siding, wall, trim, accent, cover, roof = (
    "clapboard",
    "#ddd4b5",
    "#f6f1de",
    "#35594e",
    "roof_asphalt",
    "#858483",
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
        f(c, 0.035, z + 1.16, 0.71, 0.225)
        f(c, 0.7, z + 1.49, 0.035, 0.221)
        for s in [-1, 1]:
            f(c + s * 0.195, 0.34, z + 0.16, 0.78, 0.19, accent)
        f(c + 0.39, 0.07, z + 0.91, 0.16, 0.215, "#584638", "metal")
        f(c + 0.34, 0.16, z + 0.99, 0.045, 0.265, "#c29a61", "metal", 0.2)
        f(c - 0.79, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c - 0.79, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    span(-11.19, 11.01, [(-4.95, 2.95), (0.32, 5.19), (4.73, 3.41)], True)
    for south, crest, north, left, right in [
        (-7.64, -5.76, -2.4, -6.04, 6.17),
        (3.05, 5.06, 8.38, -5.88, 6.26),
    ]:
        for a, d in [(left, -2.3), (2.55, right)]:
            span(a, d, [(south, 3.07), (crest, 4.17), (north, 3.03)], plinth=0.26)
        f = face("E", right)
        for s in (-1, 1):
            f(crest + 0.4 + s * 1.77, 0.34, 0.79, 1.58, 0.1, accent)
        light(f, crest + 0.4, 2.77, 0.84, 1.47, 3)
        for y in (south + 1.31, north - 1.32):
            light(face("W", left), y, 1.42, 1.01, 1.19)
    front = face("E", 4.73)
    entry(front, 0.31, 0.397)
    for y in (-1.44, 2.03, -9.44, 9.76):
        light(front, y, 0.88, 1.16, 1.05, 1)
    for y in (-0.51, 1.12):
        light(face("W", -4.95), y, 1.19)
    for y in (-9.62, 9.75):
        light(face("W", -4.95), y, 0.81, 1.43, 0.65)
    for i, f in enumerate([face("N", 11.01), face("S", -11.19)]):
        light(f, -2.57, 1.59, 1.01, 1.22)
        light(f, 2.32, 1.13 + i * 0.88, 1.01, 1.22)
        light(f, 0.26, 0.68, 3.26, 0.71, 2, 1)
    box(-2.4, -1.68, -4.13, -3.4, 3.65, 5.43, "brick", "#934d3d")
    box(-2.47, -1.61, -4.2, -3.33, 5.43, 5.56, "stone", stone)
    front(0.31, 3.02, 2.71, 0.18, 1.56)
    front(0.31, 3.12, 2.89, 0.09, 1.6, roof, cover)
    for y in (-0.98, 1.6):
        box(5.94, 6.09, y - 0.075, y + 0.075, -0.25, 2.72, "wood", trim)
    if not lod:
        for y in (-0.98, 1.6):
            box(5.86, 6.17, y - 0.155, y + 0.155, -0.21, 0.46, "brick", "#875137")
            box(5.83, 6.2, y - 0.18, y + 0.18, 0.46, 0.54, "stone", trim)
            box(5.88, 6.15, y - 0.14, y + 0.14, 2.5, 2.7, "wood", trim)
    m.add(house, yaw=0.05)
