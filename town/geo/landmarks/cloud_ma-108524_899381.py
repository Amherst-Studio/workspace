"""1960 ranch. Surveyed cross roof and shallow rear shed. Designed cedar, picture window and garage on drive."""

from math import radians, pi
from mesh import Mesh

NAME = "hadley_turnout_ranch"
IDS = ["ma-108524_899381"]


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    cream = "#f1e7cb"
    siding = "#9caa96"
    sash = "#444f44"
    roof = "#68645e"
    box(-10.74, 10.34, -3.94, 4.62, -1.2, 3.21, "clapboard", siding)
    box(1.58, 10.33, -7.52, -3.94, -1.21, 3.13, "clapboard", siding)
    house.extrude(
        [(4.62, -1.22), (8.4, -1.22), (8.4, 2.32), (4.62, 3.06)],
        -10.73,
        -5.97,
        "clapboard",
        "#919f8c",
    )
    house.extrude(
        [(4.52, 3.02), (8.72, 2.2), (8.72, 2.35), (4.52, 3.17)],
        -10.98,
        -5.73,
        "roof_asphalt",
        roof,
    )
    house.extrude(
        [(-3.94, 3.21), (0.42, 4.74), (4.62, 3.21)], -10.74, 10.34, "clapboard", siding
    )
    for y in [-4.35, 5.04]:
        for l, r in ([(-11.1, 1.6)] if y < 0 else [(-11.1, 10.7)]):
            house.extrude(
                [(y, 2.99), (0.42, 4.72), (0.42, 4.87), (y, 3.14)],
                l,
                r,
                "roof_asphalt",
                roof,
            )
        if y < 0:
            house.extrude(
                [(-3.91, 3.15), (0.42, 4.72), (0.42, 4.87), (-3.91, 3.30)],
                1.6,
                10.7,
                "roof_asphalt",
                roof,
            )
        box(
            -11.12,
            1.62 if y < 0 else 10.72,
            y - 0.04,
            y + 0.04,
            2.92,
            3.07,
            "paint",
            cream,
        )
    wing = Mesh()
    wing.extrude(
        [(-10.33, 3.13), (-5.43, 4.73), (-1.58, 3.13)],
        -7.52,
        -0.1,
        "board_batten",
        "#d2c5a6",
    )
    for x in (1.22, 10.73):
        wing.extrude(
            [(-x, 2.96), (-5.43, 4.70), (-5.43, 4.85), (-x, 3.11)],
            -7.96,
            0.4,
            "roof_asphalt",
            roof,
        )
        wing.extrude(
            [
                (-x + (0.02 if x > 5 else -0.02), 2.89),
                (-5.43, 4.63),
                (-5.43, 4.77),
                (-x + (0.02 if x > 5 else -0.02), 3.03),
            ],
            -8.02,
            -7.96,
            "paint",
            cream,
        )
    house.add(wing, yaw=pi / 2)
    box(-3.9, -3.12, -2.65, -2.03, 3.6, 5.32, "brick", "#904f3b")
    box(-4, -3.02, -2.74, -1.94, 5.32, 5.45, "concrete", "#b3aa9a")

    def opening(x, y, angle, w, z, h, kind="sash"):
        panel = Mesh()
        draw = panel.box
        a = w / 2
        draw(-a - 0.09, a + 0.09, -0.05, 0.01, z - 0.08, z + h + 0.09, "wood", cream)
        draw(
            -a,
            a,
            -0.075,
            -0.05,
            z,
            z + h,
            "glass" if kind in ("sash", "picture") else "paint",
            {"entry": "#a6482b", "garage": "#dbd1b8"}.get(kind, "#394c54"),
        )
        if not lod:
            for side in [-a, a]:
                draw(side - 0.04, side + 0.04, -0.145, -0.06, z, z + h, "wood", cream)
            draw(-a - 0.12, a + 0.12, -0.19, -0.04, z - 0.075, z, "wood", cream)
            if kind == "garage":
                for j in range(1, 5):
                    draw(
                        -a,
                        a,
                        -0.092,
                        -0.075,
                        z + j * h / 5,
                        z + j * h / 5 + 0.023,
                        "metal",
                        "#938a77",
                    )
                for j in range(8):
                    u = (j - 3.5) * 0.58
                    draw(
                        u - 0.23, u + 0.23, -0.1, -0.08, 1.97, 2.22, "glass", "#38434a"
                    )
            elif kind == "entry":
                for j in range(3):
                    draw(
                        -0.31,
                        0.31,
                        -0.1,
                        -0.075,
                        z + 1.25 + j * 0.23,
                        z + 1.4 + j * 0.23,
                        "glass",
                        "#344651",
                    )
                draw(0.34, 0.39, -0.19, -0.07, z + 0.86, z + 1.13, "metal", "#dfb360")
                draw(0.73, 0.91, -0.22, 0, 1.68, 2.03, "lit_glass", "#ffe3a6")
                draw(0.69, 0.95, -0.26, 0, 2.03, 2.1, "metal", sash)
            else:
                if kind == "picture":
                    for u in [-a + 0.7, a - 0.7]:
                        draw(u - 0.04, u + 0.04, -0.15, -0.08, z, z + h, "wood", cream)
                else:
                    draw(
                        -a,
                        a,
                        -0.136,
                        -0.075,
                        z + h * 0.52,
                        z + h * 0.52 + 0.05,
                        "wood",
                        cream,
                    )
                draw(
                    -a - 0.1, a + 0.1, -0.16, -0.05, z + h, z + h + 0.08, "wood", cream
                )
        house.add(panel, (x, y, 0), radians(angle))

    opening(-7.52, -3.94, 0, 5.12, 0.035, 2.37, "garage")
    opening(-2.65, -3.94, 0, 1.38, 1, 1.25)
    opening(0.12, -3.94, 0, 1.04, 0.32, 2.12, "entry")
    for j in range(2):
        box(
            -0.99,
            1.21,
            -5.65 + j * 0.35,
            -3.94,
            -0.35 if not j else 0.14,
            0.14 + j * 0.15,
            "concrete",
            "#aba396",
        )
    opening(5.29, -7.52, 0, 3.99, 0.7, 1.68, "picture")
    opening(8.83, -7.52, 0, 1.08, 0.83, 1.53)
    for y in [-5.89, -2.22, 1.62]:
        opening(10.33 if y < -4 else 10.34, y, 90, 1.32, 1.04, 1.32)
    for x in [8.43, 6.95, 3.6, -2.74]:
        opening(x, 4.62, 180, 1.16, 1.15, 1.18)
    opening(-0.18, 4.62, 180, 0.98, 0.11, 2.09, "entry")
    opening(-8.37, 8.4, 180, 2.13, 0.85, 1.04, "picture")
    for y in [-1.72, 2.19, 6.14]:
        opening(-10.74, y, -90, 1.21, 1.35, 0.78)
    if not lod:
        for x, y in [(-10.66, -4.04), (10.23, -7.61), (1.69, -7.61), (10.24, 4.72)]:
            box(x - 0.05, x + 0.05, y - 0.06, y + 0.06, -0.24, 3.08, "metal", cream)
        for j in range(6):
            box(
                4.95, 5.91, -7.61, -7.52, 3.46 + 0.09 * j, 3.51 + 0.09 * j, "wood", sash
            )
        box(-0.61, 0.82, -5.14, -4.37, 0.29, 0.313, "wood", "#604533")
        for y in [-4.61, -4.83]:
            box(-0.55, 0.76, y, y + 0.035, 0.313, 0.326, "wood", "#b8905d")
        box(-1.04, -0.77, -4.03, -3.94, 1.14, 1.5, "metal", "#53584d")
        box(-1.07, -0.74, -4.07, -3.94, 1.49, 1.55, "metal", "#343936")
        for x in [-0.31, 0.55]:
            box(x - 0.035, x + 0.035, -4.06, -4.01, 0.46, 1.38, "wood", "#813820")
        box(-5.1, -4.7, 4.62, 4.83, 1.02, 1.62, "metal", "#797d76")
        box(-4.97, -4.87, 4.66, 4.76, -0.35, 1.02, "metal", "#646660")
    m.add(house, yaw=radians(11))
