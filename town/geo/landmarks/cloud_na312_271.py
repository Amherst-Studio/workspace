"""Whately, Massachusetts. Broad packhouse with an off-centre cross gable and patched eastern bays.
MEASURED  Spring 2024 USGS MA_Western_1_B24 planes, local median grade.
FOUND  MassGIS roofprint and Esri Wayback 16453, links in research.
INFERRED  Agricultural use, cladding and roof finish.
MADE UP  Opening layout, joinery, hardware and paint.
"""

NAME = "cloud_na312_271"
IDS = ["na312-271"]
YAW = 0.10206496
WALL, LEAF, TRIM = ("#b9b3a0", "#707a75", "#e1dac6")

import math
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient


def build(b, lod, m, pieces):
    shell = Mesh()
    c, s = math.cos(YAW), math.sin(YAW)
    ring = [(x * c + y * s, y * c - x * s) for x, y in b["ring"]]
    plan = Polygon(ring)

    def panel(region, height, finish):
        # Cut each plane on the surveyed perimeter. Only outside edges get siding.
        for face in getattr(region, "geoms", [region]):
            if face.area < 0.001:
                continue
            xy = list(orient(face).exterior.coords)
            top = [(x, y, height(x, y)) for x, y in xy]
            shell.poly(top[:-1], "roof_seam", finish)
            for a, d in zip(top, top[1:]):
                x, y, z = a
                u, v, w = d
                from shapely.geometry import Point

                if plan.boundary.distance(Point((x + u) / 2, (y + v) / 2)) > 0.001:
                    continue
                shell.poly([(x, y, -1.2), (u, v, -1.2), d, a], "board_batten", WALL)
                if not lod:
                    shell.tube(a, d, 0.075, n=7, slot="metal", color=TRIM, caps=False)

    def fitting(edge, at, width, bottom, height, kind):
        # Stations follow the wall. Door heights start at the local game grade.
        x, y = ring[edge]
        u, v = ring[(edge + 1) % len(ring)]
        part = Mesh()
        h = bottom + height
        w = width / 2

        def bar(l, r, z, t, depth, color, slot="wood", back=0.012):
            part.box(l, r, -depth, -back, z, t, slot, color, skip="b")

        vent = kind == "vent"
        small = kind == "entry"
        bar(
            -w,
            w,
            bottom,
            h,
            0.056,
            "#302c28" if vent else LEAF,
            "metal" if small else "wood",
            -0.03,
        )
        for j in [-w, w]:
            bar(j - 0.058, j + 0.058, bottom - 0.01, h - 0.007, 0.158, TRIM)
        bar(-w - 0.09, w + 0.09, h, h + 0.12, 0.19, TRIM, "metal")
        if not lod:
            if vent:
                for k in range(1, int(height / 0.12)):
                    z = bottom + k * 0.12
                    bar(-w + 0.06, w - 0.06, z, z + 0.048, 0.127, TRIM)
            elif small:
                bar(
                    -w + 0.06,
                    w - 0.06,
                    bottom - 0.19,
                    bottom,
                    0.26,
                    "#87827b",
                    "concrete",
                )
                bar(-0.31, 0.31, h - 0.98, h - 0.25, 0.074, "#283d46", "glass")
                for j in [-0.32, 0, 0.32]:
                    bar(j - 0.02, j + 0.02, h - 0.95, h - 0.26, 0.10, TRIM)
                for z in [h - 1, h - 0.64, h - 0.25]:
                    bar(-0.33, 0.33, z, z + 0.04, 0.105, TRIM)
                bar(0.32, 0.38, bottom + 0.79, bottom + 1.04, 0.17, "#363736", "metal")
            else:
                bar(-0.04, 0.04, bottom + 0.01, h - 0.01, 0.11, TRIM)
                for j in (-1, 1):
                    for z in (bottom + 0.19, h - 0.26):
                        bar(
                            min(j * 0.04, j * (w - 0.06)),
                            max(j * 0.04, j * (w - 0.06)),
                            z,
                            z + 0.12,
                            0.123,
                            TRIM,
                        )
                    part.tube(
                        (j * 0.11, -0.185, bottom + 0.96),
                        (j * 0.11, -0.185, bottom + 1.27),
                        0.026,
                        n=7,
                        slot="metal",
                        color="#26292b",
                    )
                    for z in (bottom + 0.96, bottom + 1.27):
                        bar(
                            j * 0.11 - 0.03,
                            j * 0.11 + 0.03,
                            z - 0.03,
                            z + 0.03,
                            0.19,
                            "#26292b",
                            "metal",
                        )
                    part.tube(
                        (j * (w - 0.1), -0.094, bottom + 0.32),
                        (j * 0.09, -0.094, h - 0.32),
                        0.066,
                        n=4,
                        slot="wood",
                        color=TRIM,
                    )
                bar(-1.62 * w, 1.62 * w, h + 0.13, h + 0.21, 0.14, "#353536", "metal")
        angle = math.atan2(v - y, u - x)
        shell.add(part, (x + at * math.cos(angle), y + at * math.sin(angle), 0), angle)

    # Cross ridge meets the main south slope at y = .24.
    # Project the valley lines to the wing edges before clipping the footprint.
    cross = Polygon(
        [(-11.6, -20), (1.85, -20), (1.85, -7.85), (-6.65, 0.24), (-11.6, -4.47)]
    )
    south = box(-30, -20, 30, 1.9)
    panel(
        plan.intersection(box(-30, 1.9, 30, 17)),
        lambda x, y: 8.16 - 0.332 * (y - 1.9),
        "#81928e",
    )
    for l, r, color in [(-30, 14.2, "#859893"), (14.2, 30, "#555956")]:
        area = plan.intersection(south.difference(cross)).intersection(
            box(l, -20, r, 2)
        )
        panel(area, lambda x, y: 8.16 + 0.326 * (y - 1.9), color)
    panel(
        plan.intersection(cross).intersection(box(-12, -19, -6.65, 1)),
        lambda x, y: 7.619 + 0.31 * (x + 6.65),
        "#8b9b92",
    )
    panel(
        plan.intersection(cross).intersection(box(-6.65, -19, 2, 1)),
        lambda x, y: 7.619 - 0.31 * (x + 6.65),
        "#9ea9a1",
    )
    # Vertical sides above the lower apron.
    for x, stop, top in [(-11.6, -4.47, 6.085), (1.85, -7.85, 4.984)]:
        p = [
            (x, -14 if x < 0 else -9.73, 2.78),
            (x, stop, top),
            (x, -14 if x < 0 else -9.73, top),
        ]
        shell.poly(p[::-1] if x < 0 else p, "metal_panel", WALL)
    fitting(3, 4.78, 4.46, 0.22, 3.69, "slider")
    fitting(3, 8.8, 1.08, 0.11, 2.1, "entry")
    fitting(3, 4.8, 1.35, 5.31, 0.93, "vent")
    fitting(1, 4, 2.96, 0.11, 2.09, "slider")
    for a, sill in [(6.3, -0.52), (13.4, -0.64), (20.6, -0.63)]:
        fitting(5, a, 4.53, sill, 3.58, "slider")
    fitting(6, 11.47, 4.69, -0.68, 3.84, "slider")
    fitting(6, 17.34, 1.05, -0.58, 2.1, "entry")
    fitting(8, 14.4, 4.6, -0.5, 3.82, "slider")
    fitting(9, 3.11, 1.03, -0.26, 2.1, "entry")
    for i in range(8):
        fitting(7, 4.03 + i * 6.5, 1.49, 1.98, 0.81, "vent")
    for edge in [6, 8]:
        for a in (8, 12, 16):
            fitting(edge, a, 1.36, 5, 0.81, "vent")
    m.add(shell, yaw=YAW)
