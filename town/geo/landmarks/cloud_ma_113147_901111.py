"""Tapered wine store. Low wooded-side projection and raised southern stock room.
Record ring and one storey, April 2024 scan heights. Unseen elevations designed.
"""

import math
import numpy as np
from mesh import Mesh
from letters import signband

NAME = "four_seasons_cellar"
IDS = ["ma-113147_901111"]
SEAT = {IDS[0]: 0.89}


def build(b, lod, m, pieces):
    ring = np.array(b["ring"])
    origin = ring[2]
    axis = ring[3] - origin
    yaw = math.atan2(axis[1], axis[0])
    roof = Mesh()
    r = roof.box
    for edge, a in enumerate(ring):
        dx, dy = ring[(edge + 1) % len(ring)] - a
        L = math.hypot(dx, dy)
        wall = Mesh()
        box = wall.box
        frame, glass = "#433329", "#344d50"
        wine, plaster = "#67303b", "#c9b991"
        height = 2.24 if edge in (8, 9, 10) else 6.34 if edge in (4, 5, 6) else 5.24

        def lights(left, right, sill, head, panes, door=False):
            mid = (left + right) / 2
            box(left, right, 0.105, 0.14, sill, head, "glass", glass)
            if lod:
                return
            for j in range(panes + 1):
                x = left + (right - left) * j / panes
                box(x - 0.038, x + 0.038, -0.045, 0.11, sill, head, "metal", frame)
            for z in (
                (sill, head, min(head - 0.27, 2.22))
                if head - sill > 2.35
                else (sill, head)
            ):
                box(
                    left - 0.05,
                    right + 0.05,
                    -0.062,
                    0.105,
                    z - 0.038,
                    z + 0.038,
                    "metal",
                    frame,
                )
            box(
                left - 0.08,
                right + 0.08,
                -0.16,
                0.106,
                sill - 0.09,
                sill - 0.04,
                "concrete",
                "#b3aba0",
            )
            if door:
                for x in (mid - 0.13, mid + 0.13):
                    box(
                        x - 0.019,
                        x + 0.019,
                        -0.106,
                        -0.068,
                        sill + 0.8,
                        sill + 1.3,
                        "metal",
                        "#e1daca",
                    )
                    for h in (0.84, 1.26):
                        box(
                            x - 0.016,
                            x + 0.016,
                            -0.07,
                            0.11,
                            sill + h,
                            sill + h + 0.023,
                            "metal",
                            frame,
                        )
                box(left, right, -0.02, 0.1, sill + 0.05, sill + 0.22, "metal", frame)
                box(
                    left - 0.05,
                    right + 0.05,
                    -0.51,
                    0.1,
                    sill - 0.36,
                    sill - 0.095,
                    "concrete",
                    "#aaa498",
                )

        # Windows turn the parking corner. The narrow east return is downhill.
        spans = {
            0: [(1, 3.2, 2), (5.4, 7.6, 2)],
            1: [(0.62, 2.4, 2)],
            2: [(0.74, 4.05, 3), (4.58, 7.48, 2), (8, 10, 2), (10.54, 14.55, 3)],
            3: [(1, 4, 3), (5.1, 8.1, 3), (10.7, 12.3, 2), (14, 15.6, 2)],
            4: [(0.69, 2.58, 2)],
            5: [(1, 2.6, 2), (4.7, 7.21, 3)],
            6: [(0.9, 3.85, 3)],
            7: [(1.1, 3, 2), (5.5, 7.5, 2), (9, 10.7, 2)],
            8: [],
            9: [],
            10: [],
        }[edge]
        last = 0
        for l, h, count in spans + [(L, L, 0)]:
            box(
                last,
                l,
                0,
                0.16,
                -1.3,
                height,
                "brick",
                "#925747",
                "lrdu"
                if not last and not count
                else "ldu"
                if not last
                else "rdu"
                if not count
                else "du",
            )
            if not count:
                break
            entry = edge == 2 and l == 8
            low = (
                0.12 if entry else 0.74 if edge == 2 or (edge == 3 and l < 9) else 2.25
            )
            box(l, h, 0, 0.16, -1.3, low, "brick", "#8b5040")
            box(l, h, 0, 0.16, 3.08, height, "brick", "#9a614c", "u")
            lights(l, h, low, 3.08, count, entry)
            last = h
        box(
            L * 0.767 if edge == 7 else 0,
            L,
            -0.13,
            0.18,
            height - 0.23,
            height + 0.035,
            "metal",
            frame,
            "lr",
        )
        if edge in (8, 9, 10):
            box(0.22, L - 0.22, -0.058, 0, 0.35, 1.42, "metal", frame)
            if not lod:
                for j in range(9):
                    box(
                        0.25,
                        L - 0.25,
                        -0.097,
                        -0.058,
                        0.42 + 0.11 * j,
                        0.47 + 0.11 * j,
                        "metal",
                        "#877766",
                    )
        else:
            box(0, L, -0.045, 0, 3.29, 3.54, "stone", plaster, "lr")
            if not lod:
                for x in (0.29, L - 0.29):
                    box(
                        x - 0.053,
                        x + 0.053,
                        -0.16,
                        0,
                        -0.32,
                        height - 0.24,
                        "metal",
                        "#655044",
                    )
        if edge == 2:
            signband(
                wall,
                "FOUR SEASONS",
                1.6,
                13.68,
                -0.07,
                3.68,
                4.88,
                style="serif",
                color="#f7de9f",
                band=wine,
                lod=lod,
            )
            box(7.62, 10.38, -1.24, 0, 2.78, 3.04, "wood", wine)
            if not lod:
                for x in (7.75, 10.25):
                    wall.tube(
                        (x, -1.09, -0.46),
                        (x, -1.09, 2.78),
                        0.068,
                        slot="metal",
                        color=frame,
                    )
                    box(
                        x - 0.123,
                        x + 0.123,
                        -0.27,
                        0,
                        2.01,
                        2.46,
                        "lit_glass",
                        "#ffdc90",
                    )
                    box(x - 0.15, x + 0.15, -0.31, 0, 2.46, 2.55, "metal", frame)
                box(7.91, 10.09, -1.36, -0.51, -0.36, 0.02, "concrete", "#b2a089")
        if edge == 3:
            signband(
                wall, "WINE & LIQUOR", 1, 8.12, -0.06, 3.76, 4.66, band=wine, lod=lod
            )
        if edge == 7:
            # The higher membrane ends in line with the stock-room return.
            box(0, L * 0.767, 0, 0.17, 5.24, 6.34, "brick", "#905441", "lru")
            box(0, L * 0.767, -0.13, 0.18, 6.11, 6.375, "metal", frame, "lr")
        m.add(wall, (*a, 0), math.atan2(dy, dx))
    split = ring[7] + 0.767 * (ring[8] - ring[7])

    def deck(points, z):
        m.poly([(*p, z) for p in points], "roof_membrane", "#575757")

    deck([*ring[:5], split, ring[8]], 5.24)
    deck([*ring[4:8], split], 6.34)
    deck([*ring[8:], ring[0]], 2.24)
    for a, b, lo, hi in [(ring[4], split, 5.24, 6.34), (ring[0], ring[8], 2.24, 5.24)]:
        m.poly([(*b, lo), (*a, lo), (*a, hi), (*b, hi)], "brick", "#925747")
    if not lod:
        for x, y in [(6, 7), (11, 13), (15, 21)]:
            z = 6.34 if y > 17 else 5.24
            roof.tube(
                (x, y, z - 0.08), (x, y, z + 0.27), 0.13, slot="metal", color="#766d61"
            )
    m.add(roof, (*origin, 0), yaw)
