"""Mountain Farms stepped strip. Current 3DEP survey supersedes the historical
cross-gable for design. Photo-led Grill portal and Five Guys corner. Inferred
center and service elevations. Coordinates run southwest from the drive."""

from math import atan2, hypot, sin
from letters import sign
from mesh import Mesh

NAME = "mountain_farms_strip"
IDS = ["ma-113363_901238"]
black = "#181b20"
white = "#eeeae2"
copper = "#c28654"
gray = "#737b82"
cedar = "#85482e"
brick = "#615851"
base = "#afa69a"


def build(b, lod, m, pieces):
    ring = b["ring"]
    # Each bay has a clear opening below its own header.
    for edge, (a, c) in enumerate(zip(ring, ring[1:] + ring[:1])):
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = hypot(dx, dy)
        w = Mesh()
        box = w.box

        def bay(l, r, h, slot, color, n=0, sill=0.38, head=4.22):
            h += 0.015 * (edge % 2)
            box(
                l,
                r,
                0,
                0.31,
                head,
                h,
                slot,
                color,
                "" if n else ("dr" if edge == 1 else "d"),
            )
            box(l, r, -0.05, 0.34, h, h + 0.11, "metal", "#04080e", "lr")
            if not lod:
                box(l, r, -0.137, 0.35, h + 0.11, h + 0.128, "metal", "#07101c", "lr")
            if not n:
                box(l, r, 0, 0.24, -1.2, head, slot, color, "lrud")
                return
            box(l, r, 0, 0.21, -1.2, sill, "stone", base, "lr")
            box(
                l,
                r,
                0.19,
                0.22,
                sill,
                head,
                "glass",
                "#394b56" if head > 4 else "#34454b",
                "lrudb",
            )
            for x in (l, r - 0.09):
                box(x, x + 0.09, -0.045, 0.2, sill, head, "metal", black)
            if lod:
                return
            for j in range(1, n):
                x = l + (r - l) * j / n
                box(
                    x - 0.034,
                    x + 0.034,
                    0.072,
                    0.195,
                    sill + 0.014,
                    head - 0.01,
                    "metal",
                    black,
                )
            for z in [sill + 0.012, 2.21, head - 0.103] + ([3.39] if head > 4 else []):
                box(l + 0.09, r - 0.09, 0.025, 0.18, z, z + 0.089, "metal", black)
            if sill < 0.2:
                box(l, r, -0.42, 0, 0.01, sill, "concrete", base)
                for direction in (-1, 1):
                    x = (r + l) / 2 + direction * 0.14
                    w.tube(
                        (x, -0.065, 0.83),
                        (x, -0.065, 1.32),
                        0.023,
                        n=8,
                        slot="metal",
                        color="#bbb6aa",
                    )
                    for z in (0.85, 1.27):
                        box(
                            x - 0.019,
                            x + 0.019,
                            -0.07,
                            0.2,
                            z,
                            z + 0.035,
                            "metal",
                            black,
                        )
                    box(x - 0.1, x + 0.1, 0.054, 0.17, 2.03, 2.14, "metal", black)
            else:
                box(
                    l + 0.01,
                    r - 0.01,
                    -0.12,
                    0.14,
                    sill - 0.12,
                    sill - 0.008,
                    "metal",
                    black,
                )

        def grille(l, r, n=0, foot=0.68):
            bay(l, r, 7.48, "metal_panel", gray, n, foot, 3.64)

        def burger(l, r, n=0, foot=0.25):
            bay(l, r, 7.56, "brick", brick, n, foot, 4.96)

        if edge == 4:
            grille(0, 0.86)
            grille(0.86, 6.24, 4)
            grille(6.24, 7.35)
            grille(7.35, 12.11, 4)
            grille(12.11, 13.25)
            grille(13.25, 15.02, 1)
            grille(15.02, 17.18, 2, 0.1)
            grille(17.18, 18.94, 1)
            grille(18.94, 20.8)
            # Weathered lap panels above the dining windows.
            if not lod:
                for j in range(13):
                    z = 4.12 + 0.254 * j
                    box(
                        0.04,
                        20.75,
                        -0.043,
                        0.015,
                        z,
                        z + 0.223,
                        "metal_panel",
                        "#68717b" if j % 3 else "#707882",
                    )
            for x in (12.12, 18.97):
                box(x, x + 0.83, -0.37, 0.02, -0.2, 5.62, "wood", cedar)
                box(x - 0.04, x + 0.87, -0.42, 0.04, -0.31, 0.84, "stone", base)
            # Sloping entry crown and a bowed copper eyebrow with a flat return.
            q = [(12.09, 4.88), (19.84, 4.88), (19.84, 5.51), (12.09, 6.64)]
            w.poly([(x, -0.41, z) for x, z in q], "wood", cedar)
            for (x, z), (xx, zz) in zip(q, q[1:] + q[:1]):
                w.poly(
                    [(x, -0.41, z), (x, 0.01, z), (xx, 0.01, zz), (xx, -0.41, zz)],
                    "metal",
                    black,
                )
            path = [(0.13, -1.03), (10.9, -1.03)] + [
                (11.1 + k * 0.61, -1.04 - 0.92 * sin(k * 3.141593 / 16))
                for k in range(17)
            ]
            for (x, y), (xx, yy) in zip(path, path[1:]):
                w.poly(
                    [(x, y, 4), (xx, yy, 4), (xx, yy, 4.91), (x, y, 4.91)],
                    "metal_panel",
                    copper,
                )
                for z in (4, 4.91):
                    pts = [(x, y, z), (xx, yy, z), (xx, 0, z), (x, 0, z)]
                    w.poly(pts if z > 4 else pts[::-1], "metal", black)
            for x, y, s in [
                (path[0][0], path[0][1], -1),
                (path[-1][0], path[-1][1], 1),
            ]:
                w.poly(
                    [(x, y, 4), (x, 0, 4), (x, 0, 4.91), (x, y, 4.91)][::s],
                    "metal",
                    copper,
                )
            for j, ch in enumerate("110 GRILL"):
                t = (j - 4) * 0.55
                sign(
                    w,
                    ch,
                    15.98 + t,
                    -1.977 + 0.045 * t * t,
                    4.19,
                    0.55,
                    0.09 * t,
                    0.061,
                    "paint",
                    black,
                    lod=lod,
                )
            for l, r, n in [
                (20.8, 21.43, 0),
                (21.43, 25.9, 3),
                (25.9, 28.1, 2),
                (28.1, 31.65, 3),
                (31.65, 33.73, 2),
                (33.73, 34.9, 0),
            ]:
                bay(l, r, 6.52, "wood", cedar, n, 0.11 if n == 2 else 0.39)
            box(20.91, 35, -1.36, 0.02, 3.96, 4.27, "metal_panel", black)
            burger(34.9, 36.72)
            burger(36.72, 39.95, 3)
            burger(39.95, 42.1, 2, 0.105)
            burger(42.1, 44.56, 2)
            burger(44.56, L)
            box(35.59, L + 0.98, -1.56, 0.01, 3.9, 4.22, "metal", "#071327")
            sign(
                w,
                "FIVE GUYS",
                40.53,
                -0.045,
                5.44,
                0.88,
                0,
                0.14,
                "paint",
                white,
                lod=lod,
            )
            if not lod:
                for x in (6.64, 12.46, 19.35, 21.11, 34.29):
                    y = -0.52 if x in (12.46, 19.35) else -0.16
                    box(x - 0.12, x + 0.12, y, 0.01, 2.27, 2.67, "metal", black)
                    box(
                        x - 0.093,
                        x + 0.093,
                        y - 0.024,
                        y + 0.012,
                        2.31,
                        2.56,
                        "lit_glass",
                        "#e9c993",
                    )
                for j in range(8):
                    z = 4.35 + 0.26 * j
                    box(20.86, 34.84, -0.023, 0.02, z, z + 0.023, "wood", "#593427")
        elif edge == 5:
            burger(0, 0.34)
            burger(0.34, 5.6, 4)
            burger(5.6, 6.8)
            burger(6.8, 9, 2, 0.1)
            burger(9, 10.65)
            bay(10.65, L, 6.57, "block", "#877d70")
            box(0, 9.83, -0.98, 0.01, 3.91, 4.21, "metal", "#071327")
            sign(
                w,
                "FIVE GUYS",
                4.94,
                -0.043,
                5.36,
                0.81,
                0,
                0.13,
                "paint",
                white,
                lod=lod,
            )
        elif edge == 3:
            bay(0, 11.7, 6.58, "block", "#81796e")
            grille(11.7, 13.82)
            grille(13.82, 18.67, 4)
            grille(18.67, 20.44)
            grille(20.44, 26.24, 5)
            grille(26.24, L)
            box(12.6, L, -1.05, 0.01, 4.015, 4.89, "metal_panel", copper)
        else:
            bay(0, L, 6.39 + edge * 0.02, "block", "#8b8073")
        # Service court, shared meters and hooded kitchen exits.
        for x in {0: [3.6, 14.12], 1: [1.29], 2: [4.6, 15.3], 3: [3.7], 5: [13.2]}.get(
            edge, []
        ):
            box(x, x + 1.31, -0.105, 0.015, -0.12, 2.29, "metal", black)
            box(
                x + 0.087, x + 1.22, -0.137, -0.09, 0.09, 2.18, "metal_panel", "#555656"
            )
            box(x - 0.27, x + 1.58, -0.8, 0.01, 2.53, 2.72, "metal", black)
            box(x + 1.83, x + 3.54, -0.1, 0.01, 2, 3.31, "metal", black)
            if not lod:
                box(x + 0.18, x + 0.4, -0.2, -0.12, 1.02, 1.076, "metal", white)
                for k in range(10):
                    z = 2.09 + 0.117 * k
                    box(
                        x + 1.89,
                        x + 3.48,
                        -0.18,
                        -0.08,
                        z,
                        z + 0.056,
                        "metal",
                        "#797973",
                    )
                for s in (-0.42, 1.69):
                    w.tube(
                        (x + s, -0.72, -0.24),
                        (x + s, -0.72, 1.06),
                        0.087,
                        n=8,
                        slot="paint",
                        color="#d09637",
                    )
        if edge in (0, 2):
            for x in (0.47, 9.34, L - 0.5):
                box(x, x + 0.17, -0.19, 0.04, -0.1, 5.8, "metal", "#534c42")
            if not lod:
                for x in (10.32, 11, 11.68):
                    box(x, x + 0.53, -0.23, 0.01, 1.08, 1.92, "metal_panel", "#a79f91")
                    box(x + 0.21, x + 0.29, -0.17, 0.01, -0.1, 1.08, "metal", black)
        m.add(w, (*a, 0), atan2(dy, dx))
    # Local y points into the service court. The deck loses 22 mm/m.
    angle = atan2(-23.54, -38.23)
    roof = Mesh()
    slope = lambda y: 6.22 - 0.022 * y
    outline = [
        (24.32, 7.64),
        (0.24, 7.64),
        (0.24, 15.32),
        (-20.58, 15.33),
        (-20.58, -11.84),
        (24.31, -11.84),
    ]
    roof.poly([(x, y, slope(y)) for x, y in outline], "roof_membrane", "#c7c4b7")
    for x, y, h in [(-2.14, -8.1, 7.61), (14.84, -7.35, 7.53)]:
        roof.box(x - 0.21, x + 0.21, -11.58, y, 6.24, h, "metal_panel", gray)
    roof.box(-20.33, -16.55, -0.73, -0.31, 6.16, 7.61, "metal_panel", gray)
    roof.box(20.43, 24.06, 0.44, 0.89, 6.14, 7.53, "brick", brick)
    # Two large front units and a row of smaller kitchen and retail plant.
    for x, y, width, depth, h in [
        (-9.65, -3.65, 3.88, 2.67, 8.22),
        (18.28, -3.4, 3.75, 2.76, 8.03),
        (-1.15, 0.05, 1.9, 2.83, 7.54),
        (6, 0.15, 1.96, 2.63, 7.58),
        (12.25, -2.45, 1.28, 3.42, 7.58),
        (18.05, 3.1, 1.86, 2.58, 7.59),
        (-13.49, 8.21, 3.72, 1.42, 7.37),
        (-13.55, 10.26, 2.18, 2.54, 7.53),
    ]:
        l, r = x - width / 2, x + width / 2
        front, back = y - depth / 2, y + depth / 2
        roof.box(l, r, front, back, slope(back) - 0.05, h, "metal_panel", "#999990")
        if not lod:
            roof.box(
                l + 0.09,
                r - 0.09,
                front - 0.06,
                front + 0.01,
                h - 0.76,
                h - 0.15,
                "metal",
                black,
            )
            for k in range(5):
                z = h - 0.7 + 0.1 * k
                roof.box(
                    l + 0.14,
                    r - 0.14,
                    front - 0.092,
                    front - 0.043,
                    z,
                    z + 0.047,
                    "metal",
                    "#6d7372",
                )
            for off in [-0.86, 0.86] if width > 3 else [0]:
                roof.tube(
                    (x + off, y, h - 0.02),
                    (x + off, y, h + 0.07),
                    min(0.62, width * 0.36, depth * 0.4),
                    n=12,
                    slot="metal",
                    color=black,
                )
    if not lod:
        for x, y, h in [
            (-8.65, 9.4, 7.36),
            (-7.9, 11.95, 7.42),
            (-5.15, 9.35, 7.23),
            (12.95, 3.15, 7.55),
            (13.3, 0.85, 7.52),
            (21.25, 4.6, 7.2),
        ]:
            roof.tube(
                (x, y, slope(y) - 0.05),
                (x, y, h - 0.21),
                0.24,
                n=10,
                slot="metal",
                color="#827e76",
            )
            roof.tube(
                (x, y, h - 0.21), (x, y, h), 0.43, 0.31, n=10, slot="metal", color=black
            )
    m.add(roof, yaw=angle)
