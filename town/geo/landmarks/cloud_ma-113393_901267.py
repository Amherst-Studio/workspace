"""Mountain Farms twin shop. Measured split roof and plant. Designed parking-side
shop windows, recessed entrances, bronze sunshade and service court."""

from math import atan2, hypot
from mesh import Mesh

IDS = ["ma-113393_901267"]
NAME = "mountain_farms_north"
bronze, limestone, charcoal = "#493f35", "#c5b69c", "#343537"


def build(b, lod, m, pieces):
    ring = b["ring"]
    # Frontage coordinates run from NE to SW.
    house = Mesh()
    for left, right, h, end in [
        (-11.39, -1.4, 4.44, 4.32),
        (-1.4, 5, 4.32, 3.94),
        (5, 11.4, 3.94, 4.21),
    ]:
        house.poly(
            [
                (left, -8.98, h),
                (right, -8.98, end),
                (right, 8.98, end),
                (left, 8.98, h),
            ],
            "roof_membrane",
            "#515255",
        )
    house.box(-1.51, -1.32, -8.9, 8.9, 4.19, 4.72, "metal_panel", bronze)
    for x, y, w, d, h in [
        (-4, -4, 3.4, 1.8, 6),
        (-3.35, 1.5, 2, 2.65, 5.46),
        (1.9, 1, 1.9, 1.78, 5.62),
        (7.98, 1, 1.9, 1.85, 5.76),
    ]:
        house.box(
            x - w / 2,
            x + w / 2,
            y - d / 2,
            y + d / 2,
            3.88,
            h,
            "metal_panel",
            "#999990",
        )
        if not lod:
            house.box(
                x - w * 0.43,
                x + w * 0.43,
                y - d * 0.51,
                y - d * 0.48,
                h - 0.58,
                h - 0.1,
                "metal",
                charcoal,
            )
            for dx in [-0.43, 0.43]:
                house.tube(
                    (x + dx, y, h - 0.03),
                    (x + dx, y, h + 0.06),
                    0.36,
                    n=12,
                    slot="metal",
                    color=charcoal,
                )
    m.add(house, yaw=atan2(-12.89, -18.79))
    for side, (a, bp) in enumerate(zip(ring, ring[1:] + ring[:1])):
        dx, dy = bp[0] - a[0], bp[1] - a[1]
        length = hypot(dx, dy)
        wall = Mesh()
        box = wall.box

        def bay(l, r, high, panes=0, door=False):
            h = (5.91 if high else 4.65) + 0.012 * (side % 2)
            material, tone = ("stucco", limestone) if high else ("brick", "#874f3b")
            box(l, r, 0, 0.24, 3.35, h, material, tone, "lr")
            box(l, r, -0.065, 0.27, h, h + 0.09, "metal", bronze, "lr")
            if not panes:
                box(l, r, 0, 0.2, -1.2, 3.35, material, tone, "lru")
                return
            base = 0.09 if door else 0.55
            box(l, r, 0, 0.23, -1.2, base, "stone", "#978977", "lr")
            box(
                l,
                r,
                0.18,
                0.2,
                base,
                3.35,
                "glass",
                "#364c50" if high else "#485963",
                "lrudb",
            )
            for x in (l, r - 0.1):
                box(x, x + 0.1, -0.04, 0.19, base, 3.34, "metal", bronze)
            if lod:
                return
            for j in range(1, panes):
                x = l + j * (r - l) / panes
                box(
                    x - 0.032,
                    x + 0.032,
                    0.065,
                    0.185,
                    base + 0.009,
                    3.33,
                    "metal",
                    bronze,
                )
            for z in (base + 0.012, 2.22, 3.24):
                box(l + 0.1, r - 0.1, 0.025, 0.19, z, z + 0.095, "metal", bronze)
            if door:
                box(l, r, -0.35, 0, 0.01, 0.09, "concrete", "#b6b3a3")
                for x in [(l + r) / 2 - 0.14, (l + r) / 2 + 0.14]:
                    box(
                        x - 0.022,
                        x + 0.022,
                        -0.045,
                        0.18,
                        0.84,
                        1.43,
                        "metal",
                        "#c79b63",
                    )
                    box(x - 0.094, x + 0.094, 0.09, 0.16, 1.94, 2.06, "metal", bronze)
            else:
                box(l, r, -0.11, 0.165, base - 0.12, base - 0.012, "stone", "#cabca5")

        if side == 0:
            for l, r, n in [
                (0, 0.76, 0),
                (0.76, 5.1, 4),
                (5.1, 5.6, 0),
                (5.6, 7.7, 2),
                (7.7, 10, 0),
                (10, 11.25, 0),
                (11.25, 16.7, 4),
                (16.7, 17.45, 0),
                (17.45, 19.55, 2),
                (19.55, 22, 2),
                (22, length, 0),
            ]:
                bay(l, r, l >= 10, n, l in (5.6, 17.45))
            box(0.42, 8.48, -1.27, 0.01, 3.39, 3.62, "metal_panel", "#346058")
            box(16.92, 20.04, -1.86, 0.04, 3.52, 3.86, "metal_panel", bronze)
            for x in (17.03, 19.91):
                box(x - 0.085, x + 0.085, -1.76, -1.59, -0.25, 3.52, "metal", bronze)
                box(x - 0.16, x + 0.16, -1.83, -1.51, -0.32, 0.44, "stone", "#97846e")
            if not lod:
                for j in range(12):
                    x = 10.42 + j * 0.31
                    box(x, x + 0.11, -0.165, 0.02, 3.7, 5.64, "wood", "#965833")
                for x in (1, 4, 7.98):
                    wall.tube(
                        (x, -1.17, 3.6),
                        (x, 0, 4.38),
                        0.035,
                        n=6,
                        slot="metal",
                        color=bronze,
                    )
        elif side == 2:
            bay(0, 12.79, True)
            bay(12.79, length, False)
            for x in (3.8, 15.35):
                box(x, x + 1.26, -0.085, 0.01, 0, 2.27, "metal", charcoal)
                box(
                    x + 0.08,
                    x + 1.18,
                    -0.11,
                    -0.07,
                    0.1,
                    2.16,
                    "metal_panel",
                    "#747467",
                )
                box(x - 0.13, x + 1.39, -0.54, 0, 2.42, 2.54, "metal", bronze)
                if not lod:
                    box(x + 0.15, x + 0.35, -0.17, -0.1, 1, 1.06, "metal", charcoal)
                    for k in range(7):
                        box(
                            x + 1.7,
                            x + 2.68,
                            -0.115,
                            0.02,
                            1.72 + k * 0.1,
                            1.78 + k * 0.1,
                            "metal",
                            bronze,
                        )
            if not lod:
                for x in (7.6, 8.2, 8.8):
                    box(x, x + 0.42, -0.21, 0.02, 0.82, 1.54, "metal_panel", "#726f64")
                    box(x + 0.18, x + 0.24, -0.12, 0.01, -0.1, 0.82, "metal", bronze)
                    wall.tube(
                        (x + 0.21, -0.19, 1.27),
                        (x + 0.21, -0.29, 1.27),
                        0.13,
                        n=10,
                        slot="glass",
                        color="#43525a",
                    )
            for x in (0.45, 12.43, 21.99):
                box(x, x + 0.13, -0.14, 0.02, -0.1, 4.34, "metal", bronze)
        else:
            high = side == 1
            l, r = (1.2, 5.7) if high else (11.3, 16.96)
            bay(0, l, high)
            bay(l, r, high, 3)
            bay(r, length, high)
            for x in [7.3, 11.7, 16.1] if high else [1.1, 5.4, 9.7]:
                box(x, x + 0.47, -0.14, 0.02, -1, 4.52, "brick", "#764c3b")
                if not lod:
                    box(x + 0.08, x + 0.39, -0.28, -0.13, 2.67, 3.18, "metal", charcoal)
                    box(
                        x + 0.11,
                        x + 0.36,
                        -0.3,
                        -0.27,
                        2.74,
                        2.98,
                        "lit_glass",
                        "#e9d3a2",
                    )
        m.add(wall, (*a, 0), atan2(dy, dx))
