"""1953 office. Two scanned pitches, northwest stack and low rear shed.
Brickwork, inset bronze storefronts and the canopy are design inferences.
"""

from mesh import Mesh
from math import pi

IDS = ["ma-110917_899718"]
NAME = "russell_split_office"
brick = "#a26047"
buff = "#decbaa"
frame = "#373739"
zinc = "#44635f"
roof = "#625f5c"


def build(b, lod, m, pieces):
    hall = Mesh()

    # Each wing has its own ridge station. The tall narrow return beside the valley is a stack.
    def pitch(a, c, u, h, v, k):
        hall.extrude(
            [(u, h), (v, k), (v, k - 0.16), (u, h - 0.16)], a, c, "roof_asphalt", roof
        )

    pitch(-10.15, -0.83, -4.08, 2.95, -0.27, 4.57)
    pitch(-10.15, -0.83, -0.27, 4.57, 4.55, 2.66)
    pitch(-0.86, 11.55, -3.98, 2.98, 1.44, 5.19)
    pitch(-0.86, 11.55, 1.44, 5.19, 5.54, 3.34)
    pitch(-1.22, 7.55, 3.43, 4.37, 6.88, 2.94)
    pitch(-10.04, -4.83, -9.23, 2.19, -3.76, 2.92)
    for a, c, y, z in [
        (-10.11, -1.24, 4.55, 2.66),
        (-1.2, 7.52, 6.88, 2.94),
        (7.55, 11.52, 5.54, 3.34),
        (-0.85, 11.53, -3.98, 2.98),
    ]:
        hall.box(a, c, y - 0.06, y + 0.06, z - 0.19, z - 0.028, "metal", buff)
    hall.box(-1.63, -0.83, 3.46, 4.1, 1, 5.46, "brick", brick)
    hall.box(-1.72, -0.74, 3.37, 4.19, 5.46, 5.59, "stone", buff)
    hall.poly(
        [(-0.86, 4.2, 2.69), (-0.86, -3.6, 2.69), (-0.86, 1.44, 5.12)], "brick", brick
    )

    def wall(x, y, angle, path, bays, entry=False, material="brick"):
        w = Mesh()
        end = path[-1][0]
        w.poly(
            [(0, 0, -1.2), (end, 0, -1.2), (end, 0, 0.26), (0, 0, 0.26)],
            "concrete",
            "#948476",
        )
        w.poly(
            [(0, 0, 0.26), (end, 0, 0.26)] + [(u, 0, h) for u, h in reversed(path)],
            material,
            brick if material == "brick" else buff,
        )

        def trim(a, c, z, h, d, col, slot="metal", base=0):
            w.box(a, c, -d, -base, z, h, slot, col, skip="b")

        for start, width, panes, sill in bays:
            stop = start + width
            trim(start - 0.07, stop + 0.07, sill - 0.09, 2.39, 0.045, frame)
            trim(start, stop, sill, 2.31, 0.06, "#344b54", "glass")
            trim(
                start - 0.12,
                stop + 0.12,
                sill - 0.13,
                sill - 0.045,
                0.18,
                buff,
                "stone",
            )
            if lod:
                continue
            trim(start - 0.1, stop + 0.1, 2.4, 2.51, 0.114, buff, "stone")
            for j in range(panes + 1):
                u = start + width * j / panes
                trim(u - 0.027, u + 0.027, sill - 0.03, 2.36, 0.112, frame)
            trim(start - 0.03, stop + 0.03, 1.89, 1.94, 0.131, frame, base=0.06)
        if entry:
            trim(2.86, 5.26, 0.11, 2.6, 0.09, frame)
            trim(2.95, 5.17, 0.33, 2.49, 0.11, "#435456", "glass")
            trim(3.47, 4.65, 0.17, 2.29, 0.14, zinc)
            trim(3.57, 4.55, 0.46, 2.16, 0.165, "#27343d", "glass")
            trim(2.41, 5.71, 2.62, 2.78, 1.27, zinc)
            trim(2.74, 5.38, -0.6, 0.16, 1.38, "#b4a592", "concrete")
            if not lod:
                trim(2.94, 5.18, 2.24, 2.31, 0.18, frame)
                trim(3.51, 4.61, 0.18, 0.32, 0.19, buff)
                trim(4.12, 4.57, 2.17, 2.23, 0.212, buff)
                for u in (3, 4.69):
                    trim(u, u + 0.42, 1.03, 1.085, 0.196, buff)
                trim(3.62, 3.66, 0.9, 1.39, 0.247, buff)
                for k in (2.61, 5.51):
                    trim(k - 0.106, k + 0.106, 1.47, 1.97, 0.15, frame)
                    trim(k - 0.081, k + 0.081, 1.54, 1.9, 0.18, "#ffdc99", "lit_glass")
                    w.tube(
                        (k, -0.12, 2.12),
                        (k, -1.19, 2.63),
                        0.034,
                        slot="metal",
                        color=zinc,
                    )
                for j in range(10):
                    trim(
                        2.5 + j * 0.32,
                        2.53 + j * 0.32,
                        2.63,
                        2.77,
                        1.29,
                        buff,
                        base=1.27,
                    )
        hall.add(w, (x, y, 0), angle)

    wall(
        7.22,
        6.46,
        pi,
        [(0, 3.08), (8.13, 3.08)],
        [(0.31, 1.94, 2, 0.64), (5.89, 1.92, 2, 0.64)],
        True,
    )
    wall(11.13, 5.13, pi, [(0, 3.46), (3.91, 3.46)], [(0.65, 2.67, 3, 0.88)])
    wall(
        -0.9,
        4.14,
        pi,
        [(0, 2.82), (8.88, 2.82)],
        [(1.11, 3.36, 4, 0.98), (5.06, 3.16, 3, 0.98)],
    )
    wall(-0.91, 6.46, -pi / 2, [(0, 3.05), (2.32, 4.02)], [(0.55, 1.15, 1, 0.93)])
    wall(7.22, 5.13, pi / 2, [(0, 3.61), (1.33, 3.06)], [])
    wall(
        11.13,
        -3.53,
        pi / 2,
        [(0, 3.14), (4.96, 5.1), (8.65, 3.45)],
        [(0.86, 1.49, 2, 1.12), (3.07, 1.49, 2, 1.12), (5.72, 2.33, 3, 0.81)],
    )
    wall(
        -9.78,
        4.15,
        -pi / 2,
        [(0, 2.8), (4.42, 4.49), (8.05, 2.91), (13.12, 2.2)],
        [(0.69, 2.53, 3, 0.79), (4.13, 2.45, 3, 0.79)],
    )
    wall(
        -5.06,
        -3.53,
        0,
        [(0, 3.08), (4.2, 3.08), (4.21, 3.15), (16.19, 3.15)],
        [
            (0.9, 2.12, 2, 1.1),
            (4.31, 3.66, 4, 0.88),
            (9.46, 1.6, 2, 1.25),
            (12.66, 2.71, 3, 0.88),
        ],
    )
    wall(-9.78, -8.97, 0, [(0, 2.2), (4.72, 2.2)], [], material="board_batten")
    wall(-5.06, -8.97, pi / 2, [(0, 2.2), (5.43, 2.86)], [], material="board_batten")
    hall.box(-8.92, -7.75, -9.05, -8.96, -0.29, 1.96, "wood", zinc)
    if not lod:
        hall.box(-9.08, -7.59, -9.6, -8.94, -0.81, -0.30, "concrete", buff)
        for j in range(6):
            y = -5.05 - j * 0.51
            hall.box(-9.91, -9.75, y, y + 0.09, 0.3, 2.63 - j * 0.062, "wood", buff)
        hall.box(-9.83, -9.77, -7.9, -4.79, 0.49, 2.14, "board_batten", zinc)
        hall.box(-8.8, -7.87, -9.09, -9.05, 1.15, 1.79, "glass", frame)
        hall.box(-8.9, -8.71, -9.17, -9.06, 0.71, 0.76, "metal", buff)
        for j in range(9):
            z = 1.1 + j * 0.075
            hall.box(-6.84, -5.76, -9.12, -8.97, z, z + 0.048, "metal", frame)
            hall.box(-5.07, -4.9, -7.4, -6, z, z + 0.05, "metal", zinc)
        for x, y, h in [(-9.56, 4.22, 2.7), (10.91, -3.61, 3.05), (7.03, 6.56, 3.01)]:
            hall.tube((x, y, -0.14), (x, y, h), 0.063, slot="metal", color=zinc)
    m.add(hall, yaw=0.301)
