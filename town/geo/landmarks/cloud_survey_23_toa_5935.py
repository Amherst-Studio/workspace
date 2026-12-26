"""Gambrel residence off East Leverett Road.

MEASURED: Town footprint, local ground and scan roof planes.
FOUND: MassGIS 2025 aerial shows brown roofing, three small southern
roof breaks and an offset east wing.
INFERRED: East driveway orientation and likely east entrance.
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

NAME = "cloud_survey_23_toa_5935"
IDS = ["toa-5935"]

WALL = "#a69b83"
TRIM = "#cbc4b3"
ROOF = "#756559"

# Bounds in the measured u/v axes and upward-facing planes z = a*u + b*v + c.
# Within each mass the lowest plane is visible, and roofs meet at real valleys.
ROOF_MASSES = [
    ((-14, -8.8, 16.1, 9.8), [(0, 0.43, 7.16), (0, -0.37, 6.12), (0.47, 0, 10.37), (0, 0, 4.42)], '#817266'),
    ((-11.9, -6.3, 5.2, 3.9), [(1.65, 0, 22.4), (-1.73, 0, 11.48), (0, 1.37, 12.2), (0, 0.31, 7.87), (0, -0.313, 6.94), (0, -1.52, 9.68)], ''),
    ((8.1, 1.08, 16.08, 9.75), [(1.47, 0, -8.63), (0.22, 0, 4.03), (-0.21, 0, 9.22), (-1.52, 0, 28.18), (0, 0, 6.65)], ''),
    ((8.15, 3.7, 16.03, 7.18), [(0, 0.9, 1.39), (0, -0.92, 11.75), (0, 0, 6.67)], '#76675b'),
    ((-10.05, -5.83, -6.30, -2.75), [(0.86, 0, 14.1), (-0.85, 0, 0.34), (0, 0.6, 10.63)], '#78685e'),
    ((-5.65, -5.83, -1.38, -2.75), [(0.88, 0, 10.39), (-0.86, 0, 4.47), (0, 0.6, 10.6)], '#78685e'),
    ((-0.62, -5.83, 2.75, -2.75), [(0.89, 0, 6.08), (-0.88, 0, 8.53), (0, 0.6, 10.62)], '#78685e')]

# Edges are in the town record's order. Values place openings along each wall.
WINDOWS = {
    3: [(0.68, 1.24, 1.16, 1.09, 0)],
    6: [(0.25, 1.0, 1.71, 1.0, 0), (0.73, 1.0, 1.71, 1.0, 0)],
    7: [(0.24, 1.16, 1.63, 1.1, 1)],
    8: [(0.31, 1, 1.67, 1.2, 0), (0.69, 1, 1.67, 1.2, 0)],
    10: [(0.17, 1.04, 1.36, 1.18, 0), (0.77, 1.52, 1.36, 1.18, 1)],
    12: [(0.25, 1.43, 0.99, 1.29, 1), (0.72, 1.05, 0.99, 1.29, 0)],
    17: [(0.32, 1.03, 0.41, 1.25, 0), (0.73, 1.13, 0.41, 1.25, 0)],
    18: [(0.2, 1.02, 0.04, 1.36, 0), (0.47, 2.1, 0.12, 1.48, 2), (0.79, 1.22, 0.12, 1.48, 1)]}
DOORS = {7: [(0.61, 1.18, 0.84)],
    10: [(0.46, 1.08, 0.57)],
    18: [(0.66, 1.17, -0.91)]}
DOWNPIPES = (6, 8, 12, 17, 18)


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
            base = [[(0., -1.44), (length, -1.44)]]
            openings = [
                W(t * length, width, sill, sill + h, bars=(bars, 1), frame=TRIM,
                  depth=.16, case=TRIM, glass="#414948", head=None)
                for t, width, sill, h, bars in WINDOWS.get(edge, ())
            ]
            for t, width, z in DOORS.get(edge, ()):
                openings.append(W(t * length, width, z, z + 2.1, door=True, case=TRIM,
                                  frame=TRIM, leaf="#595647", depth=.20))
            built = upwall(section, base, top, WALL, openings, lod, "wood",
                           base=(0.25, "concrete", "#8b8a80"))
            if lod:
                return
            for opening in built:
                if not opening.get("door"):
                    continue
                a, c = opening["x0"] - .20, opening["x1"] + .20
                z = opening["z0"]
                bx(section, a, c, 0, .63, z - .32, z - .006, "#9a978a", "concrete")
                bx(section, a, c, .63, .96, z - .32, z - .16, "#89877c", "concrete")
                if edge == 7:
                    bx(section, a, c, 0, .94, -.10, z - .324, "#928b7e", "concrete")
                    bx(section, a, c, .94, 1.23, -.10, z - .39, "#898275", "concrete")
                bx(section, c + .07, c + .20, 0, .15, z + 1.76, z + 1.98,
                   "#494942", "metal")
            if edge in DOWNPIPES:
                x = length - .23
                section.tube((x, -.085, 0.25), (x, -.085, top[-1][1][1] - .19),
                             .032, n=6, slot="metal", color="#72746a")
        face(mesh, start, end, facade)

    clean = RoofMesh()
    close_roof(clean, bodies, Polygon(ring))
    mesh.add(clean)


draw.angle = 17.485
build = turned(draw)
