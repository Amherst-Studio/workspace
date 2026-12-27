"""Mountain Farms showroom with a west entry and a second sign toward traffic.
Record ring and one storey, April 2024 scan heights. Unseen elevations designed.
"""

import math
import numpy as np
from mesh import Mesh
from letters import signband

NAME = "mountain_farms_showroom"
IDS = ["ma-113370_901109"]
SEAT = {IDS[0]: 0}


def build(b, lod, m, pieces):
    ring = np.array(b["ring"])
    origin = ring[0]
    axis = ring[1] - origin
    yaw = math.atan2(axis[1], axis[0])
    roof = Mesh()
    r = roof.box
    for edge, a in enumerate(ring):
        dx, dy = ring[(edge + 1) % len(ring)] - a
        L = math.hypot(dx, dy)
        wall = Mesh()
        box = wall.box
        frame, glass = "#393934", "#476575"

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

        bays = {
            0: [
                (1, 4.45, 3),
                (4.95, 7.05, 2),
                (7.55, 13, 4),
                (14, 19.5, 4),
                (20.5, 25.5, 4),
            ],
            1: [(1.2, 6.8, 4), (8, 13.6, 4), (18, 21.8, 3), (27.4, 30.8, 3)],
            2: [(1.3, 6.7, 4), (8, 12.5, 3), (14, 18.5, 3), (19.8, 25.2, 4)],
            3: [(3, 6, 3), (10, 13, 3), (18, 21, 3), (25.6, 31, 4)],
        }[edge]
        last = 0
        for left, right, n in bays + [(L, L, 0)]:
            box(
                last,
                left,
                0,
                0.22,
                -1.2,
                3.45,
                "stucco",
                "#d0b797",
                "l" if not last else "r" if not n else "",
            )
            if not n:
                break
            door = edge == 0 and left == 4.95
            dock = edge == 3 and left == 10
            sill = (
                -0.08
                if door
                else 0.05
                if dock
                else 2.15
                if edge == 3 and left < 22
                else 0.59
            )
            box(left, right, 0, 0.22, -1.2, sill, "block", "#957764")
            box(left, right, 0, 0.22, 3.14, 3.45, "stucco", "#ceb595")
            if dock:
                box(left, right, 0.04, 0.14, sill, 3.14, "metal_panel", "#928b83")
                if not lod:
                    for j in range(1, 10):
                        box(
                            left,
                            right,
                            0.01,
                            0.04,
                            j * 0.31,
                            j * 0.31 + 0.028,
                            "metal",
                            frame,
                        )
            else:
                lights(left, right, sill, 3.14, n, door)
            last = right
        box(0, L, 0, 0.22, 3.45, 5.55, "stucco", "#d5bb98", "lrud")
        box(0, L, -0.09, 0.26, 5.49, 5.66, "metal", "#756355", "lr")
        box(0, L, -0.085, 0, 3.34, 3.47, "paint", "#fae3c2", "lr")
        if edge in (0, 2):
            signband(
                wall,
                "MATTRESS FIRM",
                1 if edge == 0 else 7,
                11 if edge == 0 else 19,
                -0.04,
                3.73,
                5.15,
                band="#a51e2e",
                lod=lod,
            )
        if edge != 3:
            for l, h, n in bays:
                reach = 1.48 if edge == 0 and n == 2 else 0.83
                box(l - 0.13, h + 0.13, -reach, 0, 3.05, 3.28, "metal_panel", "#982030")
                if not lod:
                    for x in (l + 0.17, h - 0.17):
                        wall.tube(
                            (x, -reach + 0.08, 3.27),
                            (x, 0, 3.69),
                            0.023,
                            slot="metal",
                            color=frame,
                        )
        if not lod:
            for x in (0.45, L - 0.46):
                box(x - 0.065, x + 0.065, -0.17, 0, -0.24, 5.48, "metal", "#877566")
            for j in range(1, 6):
                x = L * j / 6
                box(x - 0.025, x + 0.025, -0.02, 0, 3.48, 5.46, "stucco", "#ab9579")
            if edge == 0:
                for x in (4.7, 7.3):
                    box(
                        x - 0.095,
                        x + 0.095,
                        -0.19,
                        0,
                        2.22,
                        2.66,
                        "lit_glass",
                        "#ffdfaa",
                    )
                    box(x - 0.12, x + 0.12, -0.22, 0, 2.66, 2.73, "metal", frame)
        m.add(wall, (*a, 0), math.atan2(dy, dx))
    m.poly([(*p, 5.52) for p in ring], "roof_membrane", "#d5d3c8")
    for x, y in [(19.3, 12.5), (8, 20.4), (19.3, 20.4)]:
        r(x - 1, x + 1, y - 1.17, y + 1.17, 5.46, 6.95, "metal_panel", "#a6a59e")
        if not lod:
            r(x - 1.05, x + 1.05, y - 1.21, y + 1.21, 6.95, 7.02, "metal", "#777873")
            for j in range(8):
                r(
                    x - 0.82,
                    x + 0.82,
                    y - 1.2,
                    y - 1.17,
                    5.83 + j * 0.1,
                    5.88 + j * 0.1,
                    "metal",
                    "#484945",
                )
    for x, y in [(17.3, 7.5), (14.3, 22)]:
        roof.tube((x, y, 5.45), (x, y, 6.69), 0.19, slot="metal", color="#807c76")
    m.add(roof, (*origin, 0), yaw)
