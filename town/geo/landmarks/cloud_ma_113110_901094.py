"""Stepped fast-food pad with a pickup hatch on the lane and two dining rooms.
Record ring and one storey, April 2024 scan heights. Unseen elevations designed.
"""

import math
import numpy as np
from mesh import Mesh
from letters import signband

NAME = "russell_coffee"
IDS = ["ma-113110_901094"]
SEAT = {IDS[0]: 0}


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
        frame, glass = "#422e29", "#476271"
        orange, pink = "#e7681f", "#b92368"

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

        # The inside corners are short returns, not additional shop fronts.
        bays = {
            0: [(1.3, 3.4, 2), (5, 6.1, 1), (9, 12, 3)],
            1: [(2, 4.2, 2), (6, 8, 2), (10.1, 14.5, 4)],
            2: [(0.92, 5.32, 4), (5.94, 10.55, 4), (11.28, 13.48, 2)],
            3: [],
            4: [(0.72, 3.7, 3), (4.4, 7.55, 3), (8.2, 11.24, 3)],
            5: [(1.15, 5.15, 3), (6.2, 9.2, 3), (12, 13.1, 1)],
            6: [(1, 3.65, 2), (5.1, 7.75, 2), (9, 11.3, 2)],
            7: [],
        }[edge]
        last = 0
        for l, h, n in bays + [(L, L, 0)]:
            box(
                last,
                l,
                0,
                0.2,
                -1.2,
                3.1,
                "brick",
                "#975340",
                "lrd"
                if not n and last == 0
                else "ld"
                if last == 0
                else "rd"
                if not n
                else "d",
            )
            if not n:
                break
            entry = edge == 2 and l > 11
            pickup = edge == 1 and l == 6
            kitchen = edge in (0, 6) or edge == 1 and l < 5
            low = (
                0.07
                if entry
                else 0.1
                if n == 1
                else 1.04
                if pickup
                else 1.96
                if kitchen
                else 0.72
            )
            box(l, h, 0, 0.2, -1.2, low, "brick", "#854739")
            box(l, h, 0, 0.2, 2.79, 3.1, "brick", "#9c5941")
            if n == 1:
                box(l, h, 0.04, 0.16, low, 2.79, "metal_panel", frame)
                if not lod:
                    box(l + 0.12, l + 0.16, -0.08, 0.04, 0.97, 1.26, "metal", "#c7bbb1")
                    box(l, h, -0.07, 0.04, 2.22, 2.29, "metal", "#907765")
            else:
                lights(l, h, low, 2.79, n, entry)
            if pickup:
                box(l - 0.35, h + 0.35, -1.1, 0, 2.64, 2.85, "metal_panel", orange)
                box(l - 0.08, h + 0.08, -0.42, 0.02, 1.055, 1.12, "metal", frame)
            last = h
        box(0, L, 0, 0.16, 3.1, 4.65, "stucco", "#ddd1ba", "lrud")
        box(0, L, -0.065, 0.21, 4.58, 4.75, "metal", frame, "lr")
        if edge in (1, 2, 4, 5):
            box(0, L, -0.11, 0, 3.04, 3.29, "metal_panel", orange, "lr")
            box(0, L, -0.08, 0, 3.31, 3.39, "paint", pink, "lr")
        if edge in (2, 5):
            signband(
                wall,
                "DUNKIN'",
                2,
                8.75,
                -0.05,
                3.48,
                4.49,
                color="#fff3da",
                band=orange,
                lod=lod,
            )
        if edge == 2:
            box(10.85, 13.91, -1.46, 0, 2.72, 2.96, "metal_panel", frame)
            box(10.83, 13.93, -1.49, -1.46, 2.71, 2.97, "paint", orange)
            if not lod:
                for x in (11, 13.75):
                    box(x - 0.092, x + 0.092, -0.2, 0, 2.31, 2.385, "metal", frame)
                    box(x - 0.07, x + 0.07, -0.18, 0, 1.8, 2.31, "lit_glass", "#ffda94")
                    wall.tube(
                        (x, -1.31, 2.94), (x, 0, 3.75), 0.028, slot="metal", color=frame
                    )
        if edge == 4:
            for l, h, n in bays:
                box(l - 0.12, h + 0.12, -0.68, 0, 2.81, 3, "metal_panel", frame)
        if not lod and edge in (0, 6, 7, 3):
            x = L * 0.5
            box(x - 0.31, x + 0.31, -0.16, 0, 1.04, 1.74, "metal_panel", "#8e8b7f")
            box(x - 0.07, x + 0.07, -0.11, 0, -0.2, 1.04, "metal", frame)
            for j in range(6):
                box(
                    x - 0.22,
                    x + 0.22,
                    -0.2,
                    -0.16,
                    1.36 + 0.05 * j,
                    1.38 + 0.05 * j,
                    "metal",
                    frame,
                )
        m.add(wall, (*a, 0), math.atan2(dy, dx))
    # Roof drains toward the two back runs, below a continuous parapet.
    inward = np.array([-math.sin(yaw), math.cos(yaw)])
    m.poly(
        [(*p, 4.48 - 0.018 * np.dot(p - origin, inward)) for p in ring],
        "roof_membrane",
        "#514f4c",
    )
    for x, y, w, d, z in [
        (7, 4, 2, 2, 5.87),
        (4.6, 12.7, 2.7, 1.53, 5.72),
        (19.4, 10, 2.1, 1.9, 5.54),
    ]:
        r(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 4.12, z, "metal_panel", "#a0988c")
        if not lod:
            r(
                x - w / 2 - 0.04,
                x + w / 2 + 0.04,
                y - d / 2 - 0.04,
                y + d / 2 + 0.04,
                z,
                z + 0.08,
                "metal",
                "#cec8bb",
            )
            roof.tube(
                (x, y, z + 0.08),
                (x, y, z + 0.14),
                0.53,
                n=16,
                slot="metal",
                color="#403e39",
            )
            for j in range(5):
                r(
                    x - 0.65,
                    x + 0.65,
                    y - d / 2 - 0.04,
                    y - d / 2,
                    z - 0.78 + j * 0.12,
                    z - 0.72 + j * 0.12,
                    "metal",
                    frame,
                )
    m.add(roof, (*origin, 0), yaw)
