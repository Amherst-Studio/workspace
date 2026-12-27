"""Contemporary house off January Hills Road. LOOKS UNPROVEN.

MEASURED: Town ring and ground, low west roof, higher middle gable,
and perpendicular northeast roof planes fitted to the scan.
FOUND: 2025 MassGIS aerial shows three linked masses, a northwest
drive, a small south projection and gray-brown roofing. INFERRED:
the northwest approach faces the low wing. MADE UP: siding, fenestration,
door details and rainwater goods for this recorded contemporary house.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from shapely.geometry import LineString, Point
from shapely.geometry.polygon import orient
from mesh import Mesh
from old_campus_common import W, bx, face, turned, uv
from cloud_downtown_2_common import Body, Polygon, box, cells, flat, profile, upwall

NAME = "cloud_survey_23_toa_5923"
IDS = ["toa-5923"]
ROOF = "#77766b"
WALL = "#929c84"
TRIM = "#bebbb0"


def bodies_for(outline):
    def body(bounds, planes, color=ROOF):
        # Keep the flat plan overhang small and let the wings meet as
        # intersecting roof volumes instead of slicing the valleys into boxes.
        x0, x1, y0, y1 = bounds
        body = Body(outline.buffer(.32, join_style=2).intersection(box(x0, y0, x1, y1)),
                    planes, color=color, trim=TRIM, thick=.15)
        body.own = outline
        return body

    return [
        body((-16, -4.33, -6.82, 2.1), [(-.006, -.428, 3.583), (-.016, .38, 5.275)]),
        body((-16, -11.48, -11.7, -5.5), [(.37, 0, 8.6), (-.46, 0, -2.68)], "#74776d"),
        body((-4.33, 8.08, -6.9, 4.47), [(-.007, -.371, 5.295), (.005, .499, 7.772)]),
        body((3.23, 13.1, -5.1, 12.8),
             [(.45, .007, 1.51), (-.395, .014, 8.204), (0, 0, 5.23)], "#6c7067"),
        body((3.40, 7.55, 7.15, 12.78),
             [(0, .53, -.34), (0, -.40, 8.57)], "#73776d"),
        body((-2.9, .4, -6.79, -3.46),
             [(.69, 0, 7.34), (-.69, 0, 5.63)], "#777970"),
    ]


def window(x, width=1.11, sill=1.03, height=1.23):
    return W(x, width, sill, sill + height, bars=(0, 1), frame=TRIM, depth=.16,
             glass="#424948", head=None, case=TRIM)


def openings(edge, length):
    positions = {0: (.61,), 1: (.31,.69), 3: (.27,.72), 4: (.26,.68),
                 5: (.60,), 8: (.52,), 9: (.55,), 10: (.28,.75),
                 12: (.76,), 13: (.23,.65), 16: (.15,.40,.83)}
    result = [window(length * t, 1.35 if edge in (3, 16) else 1.03)
              for t in positions.get(edge, ()) if length > 2.1]
    if edge in (12, 16, 5):
        center = length * {12: .36, 16: .62, 5: .25}[edge]
        z = .04 if edge != 5 else -.05
        result.append(W(center, 1.07, z, z + 2.1, door=True, frame=TRIM,
                        leaf="#5c574c", case=TRIM, depth=.21))
    return result



class RoofMesh(Mesh):
    """Remove collinear vertices introduced where the roof clips the ring."""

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
    bodies = bodies_for(Polygon(ring))
    for i, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        def build_wall(section, length):
            top = profile(bodies, p, q, -.008)
            base = [[(0., -.62), (length, -.62)]]
            ops = upwall(section, base, top, WALL, openings(i, length), lod, "wood",
                         base=(.09, "concrete", "#83837a"))
            if lod:
                return
            for o in ops:
                if o.get("door"):
                    a, c, z = o["x0"] - .22, o["x1"] + .22, o["z0"]
                    bx(section, a, c, 0, .74, z - .24, z - .006, "#8b8980", "concrete")
                    if i == 12:
                        bx(section, a - .09, c + .09, 0, .48, z + 2.29, z + 2.42,
                           "#6d7568", "wood")
                        bx(section, a, c, .74, 1.04, z - .24, z - .15,
                           "#89877c", "concrete")
                    bx(section, c + .09, c + .23, 0, .14, z + 1.91, z + 2.16,
                       "#4a4a42", "metal")
            if i in (3, 12, 13, 16):
                x = length - .27
                section.tube((x, -.075, .08), (x, -.075, top[-1][1][1] - .20),
                             .033, n=6, slot="metal", color="#666c65")
        face(mesh, p, q, build_wall)
    roof_mesh = RoofMesh()
    close_roof(roof_mesh, bodies, Polygon(ring))
    mesh.add(roof_mesh)


draw.angle = 15.782
build = turned(draw)
