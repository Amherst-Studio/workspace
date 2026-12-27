"""Cushman Place gabled facility (toa-5669).

MEASURED: Two joined gable sections with a 1.2 m step over the south
approach. The ridge is 10.95 m on the taller part, 9.75 m on the lower
part. A flat rear projection is approximately 8.05 m high.
FOUND: MassGIS 2025 shows a paved south approach, scattered roof vents
and a flat extension at the north gable.
INFERRED: Painted block service elevations. Facility name and use are
unconfirmed. MADE UP: Door and window arrangement. LOOKS UNPROVEN.
"""

import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import flat, runs, slope, square, tile
from old_campus_common import W, bx, face, q, shade, turned, uv, wall


NAME = "cloud_survey_15_toa_5669"
IDS = ["toa-5669"]
GROUND = {0: [0.08, 0.12, 0.06, 0.13, 0.2, 0.23, 0.04], 1: [0.04, 0.01, 0.06, 0.17, 0.0, -0.1, -0.08], 2: [-0.08, -0.42, -0.75, -0.85, -0.89, -0.94, -0.96], 3: [-0.96, -0.86, -0.74, -0.51, -0.27, -0.09, 0.08]}

ANGLE = -16.74
SIDING_SLOT = "block"
SIDING = "#a09c8b"
TRIM = "#b4b4a7"
BASE = "#85867f"
GLASS = "#3a4648"
DOOR = "#565b55"
DOOR_TRIM = "#676c65"
ROOFS = [
    ("south west", (-20, 0, -20, -6.55), (.252, 0, 9.76), "#858e83", "roof_membrane"),
    ("south east", (0, 20, -20, -6.55), (-.253, 0, 9.76), "#899084", "roof_membrane"),
    ("main west", (-20, 0, -20, 20), (.247, 0, 10.95), "#8b9184", "roof_membrane"),
    ("main east", None, (-.248, 0, 10.95), "#909384", "roof_membrane"),
]
OPENINGS = {
    0: [(.15, 1.12, .10, 2.10, "door"), (.78, 1.65, 2.7, 1.0, "window")],
    1: [(.34, 1.55, 1.55, 1.10, "window"), (.63, 1.55, 1.55, 1.10, "window"),
        (.89, 1.06, .08, 2.10, "door")],
    2: [(.18, 1.36, 1.18, 1.27, "window"), (.39, 1.16, .09, 2.10, "entry"),
        (.68, 3.55, .07, 3.24, "door"), (.88, 1.1, 1.45, .92, "window")],
    3: [(.18, 1.11, .10, 2.10, "door"), (.51, 1.72, 1.6, .84, "window"),
        (.77, 2.14, 1.95, .86, "window")],
}
SERVICE = (1, 3)
ROOF_DETAILS = [(4, 11.5, .38, .4, .4, "vent"),
                (4.8, 6.2, .39, .4, .46, "vent"),
                (5, .7, .42, .4, .53, "vent"),
                (4.1, -5.6, .6, .55, .22, "box"),
                (6.0, -11, .91, .68, .23, "box")]


def roof_height(zone, point):
    x, y, z = zone["o"]["plane"]
    return x * point[0] + y * point[1] + z


def build_local(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    edges = [LineString([p, ring[(i + 1) % len(ring)]])
             for i, p in enumerate(ring)]
    ground = slope(ring, GROUND)
    specifications = [(name, [ring[i] for i in bounds] if isinstance(bounds, list) else bounds,
                       coeff[2], {"plane": coeff, "color": color,
                       "slot": slot}) for name, bounds, coeff, color, slot in ROOFS]
    floor = -1.45
    zones = tile(ring, specifications[:-1],
                 (specifications[-1][0], specifications[-1][2], specifications[-1][3]))
    for zone in zones:
        for triangle in constrained_delaunay_triangles(zone["poly"]).geoms:
            flat(mesh, triangle, lambda x, y: roof_height(zone, (x, y)),
                 zone["o"]["slot"], zone["o"]["color"])
            flat(mesh, triangle, floor, "concrete", BASE, up=False)

    for zone, neighbour, start, end in runs(zones):
        z0, z1 = (roof_height(zone, p) for p in (start, end))
        length = math.dist(start, end)
        if neighbour is not None:
            n0, n1 = (roof_height(neighbour, p) for p in (start, end))
            if max(z0 - n0, z1 - n1) < .012:
                continue
            if (z0 - n0) * (z1 - n1) < 0:
                t = (z0 - n0) / ((z0 - n0) - (z1 - n1))
                middle = tuple(x + (y - x) * t for x, y in zip(start, end))
                h = z0 + (z1 - z0) * t
                points = ([(*start, n0), (*middle, h), (*start, z0)] if z0 > n0
                          else [(*middle, h), (*end, n1), (*end, z1)])
            else:
                points = [(*start, n0), (*end, n1)]
                if abs(z1 - n1) > .002:
                    points.append((*end, z1))
                if abs(z0 - n0) > .002:
                    points.append((*start, z0))
            if len(points) >= 3:
                mesh.poly(points, SIDING_SLOT, SIDING)
            continue

        edge_index = min(range(len(edges)), key=lambda i: edges[i].distance(
            LineString([start, end]).interpolate(.5, normalized=True)))
        ref = ring[edge_index]
        direction = ((end[0] - start[0]) / length, (end[1] - start[1]) / length)
        along = sum((start[i] - ref[i]) * direction[i] for i in range(2))
        low = min(z0, z1) - .018
        specs = []
        for position, width, bottom, height, kind in OPENINGS.get(edge_index, ()):
            x = position * edges[edge_index].length - along
            if not width / 2 + .08 < x < length - width / 2 - .08:
                continue
            px, py = (start[i] + direction[i] * x for i in range(2))
            threshold = ground(px, py) + bottom
            if threshold + height > low - .1:
                continue
            glazed = kind == "window"
            frame = TRIM if glazed else DOOR_TRIM
            spec = W(x, width, threshold, threshold + height,
                     bars=(1 if width > .75 else 0, 1 if glazed and height > .9 else 0),
                     depth=.15 if glazed else .13, frame=frame,
                     glass=GLASS if glazed else DOOR, head=None, sill=glazed)
            specs.append((spec, kind))

        def elevation(f, run):
            color = shade(SIDING, (1, .96, .98, .94)[edge_index % 4])
            datum = min(ground(*start), ground(*end)) + .10
            if specs:
                datum = min(datum, min(o["z0"] for o, _ in specs) - .022)
            datum = max(floor + .06, min(datum, low - .1))
            q(f, 0, run, floor, datum, 0, BASE, "concrete")
            wall(f, run, datum, low, color, [o for o, _ in specs], lod, SIDING_SLOT)
            f.poly([(0, 0, low), (run, 0, low), (run, 0, z1), (0, 0, z0)],
                   SIDING_SLOT, color)
            if lod:
                return
            f.poly([(0, -.032, z0 - .14), (run, -.032, z1 - .14),
                    (run, -.032, z1), (0, -.032, z0)], "wood", TRIM)
            for o, kind in specs:
                if kind == "window":
                    continue
                x0, x1, bottom, top = (o[k] for k in ("x0", "x1", "z0", "z1"))
                for x in (x0 + .035, x1 - .081):
                    bx(f, x, x + .046, -.096, -.043, bottom, top - .08,
                       DOOR_TRIM, "wood", "")
                bx(f, x0 + .02, x1 - .02, -.091, -.038, top - .069, top - .01,
                   DOOR_TRIM, "wood", "")
                bx(f, x1 - .23, x1 - .184, -.044, .006, bottom + .93,
                   bottom + 1.04, "#444440", "metal", "")
                bx(f, x0 - .06, x1 + .06, 0, .10, bottom - .085, bottom,
                   BASE, "concrete", "bd")
                if kind == "entry":
                    x = (x0 + x1) / 2
                    bx(f, x - .085, x + .085, .01, .125, top + .09, top + .23,
                       "#4b4b45", "metal", "b")
            if edge_index in SERVICE and run > 3 and abs(along) < .06:
                x = .24
                top = z0 + (z1 - z0) * x / run - .13
                f.tube((x, -.075, max(datum, low - 3.1)), (x, -.075, top),
                       .035, n=6, slot="metal", color=DOOR_TRIM)

        face(mesh, start, end, elevation)

    # The record marks this outline as a deck. Its high scan returns
    # and the uninterrupted cap in the aerial show an enclosed projection.
    x0, x1, y0, y1, top = -8.9, -.8, 16.55, 24.45, 8.04
    mesh.box(x0, x1, y0, y1, floor, top, SIDING_SLOT, SIDING, "fu")
    mesh.box(x0, x1, y0, y1, top, top + .06, "roof_membrane", "#ada494", "d")
    if not lod:
        for u, v, z in [(-7.5, 21.7, .28), (-4.7, 20.8, .36), (-2.8, 22.4, .23)]:
            mesh.box(u-.34, u+.34, v-.38, v+.38, top + .052,
                     top + z, "metal_panel", "#aaa99b", "d")

    if not lod:
        for x, y, width, depth, height, style in ROOF_DETAILS:
            zone = next((z for z in zones if z["poly"].covers(
                LineString([(x, y), (x + .001, y)]))), None)
            if zone is None:
                continue
            z = roof_height(zone, (x, y))
            if style == "vent":
                mesh.tube((x, y, z - .16), (x, y, z + height), width / 2,
                          n=8, slot="metal", color=DOOR_TRIM)
            else:
                mesh.box(x-width/2, x+width/2, y-depth/2, y+depth/2,
                         z-.16, z+height, "metal_panel", TRIM, "d")


build_local.angle = ANGLE
build = turned(build_local)
