"""Cape-style house off Flat Hills Road.

MEASURED: Town footprint, local ground and scan roof planes.
FOUND: MassGIS 2025 aerial shows the steep main and northwest-facing
cross-gables, a low connecting roof and the separate tall gable.
INFERRED: The stair and grade records locate a southeast entrance.
MADE UP: Siding, openings, trim and entrance fixtures. LOOKS UNPROVEN.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from mesh import Mesh
from old_campus_common import W, bx, face, turned, uv
from cloud_downtown_2_common import Body, Polygon, box, cells, flat, profile, upwall

NAME = "cloud_survey_23_toa_5825"
IDS = ["toa-5825"]
SEAT = {"toa-5825": 0.0}
WALL = "#88928f"
TRIM = "#c8c5b8"
ROOF = "#727b78"

# Bounds in the measured u/v axes and upward-facing planes z = a*u + b*v + c.
# Within each mass the lowest plane is visible, and roofs meet at real valleys.
ROOF_MASSES = [
    ((-7.7, -11.1, 4.5, 4.72), [(1.156, 0, 14.258), (-1.155, 0, 8.595)], ''),
    ((-14.16, -9.04, -2.35, 1.67), [(0, 1.136, 14.474), (0.011, -0.513, 8.762), (1.1, 0, 20.85)], '#7c8581'),
    ((-3.05, -9.04, 3.32, 2.01), [(0, 1.136, 14.474), (0.011, -0.513, 8.762),
                                   (-1.60, 0, 10.80), (0, -0.90, 8.45)], '#7c8581'),
    ((1.5, -11.15, 4.49, 3.98), [(-0.61, 0, 7.641)], '#777e77'),
    ((1.18, -0.25, 6.42, 6.02), [(0, 0.55, 5.12), (0, -0.99, 10.13), (-0.22, 0, 8.09)], '#737c76'),
    ((3.55, 3.0, 13.61, 13.75), [(1.09, -0.026, -0.248), (-1.131, 0, 20.016)], '#76817d'),
    ((-1.55, 1.1, 3.9, 4.71), [(-0.019, -0.527, 9.145), (0, 0.76, 4.33)], '#7b8382')]

# Edges are in the town record's order. Values place openings along each wall.
WINDOWS = {
    1: [(0.58, 1.12, 0.56, 1.3, 0)],
    2: [(0.25, 1.11, -0.34, 1.22, 0), (0.65, 1.58, -0.49, 1.22, 1), (0.55, 1.36, 3.14, 1.24, 0)],
    3: [(0.36, 1.2, -0.29, 1.16, 0), (0.51, .97, 5.89, 1.18, 0)],
    6: [(0.33, 1.26, -0.31, 1.15, 0), (0.73, 1.26, -0.31, 1.15, 0)],
    9: [(0.44, .96, 6.28, 1.22, 0), (0.17, 1.2, -0.39, 1.2, 0), (0.48, 1.65, -0.39, 1.2, 1), (0.8, 1.14, -0.39, 1.2, 0)],
    11: [(0.22, 0.92, 0.03, 1.17, 0), (0.71, 1.2, 0.11, 1.26, 0)],
    14: [(0.35, 1.12, 1.13, 1.23, 0), (0.71, 1.19, 1.24, 1.23, 0)],
    17: [(0.416, .98, 6.95, 1.18, 0), (0.19, 1.16, 2.4, 1.21, 0), (0.58, 1.17, 2.41, 1.21, 0), (0.8, 1.32, 2.3, 1.25, 0)],
    18: [(0.2, 1.07, 2.06, 1.32, 0), (0.78, 1.56, 1.81, 1.29, 1)]}
DOORS = {9: [(0.64, 1.04, -1.11)],
    17: [(0.45, 1.16, 1.64)],
    18: [(0.51, 1.17, 0.93)]}
DOWNPIPES = (2, 9, 11, 14, 17)


def model_roofs(outline):
    eaves = outline.buffer(.32, join_style=2)
    bodies = []
    for bounds, planes, color in ROOF_MASSES:
        body = Body(eaves.intersection(box(*bounds)), planes, color=color or ROOF,
                    trim=TRIM, thick=.14)
        body.own = outline
        bodies.append(body)
    return bodies


class RoofMesh(Mesh):
    """Remove collinear vertices created by plane intersections."""

    def poly(self, points, slot, color, smooth=False):
        points = [np.array(p, dtype=float) for p in points]
        for i in range(len(points) - 1, -1, -1):
            if len(points) < 3:
                return
            a, b, c = points[i - 1], points[i], points[(i + 1) % len(points)]
            edge = c - a
            if np.linalg.norm(np.cross(b - a, edge)) < .00015 * max(.01, np.linalg.norm(edge)):
                del points[i]
        if len(points) >= 3:
            super().poly(points, slot, color, smooth)


def close_roof(mesh, bodies, outline):
    """Close the visible roof cells against adjacent slopes and the walls."""
    for body, plane, cell in cells(bodies):
        def z(u, v):
            return plane[0] * u + plane[1] * v + plane[2]

        flat(mesh, cell, z, body.slot, body.color)
        flat(mesh, cell.difference(outline), lambda u, v: z(u, v) - body.thick,
             "wood", TRIM, up=False)
        polygon = orient(cell.simplify(.005))
        for boundary in (polygon.exterior, *polygon.interiors):
            points = list(boundary.coords)
            for a, b in zip(points, points[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dy)
                if length < .02:
                    continue
                # Profiles are linear between roof intersections. Break long
                # exposed edges where the neighbouring outline changes.
                line = LineString([a, b])
                stops = {0., 1.}
                for other in bodies:
                    intersection = other.poly.boundary.intersection(line)
                    for part in getattr(intersection, "geoms", [intersection]):
                        if part.is_empty:
                            continue
                        for p in getattr(part, "coords", ()):
                            stops.add(line.project(Point(p)) / length)
                stops = sorted(stops)
                for start, end in zip(stops, stops[1:]):
                    if (end - start) * length < .012:
                        continue
                    middle = (start + end) / 2
                    probe = Point(a[0] + dx * middle + .012 * dy / length,
                                  a[1] + dy * middle - .012 * dx / length)
                    adjacent = [other for other in bodies if other.poly.covers(probe)]
                    if body in adjacent:
                        continue  # a ridge or valley within the same continuous roof
                    p, q = ((a[0] + dx * t, a[1] + dy * t) for t in (start, end))
                    z0, z1 = z(*p), z(*q)
                    if adjacent:
                        low0 = min(z0, max(other.z(*p) for other in adjacent))
                        low1 = min(z1, max(other.z(*q) for other in adjacent))
                    else:
                        low0, low1 = z0 - body.thick, z1 - body.thick
                    vertices = [(*p, low0), (*q, low1), (*q, z1), (*p, z0)]
                    if z0 - low0 < .003:
                        vertices.pop()
                    if z1 - low1 < .003:
                        del vertices[2]
                    if len(vertices) >= 3:
                        mesh.poly(vertices, "wood", WALL if adjacent else TRIM)


def draw(mesh, b, lod, pieces):
    ring = uv(b["ring"], draw.angle)
    bodies = model_roofs(Polygon(ring))
    for edge, (start, end) in enumerate(zip(ring, ring[1:] + ring[:1])):
        def facade(section, length):
            top = profile(bodies, start, end, -.008)
            base = [[(0., -1.39), (length, -1.39)]]
            openings = [
                W(t * length, width, sill, sill + h, bars=(bars, 1), frame=TRIM,
                  depth=.16, case=TRIM, glass="#414948", head=None)
                for t, width, sill, h, bars in WINDOWS.get(edge, ())
            ]
            for t, width, z in DOORS.get(edge, ()):
                openings.append(W(t * length, width, z, z + 2.1, door=True, case=TRIM,
                                  frame=TRIM, leaf="#595647", depth=.20))
            built = upwall(section, base, top, WALL, openings, lod, "wood",
                           base=(0.5, "concrete", "#8b8a80"))
            if lod:
                return
            for opening in built:
                if not opening.get("door"):
                    continue
                a, c = opening["x0"] - .20, opening["x1"] + .20
                z = opening["z0"]
                bx(section, a, c, 0, .63, z - .32, z - .006, "#9a978a", "concrete")
                bx(section, a, c, .63, .96, z - .32, z - .16, "#89877c", "concrete")
                if edge == 17:
                    bx(section, a - .10, c + .10, 0, .39, z + 2.32, z + 2.45,
                       "#737c75", "wood")
                bx(section, c + .07, c + .20, 0, .15, z + 1.76, z + 1.98,
                   "#494942", "metal")
            if edge in DOWNPIPES:
                x = length - .23
                section.tube((x, -.085, 0.5), (x, -.085, top[-1][1][1] - .19),
                             .032, n=6, slot="metal", color="#72746a")
        face(mesh, start, end, facade)

    clean = RoofMesh()
    close_roof(clean, bodies, Polygon(ring))
    mesh.add(clean)


draw.angle = 57.166
build = turned(draw)
