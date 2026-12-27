"""Sunderland survey • silver_west_wing_and_cross_link"""

import numpy as np
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.geometry.polygon import orient
from shapely.ops import split
from mesh import Mesh

NAME = "silver_west_wing_and_cross_link"
IDS = ["na312-123"]


def build(b, lod, m, pieces):
    angle, datum = -15, [0, 0]
    cuts = ([-12.7, -7.95, -4.2, 1.4, 2.45, 7.04, 11.8], [0.2, 3.21, 6.3])
    siding, roofing, wall, batten, trim, door_color = (
        "clapboard",
        "roof_seam",
        "#b4ada0",
        "#61574f",
        "#d6d0bd",
        "#394f50",
    )
    eave = 2.06

    def roof(u, v):
        if u < -12.7 and v < 6.3 or -4.2 < u < 2.45 and (v > 0.2 or u < 1.4):
            return (
                lambda x, y: (4.15 if x < -12 else 4.79) - 0.52 * abs(y - 3.21),
                "#828882",
            )
        if u < -4.2:
            return lambda x, y: 8.35 - 0.58 * abs(x + 7.95), "#bcbebc"
        if u > 11.8:
            return lambda x, y: 3.52 - 0.07 * x, "#838680"
        return lambda x, y: 6.56 - 0.626 * abs(x - 7.04), "#636967"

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

    elevation(0, 0.085, [])
    elevation(
        1,
        0.085,
        [
            (2.0, 0.95, 0.92, 1.31, "sash"),
            (4.5, 0.95, 0.92, 1.31, "sash"),
            (8.0, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(2, 0.085, [])
    elevation(
        3, 0.085, [(2.0, 0.95, 0.92, 1.31, "sash"), (5.5, 0.95, 0.92, 1.31, "sash")]
    )
    elevation(4, 0.085, [])
    elevation(
        5,
        0.085,
        [
            (1.6, 0.95, 0.92, 1.31, "sash"),
            (4.7, 0.95, 0.92, 1.31, "sash"),
            (6.4, 0.95, 0.92, 1.31, "sash"),
            (4.7, 0.86, 3.45, 0.86, "sash"),
            (6.4, 0.86, 3.45, 0.86, "sash"),
        ],
    )
    elevation(
        6,
        0.085,
        [
            (2.0, 1.06, 0.12, 2.12, "entry"),
            (4.1, 0.95, 0.92, 1.31, "sash"),
            (6.6, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(
        7,
        0.085,
        [
            (2.0, 0.95, 0.92, 1.31, "sash"),
            (4.6, 0.95, 0.92, 1.31, "sash"),
            (4.6, 0.86, 3.45, 0.86, "sash"),
            (7.5, 0.95, 0.92, 1.31, "sash"),
            (7.5, 0.86, 3.45, 0.86, "sash"),
            (11.0, 1.06, 0.12, 2.12, "entry"),
            (14.0, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(
        8, 0.085, [(2.1, 0.95, 0.92, 1.31, "sash"), (6.0, 0.95, 0.92, 1.31, "sash")]
    )
    elevation(
        9,
        0.085,
        [
            (4.0, 3.5, 0.11, 2.55, "slide"),
            (8.0, 1.06, 0.12, 2.12, "entry"),
            (11.0, 0.95, 0.92, 1.31, "sash"),
        ],
    )
    elevation(10, 0.085, [])
    elevation(11, 0.085, [])
    elevation(12, 0.085, [(2.3, 0.95, 0.92, 1.31, "sash")])
    elevation(13, 0.085, [])
