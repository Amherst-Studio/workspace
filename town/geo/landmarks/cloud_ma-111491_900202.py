"""1983 industrial condo. Measured low gable and array courses, designed office elevations."""

NAME = "solar_offices"
IDS = ["ma-111491_900202"]
L, W, E, R, yaw = 21.79, 9.57, 3.71, 4.47, 1.60865
wall = "#c4bca7"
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

    # The two fields climb toward the spine. Each rack also rises north.
    for sign in (-1, 1):
        for row in range(15):
            x = -20.6 + row * 2.78
            count = 1 if lod else 8
            for j in range(count):
                if row == 0 and j in (2, 3) and not lod:
                    continue
                y = sign * (0.52 + 8.1 * j / count)
                end = y + sign * (8.1 / count - 0.035)
                z = R - 0.079 * abs(y) + 0.16
                dz = -0.079 * (abs(end) - abs(y))
                a = (x, y, z)
                b1 = (x + 2.52, y, z + 0.42)
                c = (x + 2.52, end, z + 0.42 + dz)
                d = (x, end, z + dz)
                top = [a, b1, c, d][::sign]
                bottom = [(u, v, h - 0.071) for u, v, h in top]
                hall.poly(top, "glass", "#25364e")
                hall.poly(bottom[::-1], "metal", iron)
                for k in range(4):
                    hall.poly(
                        [top[k - 1], bottom[k - 1], bottom[k], top[k]], "metal", zinc
                    )
                if not lod:
                    hall.box(
                        x + 2,
                        x + 2.09,
                        min(y, end) + 0.12,
                        max(y, end) - 0.12,
                        z - 0.22,
                        z + 0.28,
                        "metal",
                        iron,
                    )
    hall.box(L - 0.66, L + 0.135, -1, 1, 4.29, 4.74, "metal_panel", trim)
    bronze = "#413d37"
    red = "#854633"

    def bay(x, w, door=False):
        low = 0.095 if door else 0.89
        panel(x, w, low, 2.64, bronze, 0.095)
        panel(x, w - 0.15, low + 0.1, 2.55, "#426271", 0.117, "glass")
        panel(x, w + 0.14, low - 0.118, low, zinc, 0.195)
        if lod:
            return
        for j in (-1, 1):
            panel(x + j * (w / 2 - 0.028), 0.08, low + 0.025, 2.61, bronze, 0.19)
        panel(x, 0.068, low + 0.016, 2.59, bronze, 0.174)
        panel(x, w - 0.085, 2.16, 2.235, bronze, 0.16)
        if door:
            for j in (-1, 1):
                panel(x + j * 0.12, 0.035, 0.89, 1.34, zinc, 0.235)
                panel(x + j * w * 0.25, w * 0.5 - 0.11, 0.17, 0.38, bronze, 0.14)
            lamp(x + w * 0.5 + 0.36)
        else:
            panel(x, w + 0.18, 2.64, 2.73, trim, 0.162)

    def entry(x):
        bay(x, 2.02, True)
        f.box(x - 2, x + 2, -1.62, 0.02, 2.89, 3.11, "metal", red)
        f.box(x - 2.12, x + 2.12, -1.74, 0.04, 3.11, 3.18, "metal", bronze)
        f.box(x - 2.05, x + 2.05, -1.87, 0.01, -0.34, 0.07, "concrete", "#aaa498")
        for j in (-1.82, 1.82):
            panel(x + j, 0.26, 0.08, 2.88, red, 0.24, "brick")
            f.box(
                x + j - 0.065, x + j + 0.065, -1.5, -1.37, 0.06, 2.91, "metal", bronze
            )

    def base(length):
        edge(length)
        panel(0, 2 * length - 0.38, 0.145, 0.75, red, 0.074, "brick")
        panel(0, 2 * length - 0.4, 0.75, 0.82, trim, 0.086)

    base(L)
    entry(-12)
    entry(8.5)
    for x in (-19, -16, -8, -5, 0, 3.1, 13, 16, 19):
        bay(x, 2.35)
    face(0)
    base(W)
    for x in (-6, 5):
        bay(x, 3.65)
    grille(-0.4, 2.89, 2)
    panel(-0.4, 1.23, 0.08, 2.26, bronze, 0.146)
    panel(0.03, 0.095, 0.96, 1.04, zinc, 0.196)
    lamp(0.66)
    face(1)
    base(L)
    for x in (-18, -14, -6, -2, 2, 10, 14, 18):
        bay(x, 2.66)
    for x in (-10, 6):
        bay(x, 1.95, True)
        grille(x, 2.93, 1.35)
    face(2)
    base(W)
    entry(0)
    for x in (-7, -4, 4, 7):
        bay(x, 2.28)
    face(3)
    m.add(hall, yaw=yaw)
