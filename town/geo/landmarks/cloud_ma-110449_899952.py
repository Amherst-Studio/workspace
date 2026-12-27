"""Golden Court north row. Six designed entries in three pairs under the measured shallow gable.
Survey geometry and evidence by elevation in out/research/ma-110449_899952.md.
"""

NAME = "cloud_ma-110449_899952"
IDS = ["ma-110449_899952"]
SIDING, COLOR, ROOF, DOOR, PANEL = "brick", "#ae7259", "#706f69", "#284e4d", "#3c6861"
from math import pi, atan2, hypot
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

    # Broad living lights flank each pair. The outer doors share a low shelter.
    front = []
    rear = []
    for centre in (5.85, 17.54, 29.23):
        for sign in (-1, 1):
            front.extend(
                [
                    (centre + sign * 1.08, 1, 0.1, 2.16, "door"),
                    (centre + sign * 3.83, 2.46, 0.62, 2.11, 3),
                ]
            )
            rear.extend(
                [
                    (centre + sign * 1.45, 0.95, 0.1, 2.12, "door"),
                    (centre + sign * 4, 1.58, 0.88, 2.05, 2),
                ]
            )
        x = centre - 17.54
        h.box(x - 2.19, x + 2.19, -6.13, -4.84, 2.36, 2.49, "metal_panel", "#546560")
        if not lod:
            for u in [x - 2, x + 2]:
                h.box(u - 0.055, u + 0.055, -6.04, -5.93, -0.2, 2.36, "metal", IRON)
                h.box(
                    u - 0.09, u + 0.09, -6.07, -5.9, -0.25, 0.22, "concrete", "#948979"
                )
            h.box(
                x - 0.26, x + 0.26, -5.05, -4.88, -0.2, 2.36, "board_batten", "#796653"
            )
            for u in [x - 5.54, x + 5.54]:
                h.box(u - 0.045, u + 0.045, 4.87, 4.98, 0.16, 2.5, "metal", TRIM)
    wall((-17.54, -4.89), (17.54, -4.89), 2.61, front)
    wall((17.54, 4.88), (-17.54, 4.88), 2.31, rear)
    for s in (-1, 1):
        a = (17.54 * s, -4.89 if s == 1 else 4.88)
        b0 = (a[0], 4.88 if s == 1 else -4.89)
        wall(a, b0, 2.31, [(2.24, 1.3, 0.94, 2.02, 2), (7.2, 0.81, 1.31, 2, 1)])
        h.poly(
            [(*a, 2.31), (*b0, 2.31), (a[0], -0.56, 4.12), (a[0], -4.89, 2.61)]
            if s == 1
            else [(*a, 2.31), (*b0, 2.31), (a[0], -4.89, 2.61), (a[0], -0.56, 4.12)],
            "clapboard",
            "#dbceaf",
        )
        if not lod:
            for j in range(6):
                h.box(
                    a[0] + s * 0.01,
                    a[0] + s * 0.06,
                    -0.94,
                    -0.18,
                    3 + j * 0.07,
                    3.04 + j * 0.07,
                    "metal",
                    IRON,
                )
    roof((-17.76, 0), (17.76, 0), [(-5.16, 2.61), (-0.56, 4.15), (5.1, 2.27)])
    h.box(0.26, 0.86, 0.07, 0.67, 3.6, 4.38, "metal", "#aaaba0")
    h.box(0.2, 0.92, 0, 0.74, 4.38, 4.46, "metal", IRON)
    m.add(h, yaw=-0.158914)
