"""Contemporary residence off High Point Drive.

MEASURED: Town footprint, local ground and scan roof planes.
FOUND: MassGIS 2025 aerial shows pale gray intersecting hips, several
projecting bays and the driveway entering from the west.
INFERRED: Likely entrance group along the road-facing west wall.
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

NAME = "cloud_survey_23_toa_5459"
IDS = ["toa-5459"]

WALL = "#b5afa0"
TRIM = "#d0c9b9"
ROOF = "#858986"

# Bounds in the measured u/v axes and upward-facing planes z = a*u + b*v + c.
# Within each mass the lowest plane is visible, and roofs meet at real valleys.
ROOF_MASSES = [
    ((-5.55, -7.38, 5.44, 14.32), [(0.813, -0.007, 7.44), (-0.808, 0.008, 8.432), (-0.011, -0.861, 15.512), (0, 0.82, 13.316)], ''),
    ((-7.4, -12.29, 10.07, -0.91), [(0.8, 0, 9.23), (-0.828, -0.004, 11.353), (0.005, 0.822, 13.316), (-0.059, -0.778, 2.915)], '#89908c'),
    ((-9.25, -2.8, 2.08, 10.79), [(0.789, -0.004, 10.83), (0.023, -0.793, 12.244), (-0.008, 0.799, 5.881), (-1.14, 0, 9.04)], '#7e8582'),
    ((-9.3, 5.61, -2.1, 10.79), [(0.67, 0, 10.3), (0, -0.83, 12.7), (0, 0.8, -0.07), (-0.58, 0, 4.75)], '#828886'),
    ((-9.19, -2.72, -2.84, 2.3), [(0.72, 0, 10.29), (0, 0.76, 6.13), (0, -0.76, 5.92)], '#8b8e87'),
    ((-7.33, -10.32, -2.1, -4.83), [(0.8, 0, 9.23), (0, 0.72, 10.64), (0, -0.74, 1.65)], '#838783'),
    ((4.83, 6.25, 6.62, 11.25), [(-0.82, 0, 9.22), (0, 0.78, -0.98), (0, -0.82, 12.88), (0.80, 0, 0.65)], '#939590')]

# Edges are in the town record's order. Values place openings along each wall.
WINDOWS = {
    1: [(0.29, 1.36, 1.91, 1.29, 1), (0.7, 1.33, 1.91, 1.29, 1)],
    6: [(0.22, 1.16, 0.19, 1.3, 0), (0.6, 1.64, 0.19, 1.3, 1)],
    7: [(0.48, 1.14, 1.0, 1.38, 0)],
    10: [(0.5, 1.0, 1.26, 1.22, 0)],
    14: [(0.29, 1.18, 1.34, 1.19, 0), (0.72, 1.18, 1.34, 1.19, 0)],
    17: [(0.5, 0.9, 1.55, 1.22, 0)],
    22: [(0.5, 1.11, 1.47, 1.26, 0)],
    24: [(0.28, 1.28, 1.58, 1.19, 1), (0.74, 1.3, 1.58, 1.19, 1)],
    25: [(0.15, 1.48, 1.53, 1.2, 1), (0.47, 1.3, 1.57, 1.26, 1), (0.81, 1.53, 1.53, 1.2, 1)],
    26: [(0.24, 1.23, 1.64, 1.2, 0), (0.75, 1.3, 1.66, 1.2, 0)]}
DOORS = {6: [(0.42, 1.03, -0.91)],
    25: [(0.33, 1.2, 0.52)],
    1: [(0.49, 1.67, 0.99)]}
DOWNPIPES = (1, 6, 14, 24, 25, 26)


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
                        mesh.poly(vertices, "wood", TRIM)


def draw(mesh, b, lod, pieces):
    ring = uv(b["ring"], draw.angle)
    bodies = model_roofs(Polygon(ring))
    for edge, (start, end) in enumerate(zip(ring, ring[1:] + ring[:1])):
        def facade(section, length):
            top = profile(bodies, start, end, -.008)
            base = [[(0., -1.21), (length, -1.21)]]
            openings = [
                W(t * length, width, sill, sill + h, bars=(bars, 1), frame=TRIM,
                  depth=.16, case=TRIM, glass="#414948", head=None)
                for t, width, sill, h, bars in WINDOWS.get(edge, ())
            ]
            for t, width, z in DOORS.get(edge, ()):
                openings.append(W(t * length, width, z, z + 2.1, door=True, case=TRIM,
                                  frame=TRIM, leaf="#595647", depth=.20))
            built = upwall(section, base, top, WALL, openings, lod, "wood",
                           base=(0.47, "concrete", "#8b8a80"))
            if lod:
                return
            for opening in built:
                if not opening.get("door"):
                    continue
                a, c = opening["x0"] - .20, opening["x1"] + .20
                z = opening["z0"]
                bx(section, a, c, 0, .63, z - .32, z - .006, "#9a978a", "concrete")
                bx(section, a, c, .63, .96, z - .32, z - .16, "#89877c", "concrete")
                if edge == 25:
                    bx(section, a, c, 0, .94, -.14, z - .324, "#979386", "concrete")
                    bx(section, a, c, .94, 1.24, -.14, z - .37, "#918e83", "concrete")
                    bx(section, a - .05, c + .05, 0, .33, z + 2.28, z + 2.38,
                       "#727874", "wood")
                bx(section, c + .07, c + .20, 0, .15, z + 1.76, z + 1.98,
                   "#494942", "metal")
            if edge in DOWNPIPES:
                x = length - .23
                section.tube((x, -.085, 0.47), (x, -.085, top[-1][1][1] - .19),
                             .032, n=6, slot="metal", color="#72746a")
        face(mesh, start, end, facade)

    clean = RoofMesh()
    close_roof(clean, bodies, Polygon(ring))
    mesh.add(clean)


draw.angle = -68.418
build = turned(draw)
