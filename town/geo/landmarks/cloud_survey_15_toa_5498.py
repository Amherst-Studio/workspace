"""Puffer Circle contemporary residence (toa-5498).

MEASURED: Low main gable, raised hipped end and projecting east range.
The scan's clean roof returns top out around 7.8 m. Much taller returns
at the south and east edge are branches.
FOUND: MassGIS 2025 confirms the pale roofing, hip and stepped plan,
and the street approach from the west.
INFERRED: Board siding and contrasting trim based on the 1966
contemporary record. MADE UP: Exterior window rhythm and door details.
LOOKS UNPROVEN.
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


NAME = "cloud_survey_15_toa_5498"
IDS = ["toa-5498"]
GROUND = {0: [-0.43, -0.03], 1: [-0.03, -0.27], 2: [-0.27, -0.31], 3: [-0.31, -0.29], 4: [-0.29, -0.26], 5: [-0.26, -0.22], 6: [-0.22, -0.2], 7: [-0.2, -0.14], 8: [-0.14, -0.07], 9: [-0.07, -0.01], 10: [-0.01, -0.16], 11: [-0.16, -0.15], 12: [-0.15, -0.07], 13: [-0.07, -0.19, 0.05, -0.16, -0.41], 14: [-0.41, -0.37, -0.43]}

ANGLE = 24.12
OVERHANG = .35
SIDING_SLOT = "board_batten"
SIDING = "#827c68"
TRIM = "#d2c9af"
BASE = "#827a70"
GLASS = "#3d4a49"
DOOR = "#5a665e"
DOOR_TRIM = "#b6af97"
ROOFS = [('east range 1',
  [(0.18, -8.41), (5.242424, -8.41), (5.242424, -1.16), (0.18, -1.16)],
  (0.35, 0, 5.84),
  '#b9bab1',
  'roof_asphalt'),
 ('east range 2',
  [(5.242424, -8.41), (16, -8.41), (16, -1.16), (5.242424, -1.16)],
  (-0.31, 0, 9.3),
  '#b9bab1',
  'roof_asphalt'),
 ('end hip 1',
  [(-17, 9.17), (-2.947368, 9.17), (-2.947368, 15.147691), (-11.507463, 21.0), (-17, 21)],
  (0.67, 0, 9.7),
  '#bcbdb3',
  'roof_asphalt'),
 ('end hip 2',
  [(-2.947368, 9.17), (16, 9.17), (16, 21), (5.742424, 21.0), (-2.947368, 15.147691)],
  (-0.66, 0, 5.78),
  '#bcbdb3',
  'roof_asphalt'),
 ('end hip 3',
  [(5.742424, 21.0), (-11.507463, 21.0), (-2.947368, 15.147691)],
  (0, -0.98, 22.57),
  '#bcbdb3',
  'roof_asphalt'),
 ('low west slope', (-17, -0.65, -19, 21), (0.284, 0, 4.617), '#c1c2b9', 'roof_asphalt'),
 ('low east slope', None, (-0.268, 0, 4.258), '#c1c2b9', 'roof_asphalt')]
OPENINGS = {
    0: [(.47, 1.74, 1.17, 1.08, "window")],
    2: [(.25, 1.38, 1.18, 1.08, "window"), (.72, 2.18, 2.96, 1.15, "window")],
    4: [(.45, 1.03, .08, 2.10, "door"), (.79, 1.13, 1.13, 1.14, "window")],
    9: [(.49, 1.21, 1.34, 1.27, "window")],
    10: [(.25, 1.16, 1.25, 1.10, "window"), (.70, 1.62, 2.45, 1.22, "window")],
    11: [(.26, 1.32, 1.44, 1.19, "window"), (.63, 1.61, 1.02, 1.23, "window")],
    13: [(.25, 1.05, .22, 2.10, "entry"), (.41, 2.4, .93, 1.28, "window"),
         (.67, 1.54, 1.02, 1.17, "window"), (.87, .97, 1.08, 1.05, "window")],
    14: [(.24, 1.34, 1.06, 1.13, "window"), (.71, 1.07, .13, 2.10, "door")],
}
SERVICE = (4, 11, 13)
ROOF_DETAILS = [(-2.5, 13.9, .40, .38, .29, "vent")]


def roof_height(zone, point):
    x, y, z = zone["o"]["plane"]
    return x * point[0] + y * point[1] + z


def eave(mesh, zone, ring, outer, index, a, b, za, zb, junctions, transitions):
    """Extend the roof plane over the wall and close its fascia and soffit."""
    p, q = ring[index], ring[(index + 1) % len(ring)]
    op, oq = outer[index], outer[(index + 1) % len(ring)]
    edge = (q[0] - p[0], q[1] - p[1])
    scale = edge[0] ** 2 + edge[1] ** 2

    def project(point):
        t = sum((point[i] - p[i]) * edge[i] for i in range(2)) / scale
        delta = tuple(oq[i] - op[i] for i in range(2))
        out = tuple(op[i] + delta[i] * t for i in range(2))
        key = (index, round(point[0], 2), round(point[1], 2))
        for other in transitions[key]:
            if other is zone or abs(roof_height(other, point) - roof_height(zone, point)) > .035:
                continue
            slope_delta = sum((zone["o"]["plane"][i] - other["o"]["plane"][i]) *
                              delta[i] for i in range(2))
            if abs(slope_delta) < .01:
                continue
            shift = (roof_height(other, out) - roof_height(zone, out)) / slope_delta
            if abs(shift) * math.dist(op, oq) < .5:
                return tuple(out[i] + shift * delta[i] for i in range(2))
        return out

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
    specifications = [(name, [ring[i] for i in bounds] if isinstance(bounds, list) and isinstance(bounds[0], int) else bounds,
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

    def closest_edge(a, b):
        midpoint = LineString([a, b]).interpolate(.5, normalized=True)
        return min(range(len(edges)), key=lambda i: edges[i].distance(midpoint))

    wall_runs = runs(zones)
    transitions = {}
    for zone, neighbour, start, end in wall_runs:
        if neighbour is None:
            index = closest_edge(start, end)
            for x, y in (start, end):
                transitions.setdefault((index, round(x, 2), round(y, 2)), []).append(zone)

    for zone, neighbour, start, end in wall_runs:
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

        edge_index = closest_edge(start, end)
        eave(mesh, zone, ring, outer, edge_index, start, end, z0, z1, junctions, transitions)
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
