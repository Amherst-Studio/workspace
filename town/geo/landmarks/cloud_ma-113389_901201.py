"""Popeyes. Surveyed east-facing pad with shallow crossfall and raised
parapet panels. Dining bays, pickup counter and service detailing designed."""

from math import atan2, hypot
from mesh import Mesh
from letters import sign

NAME = "mountain_farms_popeyes"
IDS = ["ma-113389_901201"]
iron = "#363435"
orange = "#d45415"
cream = "#edd8b3"
clay = "#904931"


def build(b, lod, m, pieces):
    ring = b["ring"]
    deck = Mesh()
    deck.poly(
        [
            (-5.65, -10.87, 4.29),
            (5.63, -10.87, 4.5),
            (5.63, 10.88, 4.5),
            (-5.65, 10.88, 4.29),
        ],
        "roof_membrane",
        "#d2cfc1",
    )
    for x, y, w, d, z in [
        (1.56, 4.96, 2.14, 3.43, 5.98),
        (1.52, 0.5, 2.15, 2.92, 5.96),
        (-0.94, -6.02, 1.86, 3.6, 6.05),
        (-2.47, 5.74, 0.65, 3.44, 5.39),
    ]:
        deck.box(
            x - w / 2,
            x + w / 2,
            y - d / 2,
            y + d / 2,
            4.28,
            z,
            "metal_panel",
            "#a29e92",
        )
        if not lod:
            for dy in (-0.77, 0.77):
                deck.tube(
                    (x, y + dy, z - 0.02),
                    (x, y + dy, z + 0.065),
                    min(0.59, w * 0.38),
                    n=16,
                    slot="metal",
                    color=iron,
                )
            for k in range(5):
                deck.box(
                    x - w / 2 - 0.04,
                    x - w / 2 + 0.06,
                    y - d * 0.43,
                    y + d * 0.43,
                    z - 0.72 + k * 0.12,
                    z - 0.66 + k * 0.12,
                    "metal",
                    iron,
                )
    m.add(deck, yaw=atan2(11.19, 1.42))
    for edge, (a, c) in enumerate(zip(ring, ring[1:] + ring[:1])):
        dx, dy = c[0] - a[0], c[1] - a[1]
        L = hypot(dx, dy)
        face = Mesh()
        box = face.box

        # Intervals are measured from each corner along the record.
        def panel(l, r, n=0, sill=0.64, tower=False):
            z = (5.47 if tower else 5.15) + edge * 0.012
            slot, color = ("metal_panel", orange) if tower else ("stucco", cream)
            box(l, r, 0, 0.35, 3.1, z, slot, color, "lrd" if not n else "lr")
            box(l, r, -0.055, 0.38, z, z + 0.08, "metal", iron, "lr")
            if not n:
                box(l, r, 0, 0.19, -1.2, 3.1, "brick", clay, "lru")
                return
            box(l, r, 0, 0.2, -1.2, sill, "brick", clay, "lr")
            box(l, r, 0.16, 0.18, sill, 3.1, "glass", "#314854", "lrudb")
            for x in (l, r - 0.085):
                box(x, x + 0.085, -0.025, 0.17, sill, 3.1, "metal", iron)
            if lod:
                return
            for j in range(1, n):
                x = l + j * (r - l) / n
                box(x - 0.037, x + 0.037, 0.035, 0.17, sill + 0.01, 3.09, "metal", iron)
            for z0 in [sill + 0.02, 2.19, 3.01]:
                box(l + 0.085, r - 0.085, 0.012, 0.155, z0, z0 + 0.078, "metal", iron)
            box(
                l + 0.01,
                r - 0.01,
                -0.2,
                0.15,
                sill - 0.115,
                sill - 0.008,
                "concrete",
                "#b7ac99",
            )
            if sill < 0.2:
                for x in ((l + r) / 2 - 0.13, (l + r) / 2 + 0.13):
                    face.tube(
                        (x, -0.075, 0.76),
                        (x, -0.075, 1.35),
                        0.024,
                        n=8,
                        slot="metal",
                        color="#ddd5bd",
                    )
                    for z0 in (0.81, 1.3):
                        box(
                            x - 0.018,
                            x + 0.018,
                            -0.082,
                            0.16,
                            z0,
                            z0 + 0.032,
                            "metal",
                            iron,
                        )
                box(l + 0.1, r - 0.1, -0.01, 0.14, 0.18, 0.34, "metal", iron)
            elif sill < 1:
                box(l + 0.09, r - 0.09, 0.085, 0.145, 1.24, 1.3, "paint", orange)

        def shade(l, r, depth):
            box(l, r, -depth, 0.01, 3.14, 3.39, "metal_panel", orange)
            box(l - 0.045, r + 0.045, -depth - 0.04, 0.035, 3.39, 3.46, "metal", iron)
            if not lod:
                for x in (l + 0.34, r - 0.34):
                    face.tube(
                        (x, -depth + 0.14, 3.45),
                        (x, 0, 3.87),
                        0.025,
                        n=6,
                        slot="metal",
                        color=iron,
                    )

        if edge == 2:
            panel(0, 0.64)
            panel(0.64, 4.87, 3)
            panel(4.87, 5.52)
            panel(5.52, 7.65, 2, 0.11)
            panel(7.65, 10.62, 2)
            panel(10.62, L)
            shade(0.32, 10.95, 1.52)
            sign(
                face,
                "POPEYES",
                5.65,
                -0.045,
                3.98,
                0.76,
                0,
                0.08,
                "paint",
                orange,
                lod=lod,
            )
        elif edge == 1:
            panel(0, 4.75)
            panel(4.75, 6.83, 2, 1.05)
            panel(6.83, 8.78)
            panel(8.78, 12.7, 0, tower=True)
            panel(12.7, 13.46)
            panel(13.46, 17, 3)
            panel(17, 17.69)
            panel(17.69, 21, 3)
            panel(21, L)
            shade(4.11, 7.34, 1.16)
            shade(13.17, 21.25, 0.79)
            box(4.65, 6.93, -0.39, 0.08, 0.91, 1.02, "metal", iron)
            box(4.83, 6.75, -0.05, 0.16, 2.36, 3.04, "metal_panel", iron)
            sign(
                face,
                "PICK UP",
                5.74,
                -0.07,
                2.58,
                0.29,
                0,
                0.04,
                "paint",
                cream,
                lod=lod,
            )
        elif edge == 3:
            panel(0, 0.78)
            panel(0.78, 5.62, 4)
            panel(5.62, 6.36)
            panel(6.36, 8.6, 2, 0.11)
            panel(8.6, 13.35, 0, tower=True)
            panel(13.35, 16.24)
            panel(16.24, 20.58, 3, 1.67)
            panel(20.58, L)
            shade(0.52, 8.94, 1.07)
            for x in (14.05, 15.3, 21.12):
                box(x, x + 0.19, -0.15, 0.01, -0.12, 4.43, "metal", iron)
        else:
            panel(0, L)
            box(2.45, 3.78, -0.09, 0.01, 0, 2.27, "metal", iron)
            box(2.54, 3.69, -0.13, -0.08, 0.09, 2.17, "metal_panel", "#736457")
            box(3.35, 3.61, -0.2, -0.12, 0.99, 1.06, "metal", cream)
            shade(2.08, 4.17, 0.83)
            for x in (6.4, 8.06):
                box(x, x + 1.34, -0.07, 0.01, 1.43, 2.58, "metal", iron)
                if not lod:
                    for j in range(9):
                        box(
                            x + 0.06,
                            x + 1.28,
                            -0.14,
                            -0.06,
                            1.52 + j * 0.11,
                            1.56 + j * 0.11,
                            "metal",
                            "#a18f79",
                        )
            for x in (1, 4.75, 9.95):
                face.tube(
                    (x, -0.55, -0.23),
                    (x, -0.55, 0.97),
                    0.087,
                    n=8,
                    slot="paint",
                    color="#dea438",
                )
        if edge in (1, 3):
            sign(
                face,
                "POPEYES",
                10.85,
                -0.04,
                4.06,
                0.51,
                0,
                0.07,
                "paint",
                cream,
                lod=lod,
            )
            if not lod:
                for x in (9.24, 12.36):
                    box(x, x + 0.22, -0.21, 0.015, 2.2, 2.64, "metal", iron)
                    box(
                        x + 0.025,
                        x + 0.195,
                        -0.23,
                        -0.19,
                        2.26,
                        2.49,
                        "lit_glass",
                        "#ffda93",
                    )
        m.add(face, (*a, 0), atan2(dy, dx))
