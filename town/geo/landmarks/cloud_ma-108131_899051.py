"""1997 raised ranch. Scan and aerial give the green roof, river canopy and gable. Walkout base, gallery and joinery designed."""

from math import radians, pi
from mesh import Mesh

NAME = "river_gallery"
IDS = ["ma-108131_899051"]


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    ivory = "#eae8d9"
    pine = "#356456"
    dark = "#244739"
    glass = "#3a515d"
    box(-10.66, 10.66, -5.85, 5.85, -1.2, 2.95, "block", "#aba99e")
    box(-10.66, 10.66, -5.85, 5.85, 2.95, 6.07, "clapboard", ivory)
    box(-10.75, 10.75, -5.94, 5.94, 2.91, 3.09, "wood", dark)
    house.extrude(
        [(-5.85, 6.07), (-0.24, 9.66), (5.85, 6.07)], -10.66, 10.66, "clapboard", ivory
    )
    for y in [-6.26, 6.29]:
        house.extrude(
            [(y, 5.78), (-0.24, 9.62), (-0.24, 9.79), (y, 5.95)],
            -11,
            11,
            "roof_seam",
            pine,
        )
        if not lod:
            for j in range(-19, 20):
                x = j * 0.55
                house.tube(
                    (x, y, 5.95), (x, -0.24, 9.79), 0.022, n=5, slot="metal", color=dark
                )
    peak = Mesh()
    peak.extrude(
        [(-4.2, 6.03), (0.14, 9.45), (4.4, 6.03)],
        -5.86,
        -0.46,
        "board_batten",
        "#d5d7c4",
    )
    for x in [-4.38, 4.58]:
        peak.extrude(
            [(x, 5.97), (0.14, 9.4), (0.14, 9.58), (x, 6.15)],
            -6.42,
            -0.32,
            "roof_seam",
            pine,
        )
    house.add(peak, yaw=pi / 2)
    house.extrude(
        [(-10.15, 5.54), (-5.76, 6.23), (-5.76, 6.38), (-10.15, 5.69)],
        -6.3,
        6.3,
        "roof_seam",
        "#477467",
    )
    box(-6.2, 6.2, -9.89, -5.86, 2.73, 2.94, "wood", "#896a4e")
    box(-6.2, 6.2, -9.91, -9.69, 5.34, 5.65, "wood", ivory)
    for x in [-6, -3, 0, 3, 6]:
        box(x - 0.11, x + 0.11, -9.87, -9.65, -1.2, 5.44, "wood", ivory)
        box(x - 0.18, x + 0.18, -9.94, -9.58, -0.56, 0.47, "stone", "#8b8984")
    for z in [3.11, 3.96]:
        box(-6.13, 6.13, -9.82, -9.7, z, z + 0.085, "wood", dark)
        for x in [-6, 6]:
            box(x - 0.06, x + 0.06, -9.67, -5.84, z, z + 0.085, "wood", dark)
    if not lod:
        for j in range(1, 80):
            if j % 20:
                x = -6 + j * 0.15
                box(x - 0.023, x + 0.023, -9.79, -9.73, 3.18, 3.98, "wood", ivory)
        for x in [-6, 6]:
            for j in range(1, 25):
                y = -9.7 + j * 0.15
                box(x - 0.03, x + 0.03, y - 0.024, y + 0.024, 3.18, 3.98, "wood", ivory)

    def light(x, y, a, w, h, z, panes, door=False):
        f = Mesh()
        draw = f.box
        l, r = -w / 2, w / 2
        draw(l - 0.1, r + 0.1, -0.06, 0.01, z - 0.08, z + h + 0.1, "wood", dark)
        draw(l, r, -0.08, -0.06, z, z + h, "glass", glass)
        if not lod:
            for j in range(panes + 1):
                t = l + j * w / panes
                draw(
                    t - 0.038,
                    t + 0.038,
                    -0.155,
                    -0.071,
                    z - 0.01,
                    z + h + 0.01,
                    "wood",
                    ivory,
                )
            draw(l - 0.14, r + 0.14, -0.2, -0.055, z - 0.075, z, "wood", ivory)
            draw(l - 0.1, r + 0.1, -0.15, -0.047, z + h, z + h + 0.07, "wood", ivory)
            if door:
                draw(l + 0.04, r - 0.04, -0.12, -0.08, z + 0.02, z + 0.44, "wood", pine)
                draw(0.09, 0.14, -0.21, -0.08, z + 0.8, z + 1.12, "metal", "#dcac60")
                draw(l + 0.04, r - 0.04, -0.14, -0.08, z + 1.8, z + 1.86, "wood", ivory)
            else:
                draw(
                    l,
                    r,
                    -0.135,
                    -0.077,
                    z + h * 0.61,
                    z + h * 0.61 + 0.05,
                    "wood",
                    ivory,
                )
        house.add(f, (x, y, 0), radians(a))

    for x in [-8.38, -4.33, 0, 4.33, 8.38]:
        light(
            x,
            -5.85,
            0,
            2.8 if not x else 2.23,
            2.24 if not x else 1.61,
            3.12 if not x else 3.73,
            3 if not x else 2,
            not x,
        )
        light(x, -5.85, 0, 1.84, 1 if x else 2.16, 1.28 if x else 0.15, 2, not x)
    light(0, -5.86, 0, 2.28, 1.16, 6.66, 3)
    for x in [-8.27, -5.81, -1.67, 2.85, 8.19]:
        light(x, 5.85, 180, 1.66, 1.36, 3.94, 2)
    for x in [-7, 1.7, 7.66]:
        light(x, 5.85, 180, 1.57, 0.79, 1.58, 2)
    for side in [-1, 1]:
        for y in [-3.46, 0, 3.46]:
            light(side * 10.66, y, 90 * side, 1.69, 1.62, 3.74, 2)
        light(side * 10.66, 0, 90 * side, 1.26, 0.87, 7.34, 2)
    for y in [-3, 2.94]:
        light(10.66, y, 90, 1.64, 0.95, 1.46, 2)
    light(-10.66, 2, -90, 1.91, 2.29, 0.23, 2, True)
    light(-10.66, -2.63, -90, 2.25, 0.91, 1.36, 3)
    box(-12.21, -10.66, 0.53, 3.47, -0.4, 0.19, "stone", "#99988d")
    box(-12.44, -10.66, 0.35, 3.65, 2.59, 2.77, "metal", pine)
    for y in [0.61, 3.39]:
        box(-12.18, -12.04, y - 0.07, y + 0.07, 0.19, 2.59, "wood", ivory)
        box(-10.96, -10.67, y - 0.1, y + 0.1, 1.63, 1.97, "lit_glass", "#ffdda0")
        if not lod:
            for z in [1.59, 1.97]:
                box(-11, -10.66, y - 0.135, y + 0.135, z, z + 0.04, "metal", dark)
            box(-10.81, -10.66, y - 0.04, y + 0.04, 1.43, 1.59, "metal", dark)
    if not lod:
        for side in [-1, 1]:
            for x in [-10.57, 10.57]:
                box(
                    x - 0.07,
                    x + 0.07,
                    side * 5.85,
                    side * 6,
                    -0.32,
                    5.94,
                    "metal",
                    ivory,
                )
        for j in range(3):
            box(
                -11.85 + j * 0.29,
                -11.62 + j * 0.29,
                1.16,
                2.84,
                0.19,
                0.216,
                "wood",
                "#6a503c",
            )
    box(-0.72, 0.45, -0.6, 0.35, 9.1, 10.23, "brick", "#9a846e")
    box(-0.83, 0.56, -0.7, 0.45, 10.23, 10.37, "stone", "#b3afa0")
    m.add(house, yaw=radians(-22))
