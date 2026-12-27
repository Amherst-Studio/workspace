"""Sunderland survey • offset_gables_and_west_return"""

import numpy as np
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import split
from mesh import Mesh

NAME = "offset_gables_and_west_return"
IDS = ["na312-115"]


def build(b, lod, m, pieces):
    angle, datum = 72, [0, 0]
    cuts = ([-3.4, 4.8, 7.6, 10.57], [-6.7, -2, -3.65, 1.85, 4.2])
    siding, roofing, wall, batten, trim, door_color = (
        "clapboard",
        "roof_asphalt",
        "#c1b7a2",
        "#78594d",
        "#dbd4c1",
        "#6c4940",
    )
    eave = 2.53

    def roof(u, v):
        if u < -3.4 and v < -2:
            return (
                lambda x, y: 7.16 + min(0.82 * (y + 6.7), -0.31 * (y + 6.7)),
                "#79685c",
            )
        if u < 4.8:
            return lambda x, y: 5.13 - 0.495 * abs(y + 3.65), "#716357"
        if v > 4.2 and u < 10.57:
            return lambda x, y: 4.69 - 0.63 * abs(x - 7.6), "#756454"
        return lambda x, y: 5.55 - 0.65 * abs(y - 1.85), "#847365"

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
    def elevation(edge, base, bays):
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
            if door:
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
            (1.6, 0.95, 0.92, 1.31, "sash"),
            (4.3, 1.06, 0.12, 2.12, "entry"),
            (7.6, 0.95, 0.92, 1.31, "sash"),
            (9.6, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(
        1, 0.085, [(2.0, 0.95, 0.92, 1.31, "sash"), (5.6, 0.95, 0.92, 1.31, "sash")]
    )
    elevation(2, 0.085, [(2.0, 0.95, 0.92, 1.31, "sash")])
    elevation(3, 0.085, [(2.2, 0.95, 0.92, 1.31, "sash")])
    elevation(
        4, 0.085, [(1.4, 0.95, 0.92, 1.31, "sash"), (3.6, 0.95, 0.92, 1.31, "sash")]
    )
    elevation(
        5,
        0.085,
        [
            (1.3, 1.06, -0.19, 2.12, "entry"),
            (4.0, 0.95, 0.92, 1.31, "sash"),
            (7.0, 0.95, 0.92, 1.31, "sash"),
            (8.7, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(
        6,
        0.085,
        [
            (2.2, 0.95, 0.92, 1.31, "sash"),
            (6.0, 1.06, 0.12, 2.12, "entry"),
            (9.0, 0.95, 0.92, 1.31, "sash"),
            (12.5, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(7, 0.085, [])
    elevation(8, 0.085, [(2.0, 0.95, 0.92, 1.31, "sash")])
    elevation(
        9,
        0.085,
        [
            (1.5, 0.95, 0.92, 1.31, "sash"),
            (4.0, 0.95, 0.92, 1.31, "sash"),
            (7.0, 0.95, 0.92, 1.31, "sash"),
            (4.0, 0.86, 3.45, 0.86, "sash"),
            (6.8, 0.86, 3.45, 0.86, "sash"),
        ],
    )
    elevation(
        10,
        0.085,
        [
            (2.0, 0.95, 0.92, 1.31, "sash"),
            (5.0, 0.95, 0.92, 1.31, "sash"),
            (8.0, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(11, 0.085, [(1.65, 0.95, 0.92, 1.31, "sash")])
    elevation(
        12, 0.085, [(1.6, 0.95, 0.92, 1.31, "sash"), (4.5, 0.95, 0.92, 1.31, "sash")]
    )
    elevation(13, 0.085, [(2.4, 0.95, 0.92, 1.31, "sash")])
