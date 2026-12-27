"""Newton Lane Colonial. Surveyed crossing ridges and dormers, aerial solar array. Designed joinery and garage.
Survey geometry and evidence by elevation in out/research/ma-110425_900133.md.
"""

NAME = "cloud_ma-110425_900133"
IDS = ["ma-110425_900133"]
SIDING, COLOR, ROOF, DOOR, PANEL = (
    "clapboard",
    "#d6cfb9",
    "#625f5c",
    "#773839",
    "#904946",
)
from math import atan2, hypot
from mesh import Mesh

TRIM = "#eee9d9"
IRON = "#384044"
GLASS = "#526879"


def build(b, lod, m, pieces):
    h = Mesh()

    def wall(start, end, height, openings, finish=SIDING, tone=COLOR):
        # Work along the outside edge, with reveals extending into the plan.
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = hypot(dx, dy)
        w = Mesh()

        def panel(a, b, z, t, y, slot, col):
            if b > a and t > z:
                w.poly([(a, y, z), (b, y, z), (b, y, t), (a, y, t)], slot, col)

        def bar(a, b, z, t, d=0.065, col=TRIM, slot="wood", back=0.085):
            w.box(a, b, -d, back, z, t, slot, col, skip="bdu" if slot == "wood" else "")

        panel(0, length, -1.2, 0.1, 0, "concrete", "#958f82")
        last = 0
        for x, width, sill, head, kind in sorted(openings):
            a, c = x - width / 2, x + width / 2
            assert a >= last and c <= length and head <= height, (
                start,
                x,
                last,
                length,
            )
            panel(last, a, 0.1, height, 0, finish, tone)
            panel(a, c, 0.1, sill, 0, finish, tone)
            panel(a, c, head, height, 0, finish, tone)
            last = c
            door = kind == "door"
            glass = "#405362" if int(2 * x) % 3 == 0 else GLASS
            if lod:
                panel(
                    a,
                    c,
                    sill,
                    head,
                    0,
                    "wood" if door else "glass",
                    DOOR if door else glass,
                )
                panel(a - 0.07, c + 0.07, head, head + 0.09, -0.02, "wood", TRIM)
                if not door:
                    panel(x - 0.04, x + 0.04, sill, head, -0.02, "wood", TRIM)
                continue
            for left in [a - 0.07, c]:
                bar(left, left + 0.07, sill, head)
            bar(a - 0.085, c + 0.085, head, head + 0.092, 0.085)
            bar(
                a - 0.09,
                c + 0.09,
                sill - 0.06,
                sill,
                0.13,
                TRIM if not door else IRON,
                "metal",
            )
            if door:
                bar(a, c, sill, head, -0.048, DOOR, "wood", 0.11)
                panel(a + 0.13, c - 0.13, 1.25, head - 0.15, 0.03, "glass", glass)
                for z in [1.23, 1.58, head - 0.15]:
                    bar(a + 0.12, c - 0.12, z, z + 0.031, -0.012, TRIM, "wood", 0.043)
                for u in [a + 0.11, x - 0.016, c - 0.14]:
                    bar(u, u + 0.032, 1.24, head - 0.14, -0.009, TRIM, "wood", 0.04)
                for u in [a + 0.11, x + 0.04]:
                    bar(u, u + 0.31, 0.29, 0.91, -0.018, PANEL, "wood", 0.05)
                bar(c - 0.13, c - 0.07, 0.94, 1.14, 0.006, IRON, "metal", 0.05)
                bar(c - 0.23, c - 0.08, 1.02, 1.05, 0.075, "#be985d", "metal", 0.01)
                bar(c + 0.16, c + 0.3, 1.62, 1.94, 0.09, IRON, "metal")
                bar(
                    c + 0.17,
                    c + 0.29,
                    1.68,
                    1.88,
                    0.155,
                    "#ffe6b3",
                    "lit_glass",
                    -0.086,
                )
                bar(a - 0.29, c + 0.29, -0.25, 0.09, 1.04, "#b4afa3", "concrete", 0)
            else:
                panel(a, c, sill, head, 0.07, "glass", glass)
                for u in [a, c - 0.04]:
                    bar(u, u + 0.04, sill, head, 0.013)
                for z in [sill, head - 0.04]:
                    bar(a + 0.04, c - 0.04, z, z + 0.04, 0.013)
                mid = (sill + head) / 2
                bar(a + 0.04, c - 0.04, mid - 0.028, mid + 0.028, 0.022)
                for j in range(1, kind):
                    u = a + width * j / kind
                    bar(u - 0.035, u + 0.035, sill, head, 0.032)
                if kind == 1 and width > 1:
                    for u in (a - 0.42, c + 0.1):
                        bar(u, u + 0.32, sill, head, 0.04, "#3f554e")
                    bar(x - 0.017, x + 0.017, sill + 0.05, head - 0.05, 0.03)
                    for z in [(sill + mid) / 2, (mid + head) / 2]:
                        bar(a + 0.05, c - 0.05, z, z + 0.026, 0.02)
        panel(last, length, 0.1, height, 0, finish, tone)
        if not lod:
            for u in [0.012, length - 0.112]:
                bar(u, u + 0.1, 0.1, height, 0.045)
            bar(0.1, length - 0.1, height - 0.105, height, 0.055)
        h.add(w, (*start, 0), atan2(dy, dx))

    def roof(start, end, profile):
        # Closed roof section in metres from the local centreline.
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        r = Mesh()
        r.extrude(
            profile + [(u, z - 0.13) for u, z in profile[::-1]],
            0,
            hypot(dx, dy),
            "roof_asphalt",
            ROOF,
        )
        if not lod:
            for u, z in (profile[0], profile[-1]):
                r.box(
                    -0.01,
                    hypot(dx, dy) + 0.01,
                    u - 0.035,
                    u + 0.035,
                    z - 0.17,
                    z + 0.01,
                    "metal",
                    TRIM,
                )
        h.add(r, (x, y, 0), atan2(dy, dx))

    def gable(start, end, base, rise, peak=0.5):
        x, y = start
        dx, dy = end[0] - x, end[1] - y
        h.poly(
            [(*start, base), (*end, base), (x + peak * dx, y + peak * dy, rise)],
            SIDING,
            COLOR,
        )

    # North elevation, measured main ridge offset towards the rear.
    wall(
        (12.07, 5.77),
        (-4.4, 5.77),
        3.36,
        [
            (1.61, 1.04, 0.82, 2.33, 1),
            (4.76, 1.13, 0.82, 2.33, 1),
            (8.37, 1.08, 0.1, 2.24, "door"),
            (11.41, 1.13, 0.82, 2.33, 1),
            (14.51, 1.04, 0.82, 2.33, 1),
        ],
    )
    roof(
        (-2.79, 0), (12.32, 0), [(-4.23, 3.46), (0.24, 8.01), (4.8, 3.59), (6.08, 3.38)]
    )
    # Long rear shed dormer and the flush panel bank.
    roof((-2.68, 0), (11.61, 0), [(-4.58, 6.08), (0.02, 7.84)])
    wall(
        (-3.37, -3.36),
        (7.26, -3.36),
        6.44,
        [
            (1.72, 1.55, 0.86, 2.26, 2),
            (5.45, 1, 0.1, 2.17, "door"),
            (8.87, 1.74, 0.82, 2.22, 2),
        ],
    )
    for x, s in [(-2.6, -1), (11.48, 1)]:
        pts = [(x, -4.1, 3.52), (x, 0.02, 7.79), (x, -4.1, 6.24)]
        h.poly(pts if s > 0 else pts[::-1], SIDING, COLOR)
    h.poly(
        [
            (-2.6, -4.1, 3.56),
            (11.48, -4.1, 3.56),
            (11.48, -4.1, 6.23),
            (-2.6, -4.1, 6.23),
        ],
        SIDING,
        COLOR,
    )
    for x in [-1.46, 1.32, 4.12, 6.91, 9.59]:
        h.box(x - 0.75, x + 0.75, -4.16, -4.09, 4.27, 5.81, "wood", TRIM)
        h.box(x - 0.66, x + 0.66, -4.18, -4.15, 4.38, 5.72, "glass", GLASS)
        if not lod:
            h.box(x - 0.034, x + 0.034, -4.21, -4.17, 4.36, 5.74, "wood", TRIM)
            h.box(x - 0.68, x + 0.68, -4.2, -4.17, 5.02, 5.08, "wood", TRIM)
    for i in range(9):
        for j in range(2):
            x = -2.51 + i * 1.02
            y = -3.91 + j * 1.83
            z = 7.92 + y * 0.381
            h.extrude(
                [(y, z), (y + 1.79, z + 0.682), (y + 1.79, z + 0.727), (y, z + 0.045)],
                x,
                x + 0.99,
                "metal_panel",
                "#28374c" if i % 2 else "#303e53",
            )
    # North dormers with cheek boards and sash.
    for x in [1.81, 7.77]:
        wall((x + 1.09, 4.48), (x - 1.09, 4.48), 5.51, [(1.09, 1.16, 4, 5.32, 1)])
        gable((x + 1.09, 4.48), (x - 1.09, 4.48), 5.51, 6.74)
        roof((x, 1.41), (x, 4.72), [(-1.24, 5.46), (0, 6.79), (1.24, 5.46)])
        for s in [-1, 1]:
            u = x + s * 1.09
            cheek = [(u, 2.58, 5.5), (u, 4.48, 3.78), (u, 4.48, 5.5)]
            h.poly(cheek if s > 0 else cheek[::-1], SIDING, COLOR)
    # East garden projection under a lower gable.
    wall(
        (12.07, -7.26),
        (12.07, 5.77),
        3.34,
        [
            (1.43, 1.13, 0.77, 2.18, 1),
            (5.37, 1.35, 0.85, 2.2, 2),
            (10.29, 1.1, 0.99, 2.29, 1),
        ],
    )
    gable((12.07, -4.1), (12.07, 4.96), 3.34, 8, 0.48)
    wall((7.26, -7.26), (12.07, -7.26), 3.34, [(2.405, 2.72, 0.65, 2.36, 3)])
    gable((7.26, -7.26), (12.07, -7.26), 3.34, 4.23)
    wall((7.26, -3.36), (7.26, -7.26), 3.34, [(2, 1.77, 0.79, 2.19, 2)])
    roof((9.66, -7.54), (9.66, -3.22), [(-2.62, 3.29), (0, 4.26), (2.62, 3.29)])
    # Cross wing and low connector, leaving the separate western roof alone.
    roof((-9.53, -5.37), (-9.53, 3.88), [(-4.19, 3.61), (-0.59, 8.01), (4.39, 3.22)])
    wall(
        (-13.62, 3.63),
        (-13.62, -5.09),
        3.39,
        [(2.1, 1.04, 1.1, 2.23, 1), (6.6, 1.04, 1.1, 2.23, 1)],
    )
    wall(
        (-13.62, -5.09),
        (-5.6, -5.09),
        3.39,
        [
            (1.7, 1.25, 0.97, 2.18, 2),
            (4, 1, 0.1, 2.16, "door"),
            (6.3, 1.25, 0.97, 2.18, 2),
        ],
    )
    gable((-13.62, -5.09), (-5.6, -5.09), 3.39, 7.95, 0.58)
    wall((-6.04, 3.63), (-13.62, 3.63), 3.39, [])
    gable((-5.6, 3.63), (-13.62, 3.63), 3.39, 7.95, 0.42)
    h.box(-12.53, -6.71, 3.61, 3.78, 0.06, 2.62, "wood", "#e3dfcd")
    if not lod:
        for j in range(8):
            x = -12.46 + j * 0.71
            h.box(x, x + 0.6, 3.78, 3.83, 1.96, 2.46, "glass", GLASS)
            for z in [0.22, 0.81, 1.4]:
                h.box(x, x + 0.6, 3.78, 3.81, z, z + 0.42, "wood", "#c1bcac")
    for y in [3.66, -5.12]:
        h.box(-10.27, -8.79, y - 0.052, y + 0.052, 4.17, 5.93, "wood", TRIM)
        h.box(-10.16, -8.9, y - 0.073, y + 0.073, 4.29, 5.81, "glass", GLASS)
        h.box(-9.56, -9.5, y - 0.1, y + 0.1, 4.27, 5.84, "wood", TRIM)
        h.box(-10.17, -8.89, y - 0.09, y + 0.09, 5, 5.08, "wood", TRIM)
    wall((-4.4, 5.77), (-4.4, 4.59), 3.41, [(0.54, 0.47, 1.22, 2.2, 1)])
    wall((-4.4, 4.59), (-6.04, 4.59), 3.31, [(0.8, 0.86, 0.83, 2.19, 1)])
    wall((-6.04, 4.59), (-6.04, 3.63), 3.33, [(0.47, 0.44, 1.23, 2, 1)])
    wall((-5.6, -5.09), (-5.6, -6.82), 3.36, [(0.84, 0.7, 1.1, 2.14, 1)])
    wall((-5.6, -6.82), (-3.37, -6.82), 3.36, [(1.08, 1.29, 0.96, 2.18, 2)])
    wall((-3.37, -6.82), (-3.37, -3.36), 3.36, [(1.62, 1.37, 1.07, 2.2, 2)])
    roof((-8, 0), (-2.46, 0), [(-4.23, 3.34), (-0.92, 6.21), (2.1, 3.61), (4.81, 3.37)])
    roof((-5.82, 0), (-3.13, 0), [(-7, 3.29), (-3.28, 3.74)])
    gable((-2.59, 4.98), (-2.59, -4.11), 3.32, 7.98, 0.52)
    roof((-4.62, 0), (-2.52, 0), [(2.13, 3.59), (6.08, 3.38)])
    # Classical entry with paired pilasters and a projecting cornice.
    for x in [2.81, 4.59]:
        h.box(x - 0.104, x + 0.104, 5.76, 5.98, -0.23, 2.51, "wood", TRIM)
        h.box(x - 0.16, x + 0.16, 5.75, 6.02, 2.36, 2.49, "wood", TRIM)
    h.box(2.54, 4.86, 5.74, 6.09, 2.49, 2.71, "wood", TRIM)
    h.box(2.44, 4.96, 5.73, 6.15, 2.71, 2.79, "metal", IRON)
    m.add(h, yaw=0.064427)
