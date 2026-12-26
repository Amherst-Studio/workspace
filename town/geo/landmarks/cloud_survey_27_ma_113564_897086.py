"""Modern flat-roof residence near Bay Road. LOOKS UNPROVEN.

MEASURED: Main roof falls from approximately 4.05 m to 3.6 m toward
the north. A higher rear shed meets it at about 7.2 m. The narrower
rear projection descends on its own plane toward the yard.
FOUND: MassGIS 2025 shows the dark main deck, pale rear planes and
small rooftop fixtures. The drive arrives at the northwest.
INFERRED: The recessed entrance, window bays and exterior finish.
"""
from pathlib import Path
import math
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_27_ma_113564_897086'
IDS = ['ma-113564_897086']
ANGLE = 1.66
SIDING = '#a9a49a'
FOUNDATION = '#8c877b'
TRIM = '#bebcb1'
DARK = '#454847'
PALE = '#dedbd0'


def main(x, y):
    return 3.92 - .044 * y


def rear(x, y):
    return 7.16 + .49 * (y + 4.62)


def tail(x, y):
    return 5.06 + .48 * (y + 8.31)


def raised_deck(x, y):
    return 7.22


def clerestory(x, y):
    return 7.15 - .42 * (y + 3)


def patches(outline):
    low = outline.intersection(box(-20, -20, 20, -4.62))
    raised = outline.intersection(box(-4.2, -4.62, 5.35, -2.14))
    monitor = outline.intersection(box(-2.35, -2.14, 1.5, -.42))
    narrow = low.intersection(box(-20, -20, 20, -10.29))
    return [
        (outline.difference(low.union(raised).union(monitor)), main, 'roof_membrane', DARK),
        (low.difference(narrow), rear, 'roof_seam', PALE),
        (raised, raised_deck, 'roof_seam', PALE),
        (narrow, tail, 'roof_seam', PALE),
        (monitor, clerestory, 'roof_seam', '#ccc8bd'),
    ]


def draw_elevation(mesh, a, b, height, lod):
    mx, my = ((p + q) / 2 for p, q in zip(a, b))
    length = math.dist(a, b)
    eave = min(height(*a), height(*b)) - .085
    if eave < .30:
        return

    def facade(model, width):
        openings = []
        if length > 4.5 and eave > 2.6:
            street = my > 8 and mx < .5
            if street:
                openings.append(W(width * .70, 1.10, .14, 2.24, door=True,
                                  leaf='#6c5749', frame=TRIM, depth=.22))
                openings.append(W(width * .43, 2.55, .96, 2.48,
                                  bars=(2, 0), head=None, frame=TRIM, depth=.16))
            elif mx < -5 or mx > 5:
                openings.append(W(width * .53, min(2.35, width * .42), .94, 2.30,
                                  bars=(1, 0), head=None, frame=TRIM, depth=.15))
            elif my < -4 and width > 4.5:
                openings.append(W(width * .50, 2.05, .18, 2.27, door=True,
                                  leaf='#817968', frame=TRIM, depth=.19))
        wall(model, width, .12, eave, SIDING, openings, lod, 'wood')
        q(model, 0, width, -.56, .12, 0, FOUNDATION, 'concrete')
        model.poly([(0, 0, eave), (width, 0, eave),
                    (width, 0, height(*b)), (0, 0, height(*a))],
                   'metal_panel', TRIM)
        if not lod and my > 8 and mx < .5 and width > 4.5:
            x = width * .70
            bx(model, x - .68, x + .68, 0, .39, -.10, .14, FOUNDATION, 'concrete')
            bx(model, x + .72, x + .87, 0, .08, 1.82, 2.05, '#51483b', 'metal')

    face(mesh, a, b, facade)


def draw(mesh, record, lod, pieces):
    outline = Polygon(uv(record['ring'], ANGLE)).buffer(0)
    zones = patches(outline)
    corners = [
        Point(x, y)
        for zone, _, _, _ in zones
        for component in getattr(zone, 'geoms', (zone,))
        if isinstance(component, Polygon)
        for x, y in component.exterior.coords
    ]
    for area, height, material, color in zones:
        components = getattr(area, 'geoms', (area,))
        for component in components:
            if not isinstance(component, Polygon) or component.area < .005:
                continue
            for triangle in constrained_delaunay_triangles(component).geoms:
                ring = list(orient(triangle, 1).exterior.coords)[:-1]
                mesh.poly([(*p, height(*p)) for p in ring], material, color)
            ring = list(orient(component, 1).exterior.coords)
            segments = []
            for a, b in zip(ring, ring[1:]):
                line = LineString([a, b])
                breaks = {0.0, line.length}
                breaks.update(line.project(p) for p in corners if line.distance(p) < .00001)
                vertices = [line.interpolate(t).coords[0] for t in sorted(breaks)]
                segments.extend(zip(vertices, vertices[1:]))
            for a, b in segments:
                length = math.dist(a, b)
                if length < .002:
                    continue
                mx, my = ((p + q) / 2 for p, q in zip(a, b))
                outer = Point(mx + .008 * (b[1] - a[1]) / length,
                              my - .008 * (b[0] - a[0]) / length)
                adjacent = next((z for p, z, _, _ in zones if p.covers(outer)), None)
                if outline.boundary.distance(Point(mx, my)) < 1e-5:
                    inner = Point(2 * mx - outer.x, 2 * my - outer.y)
                    if component.covers(inner):
                        draw_elevation(mesh, a, b, height, lod)
                elif adjacent is not None and height(mx, my) > adjacent(mx, my) + .03:
                    mesh.poly([(*a, adjacent(*a)), (*b, adjacent(*b)),
                               (*b, height(*b)), (*a, height(*a))],
                              'wood', SIDING)
    if not lod:
        for x, y, size in [(-5.2, 5.4, .82), (-3.6, 3.9, .46),
                           (.1, 5.2, .62), (4.9, 3.7, .48)]:
            z = main(x, y)
            mesh.box(x - size / 2, x + size / 2, y - size / 2, y + size / 2,
                     z - .065, z + .17, 'metal_panel', TRIM, 'd')


draw.angle = ANGLE
build = turned(draw)
