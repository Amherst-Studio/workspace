"""North East Street apartments.

MEASURED: survey footprint, ground profile and stepped roof planes.
FOUND: MassGIS 2025 aerial shows the south parking approach, entry paths,
gray roofs, and rear paved areas.
INFERRED: individual entry bays beneath the south roof.
MADE UP: wall finish, window placement and lower wall details.
"""
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, perimeter_walls, polygons, roof_facets, shell
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_39_toa_9877'
IDS = ['toa-9877']
ANGLE = -9.07
ROOF = '#747878'
TRIM = '#d6d1c5'
SIDING = '#b6afa1'
BASE = '#8a8073'
# Walk center lines read from the north-up 2025 aerial, in local u.
APPROACHES = (-17.25, -10.8, -3.2, 2.4, 7.0)

# Each patch is bounded by its wing and the intersection lines of its
# roof planes. A plane is (slope along the block, slope across it, height).
WEST = [(0, .66, 7.81), (0, -.66, 7.72), (0, 0, 5.77)]
END_WEST = [(.67, 0, 15.83), (-.52, 0, -.56), (0, 0, 5.77)]
JOIN = [(.76, 0, 9.04), (-.44, 0, 5.81), (0, -.25, 7.14)]
MAIN = [(0, .32, 8.28), (0, -.32, 7.36),
        (.52, 0, 6.51), (-.5, 0, 12.06)]
EAST = [(0, .68, 6.98), (0, -.65, 9.25)]
REAR_WEST = [(0, -.54, 5.25), (0, .12, 3.65)]
REAR_EAST = [(0, -.45, 6.64)]


CELLS = [
    (box(-30, -15, -10.7, 15), END_WEST),
    (box(-10.7, -15, -4.8, 15), WEST),
    (box(-4.8, -15, -.5, 1.55), JOIN),
    (box(-4.8, 1.55, -.5, 15), REAR_WEST),
    (box(-.5, -15, 11.82, 2.95), MAIN),
    (box(-.5, 2.95, 11.82, 15), REAR_EAST),
    (box(11.82, -15, 30, 15), EAST),
]


def facade(m, p0, p1, h0, h1, lod):
    height = min(h0, h1)
    south = p1[0] > p0[0] + abs(p1[1] - p0[1])
    def draw(f, length):
        if length < .003:
            return
        ops = []
        # Keep the openings away from the corners of each roof section.
        if length > 1.6:
            entries = []
            if south and height > 2.5:
                for u in APPROACHES:
                    x = (u - p0[0]) / (p1[0] - p0[0]) * length
                    if .55 < x < length - .55:
                        entries.append(x)
                        ops.append(W(x, .96, .04, 2.17, door=True, depth=.22,
                                     leaf='#45403a', frame=TRIM))
            count = max(1, round(length / 2.65))
            for i in range(count):
                x = (i + .5) * length / count
                if height > 2.65 and all(abs(x - entry) > 1.15 for entry in entries):
                    ops.append(W(x, 1.05, 1.03, 2.22, bars=(1, 0), head=None, frame=TRIM))
                if height > 4.85:
                    ops.append(W(x, 1.12, 3.44, 4.58, bars=(1, 0), head=None, frame=TRIM))
        wall(f, length, -.47, -.01, BASE, lod=lod, slot='block')
        wall(f, length, -.01, height, SIDING, ops, lod, 'clapboard')
        if not lod:
            for o in ops:
                if o.get('door'):
                    bx(f, o['x0'] - .12, o['x1'] + .12, 0, .23, -.16, .045, BASE, 'stone', '')
                    x = o['x1'] + .17
                    bx(f, x, x + .09, 0, .07, 1.85, 2.02, '#6b6559', 'metal', '')
        if abs(h0 - h1) > .003:
            panel(f, [(0, 0, height), (length, 0, height),
                      (length, 0, h1), (0, 0, h0)], 'clapboard', SIDING)
    face(m, p0, p1, draw)


def eaved_shell(mesh, walls, roof_outline, cells, facade, roof, siding, trim, lod):
    """Join the roof to the walls and close the projecting roof edges."""
    depth = .16

    def fascia(m, p, q, hp, hq, level):
        m.poly([(*p, hp-depth), (*q, hq-depth), (*q, hq), (*p, hp)],
               'wood', trim)

    facets = list(roof_facets(roof_outline, cells))
    shell(mesh, roof_outline, cells, fascia, roof, siding, lod,
          exact_walls=True, joint_probe=.00005)
    wall_facets = [(part, plane) for region, plane in facets
                   for part in polygons(region.intersection(walls))]
    perimeter_walls(mesh, walls, wall_facets, facade, lod)
    for region, (a, b, c) in facets:
        for part in polygons(region.difference(walls)):
            for triangle in polygons(constrained_delaunay_triangles(part)):
                if triangle.area > .0001:
                    points = list(triangle.exterior.coords[:-1])
                    mesh.poly([(x, y, a*x+b*y+c-depth) for x, y in reversed(points)],
                              'wood', trim)


def draw(m, record, lod, pieces):
    walls = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    roof_outline = walls.buffer(.38, join_style='mitre', mitre_limit=2).simplify(.055)
    eaved_shell(m, walls, roof_outline, CELLS, facade, ROOF, SIDING, TRIM, lod)


draw.angle = ANGLE
build = turned(draw)
