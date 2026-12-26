"""Bridge Street connected residence in Cushman (toa-5645).

MEASURED: Three gable ranges, with the east ridge near 8.9 m and the
two lower roofs near 5.5 m. The ground profile and steps align with the
south yard.
FOUND: MassGIS 2025 shows a pale east roof, two south-facing solar
arrays and yard steps. A nearby historic inventory point has a
different year from the game record.
INFERRED: Traditional horizontal siding and simple double-hung sash.
MADE UP: Wall colors, opening placement and trim. LOOKS UNPROVEN.
"""

import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import flat, runs, slope, square, tile
from old_campus_common import W, bx, face, offset, q, shade, turned, uv, wall


NAME = "cloud_survey_15_toa_5645"
IDS = ["toa-5645"]
GROUND = {0: [-0.16, -0.08, 0.03, 0.09, 0.06, -0.03, -0.12, -0.25], 1: [-0.25, -0.36], 2: [-0.36, -0.29, -0.2, -0.16, -0.16, 0.02, -0.04, -0.15], 3: [-0.15, -0.16]}

ANGLE = -7.14
OVERHANG = .34
SIDING_SLOT = "clapboard"
SIDING = "#b7b4a7"
TRIM = "#dcd7c8"
BASE = "#827b70"
GLASS = "#485459"
DOOR = "#5d6655"
DOOR_TRIM = "#a8ac9d"
ROOFS = [
    ("low west south", (-23, -5.60, -12, .18), (0, .486, 5.47), "#696c69", "roof_asphalt"),
    ("low west north", (-23, -5.60, .18, 12), (0, -.61, 5.667), "#6b6d68", "roof_asphalt"),
    ("middle south", (-5.60, 7.2, -12, 2.12), (0, .463, 4.61), "#8d9084", "roof_asphalt"),
    ("middle north", (-5.60, 7.2, 2.12, 12), (0, -.91, 7.521), "#6e6e67", "roof_asphalt"),
    ("east south", (7.2, 24, -12, .42), (0, .497, 8.675), "#dbddd4", "roof_seam"),
    ("east north", None, (0, -.556, 9.117), "#dadcd4", "roof_seam"),
]
OPENINGS = {
    0: [(.16, 1.05, 3.52, 1.27, "window"), (.24, 1.02, 1.11, 1.26, "window"),
        (.37, 1.05, 1.12, 1.2, "window"), (.48, 1.04, .16, 2.10, "door"),
        (.60, 1.01, 1.09, 1.04, "window"), (.81, 1.20, 1.10, 1.19, "window")],
    1: [(.22, 1.05, 1.12, 1.25, "window"), (.72, 1.24, .12, 2.10, "door")],
    2: [(.14, 1.31, 1.11, 1.18, "window"), (.28, 1.06, .23, 2.10, "entry"),
        (.47, 1.72, 1.03, 1.17, "window"), (.64, .94, 1.14, 1.22, "window"),
        (.81, 1.08, .28, 2.10, "entry"), (.94, 1.04, 1.12, 1.32, "window"),
        (.79, 1.06, 3.49, 1.24, "window"), (.94, 1.05, 3.51, 1.24, "window")],
    3: [(.19, 1.0, 1.09, 1.20, "window"), (.72, 1.03, 1.08, 1.23, "window"),
        (.24, 1.0, 3.72, 1.25, "window"), (.75, 1.04, 3.73, 1.23, "window")],
}
SERVICE = (0, 1, 3)
ROOF_DETAILS = [(1.8, 1.5, .55, .47, .52, "chimney"),
                (12.9, .27, .56, .53, .65, "chimney")]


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


    # Two separate arrays on the observed south roof slopes.
    for area, origin, nx, ny, w, h in [
        (0, (-17.0, -3.93), 6, 3, 1.65, 1.06),
        (2, (-5.25, -3.80), 2, 4, 1.60, 1.16),
    ]:
        plane = ROOFS[area][2]
        x0, y0 = origin

        def module(x, y, width, height):
            corners = [(x, y), (x+width, y), (x+width, y+height), (x, y+height)]
            glass = [(u, v, plane[0]*u + plane[1]*v + plane[2] + .085)
                     for u, v in corners]
            mesh.poly(glass, "metal_panel", "#536877")
            if not lod:
                for a, b in zip(glass, glass[1:] + glass[:1]):
                    mesh.poly([(*a[:2], a[2]-.055), (*b[:2], b[2]-.055), b, a],
                              "metal", "#8b9799")

        if lod:
            module(x0, y0, nx*w-.06, ny*h-.07)
        else:
            for ix in range(nx):
                for iy in range(ny):
                    module(x0 + ix*w, y0 + iy*h, w-.06, h-.07)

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
