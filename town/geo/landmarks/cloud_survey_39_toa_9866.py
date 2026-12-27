"""Stepped apartment block facing the south parking court.

MassGIS 2025 verifies the roof arrangement, building setbacks and front
walks. The survey supplies the pitch and heights. Wall finishes and most
openings are inferred, while the south door bays follow the aerial walks.
"""
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import (panel, perimeter_walls, polygons, roof_facets, shell)
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_39_toa_9866'
IDS = ['toa-9866']
ANGLE = -6.26
ROOF = '#727679'
SIDING = '#b9b5a7'
TRIM = '#d9d5c9'
BASE = '#918a81'
ENTRIES = (-13.3, -6.1, -2.4, 2.3, 6.7, 13.3, 17.6)

# West and east cross wings, a taller main gable, and the low east link.
# Planes in each wing are the lower envelope of its actual roof slopes.
CELLS = [
    (box(-23, -10.2, -12, 8), [(.66, 0, 14.52), (0, -.62, 8.15), (0, .4, 9.0)]),
    (box(-12, -10.2, -7.67, -.95), [(-.57, 0, -.78), (0, .19, 6.5)]),
    (box(-12, -.95, -7.67, 8), [(0, -.64, 6.77), (0, 0, 6.0)]),
    (box(-7.67, -10.2, -4.05, 8), [(0, -.64, 6.77), (0, .10, 6.12), (0, 0, 6.0)]),
    (box(-4.05, -10.2, 7.8, 8), [(0, .67, 7.64), (0, -.60, 9.29)]),
    (box(7.8, -10.2, 12.45, 8), [(0, 1.08, 5.95), (0, -.65, 8.33)]),
    (box(12.45, -10.2, 24, 8), [(.65, 0, -1.53), (-.84, 0, 21.94)]),
]


def facade(m, p0, p1, h0, h1, lod):
    top = min(h0, h1)
    run = p1[0] - p0[0]
    south = run > abs(p1[1] - p0[1])

    def draw_wall(f, length):
        if length < .004:
            return
        entries = []
        ops = []
        if south and top > 2.65:
            entries = [(u - p0[0]) / run * length for u in ENTRIES]
            entries = [x for x in entries if .60 < x < length - .60]
        for x in entries:
            ops.append(W(x, 1.0, .11, 2.23, door=True, leaf='#504f48',
                         depth=.23, frame=TRIM))
        if length > 1.7:
            count = max(1, round(length / 2.7))
            for i in range(count):
                x = (i + .5) / count * length
                w = 1.28 if i % 3 == 1 else 1.05
                if top > 2.65 and all(abs(x - at) > 1.2 for at in entries):
                    ops.append(W(x, w, 1.0, 2.27, bars=(1, 0), frame=TRIM, head=None))
                if top > 4.95:
                    ops.append(W(x, w, 3.47, 4.67, bars=(1, 0), frame=TRIM, head=None))
        wall(f, length, -.51, 0, BASE, lod=lod, slot='block')
        wall(f, length, 0, top, SIDING, ops, lod, 'clapboard')
        if not lod:
            for x in entries:
                bx(f, x - .64, x + .64, 0, .43, -.18, .11, BASE, 'concrete', '')
                bx(f, x + .62, x + .72, 0, .10, 1.96, 2.11, '#4c4c45', 'metal', '')
        if abs(h0 - h1) > .003:
            panel(f, [(0, 0, top), (length, 0, top),
                      (length, 0, h1), (0, 0, h0)], 'clapboard', SIDING)
    face(m, p0, p1, draw_wall)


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
    roof_outline = walls.buffer(.36, join_style='mitre', mitre_limit=2)
    cells = CELLS
    eaved_shell(m, walls, roof_outline, cells, facade, ROOF, SIDING, TRIM, lod)


draw.angle = ANGLE
build = turned(draw)
