"""Hadley west row. Survey shell, operator-inspired finishes and designed openings."""

NAME = "west_drive"
IDS = ["ma-111416_900198"]
L, W, E, R, yaw = 30.61, 3.095, 3.16, 3.22, 1.63765
wall, blue, rib = "#e0d5c1", "#214569", "#305579"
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

    # Deep drive-up units from the inner aisle. Fence side carries the utilities.
    edge(L)
    for i in range(20):
        shutter((i - 9.5) * 3.045, 2.63, 2.47)
    for j in (-8, -3, 3, 8):
        lamp(j * 3.045)
    face(0)
    edge(W)
    grille(0, 2.31, 1.65)
    for x in (-2, 2):
        grille(x, 0.52, 0.66)
    face(1)
    edge(L)
    for i in range(-9, 10):
        x = i * 3.04
        panel(x, 0.13, 0.14, E - 0.23, trim, 0.091)
        if i % 3 == 0:
            grille(x + 1.45, 2.16, 1.1)
    panel(0, 2 * L - 0.4, 0.27, 0.46, blue, 0.08)
    for x in (-20, 0, 20):
        lamp(x)
    face(2)
    edge(W)
    shutter(-0.96, 2.72)
    shutter(1.42, 1.32, 2.12, True)
    for x in (-2.63, 2.49):
        guard(x)
    lamp(0.56)
    face(3)
    m.add(hall, yaw=yaw)
