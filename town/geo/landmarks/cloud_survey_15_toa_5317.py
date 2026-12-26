"""Morgan Circle 1970 ranch (toa-5317).

MEASURED: Two offset pitched ranges and the low downhill grade. The
scan separates the west ridge at 5.0 m and the east ridge at 5.4 m.
FOUND: MassGIS 2025 shows the west-end drive and connected gables,
including a small roof stack near the junction. The record maps a
short stair on the north wall of the lower range.
INFERRED: Horizontal siding, west garage and recessed domestic windows.
MADE UP: Exact openings, wall colors and trim. LOOKS UNPROVEN.
"""

import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import runs, slope, square, tile
from old_campus_common import W, bx, face, offset, q, shade, turned, uv, wall


NAME = "cloud_survey_15_toa_5317"
IDS = ["toa-5317"]
GROUND = {0: [-2.26, -1.99, -1.02, -0.65], 1: [-0.65, 0.17], 2: [0.17, 0.1, -0.23], 3: [-0.23, 0.02, 0.04], 4: [0.04, -0.04], 5: [-0.04, 0.09], 6: [0.09, 0.14, 0.07, -0.2, -0.72], 7: [-0.72, -1.47, -2.26]}

ANGLE = -15.37
OVERHANG = .34
SEAT = {"toa-5317": .91}
SIDING_SLOT = "clapboard"
SIDING = "#b3aa92"
TRIM = "#d0c9b9"
BASE = "#8a8377"
GLASS = "#434e4e"
DOOR = "#726e55"
DOOR_TRIM = "#a7a18d"
ROOFS = [
    ("west south", (-25, -3.51, -14, -2.85), (0, .407, 6.185), "#827568", "roof_asphalt"),
    ("west north", (-25, -3.51, -2.85, 14), (0, -.399, 3.888), "#746c62", "roof_asphalt"),
    ("east south", (-3.51, 25, -14, 1.75), (0, .423, 4.607), "#8f7f72", "roof_asphalt"),
    ("east north", None, (0, -.418, 6.079), "#84796d", "roof_asphalt"),
]
OPENINGS = {
    0: [(.19, 1.42, 2.38, 1.05, "window"), (.43, 2.08, 1.74, 1.28, "window"),
        (.71, 1.38, 1.20, 1.21, "window"), (.90, .73, 1.15, .82, "window")],
    2: [(.43, 1.05, .22, 2.10, "entry"), (.81, 1.27, 1.04, 1.23, "window")],
    3: [(.24, 1.12, 1.10, .92, "window"), (.74, 2.68, .07, 2.15, "door")],
    4: [(.37, 1.30, 1.10, 1.19, "window"), (.79, .85, 1.17, .91, "window")],
    6: [(.06, 1.04, .07, 2.10, "door"), (.39, 2.15, .90, 1.31, "window"),
        (.70, 1.49, .97, 1.28, "window"), (.88, 1.23, 1.06, 1.18, "window")],
    7: [(.24, .92, 1.38, 1.06, "window"), (.73, 1.43, 2.27, 1.23, "window")],
}
SERVICE = (0, 3, 6)
ROOF_DETAILS = [(-3.0, -.55, .65, .54, .62, "chimney")]


def roof_height(zone, point):
    x, y, z = zone["o"]["plane"]
    return x * point[0] + y * point[1] + z


def eave(mesh, zone, ring, outer, index, a, b, za, zb, junctions):
    """Extend the roof plane over the wall and close its fascia and soffit."""
    p, q = ring[index], ring[(index + 1) % len(ring)]
    op, oq = outer[index], outer[(index + 1) % len(ring)]
    edge = (q[0] - p[0], q[1] - p[1])
    scale = edge[0] ** 2 + edge[1] ** 2

    def project(point):
        t = sum((point[i] - p[i]) * edge[i] for i in range(2)) / scale
        return tuple(op[i] + (oq[i] - op[i]) * t for i in range(2))

    ao, bo = project(a), project(b)
    ah, bh = (roof_height(zone, x) for x in (ao, bo))
    opts = zone["o"]
    mesh.poly([(*a, za), (*ao, ah), (*bo, bh), (*b, zb)], opts["slot"], opts["color"])
    mesh.poly([(*ao, ah - .14), (*bo, bh - .14), (*bo, bh), (*ao, ah)],
              "wood", TRIM)
    mesh.poly([(*a, za - .10), (*b, zb - .10), (*bo, bh - .14), (*ao, ah - .14)],
              "wood", TRIM)
    for point, outside, inside_h, outside_h, ending in [
        (a, ao, za, ah, False), (b, bo, zb, bh, True)
    ]:
        key = (round(point[0], 2), round(point[1], 2))
        previous = junctions.pop(key, None)
        if previous is None:
            junctions[key] = (inside_h, outside_h, ending)
            continue
        other_i, other_o, other_end = previous
        if abs(inside_h - other_i) < .13 and abs(outside_h - other_o) < .13:
            continue
        if inside_h + outside_h < other_i + other_o:
            inside_h, other_i = other_i, inside_h
            outside_h, other_o = other_o, outside_h
            ending = other_end
        panel = [(*outside, other_o - .14), (*point, other_i - .10),
                 (*point, inside_h), (*outside, outside_h)]
        mesh.poly(panel if ending else panel[::-1], "wood", TRIM)


def build_local(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    edges = [LineString([p, ring[(i + 1) % len(ring)]])
             for i, p in enumerate(ring)]
    ground = slope(ring, GROUND)
    outer = offset(ring, OVERHANG)
    junctions = {}
    specifications = [(name, [ring[i] for i in bounds] if isinstance(bounds, list) else bounds,
                       coeff[2], {"plane": coeff, "color": color,
                       "slot": slot}) for name, bounds, coeff, color, slot in ROOFS]
    floor = -1.45
    zones = tile(ring, specifications[:-1],
                 (specifications[-1][0], specifications[-1][2], specifications[-1][3]))
    for zone in zones:
        for triangle in constrained_delaunay_triangles(zone["poly"]).geoms:
            corners = list(orient(triangle, sign=1).exterior.coords)[:-1]
            mesh.poly([(*point, roof_height(zone, point)) for point in corners],
                      zone["o"]["slot"], zone["o"]["color"])
            mesh.poly([(*point, floor) for point in reversed(corners)], "concrete", BASE)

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
        eave(mesh, zone, ring, outer, edge_index, start, end, z0, z1, junctions)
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
                     bars=(1 if width > 1.55 else 0, 1 if glazed and height > .9 else 0),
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
            for o, kind in specs:
                x0, x1, bottom, top = (o[k] for k in ("x0", "x1", "z0", "z1"))
                if kind == "window":
                    for a, b in ((x0 - .065, x0 + .036), (x1 - .036, x1 + .065)):
                        bx(f, a, b, .007, .058, bottom + .015, top + .036,
                           TRIM, "wood", "b")
                    bx(f, x0 - .066, x1 + .066, .009, .066, top + .042,
                       top + .14, TRIM, "wood", "b")
                    continue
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
                    bx(f, x0 - .18, x1 + .18, .10, .58, bottom - .28,
                       bottom - .015, BASE, "concrete", "bd")
                    bx(f, x0 - .22, x1 + .22, .58, .87, bottom - .34,
                       bottom - .14, BASE, "concrete", "bd")
                    x = (x0 + x1) / 2
                    bx(f, x - .085, x + .085, .01, .125, top + .09, top + .23,
                       "#4b4b45", "metal", "b")
                    if top + .42 < low:
                        a, b = x0 - .24, x1 + .24
                        f.poly([(a, -.52, top + .25), (b, -.52, top + .25),
                                (b, 0, top + .38), (a, 0, top + .38)],
                               "roof_asphalt", "#746b60")
                        bx(f, a, b, .51, .56, top + .13, top + .25, TRIM, "wood", "b")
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
            elif style == "chimney":
                mesh.box(x-width/2, x+width/2, y-depth/2, y+depth/2,
                         z-.28, z+height, "brick", "#856d5e", "du")
                mesh.box(x-width/2-.06, x+width/2+.06, y-depth/2-.06,
                         y+depth/2+.06, z+height, z+height+.08, "stone", BASE, "")
            else:
                mesh.box(x-width/2, x+width/2, y-depth/2, y+depth/2,
                         z-.16, z+height, "metal_panel", TRIM, "d")


build_local.angle = ANGLE
build = turned(build_local)
