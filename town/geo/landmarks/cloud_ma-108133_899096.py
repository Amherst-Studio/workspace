"""Marina record. Separate measured shallow roofs and open lane. Designed repair bays, high lights and stepped utility rooms."""

from math import radians, pi
from mesh import Mesh

NAME = "parallel_boat_sheds"
IDS = ["ma-108133_899096"]


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    oxide = "#964735"
    grey = "#718084"
    bone = "#dfdac8"
    charcoal = "#363e42"

    def shed(l, r, low, high, ridge, eave, top, wall, roof):
        box(l, r, low, high, -1.2, eave, "metal_panel", wall)
        house.extrude(
            [(low, eave), (ridge, top - 0.08), (high, eave)], l, r, "metal_panel", wall
        )
        for y in (low - 0.21, high + 0.21):
            house.extrude(
                [(y, eave - 0.06), (ridge, top - 0.13), (ridge, top), (y, eave + 0.07)],
                l - 0.23,
                r + 0.23,
                "roof_seam",
                roof,
            )
            box(
                l - 0.24,
                r + 0.24,
                y - 0.04,
                y + 0.04,
                eave - 0.15,
                eave + 0.01,
                "metal",
                bone,
            )
        if not lod:
            for j in range(1, 13):
                u = l + (r - l) * j / 13
                for y in (low, high):
                    box(
                        u - 0.042,
                        u + 0.042,
                        y - 0.05,
                        y + 0.05,
                        -0.3,
                        eave - 0.03,
                        "metal",
                        wall,
                    )

    shed(-12.7, 9.88, 3.19, 12.31, 8.26, 3.31, 3.73, oxide, "#969896")
    shed(-12.92, 9.1, -11.23, -1.02, -6.04, 3.11, 3.54, grey, "#cecdc4")
    for x in [-9.9, -3.1, 3.7]:
        for sign in [-1, 1]:
            y = -6.04 + sign * 3.71
            house.extrude(
                [
                    (y, 3.22),
                    (y, 3.28),
                    (y - sign * 2.38, 3.47),
                    (y - sign * 2.38, 3.41),
                ],
                x,
                x + 0.71,
                "roof_membrane",
                "#898981",
            )
    # Low return behind the northwest gable, then two transverse roofs at the other end.
    box(-14.04, -12.7, 9.5, 12.29, -1.19, 3.22, "board_batten", oxide)
    box(-14.18, -12.72, 9.38, 12.41, 3.22, 3.35, "metal", "#888d8a")
    annex = Mesh()
    for l, r, y, end, z1, z2 in [
        (9.1, 10.8, -10.61, -1.04, 2.72, 3.13),
        (10.8, 13.4, -11.59, 0.23, 3.13, 3.28),
        (13.4, 15.92, -7.98, 0.21, 2.98, 2.52),
    ]:
        annex.extrude(
            [(-r, -1.2), (-l, -1.2), (-l, z1), (-r, z2)], y, end, "board_batten", bone
        )
        annex.extrude(
            [(-r, z2), (-l, z1), (-l, z1 + 0.12), (-r, z2 + 0.12)],
            y - 0.13,
            end + 0.13,
            "metal",
            "#dedbd3",
        )
    house.add(annex, yaw=pi / 2)

    def bay(x, y, angle, width, color, h, base=-0.09):
        leaf = Mesh()
        w = width / 2
        draw = leaf.box
        draw(
            -w - 0.12, w + 0.12, -0.058, 0.02, base - 0.06, h + 0.12, "metal", charcoal
        )
        draw(-w, w, -0.084, -0.058, base, h, "metal_panel", color)
        if not lod:
            for u in [-w, w]:
                draw(
                    u - 0.06,
                    u + 0.06,
                    -0.19,
                    -0.08,
                    base - 0.02,
                    h + 0.06,
                    "metal",
                    bone,
                )
            draw(-w - 0.13, w + 0.13, -0.24, -0.07, h, h + 0.12, "metal", bone)
            if width > 2:
                for j in range(1, 8):
                    z = base + (h - base) * j / 8
                    draw(
                        -w + 0.05,
                        w - 0.05,
                        -0.108,
                        -0.084,
                        z,
                        z + 0.026,
                        "metal",
                        charcoal,
                    )
                for j in range(4):
                    u = (j - 1.5) * width / 4
                    draw(
                        u - 0.31,
                        u + 0.31,
                        -0.13,
                        -0.08,
                        h - 0.67,
                        h - 0.43,
                        "glass",
                        "#263b48",
                    )
                for u in [-w + 0.41, w - 0.41]:
                    draw(
                        u - 0.13, u + 0.13, -0.155, -0.09, 0.31, 0.36, "metal", charcoal
                    )
            else:
                draw(-0.32, 0.32, -0.11, -0.084, 1.14, 1.84, "glass", "#334756")
                draw(0.32, 0.37, -0.19, -0.08, 0.78, 1.02, "metal", bone)
        house.add(leaf, (x, y, 0), radians(angle))

    bay(-12.7, 6.34, -90, 5.57, "#b5ab92", 3.02)
    bay(-14.04, 10.87, -90, 1.06, "#5b392e", 2.09)
    for y in [-8.62, -3.69]:
        bay(-12.92, y, -90, 4.18, "#3e555b", 2.81)
    bay(9.88, 8.6, 90, 4.26, "#793f31", 2.9)
    bay(15.92, -5.88, 90, 1.16, "#5a6f70", 2.13, 0.04)
    bay(5.48, 3.19, 0, 1.1, "#65372b", 2.12)
    bay(-8.25, -1.02, 180, 1.05, "#34494f", 2.12)
    bay(-6.48, 12.31, 180, 1.13, "#71392b", 2.11)
    for y, sign, centres in [
        (12.31, 1, [-10, -3.6, 0, 3.54, 7.21]),
        (3.19, -1, [-10, -5.99, -1, 2]),
        (-1.02, 1, [-5, -1.85, 3.56, 7.14]),
        (-11.23, -1, [-10.22, -6.98, -1.89, 1.64, 6.52]),
        (0.23, 1, [12.27, 14.61]),
    ]:
        for x in centres:
            box(
                x - 1.01,
                x + 1.01,
                y - sign * 0.01,
                y + sign * 0.06,
                1.8,
                2.63,
                "metal",
                bone,
            )
            box(
                x - 0.93,
                x + 0.93,
                y + sign * 0.06,
                y + sign * 0.09,
                1.88,
                2.55,
                "glass",
                "#384951",
            )
            if not lod:
                for u in [-0.32, 0.32]:
                    box(
                        x + u - 0.028,
                        x + u + 0.028,
                        y + sign * 0.079,
                        y + sign * 0.135,
                        1.86,
                        2.57,
                        "metal",
                        bone,
                    )
                box(
                    x - 1.05,
                    x + 1.05,
                    y + sign * 0.014,
                    y + sign * 0.22,
                    2.63,
                    2.69,
                    "metal",
                    charcoal,
                )
    if not lod:
        for x, y in [(-12.7, 3.58), (-12.92, -6.14), (-12.92, -10.94)]:
            box(x - 0.31, x, y - 0.09, y + 0.09, 1.81, 2.13, "lit_glass", "#ffda8c")
            box(x - 0.35, x, y - 0.13, y + 0.13, 2.13, 2.23, "metal", charcoal)
            house.tube(
                (x - 0.6, y, -0.45),
                (x - 0.6, y, 0.84),
                0.095,
                slot="metal",
                color="#d7a544",
            )
        for j in range(8):
            box(
                11.14,
                13.05,
                -11.7,
                -11.58,
                1.47 + j * 0.1,
                1.53 + j * 0.1,
                "metal",
                grey,
            )
        for y in (-3.7, -2.36):
            box(15.92, 16.01, y - 0.55, y + 0.55, 1.13, 2.08, "wood", grey)
            box(16.01, 16.05, y - 0.48, y + 0.48, 1.21, 2, "glass", "#31424c")
            box(16.05, 16.1, y - 0.03, y + 0.03, 1.2, 2.01, "metal", bone)
        for y in (-7.78, -0.03):
            box(15.92, 16.04, y - 0.065, y + 0.065, -0.34, 2.55, "metal", grey)
        for y in (-6.14, -10.94):
            box(-13.32, -12.92, y - 0.14, y + 0.14, 1.78, 1.82, "metal", charcoal)
        box(15.92, 16.37, -6.62, -5.14, -0.43, 0.035, "concrete", "#aaa59e")
    m.add(house, yaw=radians(32))
