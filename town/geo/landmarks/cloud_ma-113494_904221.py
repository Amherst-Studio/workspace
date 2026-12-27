"""2010 Colonial. Roofs from 2024 scan, openings and finishes designed."""

NAME = "cloud_ma-113494_904221"
IDS = ["ma-113494_904221"]
from mesh import Mesh
from math import atan2, hypot


def build(b, lod, m, pieces):
    body = Mesh()
    ring = b["ring"]

    def wall(i, h, openings):
        x, y = ring[i]
        u, v = ring[(i + 1) % len(ring)]
        L = hypot(u - x, v - y)
        w = Mesh()
        box = w.box
        # Split the siding around recessed lights and door leaves.
        cuts = sorted(
            {-2.2, 0.32, h}
            | {z for _, _, lo, hi, _ in openings for z in (lo, hi) if z < h}
        )
        for low, high in zip(cuts, cuts[1:]):
            left = 0
            for right, end in sorted(
                [
                    (c - width / 2, c + width / 2)
                    for c, width, z, t, _ in openings
                    if z <= low < t
                ]
            ) + [(L, L)]:
                if right > left:
                    mat = ("concrete", "#90897f") if high <= 0.32 else skin
                    w.poly(
                        [
                            (left, 0, low),
                            (right, 0, low),
                            (right, 0, high),
                            (left, 0, high),
                        ],
                        *mat,
                    )
                left = end
        box(-0.05, L + 0.05, -0.11, 0.02, h - 0.17, h, "paint", trim, skip="ud")
        if not lod:
            for post in (0.07, L - 0.07):
                box(
                    post - 0.07,
                    post + 0.07,
                    -0.068,
                    0.01,
                    0.3,
                    h - 0.18,
                    "paint",
                    trim,
                    skip="ud",
                )
        for center, width, z, top, kind in openings:
            a = center - width / 2
            d = center + width / 2
            door = kind != "glass"
            box(
                a,
                d,
                0.034,
                0.06,
                z,
                top,
                "wood" if door else "glass",
                leaf if door else "#385567",
            )
            if lod:
                continue
            for edge in (a, d):
                box(edge - 0.055, edge + 0.055, -0.145, 0.05, z, top, "paint", trim)
            box(a - 0.1, d + 0.1, -0.16, 0.055, top, top + 0.105, "paint", trim)
            box(a - 0.09, d + 0.09, -0.21, 0.054, z - 0.085, z, "stone", trim)
            if not door:
                box(
                    a,
                    d,
                    -0.097,
                    -0.05,
                    (z + top) / 2 - 0.025,
                    (z + top) / 2 + 0.025,
                    "paint",
                    trim,
                )
                for j in range(1, round(width / 0.55)):
                    t = a + width * j / round(width / 0.55)
                    box(t - 0.022, t + 0.022, -0.112, -0.06, z, top, "paint", trim)
            else:
                box(
                    d - 0.21,
                    d - 0.17,
                    -0.16,
                    -0.05,
                    z + 0.89,
                    z + 1.18,
                    "metal",
                    "#c1b491",
                )
                box(
                    a - 0.1,
                    d + 0.1,
                    -0.62,
                    -0.22,
                    z - 0.18,
                    z - 0.08,
                    "concrete",
                    "#afa599",
                )
                box(
                    a - 0.3,
                    a - 0.16,
                    -0.21,
                    -0.04,
                    z + 1.79,
                    z + 2.05,
                    "lit_glass",
                    "#ffe4ac",
                )
                for j in range(1, 5 if width > 3 else 3):
                    t = a + width * j / (5 if width > 3 else 3)
                    box(
                        t - width * 0.087,
                        t + width * 0.087,
                        -0.08,
                        -0.05,
                        z + 1.28,
                        z + 1.97,
                        "glass",
                        "#60808b",
                    )
                box(
                    a + 0.09,
                    d - 0.09,
                    -0.091,
                    -0.052,
                    z + 0.13,
                    z + 1.1,
                    "paint",
                    "#526768",
                )
                box(
                    center - 0.024, center + 0.024, -0.11, -0.095, z, top, "metal", trim
                )
        m.add(w, (x, y, 0), atan2(v - y, u - x))

    skin = "clapboard", "#b6ad91"
    trim = "#f5efe0"
    leaf = "#384d50"

    def bays(*centers):
        return [(c, 1.17, z, z + 1.51, "glass") for c in centers for z in (0.92, 3.34)]

    wall(
        6,
        5.68,
        bays(1.53, 4.36, 7.32)
        + [(c, 3.12, 0.08, 2.47, "garage") for c in (10.95, 15.05)]
        + [(c, 1.2, 3.55, 5.06, "glass") for c in (10.95, 15.05)],
    )
    wall(7, 5.58, bays(1.52, 4.15, 6.8))
    wall(9, 5.36, [(2.5, 1.22, 0.13, 2.43, "entry"), (2.5, 1.26, 3.45, 4.9, "glass")])
    wall(2, 5.21, bays(1.63, 4.14, 7.21, 10.28, 12.79))
    wall(3, 5.2, bays(1.66, 4.77, 7.74))
    wall(
        5,
        5.43,
        bays(1.55, 7.41)
        + [(4.5, 2.7, 0.12, 2.37, "entry"), (4.5, 1.8, 3.5, 5, "glass")],
    )
    for i in (0, 1, 10):
        wall(i, 5.44, bays(1.05))
    for i in (4, 8):
        wall(i, 5.5, [])

    # Sections across the main ridge, garage gable and hipped north return.
    xs = [-8.83, -7.52, -5, -3, -2.4, -1, 0.1, 1.9, 2.5, 4, 5.29, 5.65, 7.32, 8.79]
    sections = [
        (
            -8.96,
            [
                5.63,
                5.63,
                5.63,
                5.63,
                7.94,
                7.94,
                7.94,
                7.94,
                5.63,
                5.63,
                5.63,
                5.63,
                5.63,
                5.63,
            ],
        ),
        (
            -6.7,
            [
                7.99,
                7.99,
                7.99,
                8.16,
                8.65,
                9.89,
                9.89,
                8.43,
                7.78,
                7.78,
                7.78,
                7.78,
                7.78,
                7.78,
            ],
        ),
        (
            -5.15,
            [
                6.44,
                6.97,
                8.83,
                9.7,
                9.83,
                10.39,
                10.48,
                9.64,
                9.49,
                9.49,
                9.49,
                9.49,
                9.49,
                9.49,
            ],
        ),
        (
            -3.05,
            [
                5.5,
                6.25,
                8.06,
                9.77,
                10.41,
                11.73,
                11.83,
                10,
                9.42,
                7.69,
                7.4,
                7.4,
                7.4,
                7.4,
            ],
        ),
        (
            -1.1,
            [
                5.4,
                5.7,
                7.83,
                9.81,
                10.41,
                11.83,
                11.9,
                10,
                9.42,
                9.02,
                9.02,
                6.71,
                5.62,
                5.62,
            ],
        ),
        (
            -0.57,
            [
                5.4,
                5.7,
                7.83,
                9.81,
                10.41,
                11.83,
                11.9,
                10,
                9.5,
                9.5,
                9.5,
                5.55,
                5.57,
                5.57,
            ],
        ),
        (
            0.12,
            [
                5.38,
                5.5,
                7.83,
                9.81,
                10.41,
                11.83,
                11.9,
                10.12,
                10.12,
                10.12,
                10.12,
                5.53,
                5.53,
                5.53,
            ],
        ),
        (
            1.61,
            [
                5.35,
                5.35,
                7.83,
                9.81,
                10.41,
                11.83,
                11.9,
                11.28,
                11.28,
                11.28,
                11.28,
                5.53,
                5.53,
                5.53,
            ],
        ),
        (
            2.64,
            [
                5.35,
                5.35,
                7.83,
                9.81,
                10.41,
                11.83,
                11.9,
                10.27,
                10.27,
                10.27,
                10.27,
                5.53,
                5.53,
                5.53,
            ],
        ),
        (
            4.41,
            [
                5.35,
                5.35,
                7.83,
                9.81,
                10.1,
                10.1,
                10.1,
                10,
                9.42,
                8.5,
                8.5,
                5.53,
                5.53,
                5.53,
            ],
        ),
        (
            5.62,
            [
                6.8,
                6.8,
                8.36,
                8.92,
                8.92,
                8.92,
                8.92,
                8.92,
                8.92,
                8.17,
                7.55,
                7.34,
                6.51,
                5.58,
            ],
        ),
        (
            6.85,
            [
                7.58,
                7.58,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.76,
                7.09,
                5.62,
            ],
        ),
        (7.74, [6.69] * 12 + [6.63, 5.64]),
        (9.57, [5.25] * 14),
    ]
    rows = []
    for y, heights in sections:
        row = [(x, y, z) for x, z in zip(xs, heights)]
        if y > 0.12:
            row[0] = (-7.72, y, heights[0])
        if -0.57 < y < 5:
            row[-1] = (7.42, y, heights[-1])
        if y > 5:
            row[-1] = (8.57, y, heights[-1])
        if y > 9:
            row[-2:] = [(6.38, y, 5.25), (6.96, y, 5.25)]
        if y == 0.12:
            rows.append(row)
            row = [(x, 0.16, z) for x, _, z in row]
            row[0] = (-7.72, 0.16, 5.39)
        if y == -0.57:
            rows.append(row)
            row = [(x, -0.53, z) for x, _, z in row]
            row[-1] = (7.42, -0.53, 5.57)
        if y == 4.41:
            row[-1] = (7.42, 4.41, 5.53)
        rows.append(row)
    for low, high in zip(rows, rows[1:]):
        for a, b1, c, d in zip(low, low[1:], high[1:], high):
            for face in ((a, b1, c), (a, c, d)):
                body.poly(face, "roof_asphalt", "#595a5d")
    rim = (
        rows[0]
        + [r[-1] for r in rows[1:-1]]
        + rows[-1][::-1]
        + [r[0] for r in rows[-2:0:-1]]
    )
    for a, d in zip(rim, rim[1:] + rim[:1]):
        body.poly([(*a[:2], 5.16), (*d[:2], 5.16), d, a], *skin)
    # Apron-facing sectional doors have separate bottom and intermediate rails.
    for x in (2.15, 6.25):
        for z in (0.23, 0.73, 1.21, 2.22):
            body.box(
                x - 1.52, x + 1.52, -9.08, -9.025, z, z + 0.048, "paint", "#adb3ad"
            )
    # Pair of attic lights under the central garage-side gable.
    for x in (-1.06, 0.44):
        body.box(x - 0.41, x + 0.41, -9.04, -8.93, 5.96, 7.06, "glass", "#344858")
        for t in (x - 0.43, x, x + 0.43):
            body.box(t - 0.035, t + 0.035, -9.11, -9.01, 5.93, 7.10, "paint", trim)
        for z in (5.91, 6.5, 7.06):
            body.box(x - 0.49, x + 0.49, -9.13, -9.04, z, z + 0.06, "paint", trim)
    for j in range(5):
        x = 3.46 + j * 1.02
        for k in range(2):
            y = -8.83 + k * 1.67
            body.poly(
                [
                    (u, v, 5.78 + (v + 8.96) * 0.99)
                    for u, v in (
                        (x, y),
                        (x + 0.97, y),
                        (x + 0.97, y + 1.6),
                        (x, y + 1.6),
                    )
                ],
                "glass",
                "#24374c",
            )
    body.box(7.13, 8.8, 0.28, 3.46, 2.87, 3.09, "wood", trim)
    for y in (0.42, 3.14):
        body.box(8.41, 8.59, y, y + 0.18, 0, 2.87, "paint", trim)
    m.add(body, yaw=0.844391)
