"""Main Street apartment building with a parking-facing east entry side.

The current aerial shows the long ridge, two transverse west wings,
several east projections, and the west patio recesses. The scan and
the town's stair footprints control height, roof slopes and two entries.
"""
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import (keep_below, panel, perimeter_walls, polygons, roof_facets, shell)
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_39_toa_9462'
IDS = ['toa-9462']
ANGLE = 2.80
ROOF = '#777c79'
SIDING = '#bab7a9'
FRAME = '#e1ded3'
BASE = '#a39b90'
LOW = [(0, 0, 3.44)]
MAIN = [(.86, 0, 9.15), (-.80, 0, 10.14),
        (0, -.74, 16.06), (0, .77, 15.93)]
ROOF_MASSES = [
    (box(-11, -18, 10, 18), LOW),
    (box(-5.64, -13.60, 6.94, 13.62), MAIN),
    (box(-9.48, 7.20, 1.25, 13.65), [(0, .96, -1.30), (0, -1.02, 18.92), (.91, 0, 13.90)]),
    (box(-9.48, -13.60, 1.25, -6.78), [(0, .99, 18.76), (0, -1.0, -1.60), (.91, 0, 13.90)]),
    (box(-9.6, 7.17, -7.15, 13.65), [(0, -.20, 7.06)]),
    (box(-9.6, -13.62, -7.1, -6.75), [(0, .18, 6.70)]),
    (box(-6.45, -1.78, -3.40, .42), [(.71, 0, 9.20)]),
    (box(2.30, 3.03, 7.60, 8.28), [(0, .91, 3.03), (0, -.91, 13.27)]),
    (box(2.30, -7.22, 7.60, -2.20), [(0, .92, 12.22), (0, -.92, 3.84)]),
    (box(3.55, -12.35, 7.60, -8.20), [(0, .79, 14.43), (0, -.79, -1.68)]),
    (box(-5.28, 13.61, 1.55, 17), [(.64, 0, 5.60), (-.68, 0, 3.62)]),
    (box(-5.28, -17, 1.55, -13.55), [(.64, 0, 5.53), (-.68, 0, 3.53)]),
]


def roof_regions(outline):
    """Clip overlapping gables along their valleys and expose their upper planes."""
    all_facets = list(roof_facets(outline, ROOF_MASSES))
    for i, (shape, (a, b, c)) in enumerate(all_facets):
        for j, (other, (x, y, z)) in enumerate(all_facets):
            if i != j and shape.intersects(other):
                shape = shape.difference(keep_below(other, a-x, b-y, c-z+1e-6))
        if not shape.is_empty:
            yield shape, [(a, b, c)]


def facade(m, p0, p1, h0, h1, lod):
    top = min(h0, h1)
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    east = dy > 2*abs(dx)
    west = -dy > 2*abs(dx)
    grade = max(-.62, min(.03, -.28 + .023*(p0[1]+p1[1])/2)) if east else -.13

    def make_wall(f, length):
        doors = []
        ops = []
        if east or west:
            stops = (-10.18, -5.36, -.87, 6.45, 10.55) if east else (-10.35, -.65, 10.1)
            for v in stops:
                x = (v-p0[1])*length/dy
                w = 1.0 if east else 1.55
                if w/2+.12 < x < length-w/2-.12:
                    z = grade+.19 if east else .04
                    if z+2.13 < top-.08:
                        doors.append((x, z, w))
                        ops.append(W(x, w, z, z+2.13, door=True, frame=FRAME,
                                     leaf='#655f53', depth=.22))
        if length > 1.35:
            count = max(1, round(length/2.50))
            for j in range(count):
                x = (j+.5)*length/count
                if top > 2.57 and all(abs(x-at) > .64+w/2 for at, z, w in doors):
                    ops.append(W(x, 1.05, .92, 2.31, bars=(0, 1), head=None, frame=FRAME))
                if top > 4.81:
                    ops.append(W(x, 1.05, 3.28, 4.60, bars=(0, 1), head=None, frame=FRAME))
        base = min([.025]+[z-.015 for x,z,w in doors])
        wall(f, length, -.90, base, BASE, lod=lod, slot='concrete')
        wall(f, length, base, top, SIDING, ops, lod, 'clapboard')
        if abs(h0-h1) > .003:
            panel(f, [(0, 0, top), (length, 0, top), (length, 0, h1),
                      (0, 0, h0)], 'clapboard', SIDING)
        if not lod:
            for x, z, w in doors:
                bx(f, x-w/2-.15, x+w/2+.15, 0, .31, z-.25, z, BASE, 'concrete', 'd')
                bx(f, x-w/2-.15, x+w/2+.15, .31, .54, z-.25, z-.12, BASE, 'concrete', 'd')
                if east and x+w/2+.13 < length:
                    bx(f, x+w/2+.06, x+w/2+.13, 0, .08,
                       z+1.75, z+1.94, '#625f56', 'metal', '')
    face(m, p0, p1, make_wall)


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
    cells = list(roof_regions(roof_outline))
    eaved_shell(m, walls, roof_outline, cells, facade, ROOF, SIDING, FRAME, lod)


draw.angle = ANGLE
build = turned(draw)
