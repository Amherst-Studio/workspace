"""High Point Drive long shed, Cushman (toa-5700).

MEASURED: 6.92-degree alignment, 8.4 m ridge, 0.42:1 roof pitch and low
east annex, from the point cloud. Tall northern returns are tree cover.
FOUND: MassGIS 2025 shows faded light south panels and green north
panels, east projections, and an open approach south of the shed.
INFERRED: Long utility shed exterior, with metal panels and broad doors.
MADE UP: Opening sizes, wall finish and trim. LOOKS UNPROVEN.
"""

import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import flat, runs, slope, tile
from old_campus_common import W, bx, face, q, shade, turned, uv, wall


NAME = "cloud_survey_15_toa_5700"
IDS = ["toa-5700"]
GROUND = {0: [-0.44, -0.16, -0.15, -0.13, -0.16, -0.1, 0.08, -0.09, -0.21], 1: [-0.21, -0.21], 2: [-0.21, -0.38], 3: [-0.38, -0.16], 4: [-0.16, -0.24], 5: [-0.24, -0.27], 6: [-0.27, -0.08], 7: [-0.08, -0.24], 8: [-0.24, -0.1, -0.03, 0.05, 0.14, 0.12, 0.07, 0.0, -0.23], 9: [-0.23, -0.28, -0.36, -0.44]}

ANGLE = 6.92
SIDING_SLOT = "metal_panel"
SIDING = "#737d70"
TRIM = "#b9bcb0"
BASE = "#85847a"
GLASS = "#424d50"
DOOR = "#5c695f"
DOOR_TRIM = "#737b6d"
ROOFS = [
    ("east annex", [2, 3, 4, 5, 6, 7], (0, 0, 2.70), "#7a927e", "roof_seam"),
    ("bright south", (-30, 30, -20, -.05), (0, .411, 8.37), "#d4ddd2", "roof_seam"),
    ("green north", None, (0, -.350, 8.36), "#a1ae92", "roof_seam"),
]
OPENINGS = {
    0: [(.12, 1.05, .07, 2.10, "entry"), (.27, 1.80, 1.15, .95, "window"),
        (.46, 1.80, 1.15, .95, "window"), (.65, 1.80, 1.15, .95, "window"),
        (.83, 3.60, .06, 3.08, "door")],
    3: [(.50, 1.03, .03, 2.10, "door")],
    8: [(.15, 1.3, 1.5, .75, "window"), (.36, 1.3, 1.5, .75, "window"),
        (.56, 1.3, 1.5, .75, "window"), (.80, 1.1, .06, 2.10, "door")],
    9: [(.31, 2.8, .06, 2.75, "door"), (.76, 1.0, 2.4, .75, "window")],
}
SERVICE = (0, 8, 9)
ROOF_DETAILS = []


def roof_height(zone, point):
    x, y, z = zone["o"]["plane"]
    return x * point[0] + y * point[1] + z


def build_local(mesh, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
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
