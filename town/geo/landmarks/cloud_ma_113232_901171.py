"""Oil service shop. Paired aprons suggest through bays, with the office at the northeast end.
Record ring and one storey, April 2024 scan heights. Unseen elevations designed.
"""

import math
import numpy as np
from mesh import Mesh
from letters import signband

NAME = "russell_service_pits"
IDS = ["ma-113232_901171"]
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
        red, frame, glass = "#b5292a", "#303840", "#456378"
        box(0, L, 0, 0.19, 3.72, 5.13, "metal_panel", "#e0ddd4", "lrud")
        box(0, L, -0.115, 0.23, 4.92, 5.21, "paint", red, "lr")
        box(0, L, -0.08, 0, 3.73, 3.92, "metal", frame, "lr")
        box(0, L, -0.075, 0, 3.96, 4.04, "paint", red, "lr")
        if edge in (0, 2):
            signband(
                wall,
                "JIFFY LUBE",
                0.4 if edge == 0 else L - 6.4,
                6.4 if edge == 0 else L - 0.4,
                -0.035,
                4.09,
                4.87,
                band=red,
                lod=lod,
            )
            # Opposite travel faces share the same pit axes.
            bays = [(1, 2.6, "door"), (3, 6, "desk")] + [
                (x - 1.84, x + 1.84, "pit") for x in (8.9, 13.96, 19.02)
            ]
            if edge == 2:
                bays = [(L - h, L - l, k) for l, h, k in reversed(bays)]
        elif edge == 1:
            bays = [(1.5, 3.6, "vent"), (5, 6.12, "exit"), (7, 8.9, "vent")]
        else:
            bays = [(1, 4.7, "desk"), (5.3, 9.3, "desk")]
        last = 0
        for left, right, kind in bays + [(L, L, None)]:
            box(
                last,
                left,
                0,
                0.2,
                -1.2,
                3.72,
                "block",
                "#c3bfb6",
                "l" if not last else "r" if not kind else "",
            )
            if not kind:
                break
            low, high = {
                "pit": (0.03, 3.53),
                "desk": (0.8, 2.67),
                "vent": (2.3, 3.16),
                "door": (0.1, 2.38),
                "exit": (0.09, 2.21),
            }[kind]
            box(left, right, 0, 0.2, -1.2, low, "block", "#666668")
            box(left, right, 0, 0.2, high, 3.72, "block", "#c3bfb6")
            mid = (left + right) / 2
            panel = kind in ("exit", "vent")
            box(
                left,
                right,
                0.13,
                0.16,
                low,
                high,
                "metal" if panel else "glass",
                frame if panel else glass,
                "lrudb",
            )
            if kind == "pit":
                for z, h in [(low, 0.6), (2.95, 0.58)]:
                    box(
                        left,
                        right,
                        0.045,
                        0.13,
                        z,
                        z + h,
                        "metal_panel",
                        "#aaaeb0",
                        "lrudb",
                    )
                if not lod:
                    for x in (left - 0.23, right + 0.23):
                        wall.tube(
                            (x, -0.41, -0.18),
                            (x, -0.41, 0.92),
                            0.085,
                            slot="paint",
                            color="#e3af31",
                        )
                        wall.tube(
                            (x, -0.41, 0.92),
                            (x, -0.41, 1.02),
                            0.086,
                            slot="paint",
                            color=frame,
                        )
                    for j in range(5):
                        z = 0.63 + j * 0.58
                        box(
                            left,
                            right,
                            0.024,
                            0.13,
                            z - 0.04,
                            z + 0.04,
                            "metal",
                            "#d4d5d0",
                            "lrb",
                        )
            if not lod:
                count = {"desk": 3, "pit": 4, "door": 1, "vent": 1, "exit": 1}[kind]
                for j in range(count + 1):
                    x = left + j * (right - left) / count
                    box(
                        x - 0.043,
                        x + 0.043,
                        -0.045,
                        0.13,
                        low,
                        high,
                        "metal",
                        frame,
                        "bud",
                    )
                box(
                    left - 0.06,
                    right + 0.06,
                    -0.09,
                    0.14,
                    high - 0.04,
                    high + 0.06,
                    "metal",
                    frame,
                )
                if kind == "vent":
                    for j in range(7):
                        box(
                            left,
                            right,
                            0.02,
                            0.13,
                            low + 0.11 * j,
                            low + 0.11 * j + 0.05,
                            "metal",
                            "#83898a",
                        )
                if kind in ("door", "exit"):
                    box(
                        left,
                        right,
                        -0.07,
                        0.115,
                        low,
                        low + 0.19,
                        "metal",
                        frame,
                        "lrd",
                    )
                    box(
                        right - 0.18,
                        right - 0.14,
                        -0.12,
                        0.12,
                        0.95,
                        1.38,
                        "metal",
                        "#ddd9ce",
                    )
                    box(
                        left - 0.07,
                        right + 0.07,
                        -0.44,
                        0.12,
                        -0.22,
                        low - 0.012,
                        "concrete",
                        "#aaa8a1",
                    )
                    box(
                        left - 0.18,
                        right + 0.18,
                        -0.96,
                        0.02,
                        high + 0.14,
                        high + 0.32,
                        "metal_panel",
                        red,
                    )
                if kind == "desk":
                    box(
                        left - 0.07,
                        right + 0.07,
                        -0.12,
                        0.13,
                        low - 0.045,
                        low + 0.05,
                        "metal",
                        frame,
                    )
                    box(left, right, -0.02, 0.13, 2.23, 2.29, "metal", frame)
            last = right
        if not lod:
            for x in (0.44, L - 0.48):
                box(x - 0.17, x + 0.17, -0.2, 0.01, 3.26, 3.47, "metal", frame)
                box(x - 0.13, x + 0.13, -0.17, 0, 3.17, 3.26, "lit_glass", "#ffe9b8")
        m.add(wall, (*a, 0), math.atan2(dy, dx))
    m.poly([(*p, 5.1) for p in ring], "roof_membrane", "#dad9d0")
    r(1.25, 3.14, 5.1, 6.8, 5, 6.12, "metal_panel", "#a19c94")
    for x, y, h in [(4.37, 4.7, 6), (3.1, 9, 6.65), (16.42, 5.9, 5.86)]:
        roof.tube((x, y, 5.04), (x, y, h), 0.145, slot="metal", color="#777877")
        if not lod:
            roof.tube((x, y, h), (x, y, h + 0.08), 0.23, slot="metal", color="#535552")
    m.add(roof, (*origin, 0), yaw)
