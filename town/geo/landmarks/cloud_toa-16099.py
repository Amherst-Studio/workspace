"""1964 Cape. Measured rear dormer, main and garage ridges.
Town photograph supplies paired panes, shutters, storm door and garage lights.
Rear fenestration, breezeway side and hardware inferred.
Sources and side-by-side evidence in out/research/toa-16099.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'orchard_cape'
IDS = ['toa-16099']
ANGLE = -30.96
WALL, TILE = 'clapboard', 'roof_asphalt'
SIDING, ROOF, TRIM = '#b8b59b', '#787975', '#eae4d5'
DOOR, GLASS, STONE = '#e3e0cc', '#29353b', '#866d5d'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    holes = {}

    def span(axis, lo, hi, profile, finish=SIDING, cover=ROOF, base=.32, lip=.22):
        """Run a measured transverse section along its ridge."""
        section = Mesh()
        a, b = profile[0][0], profile[-1][0]
        if axis == 'y':
            lo, hi = -hi, -lo
        section.box(lo, hi, a, b, -1.2, base, 'stone', STONE, skip='du')
        section.extrude([(a, base), *[(u, z-.055) for u, z in profile], (b, base)], lo, hi, WALL, finish)
        edge = list(profile)
        for j, k, d in ((0, 1, -lip), (-1, -2, lip)):
            x, z = profile[j]
            v, h = profile[k]
            edge[j] = (x+d, z+d*(h-z)/(v-x))
        soffit = [(x, z-.09) for x, z in edge]
        section.extrude(edge+soffit[::-1], lo-lip, hi+lip, TILE, cover)
        if not lod:
            section.extrude(soffit+[(x, z-.12) for x, z in soffit[::-1]],
                            lo-lip+.01, hi+lip-.01, 'wood', TRIM)
        house.add(section, yaw=0 if axis == 'x' else -pi/2)

    def place(part, side, u, plane, z=0):
        at = (u, plane, z) if side in 'SN' else (plane, u, z)
        house.add(part, at, 'SENW'.index(side)*pi/2)

    def frame(side, plane, u, z, w, h, door=False):
        f = Mesh()
        a = w/2
        if lod:
            f.box(-a-.09, a+.09, -.035, 0, -.06, h+.09, 'wood', TRIM, skip='blrud')
            f.box(-a, a, -.05, -.04, 0, h, 'wood' if door else 'glass',
                  DOOR if door else GLASS, skip='blrud')
        else:
            holes.setdefault((side, plane), []).append(shapely.box(u-a, z, u+a, z+h))
            for x in (-a, a):
                f.box(x-.053, x+.053, -.062, .145, 0, h, 'wood', TRIM)
            f.box(-a-.09, a+.09, -.082, .145, h, h+.12, 'wood', TRIM)
            f.box(-a-.11, a+.11, -.135, .145, -.075, 0, 'wood', TRIM)
            f.box(-a, a, .11, .13, 0, h, 'wood' if door else 'glass',
                  DOOR if door else GLASS, skip='b')
        return f

    def chimney(x, y, start, top, w=.72):
        for b, l, h, color in ((w/2, start, top-.15, '#8a5040'),
                               (w/2+.06, top-.15, top, '#a2745b')):
            box(x-b, x+b, y-.34, y+.34, l, h, 'brick', color)
        if not lod:
            box(x-.21, x+.21, y-.17, y+.17, top, top+.09, 'metal', '#443b37')

    def sash(side, plane, u, z, w=.89, h=1.36, cols=1, rows=2):
        f = frame(side, plane, u, z, w, h)
        if not lod:
            for j in range(1, rows):
                y = h*j/rows
                rail = .034 if j*2 == rows else .012
                f.box(-w/2, w/2, .045, .106, y-rail, y+rail, 'wood', TRIM)
            for j in range(1, cols):
                x = w*(j/cols-.5)
                f.box(x-.013, x+.013, .057, .109, 0, h, 'wood', TRIM)
        place(f, side, u, plane, z)

    span('y', -8.73, 1.73, [(-3.04, 3.02), (1.22, 6.55), (5.18, 3.06)], base=.39)
    span('y', 1.72, 4.96, [(-3.04, 2.62), (-.64, 4.76), (1.35, 2.68)], base=.25)
    span('y', 4.95, 9.58, [(-6.10, 2.49), (-1.24, 4.91), (1.35, 2.69)], base=.20)
    # Short cross gable over the garden.
    dormer = Mesh()
    dormer.extrude([(-5.27, 3.1), (-5.27, 5.19), (-3.63, 6.47),
                    (-2.03, 5.19), (-2.03, 3.1)], -2.77, 1, WALL, SIDING)
    dormer.extrude([(-5.4, 5.22), (-3.63, 6.61), (-1.9, 5.22),
                    (-1.9, 5.09), (-3.63, 6.48), (-5.4, 5.09)], -2.93, 1, TILE, ROOF)
    house.add(dormer)
    chimney(2.68, 1.71, 4.53, 6.97)
    sash('W', -2.77, -3.63, 4.05, 1.2, 1.18, 2)
    for u in (-7.25, -.35):
        sash('W', -3.04, u, 1.17)
    for u in (-1.6, 2.76):
        sash('S', -8.73, u, 1.19, .76)
    sash('S', -8.73, 1.1, 4.04, 1.08, 1.29, 2)
    sash('N', 1.73, 1.14, 4.28, .81, 1.15)
    sash('N', 9.58, -2.8, 1.1, 1.62, .82, 3, 1)
    sash('W', -6.1, 7.3, 1.26, 1, .73, 2, 1)
    sash('W', -3.04, 3.31, 1.1, 1.4, .95, 2)
    for u in (-6.84, -.89, .13):
        sash('E', 5.18, u, 1.19, .9, 1.37)
    for y in (-7.53, -6.15, -1.58, .82):
        box(5.19, 5.255, y-.15, y+.15, 1.13, 2.62, 'wood', '#392d08')
        if not lod:
            for z in (1.23, 1.84, 2.48):
                box(5.25, 5.28, y-.14, y+.14, z, z+.065, 'wood', '#423524')
    door = frame('E', 5.18, -3.5, .56, .99, 2.1, True)
    door.box(-.35, .35, .05, .106, .81, 1.96, 'glass', GLASS)
    if not lod:
        for z in (1.18, 1.56):
            door.box(-.35, .35, .02, .05, z, z+.036, 'wood', TRIM)
        door.box(-.02, .02, .01, .043, .81, 1.96, 'wood', TRIM)
        door.box(.33, .4, -.04, .11, .91, 1.08, 'metal', '#ab8753')
    place(door, 'E', -3.5, 5.18, .56)
    for j in range(3):
        box(5.18+j*.41, 5.59+j*.41, -4.21, -2.79, -.32, .53-.135*j, 'concrete', '#ada798')
    sash('E', 1.35, 3.08, 1.14, 1.12, 1.14)
    bay = frame('E', 1.35, 7.25, .23, 3.32, 2.14, True)
    for x in (-1.11, -.37, .37, 1.11):
        bay.box(x-.30, x+.30, .04, .10, 1.25, 1.65, 'glass', GLASS)
    if not lod:
        for z in (.43, .86, 1.17, 1.73):
            bay.box(-1.6, 1.6, .076, .108, z, z+.026, 'metal', '#a49c8a')
        box(5.19, 5.28, -8.71, -8.6, .14, 2.9, 'metal', TRIM)
    place(bay, 'E', 7.25, 1.35, .23)
    if not lod:
        for x in (-3.06, 5.07):
            box(x, x+.13, -8.765, -8.725, .38, 2.97, 'wood', TRIM)
        for z in (1.86, 2.16):
            box(5.21, 5.43, -2.72, -2.53, z, z+.047, 'metal', '#393737')
        box(5.17, 5.38, -2.69, -2.56, 1.9, 2.16, 'lit_glass', '#efcf99')
        box(5.16, 5.36, -8.78, 1.83, 2.76, 2.86, 'wood', TRIM)
        box(-3.19, -3.02, -8.84, 1.84, 2.72, 2.82, 'wood', TRIM)
        box(-6.26, -6.1, 8.48, 8.87, .87, 1.46, 'metal', '#77736a')

    # Cut the actual openings into the siding, preserving outward winding.
    if not lod:
        faces, house.f = house.f, []
        for face in faces:
            idx, material, color, smooth = face
            pts = [house.v[j] for j in idx]
            for (side, plane), cuts in holes.items():
                k = int(side in 'SN')
                if material != WALL or not all(abs(p[k]-plane) < .001 for p in pts):
                    continue
                wall = shapely.Polygon([(p[1-k], p[2]) for p in pts])
                rest = wall.difference(shapely.union_all(cuts))
                for tri in shapely.constrained_delaunay_triangles(rest).geoms:
                    loop = shapely.orient_polygons(tri, exterior_cw=not wall.exterior.is_ccw)
                    house.poly([(u, plane, z) if k else (plane, u, z)
                                for u, z in list(loop.exterior.coords)[:3]], material, color)
                break
            else:
                house.f.append(face)
    m.add(house, yaw=radians(ANGLE))
