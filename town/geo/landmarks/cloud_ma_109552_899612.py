"""Russell corner restaurant. Commission p25 south windows, entry and dormers.
2024 roof sections in local axes. West, east and service detail inferred.
"""

from math import atan2, hypot, sin, cos
from mesh import Mesh

NAME = "cloud_ma_109552_899612"
IDS = ["ma-109552_899612"]
SAGE = "#cacabb"
SHADE = "#76745f"
CREAM = "#dad9cf"
FRAME = "#767064"
SLATE = "#9e9787"
WINDOW = "#464240"
PLINTH = "#906b55"


def build(b, lod, m, pieces):
    a = 0.06437792
    r = [(x * cos(a) + y * sin(a), y * cos(a) - x * sin(a)) for x, y in b["ring"]]
    g = Mesh()
    box = g.box

    def side(i, z, levels, paint=SAGE):
        x, y = r[i]
        X, Y = r[(i + 1) % 8]
        L = hypot(X - x, Y - y)
        w = Mesh()

        def panel(l, u, s, t, col=paint, d=0, slot="clapboard"):
            w.poly([(l, d, s), (u, d, s), (u, d, t), (l, d, t)], slot, col)

        panel(0, L, -0.68, 0.32, PLINTH, 0, "brick")
        last = 0.32
        for low, high, windows in levels:
            panel(0, L, last, low)
            end = 0
            for center, width in windows:
                l = center - width / 2
                u = center + width / 2
                panel(end, l, low, high)
                panel(l, u, low, high, WINDOW, 0.144 if not lod else 0, "glass")
                if not lod:
                    for q in (l, u):
                        w.box(
                            q - 0.061,
                            q + 0.061,
                            -0.064,
                            0.152,
                            low,
                            high,
                            "wood",
                            FRAME,
                            "b",
                        )
                    w.box(
                        l - 0.081,
                        u + 0.081,
                        -0.118,
                        0.158,
                        low - 0.091,
                        low,
                        "wood",
                        FRAME,
                        "b",
                    )
                    w.box(
                        l - 0.076,
                        u + 0.076,
                        -0.081,
                        0.16,
                        high,
                        high + 0.09,
                        "wood",
                        FRAME,
                        "b",
                    )
                    bars = 4 if i == 0 else 2
                    if i == 0:
                        w.box(
                            center - 0.018,
                            center + 0.018,
                            0.064,
                            0.14,
                            low + 0.01,
                            high - 0.01,
                            "wood",
                            CREAM,
                            "b",
                        )
                    for j in range(1, bars):
                        q = low + (high - low) * j / bars
                        w.box(
                            l,
                            u,
                            0.05,
                            0.14,
                            q - 0.021,
                            q + 0.021,
                            "wood",
                            CREAM if i in (0, 6) else FRAME,
                            "b",
                        )
                    for q in (l + 0.082, u - 0.082):
                        w.box(
                            q - 0.019,
                            q + 0.019,
                            0.045,
                            0.14,
                            low + 0.015,
                            high - 0.015,
                            "wood",
                            CREAM,
                            "b",
                        )
                end = u
            panel(end, L, low, high)
            last = high
        panel(0, L, last, z)
        w.box(0, L, -0.1, 0.03, z - 0.144, z, "wood", FRAME, "bu")
        g.add(w, (x, y, 0), atan2(Y - y, X - x))

    side(
        6,
        6.31,
        [
            (1.18, 2.81, [(1.44, 1), (3.61, 1), (5.86, 1.02), (8.24, 1)]),
            (4.08, 6, [(1.7, 0.93), (3.68, 0.92), (7.04, 0.94)]),
        ],
    )
    side(
        5,
        6.24,
        [
            (1.14, 2.77, [(1.76, 1.05), (4.5, 1.05), (7.79, 0.97)]),
            (4, 5.77, [(1.54, 0.97), (5.14, 0.94), (8.32, 1)]),
        ],
    )
    side(7, 6.31, [])
    side(0, 3.44, [(1.02, 2.8, [(q, 0.78) for q in (0.83, 2.01, 3.19, 4.37, 5.55)])])
    side(1, 3.51, [])
    side(2, 3.68, [(0.94, 2.58, [(1.44, 1.63)])])
    side(3, 3.10, [(0.95, 2.58, [(1.3, 1.63), (4.23, 1.63)])])
    side(
        4,
        3.13,
        [
            (
                1.25,
                2.52,
                [
                    (2.27, 1.65),
                    (5.4, 1.65),
                    (12.21, 0.94),
                    (18.6, 0.84),
                    (24.3, 1),
                    (28.7, 1),
                ],
            )
        ],
    )
    # Front gable and two smaller perpendicular roof sections.
    section = [(-15.67, 6.26), (-9.61, 9.69), (-4.31, 6.31)]
    for (x, z), (X, Z) in zip(section, section[1:]):
        g.poly(
            [(x, -6.03, z), (X, -6.03, Z), (X, 5.11, Z), (x, 5.11, z)],
            "roof_asphalt",
            SLATE,
        )
        g.tube((x, -6.03, z), (X, -6.03, Z), 0.115, n=6, slot="wood", color=CREAM)
    for y, k in [(-5.73, 1), (4.87, -1)]:
        outline = [(-15.67, 6.24), (-4.31, 6.24), *reversed(section)]
        g.poly(
            [(x, y, z) for x, z in outline][::k],
            "wall_shingle",
            "#d5d3c8",
        )
    box(-15.45, -4.43, 4.67, 4.86, 3.11, 6.28, "clapboard", SAGE, "ud")
    box(-5.75, -4.44, -4.78, 4.67, 3.1, 6.3, "clapboard", SAGE, "ud")
    # Close the eave slots above the long walls and the short front return.
    for x, bottom, top, sign in [
        (-15.43, 6.24, 6.26 + 0.24 * 3.43 / 6.06, -1),
        (-4.44, 6.30, 6.31 + 0.13 * 3.38 / 5.30, 1),
    ]:
        g.poly(
            [(x, -5.73, bottom), (x, 4.87, bottom),
             (x, 4.87, top), (x, -5.73, top)][::sign],
            "wood", CREAM,
        )
    # Soffit above the setback, with the wall kept behind the front corner.
    box(-5.72, -4.44, -5.718, -4.78, 6.18, 6.30, "wood", CREAM, "ul")
    box(-10.58, -9.49, -5.84, -5.7, 6.87, 8.77, "wood", CREAM)
    box(-10.46, -9.61, -5.87, -5.81, 6.98, 8.66, "glass", WINDOW)
    box(-10.49, -9.58, -5.9, -5.85, 7.77, 7.84, "wood", CREAM)
    g.extrude(
        [
            (-5.05, 4.02),
            (0.83, 7.44),
            (3.63, 6.08),
            (3.63, 6.26),
            (0.83, 7.62),
            (-5.05, 4.2),
        ],
        -6.44,
        4.91,
        "roof_asphalt",
        SLATE,
    )
    box(-5.73, 4.76, 3.41, 3.56, 3.11, 6.22, "clapboard", SAGE)
    g.poly(
        [
            (4.8, -4.75, 3.35),
            (4.8, 3.55, 3.35),
            (4.8, 3.55, 6.23),
            (4.8, 0.83, 7.58),
            (4.8, -4.75, 4.27),
        ],
        "clapboard",
        SAGE,
    )
    box(-5.69, 4.82, -4.71, -4.52, 3.41, 4.36, "wood", SHADE)
    g.extrude(
        [
            (-4.98, 3.47),
            (0.12, 5.09),
            (4.99, 3),
            (4.99, 3.16),
            (0.12, 5.25),
            (-4.98, 3.63),
        ],
        3.02,
        14.21,
        "roof_asphalt",
        "#a7a08e",
    )
    g.extrude(
        [(-1.76, 3.64), (0.43, 4.94), (5, 3.05), (5, 3.2), (0.43, 5.1), (-1.76, 3.8)],
        14.21,
        17.21,
        "roof_asphalt",
        "#a7a08e",
    )
    # Stop at the underside of the pitched roof, including its lower rear eave.
    east = [
        (-1.52, 3.10),
        (4.865, 3.10),
        (4.865, 3.05 + 0.135 * 1.89 / 4.57),
        (0.43, 4.94),
        (-1.52, 3.64 + 0.24 * 1.30 / 2.19),
    ]
    g.poly(
        [(17.03, y, z) for y, z in east],
        "clapboard",
        SAGE,
    )
    g.poly(
        [(14.02, -1.52, 3.68), (17.03, -1.52, 3.68),
         (17.03, -1.52, east[-1][1]), (14.02, -1.52, east[-1][1])],
        "clapboard", SAGE,
    )
    box(-5.81, 4.77, 3.53, 4.97, 3.07, 3.27, "roof_membrane", "#817c70")
    # Five divided lights over a panelled skirt. Adjacent recessed door.
    box(-5.73, 0.65, -4.8, -4.69, 0.326, 1.01, "wood", SHADE)
    for x in (-4.89, -3.71, -2.53, -1.35, -0.17):
        box(x - 0.38, x + 0.38, -4.83, -4.77, 0.37, 0.919, "wood", CREAM)
        box(x - 0.325, x + 0.325, -4.864, -4.812, 0.42, 0.86, "wood", SHADE)
    box(-5.91, 4.55, -6.06, -4.53, 3.17, 3.49, "wood", "#585445")
    box(-5.99, 4.61, -6.13, -4.47, 3.43, 3.59, "metal", "#4d4840")
    box(1.04, 3.73, -4.76, -4.62, -0.13, 3.21, "wood", "#514b43")
    box(1.34, 2.48, -4.84, -4.73, -0.062, 2.19, "wood", "#75513d")
    box(1.46, 2.36, -4.88, -4.78, 0.54, 2.05, "glass", "#29292a")
    for x in (0.89, 3.37):
        box(x - 0.093, x + 0.093, -5.98, -5.81, -0.58, 3.29, "metal", "#484340")
    box(0.61, 3.65, -6.01, -4.66, -0.62, -0.061, "concrete", "#93857b")
    for x in (-0.8, 2.47):
        box(x - 0.63, x + 0.63, -3.44, -0.91, 5.04, 6.36, "clapboard", SAGE)
        g.poly(
            [(x - 0.64, -3.44, 6.35), (x + 0.64, -3.44, 6.35), (x, -3.44, 6.89)],
            "clapboard",
            SAGE,
        )
        for d in (-1, 1):
            g.poly(
                [
                    (x, -3.65, 6.99),
                    (x + d * 0.83, -3.65, 6.36),
                    (x + d * 0.83, 0.06, 6.36),
                    (x, 0.06, 6.99),
                ][::d],
                "roof_asphalt",
                SLATE,
            )
        box(x - 0.48, x + 0.48, -3.55, -3.41, 5.25, 6.29, "wood", CREAM)
        box(x - 0.405, x + 0.405, -3.59, -3.52, 5.34, 6.21, "glass", WINDOW)
    # Visible step down at the rear between the kitchen and the extract unit.
    box(5.79, 9.14, 1.84, 4.88, 3.12, 4.45, "roof_membrane", "#8e8a82")
    box(6.22, 8.26, 2.46, 4.15, 4.43, 5.58, "metal_panel", "#a3a097")
    box(6.17, 8.31, 2.41, 4.2, 5.56, 5.69, "metal", "#777471")
    box(7.42, 8.09, 1.33, 2.58, 4.41, 5.19, "metal", "#aaa599")
    # Shallow ramp along the wall. Bottom follows edge 0, clear of the stalls.
    g.poly(
        [
            (3.65, -6.01, -0.061),
            (8.02, -6.01, -0.247),
            (8.02, -4.69, -0.247),
            (3.65, -4.69, -0.061),
        ],
        "concrete",
        "#9c9287",
    )
    g.poly(
        [
            (3.65, -6.01, -0.53),
            (8.02, -6.01, -0.53),
            (8.02, -6.01, -0.247),
            (3.65, -6.01, -0.061),
        ],
        "brick",
        PLINTH,
    )
    # Cap below grade. The toe clears the high sample by 2 mm.
    g.poly(
        [(8.02, -6.01, -0.53), (8.02, -4.69, -0.53),
         (8.02, -4.69, -0.247), (8.02, -6.01, -0.247)],
        "concrete", "#9c9287",
    )
    for x in (3.56, 5.75, 7.94):
        box(
            x - 0.034,
            x + 0.034,
            -6.005,
            -5.94,
            -0.54,
            0.94 - (x - 3.65) * 0.043,
            "metal",
            "#393833",
        )
    for z in (0.48, 0.95):
        g.tube(
            (3.51, -5.976, z),
            (8, -5.976, z - 0.191),
            0.034,
            slot="metal",
            color="#373433",
        )
    box(2.67, 3.48, -4.85, -4.68, 0.83, 2.03, "glass", "#303136")
    box(1.17, 3.61, -4.91, -4.65, 2.21, 2.39, "wood", SHADE)
    if not lod:
        for x in (1.36, 2.48, 2.62, 3.53):
            box(x - 0.039, x + 0.039, -4.94, -4.74, 0.03, 2.2, "wood", FRAME)
        for z in (0.53, 2.07):
            box(1.39, 2.42, -4.9, -4.8, z - 0.04, z + 0.04, "wood", "#775641")
        g.tube((2.28, -5, 0.73), (2.28, -5, 1.27), 0.026, slot="metal", color="#ba9a66")
        for z in (0.75, 1.23):
            g.tube(
                (2.28, -5, z), (2.28, -4.84, z), 0.022, slot="metal", color="#ad915e"
            )
        box(1.55, 1.91, -4.97, -4.78, 2.09, 2.2, "metal", "#514947")
        box(-10.89, -10.72, -5.94, -5.66, 3.52, 3.91, "metal", "#585045")
        box(-10.88, -10.73, -5.97, -5.91, 3.57, 3.78, "glass", "#dbc79a")
        for x in (-0.8, 2.47):
            box(x - 0.414, x + 0.414, -3.62, -3.54, 5.74, 5.81, "wood", CREAM)
        for j in range(10):
            q = 3.7 + j * 0.43
            g.tube(
                (q, -5.977, 0.46 - j * 0.0183),
                (q, -5.977, 0.94 - j * 0.0183),
                0.013,
                slot="metal",
                color=FRAME,
            )
        for j in range(6):
            box(
                6.42,
                8.08,
                4.14,
                4.19,
                4.59 + j * 0.138,
                4.66 + j * 0.138,
                "metal",
                "#535451",
            )
    box(-2.99, -1.82, 4.8, 4.94, -0.3, 1.81, "metal_panel", "#58564d")
    box(-3.21, -1.56, 4.82, 5.43, -0.72, -0.295, "concrete", "#928979")
    box(-3.35, -1.44, 4.77, 5.33, 1.95, 2.11, "metal", FRAME)
    # Step in the east roof and gable sill trim.
    g.poly(
        [
            (14.02, -4.73, 3.45),
            (14.02, -1.52, 3.45),
            (14.02, -1.52, 4.67),
            (14.02, -4.73, 3.67),
        ],
        "clapboard",
        SAGE,
    )
    box(-15.5, -5.63, -5.87, -5.63, 6.18, 6.34, "wood", CREAM)
    box(1.3, 2.55, -5, -4.69, -0.094, -0.04, "metal", "#96816b")
    for x in (0.89, 3.37):
        box(x - 0.147, x + 0.147, -6.038, -5.78, 3.01, 3.18, "wood", FRAME)
    if not lod:
        for x in (-15.28, -5.84):
            g.tube(
                (x, -5.82, -0.53), (x, -5.82, 6.17), 0.061, slot="metal", color=FRAME
            )
        for x in (-14.03, -11.85, -9.57, -7.2):
            box(x - 0.61, x + 0.61, -6.023, -5.78, 0.96, 1.21, "wood", "#655245")
        for x in (-3.33, -1.47):
            box(x - 0.042, x + 0.042, 4.82, 5.12, -0.67, 2, "metal", FRAME)
    m.add(g, yaw=a)
