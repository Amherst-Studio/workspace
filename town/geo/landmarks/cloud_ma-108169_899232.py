"""1988 store. Scan fixes offset cross ridge, high hall and low apron. Designed storefront, loft vents and service bays."""

from math import radians, pi
from mesh import Mesh

NAME = "marina_forecourt"
IDS = ["ma-108169_899232"]


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    trim = "#f0e8d3"
    blue = "#315461"
    wall = "#adb8b5"
    steel = "#516069"
    roof = "#747374"
    # Deep south plane extends beyond the short west wall only on its east half.
    box(-16.62, 14.92, -8.14, 8.01, -1.2, 4.78, "metal_panel", wall)
    box(-3.02, 14.92, -12.37, -8.14, -1.23, 3.54, "metal_panel", wall)
    house.extrude(
        [(-8.14, 4.78), (-0.06, 7.41), (8.01, 4.78)], -16.62, 14.92, "metal_panel", wall
    )
    house.extrude(
        [(-12.37, 3.54), (-8.14, 4.84), (-8.14, 3.54)],
        -3.02,
        14.92,
        "metal_panel",
        wall,
    )
    for l, r, y, h in [
        (-18.54, 15.24, 8.3, 4.77),
        (-17.02, -3.02, -8.53, 4.82),
        (-3.02, 15.24, -12.87, 3.56),
    ]:
        house.extrude(
            [(y, h - 0.16), (-0.06, 7.32), (-0.06, 7.5), (y, h)],
            l,
            r,
            "roof_asphalt",
            roof,
        )
        box(l - 0.02, r + 0.02, y - 0.05, y + 0.05, h - 0.22, h - 0.06, "metal", trim)
    box(-18.55, 15.25, -0.16, 0.04, 7.46, 7.54, "metal", trim)
    # Low wrap on three sides, changing depth at each corner.
    for l, r, y, end in [
        (-19.25, -16.62, -0.14, 8.01),
        (14.92, 17.03, -0.14, 8.01),
        (14.92, 15.78, -12.36, -0.14),
        (-19.25, -7.83, 8.01, 9.53),
        (5.75, 17.03, 8.01, 9.57),
    ]:
        box(l, r, y, end, -1.2, 2.92, "board_batten", blue)
        box(l, r, y, end, 2.92, 3.12, "roof_membrane", steel)
    box(-7.83, 5.75, 8.01, 11.23, -1.21, 3.11, "board_batten", blue)
    box(-8.04, 5.95, 8, 11.65, 3.11, 3.24, "metal", steel)
    entry = Mesh()
    entry.extrude(
        [(-3.88, 3.2), (-3.88, 4.62), (1.52, 7.47), (6.91, 4.62), (6.91, 3.2)],
        8.01,
        11.23,
        "board_batten",
        wall,
    )
    for x in [-4.19, 7.24]:
        entry.extrude(
            [(x, 4.36), (1.52, 7.36), (1.52, 7.55), (x, 4.55)],
            0.02,
            11.86,
            "roof_asphalt",
            roof,
        )
        entry.extrude(
            [(x, 4.31), (1.52, 7.31), (1.52, 7.48), (x, 4.48)],
            11.86,
            11.95,
            "wood",
            trim,
        )
    house.add(entry, yaw=pi / 2)

    def frame(x, y, angle, w, z, h, n, kind="window"):
        f = Mesh()
        draw = f.box
        a = w / 2
        draw(-a - 0.09, a + 0.09, -0.06, 0.012, z - 0.07, z + h + 0.1, "metal", trim)
        draw(
            -a,
            a,
            -0.084,
            -0.06,
            z,
            z + h,
            "metal_panel" if kind == "shutter" else "glass",
            steel if kind == "shutter" else "#304654",
        )
        if not lod:
            draw(-a - 0.13, a + 0.13, -0.17, -0.046, z + h, z + h + 0.09, "metal", blue)
            draw(-a - 0.1, a + 0.1, -0.2, -0.05, z - 0.06, z, "metal", trim)
            for j in range(n + 1):
                t = -a + j * w / n
                draw(
                    t - 0.035,
                    t + 0.035,
                    -0.14,
                    -0.074,
                    z - 0.016,
                    z + h + 0.016,
                    "metal",
                    trim,
                )
            if kind == "shutter":
                for j in range(1, 12):
                    draw(
                        -a + 0.04,
                        a - 0.04,
                        -0.102,
                        -0.084,
                        z + h * j / 12,
                        z + h * j / 12 + 0.03,
                        "metal",
                        blue,
                    )
                for t in [-a - 0.29, a + 0.29]:
                    f.tube(
                        (t, -0.43, -0.45),
                        (t, -0.43, 0.91),
                        0.085,
                        slot="metal",
                        color="#dba744",
                    )
            else:
                draw(
                    -a,
                    a,
                    -0.128,
                    -0.08,
                    z + h * 0.77,
                    z + h * 0.77 + 0.055,
                    "metal",
                    trim,
                )
                if kind == "door":
                    for t in [-0.14, 0.14]:
                        draw(
                            t - 0.02,
                            t + 0.02,
                            -0.24,
                            -0.08,
                            z + 0.8,
                            z + 1.22,
                            "metal",
                            "#c8ab78",
                        )
                    draw(
                        -a + 0.04,
                        a - 0.04,
                        -0.12,
                        -0.08,
                        z + 0.03,
                        z + 0.27,
                        "metal",
                        steel,
                    )
        house.add(f, (x, y, 0), radians(angle))

    for x in [-5.18, 2.39]:
        frame(x, 11.23, 180, 4.11, 0.64, 1.92, 3)
    frame(-1.52, 11.23, 180, 2.08, 0.105, 2.55, 2, "door")
    frame(-1.52, 11.23, 180, 4.84, 3.85, 1.45, 5)
    for x in [-16.21, -10.92, 8.44, 13.86]:
        frame(x, 9.53 if x < 0 else 9.57, 180, 4.06, 0.89, 1.53, 4)
    for x in [-12.51, -7.28]:
        frame(x, -8.14, 0, 3.78, 0.08, 3.84, 1, "shutter")
    for x in [0.25, 5.1, 10.47]:
        frame(x, -12.37, 0, 2.69, 1.78, 0.97, 3)
    frame(-19.25, 4.2, -90, 4.44, 0.1, 2.62, 1, "shutter")
    frame(-16.62, -4.42, -90, 3.74, 1.64, 1.57, 3)
    frame(17.03, 2.11, 90, 1.15, 0.1, 2.23, 1, "door")
    frame(17.03, 6.58, 90, 4.53, 1, 1.41, 4)
    for y in [-3.77, -9.14]:
        frame(15.78, y, 90, 3.57, 1.39, 1.16, 3)
    for side in [-1, 1]:
        frame(-16.62 if side < 0 else 14.92, 0, 90 * side, 4.38, 4.99, 1.14, 5)
    box(-7.91, 5.86, 11.23, 12.22, 2.83, 3.06, "metal", blue)
    box(-7.94, 5.89, 12.22, 12.29, 2.87, 3.04, "metal", trim)
    box(-2.99, -0.05, 11.23, 12.67, -0.28, 0.085, "concrete", "#aaa698")
    for x in [-7.68, -2.94, -0.1, 5.57]:
        box(x - 0.092, x + 0.092, 11.92, 12.11, -0.3, 2.83, "wood", trim)
        if not lod:
            box(x - 0.14, x + 0.14, 11.87, 12.16, -0.31, 0.34, "stone", "#8f8a7c")
            box(x - 0.12, x + 0.12, 11.88, 12.15, 2.58, 2.74, "wood", blue)
    if not lod:
        for x in [-2.79, -0.25]:
            box(x - 0.09, x + 0.09, 11.23, 11.5, 1.73, 2.1, "lit_glass", "#ffdfa9")
            box(x - 0.15, x + 0.15, 11.23, 11.56, 2.1, 2.18, "metal", steel)
        for j in range(8):
            box(
                -2.23,
                -0.81,
                11.23,
                11.34,
                5.69 + j * 0.094,
                5.75 + j * 0.094,
                "metal",
                blue,
            )
        for x in [-18.26, -16.94]:
            box(x - 0.08, x + 0.08, 0.23, 0.39, 3.08, 7.3, "metal", steel)
        for x in [-18.22, -13.51, -9, 7.21, 11.22]:
            box(x - 0.08, x + 0.08, 7.92, 8.07, 3.08, 4.7, "metal", steel)
        for x in [-2.83, 14.62]:
            box(x - 0.07, x + 0.07, -12.51, -12.36, -0.72, 3.54, "metal", steel)
        # Tie the extended west rake into the low wing.
        for y in [2.4, 5.4, 7.9]:
            box(
                -18.35,
                -18.2,
                y - 0.075,
                y + 0.075,
                3.09,
                7.39 - 0.32 * y,
                "metal",
                blue,
            )
        for x in [-12.45, -7.33]:
            for j in range(4):
                u = x + (j - 1.5) * 0.8
                box(u - 0.31, u + 0.31, -8.29, -8.22, 2.29, 2.59, "glass", "#293b43")
        for x in [-15.6, -11, 9.1, 13.3]:
            frame(x, 8.01, 180, 2.61, 3.5, 0.82, 3)
        for x in [-2.04, -1.00]:
            box(x - 0.34, x + 0.34, 11.30, 11.42, 2.51, 2.59, "metal", steel)
        box(-2.48, -0.56, 11.47, 12.09, 0.085, 0.105, "metal", "#4c5150")
    m.add(house, yaw=radians(15))
