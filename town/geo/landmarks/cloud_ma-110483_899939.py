"""Golden Court east row. Two walk connections suggest two entrance courts. Four flats inferred.
Survey geometry and evidence by elevation in out/research/ma-110483_899939.md.
"""

NAME = "cloud_ma-110483_899939"
IDS = ["ma-110483_899939"]
SIDING, COLOR, ROOF, DOOR, PANEL = (
    "clapboard",
    "#c8c1a5",
    "#706e67",
    "#784133",
    "#925741",
)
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
                bar(a - 0.063, c + 0.063, sill - 0.12, sill - 0.065, 0.085, "#879081")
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

    # The low brick screens turn back from the walks, framing the sheltered seats.
    front = [
        (2.1, 2.41, 0.7, 2.08, 2),
        (4.36, 1, 0.1, 2.14, "door"),
        (6.98, 1, 0.1, 2.14, "door"),
        (9.1, 2.09, 0.79, 2.08, 2),
        (13.8, 2.24, 0.79, 2.08, 2),
        (16.02, 1, 0.1, 2.14, "door"),
        (18.64, 1, 0.1, 2.14, "door"),
        (21, 2.47, 0.7, 2.08, 2),
    ]
    wall((-11.61, -4.82), (11.61, -4.82), 2.61, front)
    for x in (-5.94, 5.72):
        h.box(x - 0.15, x + 0.15, -6.01, -4.81, -0.2, 2.31, "brick", "#a86b51")
        h.box(x - 2.11, x + 2.11, -6.28, -4.79, 2.31, 2.46, "wood", "#e0dac6")
        if not lod:
            h.box(x - 2.15, x + 2.15, -6.31, -4.8, 2.46, 2.52, "metal", IRON)
            for s in [-1, 1]:
                u = x + 1.96 * s
                h.box(u - 0.05, u + 0.05, -6.13, -6.03, -0.2, 2.31, "wood", TRIM)
                h.box(u - 0.11, u + 0.11, -6.19, -5.97, -0.17, 0.45, "brick", "#ae7759")
    rear = []
    for x in (2.96, 8.72, 14.5, 20.26):
        rear.extend(
            [(x - 1.31, 0.96, 0.1, 2.12, "door"), (x + 0.94, 1.81, 0.85, 2.06, 2)]
        )
    wall((11.61, 4.81), (-11.61, 4.81), 2.32, rear)
    for s in [-1, 1]:
        x = s * 11.61
        a = (x, -4.82 if s > 0 else 4.81)
        b0 = (x, 4.81 if s > 0 else -4.82)
        wall(
            a,
            b0,
            2.32,
            [(3.55, 1.16, 0.82, 2.03, 1), (5.36, 1.16, 0.82, 2.03, 1)],
            "brick",
            "#ad7258",
        )
        gable(a, b0, 2.32, 4.17, 0.44 if s > 0 else 0.56)
        if not lod:
            h.box(x, x + s * 0.1, 2.84, 3.32, 0.74, 1.42, "metal", "#80817a")
            h.box(x - s * 0.02, x + s * 0.08, 3, 3.09, -0.2, 2.49, "metal", IRON)
            for y in [-4.87, 4.86]:
                h.box(
                    x - s * 0.24,
                    x - s * 0.15,
                    y - 0.056,
                    y + 0.056,
                    0.1,
                    2.55,
                    "metal",
                    TRIM,
                )
    roof((-11.89, 0), (11.89, 0), [(-5.2, 2.62), (-0.59, 4.17), (5.11, 2.27)])
    for x in [-7.15, -4.7, 4.57, 7.07]:
        h.tube((x, 1, 3.47), (x, 1, 3.98), 0.082, n=8, slot="metal", color=IRON)
    m.add(h, yaw=-0.163095)
