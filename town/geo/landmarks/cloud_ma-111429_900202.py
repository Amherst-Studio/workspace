"""Hadley middle row. Survey shell, operator-inspired finishes and designed openings."""

NAME = "locker_aisle"
IDS = ["ma-111429_900202"]
L, W, E, R, yaw = 27.30, 3.27, 3.115, 3.18, 1.64397
wall, blue, rib = "#e7dcc7", "#294763", "#385773"
from math import pi
from mesh import Mesh

trim = "#eee6d4"
iron = "#414a50"
zinc = "#a7afb1"


def build(b, lod, m, pieces):
    hall = Mesh()
    # Long axis points north. Each elevation is drawn looking in from its lane.
    hall.extrude(
        [(-W, -1.2), (W, -1.2), (W, E - 0.08), (0, R - 0.08), (-W, E - 0.08)],
        -L,
        L,
        "metal_panel",
        wall,
    )
    hall.extrude(
        [
            (-W - 0.1, E - 0.12),
            (0, R - 0.12),
            (W + 0.1, E - 0.12),
            (W + 0.1, E),
            (0, R),
            (-W - 0.1, E),
        ],
        -L - 0.09,
        L + 0.09,
        "roof_seam",
        "#d2d0c6",
    )

    # Folded roof seams and a continuous ridge flashing.
    hall.box(-L, L, -0.08, 0.08, R - 0.035, R + 0.034, "metal", zinc)
    if not lod:
        count = round(2 * L / 0.92)
        for i in range(1, count):
            x = L * (2 * i / count - 1)
            hall.extrude(
                [
                    (-W, E - 0.02),
                    (0, R - 0.02),
                    (W, E - 0.02),
                    (W, E + 0.026),
                    (0, R + 0.026),
                    (-W, E + 0.026),
                ],
                x - 0.018,
                x + 0.018,
                "metal",
                "#b6b6ad",
            )

    def face(angle):
        nonlocal f
        hall.add(
            f, [(0, -W, 0), (L, 0, 0), (0, W, 0), (-L, 0, 0)][angle], angle * pi / 2
        )
        f = Mesh()

    f = Mesh()

    def panel(x, w, a, h, c, d=0.06, s="metal"):
        f.box(x - w / 2, x + w / 2, -d, 0.008, a, h, s, c, skip="b")

    def edge(length):
        panel(0, length * 2, -0.45, 0.14, "#918c81", 0.04, "concrete")
        panel(0, length * 2, E - 0.23, E, trim, 0.14)
        for x in (-length + 0.09, length - 0.09):
            panel(x, 0.18, 0.04, E - 0.21, trim, 0.105)
            if not lod:
                panel(x, 0.08, 0.15, E - 0.2, zinc, 0.19)

    def lamp(x):
        if lod:
            return
        panel(x, 0.31, 2.64, 2.82, iron, 0.17)
        panel(x, 0.25, 2.65, 2.75, "#fff1c4", 0.2, "lit_glass")

    def grille(x, h, w):
        panel(x, w, h, h + 0.41, iron, 0.09)
        if not lod:
            for i in range(6):
                panel(
                    x,
                    w + 0.04,
                    h + 0.012 + 0.065 * i,
                    h + 0.012 + 0.065 * i + 0.025,
                    zinc,
                    0.13,
                )

    def shutter(x, w, h=2.36, pair=False):
        a, b = x - w / 2, x + w / 2
        panel(x, w, 0.105, h, blue, 0.055, "metal_panel")
        if lod:
            return
        for j in (a - 0.06, b + 0.06):
            panel(j, 0.12, 0.09, h + 0.12, trim, 0.145)
            panel(j, 0.032, 0.15, h - 0.03, iron, 0.159)
        panel(x, w + 0.06, -0.21, 0.12, zinc, 0.21)
        panel(x, w, h, h + 0.11, trim, 0.145)
        panel(x, w - 0.03, 0.12, 0.18, iron, 0.09)
        for i in range(1, int((h - 0.16) / 0.104)):
            z = 0.15 + i * 0.104
            panel(x, w - 0.02, z, z + 0.019, rib, 0.072)
        if pair:
            panel(x, 0.051, 0.13, h - 0.015, iron, 0.103)
            for j in (a + 0.04, b - 0.04):
                for z in (0.34, 1.14, h - 0.23):
                    panel(j, 0.09, z, z + 0.065, zinc, 0.115)
        j = x if pair else b - 0.16
        panel(j, 0.22, 0.89, 1.005, zinc, 0.116)
        panel(j, 0.047, 0.85, 0.96, iron, 0.146)
        panel(x, 0.28, 0.29, 0.329, zinc, 0.121)

    def guard(x):
        if not lod:
            f.tube(
                (x, -0.32, -0.2), (x, -0.32, 1.01), 0.078, slot="metal", color="#f5b71b"
            )
            f.tube((x, -0.32, 0.81), (x, -0.32, 0.91), 0.087, slot="paint", color=iron)

    # Small lockers facing east, alternating double leaves and wide roll-ups.
    edge(L)
    for i in range(9):
        x = (i - 4) * 5.99
        shutter(x - 1.51, 2.57)
        for dx in (0.72, 2.17):
            shutter(x + dx, 1.18, 2.1, True)
        lamp(x)
    face(0)
    edge(W)
    shutter(0, 2.23, 2.16, True)
    for x in (-2.27, 2.27):
        grille(x, 1.65, 0.8)
    face(1)
    edge(L)
    for i in range(18):
        shutter((i - 8.5) * 2.99, 2.48, 2.28)
    for i in (-6, 0, 6):
        lamp(i * 2.99)
    face(2)
    edge(W)
    for x in (-1.44, 1.44):
        shutter(x, 2.37, 2.25, True)
        guard(1.9 * x)
    lamp(0)
    face(3)
    m.add(hall, yaw=yaw)
