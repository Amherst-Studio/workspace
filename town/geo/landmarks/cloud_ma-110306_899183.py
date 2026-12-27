"""Farm hip. Survey sections in metres. Designed openings per out/research/ma-110306_899183.md."""

NAME = "Farm hip"
IDS = ["ma-110306_899183"]
siding, wall, trim, accent, cover, roof = (
    "clapboard",
    "#ebe1cb",
    "#fff4de",
    "#304a46",
    "roof_slate",
    "#817f79",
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
        f(c + 1.37, 0.18, z + 1.6, 0.36, 0.17, "#383630", "metal")
        f(c + 1.37, 0.13, z + 1.66, 0.23, 0.21, "#ffdfac", "lit_glass")

    box(-6.59, 2.98, -5.81, 6.34, -1.2, 0.44, "stone", stone)
    box(-6.59, 2.98, -5.81, 6.34, 0.44, 6.78, siding, wall)
    box(2.98, 3.68, -5.8, -4.44, -1.21, 6.75, siding, wall)
    box(-6.83, 3.69, -6.04, 6.57, 6.48, 6.79, "wood", trim)
    a, b1, c, d = [
        (x, y, 6.79)
        for x, y in [(-6.85, -6.06), (3.71, -6.06), (3.71, 6.59), (-6.85, 6.59)]
    ]
    s = (-1.58, -1.54, 10.48)
    n = (-1.58, 1.42, 10.48)
    for plane in [[a, b1, s], [b1, c, n, s], [c, d, n], [d, a, s, n]]:
        house.poly(plane, cover, roof)
    span(2.98, 11.66, [(-4.44, 4.01), (-1.84, 5.36), (2.27, 3.53)])
    span(4.81, 6.74, [(2.27, 3.65), (3.37, 3.33)])
    # Open gallery with a sloping metal roof.
    porch = Mesh()
    porch.extrude(
        [(-9.56, 3.12), (-6.5, 4.19), (-6.5, 4.35), (-9.56, 3.28)],
        -6.5,
        4.35,
        "roof_seam",
        "#797b79",
    )
    house.add(porch, yaw=-pi / 2)
    box(-9.34, -6.59, -4.19, 6.34, -1.22, 0.39, "stone", stone)
    box(-9.4, -6.58, -4.24, 6.39, 0.39, 0.49, "wood", trim)
    box(-9.37, -9.11, -4.23, 6.36, 2.94, 3.24, "wood", trim)
    box(-10.42, -9.4, -0.27, 2.19, -0.4, 0.16, "stone", stone)
    box(-10.07, -9.4, -0.22, 2.14, 0.16, 0.33, "stone", stone)
    for y in (-4.02, -1.68, -0.12, 2.09, 4.12, 6.16):
        box(-9.43, -9.04, y - 0.19, y + 0.19, 0.484, 0.96, "brick", "#945641")
        house.tube((-9.23, y, 0.96), (-9.23, y, 2.94), 0.135, 0.097, 10, "wood", trim)
        box(-9.4, -9.06, y - 0.17, y + 0.17, 2.77, 2.93, "wood", trim)
    for lo, hi in [(-3.99, -0.15), (2.12, 6.13)]:
        box(-9.29, -9.18, lo, hi, 1.27, 1.37, "wood", accent)
        if not lod:
            for k in range(2, 24):
                y = lo + k * (hi - lo) / 25
                if abs(y + 1.68) < 0.23 or abs(y - 4.12) < 0.23:
                    continue
                box(-9.26, -9.21, y - 0.024, y + 0.024, 0.503, 1.28, "wood", trim)
    west = face("W", -6.59)
    entry(west, 0.98, 0.52)
    for y in (-3.02, 0.98, 4.68):
        if y != 0.98:
            light(west, y, 1.63, 0.99, 1.84, 3, 3)
        light(west, y, 1.21, 4.47, 1.56, 2, 3)
    for f in (face("N", 6.34), face("S", -5.81)):
        for x in (-5.14, -2.26, 0.82):
            for z in (1.02, 4.13):
                light(f, x, 1.21, z, 1.69, 2, 3)
    for y in (3.41, 5.24):
        for z in (1.06, 4.13):
            light(face("E", 2.98), y, 1.04, z, 1.58, 2, 3)
    for x in (4.89, 7.56, 10.21):
        light(face("S", -4.44), x, 1.23, 1.07, 1.49, 2, 3)
    entry(face("N", 3.37), 5.79, 0.3)
    for x in (8.39, 10.53):
        light(face("N", 2.27), x, 1.14, 1.08, 1.42)
    for y in (-3.15, -0.98, 1.13):
        light(face("E", 11.66), y, 1.21, 1.12, 1.33)
    box(-4.76, -4.02, -0.91, -0.14, 7.55, 9.36, "brick", "#865043")
    box(-4.84, -3.94, -0.99, -0.06, 9.36, 9.53, "stone", stone)
    for s in (-1, 1):
        light(west, 0.98 + s * 0.93, 0.34, 0.73, 1.91, 1, 4)
    if not lod:
        for y in (-5.68, 6.19):
            west(y, 0.17, 0.47, 5.91, 0.105)
        for x in (-6.39, 2.71):
            face("N", 6.34)(x, 0.14, 0.36, 6.1, 0.15, trim, "metal")
    m.add(house, yaw=0.058)
