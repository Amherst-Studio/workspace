"""Whately survey • yard_barn_and_widened_east_bay"""

import numpy as np
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import split
from mesh import Mesh

NAME = "yard_barn_and_widened_east_bay"
IDS = ["na312-177"]


def build(b, lod, m, pieces):
    angle, datum = -7.25, [-2.575, -1.025]
    cuts = ([9.6], [-0.94, 1.65])
    siding, roofing, wall, batten, trim, door_color = (
        "metal_panel",
        "roof_seam",
        "#96938a",
        "#736c5f",
        "#c4c2b7",
        "#626361",
    )
    eave = 4.26

    def roof(u, v):
        if u > 9.6 and v > 1.65:
            return lambda x, y: 6.94 - 0.236 * y, "#c6c9c7"
        return (
            lambda x, y: 8.24 - 0.655 * abs(y + 0.94),
            "#c3c7c6" if u > 9.6 else "#877e72",
        )

    # Partition the surveyed ring along the measured ridges and junctions.
    t = np.radians(angle)
    axes = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    ring = np.asarray(b["ring"])
    cells = [Polygon(ring @ axes + datum)]
    for axis, stops in enumerate(cuts):
        for stop in stops:
            line = LineString(
                [(stop, -60), (stop, 60)] if axis == 0 else [(-60, stop), (60, stop)]
            )
            cells = [
                part
                for cell in cells
                for part in split(cell, line).geoms
                if part.area > 1e-6
            ]
    edges = {}
    for cell in cells:
        xy = np.array(orient(cell).exterior.coords[:-1])
        plan = (xy - datum) @ axes.T
        z, finish = roof(*cell.representative_point().coords[0])
        points = [(*p, z(*q)) for p, q in zip(plan, xy)]
        for tri in constrained_delaunay_triangles(orient(cell)).geoms:
            face = np.array(orient(tri).exterior.coords[:-1])
            m.poly([(*((q - datum) @ axes.T), z(*q)) for q in face], roofing, finish)
        for a, c in zip(points, points[1:] + points[:1]):
            key = tuple(sorted((tuple(np.round(a[:2], 5)), tuple(np.round(c[:2], 5)))))
            edges.setdefault(key, []).append((a, c))
    for segments in edges.values():
        a, c = segments[0]
        if len(segments) == 1:
            low, high = -1.2, -1.2
            if not lod:
                m.tube(a, c, 0.104, n=6, caps=False, slot="paint", color=trim)
        else:
            d, f = segments[1]
            if a[2] + c[2] < d[2] + f[2]:
                a, c, d, f = d, f, a, c
            low, high = f[2], d[2]
            if max(abs(low - a[2]), abs(high - c[2])) < 0.005:
                continue
            if (a[2] - low) * (c[2] - high) < 0:
                ratio = (a[2] - low) / (a[2] - low + high - c[2])
                mid = np.array(a) + ratio * (np.array(c) - a)
                for end, bottom, sign in ((a, low, 1), (c, high, -1)):
                    tri = [(*end[:2], bottom), mid, end]
                    m.poly(
                        tri if sign * (end[2] - bottom) > 0 else tri[::-1], siding, wall
                    )
                continue
        m.poly([(*a[:2], low), (*c[:2], high), c, a], siding, wall)

    # Entry sills follow the rendered ground at the outer edge of each opening.
    def elevation(edge, base, bays, panels=0):
        a, b = ring[edge], ring[(edge + 1) % len(ring)]
        length = np.linalg.norm(b - a)
        side = Mesh()

        def block(x, width, low, high, out, color, mat="paint", inset=0):
            if (
                out > 0.059
                and low > 0.14
                and out not in (0.075, 0.113, 0.135, 0.154, 0.16, 0.29)
            ):
                inset = 0.06
            side.box(
                x - width / 2,
                x + width / 2,
                -out,
                -inset,
                low,
                high,
                mat,
                color,
                skip="b",
            )

        block(length / 2, length, -1.18, base, 0.035, "#79756b", "concrete")
        if not lod:
            for x in (0.19, length - 0.19):
                block(x, 0.15, base + 0.009, eave, 0.075, trim)
            if panels:
                for x in np.linspace(0.36, length - 0.36, panels):
                    if any(abs(x - q[0]) < q[1] / 2 + 0.2 for q in bays):
                        continue
                    block(x, 0.042, base + 0.018, eave - 0.12, 0.029, batten, "wood")
        for x, w, sill, h, kind in bays:
            head = sill + h
            door = kind != "sash"
            block(
                x,
                w,
                sill,
                head,
                0.059,
                door_color if door else "#344553",
                "wood" if door else "glass",
            )
            if lod:
                continue
            for j in (-1, 1):
                block(
                    x + j * (w / 2 + 0.05),
                    0.10,
                    sill - 0.012,
                    head - 0.005,
                    0.113,
                    trim,
                )
            block(x, w + 0.24, head + 0.005, head + 0.13, 0.135, trim)
            if kind == "slide":
                block(x, w + 0.78, head + 0.14, head + 0.23, 0.16, "#474741", "metal")
                block(x, 0.045, sill + 0.01, head - 0.01, 0.085, "#292824")
                for j in (-1, 1):
                    block(
                        x + j * 0.10,
                        0.035,
                        sill + 0.9,
                        sill + 1.24,
                        0.118,
                        "#aaa596",
                        "metal",
                    )
                    for z in (0.21, h - 0.2):
                        block(
                            x + j * w / 4,
                            w / 2 - 0.1,
                            sill + z,
                            sill + z + 0.105,
                            0.09,
                            trim,
                        )
            elif door:
                block(
                    x, w + 0.44, sill - 0.26, sill - 0.005, 0.46, "#88877e", "concrete"
                )
                block(x, w * 0.61, head - 0.9, head - 0.18, 0.078, "#344753", "glass")
                block(x, w * 0.67, sill + 0.16, sill + 0.79, 0.073, batten)
                block(
                    x + w * 0.37,
                    0.052,
                    sill + 0.91,
                    sill + 1.08,
                    0.126,
                    "#bdad83",
                    "metal",
                )
                block(x, w + 0.46, head + 0.14, head + 0.21, 0.29, batten, "metal")
            else:
                block(x, w + 0.29, sill - 0.09, sill - 0.005, 0.154, trim)
                block(x, 0.043, sill + 0.014, head - 0.014, 0.08, trim)
                block(
                    x, w - 0.016, sill + h * 0.49, sill + h * 0.49 + 0.054, 0.094, trim
                )
        m.add(side, (*a, 0), np.arctan2(*(b - a)[::-1]))

    elevation(
        0,
        0.085,
        [
            (4.0, 3.8, 0.08, 3.9, "slide"),
            (11.0, 3.8, -0.09, 3.9, "slide"),
            (17.0, 0.68, 2.86, 0.54, "sash"),
            (21.0, 0.68, 2.86, 0.54, "sash"),
            (26.0, 3.8, -0.29, 3.9, "slide"),
            (31.0, 1.06, -0.33, 2.12, "entry"),
            (34.0, 0.95, 0.92, 1.31, "sash"),
            (37.0, 0.95, 0.92, 1.31, "sash"),
        ],
        int(np.linalg.norm(ring[0] - ring[1]) / 0.52),
    )
    elevation(
        1,
        0.085,
        [(5.25, 3.8, -0.68, 3.9, "slide"), (5.25, 1.7, 5.2, 1.18, "sash")],
        int(np.linalg.norm(ring[1] - ring[2]) / 0.52),
    )
    elevation(
        2,
        0.085,
        [
            (3.0, 1.06, -0.7, 2.12, "entry"),
            (6.0, 0.95, 0.92, 1.31, "sash"),
            (11.0, 0.68, 2.86, 0.54, "sash"),
            (18.0, 0.68, 2.86, 0.54, "sash"),
            (24.0, 3.8, -0.44, 3.9, "slide"),
            (31.0, 3.8, -0.38, 3.9, "slide"),
            (37.0, 0.95, 0.92, 1.31, "sash"),
            (43.0, 4.7, -0.21, 4.0, "slide"),
            (50.0, 4.7, -0.13, 4.0, "slide"),
        ],
        int(np.linalg.norm(ring[2] - ring[3]) / 0.52),
    )
    elevation(
        3,
        0.085,
        [
            (5.4, 4.8, 0.1, 4.2, "slide"),
            (5.4, 1.3, 5.0, 0.97, "sash"),
            (11.3, 1.06, 0.23, 2.12, "entry"),
        ],
        int(np.linalg.norm(ring[3] - ring[4]) / 0.52),
    )
    elevation(
        4,
        0.085,
        [
            (3.0, 0.95, 0.92, 1.31, "sash"),
            (6.0, 0.95, 0.92, 1.31, "sash"),
            (10.0, 1.06, 0.12, 2.12, "entry"),
            (13.0, 0.95, 0.92, 1.31, "sash"),
        ],
        int(np.linalg.norm(ring[4] - ring[5]) / 0.52),
    )
    elevation(
        5,
        0.085,
        [(1.6, 0.68, 2.86, 0.54, "sash")],
        int(np.linalg.norm(ring[5] - ring[0]) / 0.52),
    )
