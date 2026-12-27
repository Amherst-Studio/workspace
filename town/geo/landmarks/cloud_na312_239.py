"""Whately, Massachusetts. Southern field shed with a long zinc-grey gable.
MEASURED  Spring 2024 USGS MA_Western_1_B24 planes, local median grade.
FOUND  MassGIS roofprint and Esri Wayback 16453, links in research.
INFERRED  Agricultural use, cladding and roof finish.
MADE UP  Opening layout, joinery, hardware and paint.
"""

NAME = "cloud_na312_239"
IDS = ["na312-239"]
YAW = 0.13447757
WALL, LEAF, TRIM = ("#725348", "#845e4f", "#b89a7e")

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

    def shutter(edge, a, bottom, top, width=0.36):
        if lod:
            return
        x, y = ring[edge]
        u, v = ring[(edge + 1) % len(ring)]
        angle = math.atan2(v - y, u - x)
        part = Mesh()
        part.box(0, width, -0.043, 0.02, bottom, top, "wood", LEAF)
        for z in (bottom + 0.25, top - 0.25):
            part.box(
                -0.045, width * 0.58, -0.073, -0.04, z, z + 0.058, "metal", "#403b35"
            )
        shell.add(part, (x + a * math.cos(angle), y + a * math.sin(angle), 0), angle)

    panel(
        plan.intersection(box(-27, -6, 27, 0)), lambda x, y: 8.02 + 0.58 * y, "#8a9b9a"
    )
    panel(
        plan.intersection(box(-27, 0, 27, 6)), lambda x, y: 8.02 - 0.565 * y, "#7f9091"
    )
    shell.tube(
        (-25.73, 0, 8.02), (25.73, 0, 8.02), 0.094, n=8, slot="metal", color="#b0b5ac"
    )
    fitting(0, 4.8, 4.12, -0.35, 3.96, "slider")
    fitting(0, 5.12, 1.25, 5.16, 1.12, "vent")
    fitting(2, 5.14, 4.23, 0.09, 3.91, "slider")
    fitting(2, 5.14, 1.38, 5.31, 1.09, "vent")
    fitting(3, 11, 1.01, 0.16, 2.1, "entry")
    fitting(3, 29, 3.47, -0.04, 3.4, "slider")
    for j in range(36):
        station = 0.78 + 1.42 * j
        shutter(
            1,
            station,
            0.51,
            3.42 if any(abs(station - d) < 1 for d in (3, 16, 29, 42)) else 4.53,
            0.51,
        )
        if abs(station - 11) > 1.23 and abs(station - 29) > 2.4:
            shutter(3, station, 0.46, 4.5, 0.51)
    for j in (3, 16, 29, 42):
        fitting(1, j, 1.13, 3.57, 0.67, "vent")
    m.add(shell, yaw=YAW)
