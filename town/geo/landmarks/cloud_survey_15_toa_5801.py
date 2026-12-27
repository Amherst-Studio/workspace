"""Ruxton Way service-yard building (toa-5801).

MEASURED: Two low decks border a transverse gable. From the scan the
decks sit near 5.1 m, the central ridge near 7.7 m and an east lean-to
at the south end near 3.5 m. FOUND: MassGIS 2025 shows those contrasting
roofs and a service yard on the west side.
INFERRED: Work bays and block service walls from the town-use record
and yard layout. Exact facility use unverified. MADE UP: Bay count,
wall finishes and door hardware. LOOKS UNPROVEN.
"""

import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import flat, runs, slope, square, tile
from old_campus_common import W, bx, face, q, shade, turned, uv, wall


NAME = "cloud_survey_15_toa_5801"
IDS = ["toa-5801"]
GROUND = {0: [-0.78, -0.63, -0.51, -0.28, -0.12], 1: [-0.12, -0.2], 2: [-0.2, 0.24], 3: [0.24, 0.19, -0.19], 4: [-0.19, -0.67, -0.78, -0.87, -0.89, -0.97, -1.01], 5: [-1.01, -0.87, -0.78]}

ANGLE = 16.47
SIDING_SLOT = "block"
SIDING = "#a29f91"
TRIM = "#b8b6a6"
BASE = "#818079"
GLASS = "#3d4648"
DOOR = "#726e5e"
DOOR_TRIM = "#62645c"
ROOFS = [
    ("low south east lean-to", (4.48, 15, -20, -4.45), (-.072, 0, 3.87), "#b0b5ad", "roof_seam"),
    ("north deck", (-15, 15, 6.4, 22), (0, .003, 5.12), "#626b69", "roof_membrane"),
    ("north gable slope", (-15, 15, .8, 6.4), (0, -.446, 8.02), "#b1b8ae", "roof_seam"),
    ("south gable slope", (-15, 15, -4.45, .8), (0, .482, 7.277), "#bac0b8", "roof_seam"),
    ("south deck", None, (0, 0, 5.13), "#656d69", "roof_membrane"),
]
OPENINGS = {
    0: [(.18, .82, 1.2, .75, "window"), (.48, 1.06, .06, 2.10, "door"),
        (.77, 1.42, 1.85, .78, "window")],
    2: [(.49, 1.65, 1.67, 1.10, "window")],
    3: [(.22, 1.02, .08, 2.10, "door"), (.66, 1.94, 1.23, 1.1, "window")],
    4: [(.18, 1.02, .08, 2.10, "entry"), (.584, 3.4, .07, 3.2, "door"),
        (.77, 3.15, .07, 3.05, "door")],
    5: [(.22, 1.15, .08, 2.10, "door"), (.61, 1.48, 1.35, .95, "window")],
}
SERVICE = (0, 3, 4)
ROOF_DETAILS = [(-3.9, 12.5, .28, .3, .23, "vent"),
                (-2.2, -12.1, .37, .3, .32, "vent")]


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
                if x1 - x0 > 2.4:
                    level = bottom + .36
                    while level < top - .21:
                        q(f, x0 + .084, x1 - .088, level, level + .025,
                          -.091, DOOR_TRIM, "metal_panel")
                        level += .36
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
