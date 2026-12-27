"""Salem Place block with intersecting gables and a low east extension.

The 2025 aerial places the approach at the east end of the north walk and
shows the pale south fascia. The scan fixes the hipped west end, ridge
intersection heights, and the large drop near the east end.
"""
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import (keep_below, perimeter_walls, polygons, roof_facets, salem_facade, shell)
from old_campus_common import turned, uv

NAME = 'cloud_survey_39_toa_9645'
IDS = ['toa-9645']
ANGLE = -6.80
ROOF = '#827e75'

# The two cross gables meet the main ridge in cut valleys. The east
# end descends in two roof pitches to a low extension.
ROOF_MASSES = [
    (box(-19, -9, 8.55, 9), [(0, .72, 9.62), (0, -.78, 10.85), (.76, 0, 17.95)]),
    (box(-7, -6.55, 1.05, 6.23), [(.73, 0, 12.48), (-.73, 0, 7.58),
                                       (0, .64, 12.40)]),
    (box(-1.56, 6.23, 1.05, 8), [(0, -.76, 11.75)]),
    (box(.1, -6.4, 8.20, 5.15), [(.74, 0, 7.55), (-.95, 0, 13.38),
                                       (0, .73, 11.94), (0, -.68, 11.18)]),
    (box(8.55, -5.3, 10.45, 5.6), [(0, 1.22, 10.21), (0, -1.30, 9.44)]),
    (box(8.55, -9, 10.45, -5.3), [(0, 0, 3.63)]),
    (box(10.45, -9, 14.2, 9), [(-.70, 0, 13.82), (0, .49, 6.80), (0, -.51, 6.58)]),
    (box(14.2, -9, 19, 9), [(-.14, 0, 5.86)]),
]
FACADE, SIDING = salem_facade(entries=(-12.9, -6.9, -.45, 4.5, 10.9, 14.2),
                               patios=(-12.9, -8.2, -3.4, 2.45, 6.6, 12.5))


def visible_planes(outline):
    """Keep the higher roof where the measured gables cross."""
    facets = list(roof_facets(outline, ROOF_MASSES))
    for i, (region, (a, b, c)) in enumerate(facets):
        for j, (other, (d, e, f)) in enumerate(facets):
            if i == j or not region.intersects(other):
                continue
            occluded = keep_below(other, a-d, b-e, c-f+1e-6)
            region = region.difference(occluded)
        if not region.is_empty:
            yield region, [(a, b, c)]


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
    cells = list(visible_planes(roof_outline))
    eaved_shell(m, walls, roof_outline, cells, FACADE, ROOF, SIDING, '#e2ddce', lod)


draw.angle = ANGLE
build = turned(draw)
