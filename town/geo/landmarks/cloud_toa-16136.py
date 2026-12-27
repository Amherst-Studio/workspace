"""1820 Cape with a lower connecting roof and western gable measured in 2024.
Town photograph shows pale boards, white divided entrance and two left sashes.
Right bays, garden elevations and west lights designed.
Sources and side-by-side evidence in out/research/toa-16136.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'meadow_cape'
IDS = ['toa-16136']
ANGLE = -4.5
WALL, TILE = 'clapboard', 'roof_asphalt'
SIDING, ROOF, TRIM = '#d1cfbf', '#888981', '#f0eee3'
DOOR, GLASS, STONE = '#e4e3d9', '#263536', '#918576'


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

    def sash(side, plane, u, z, w=.89, h=1.36, cols=3, rows=4):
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

    span('x', .26, 12.18, [(-5.42, 3.98), (-1.23, 7.03), (3.29, 4.02)], base=.41)
    span('x', -4.36, .26, [(-2.27, 3.62), (1.13, 5.82), (4.65, 3.39)], base=.38)
    span('x', -7.53, -4.36, [(-2.27, 4.23), (1.07, 6.59), (4.64, 4.04)], base=.39)
    span('x', -12.53, -7.53, [(-3.44, 3.67), (1.08, 6.59), (5.52, 3.42)], base=.36)
    chimney(5.44, -1.36, 6.12, 8.22, 1.04)
    for x in (1.6, 4.02, 8.51, 10.92):
        sash('S', -5.42, x, 1.43, .96, 1.51)
    for x in (.28, 12.02):
        box(x, x+.13, -5.482, -5.4, .42, 3.83, 'wood', TRIM)
    box(.22, 12.24, -5.59, -5.39, 3.61, 3.82, 'wood', TRIM)
    for y in (-3.81, 1.74):
        sash('E', 12.18, y, 1.44, .94, 1.51)
    for y in (-2.58, .27):
        sash('E', 12.18, y, 4.21, .84, 1.31)
    for x in (1.97, 4.07, 7.01, 10.02):
        sash('N', 3.29, x, 1.54, 1, 1.4)
    for x in (-6.35, -4.96, -2.94):
        sash('S', -2.27, x, 1.36, .83, 1.34, 2)
    for x in (-11.26, -8.84):
        sash('S', -3.44, x, 1.21, 1.03, 1.53)
        sash('N', 5.52, x, 1.32, .95, 1.31, 2)
    for x in (-6.17, -2.67, -1.43):
        sash('N', 4.65 if x > -4 else 4.64, x, 1.39, .88, 1.2, 2)
    for y in (-1.64, 1.02, 3.61):
        sash('W', -12.53, y, 1.34, .92, 1.45, 2)
    sash('W', -12.53, 1.03, 4.21, 1.1, 1.32, 2)
    # Tall glazed storm leaf inside the raised head casing.
    for x, y, z in ((6.24, -5.42, .77), (-.67, -2.27, .63)):
        f = frame('S', y, x, z, 1.12, 2.14, True)
        f.box(-.4, .4, .05, .09, .38, 1.97, 'glass', GLASS)
        if not lod:
            for j in range(1, 5):
                h = .38+j*.318
                f.box(-.4, .4, .012, .045, h-.017, h+.017, 'wood', TRIM)
            for a in (-.133, .133):
                f.box(a-.017, a+.017, .023, .05, .38, 1.97, 'wood', TRIM)
            f.box(-.74, .74, -.18, 0, 2.25, 2.35, 'wood', TRIM)
            f.box(-.48, -.4, -.07, .11, .91, 1.04, 'metal', '#987145')
            f.box(.74, .88, -.21, 0, 1.59, 1.81, 'metal', '#4e4e40')
        place(f, 'S', x, y, z)
        for j in range(3):
            box(x-.8, x+.8, y-.8-j*.33, y if not j else y-.8-(j-1)*.33,
                -.31, z-.04-.151*j, 'stone', STONE)
    if not lod:
        for x in (.39, 12.01):
            box(x, x+.083, 3.3, 3.41, .12, 3.8, 'metal', TRIM)
        box(-8.2, -7.83, 5.52, 5.68, 1.1, 1.61, 'metal', '#777671')
        for y in (-5.3, 3.1):
            box(12.18, 12.23, y, y+.14, .41, 3.94, 'wood', TRIM)
        for j in range(6):
            box(12.19, 12.28, -1.54, -.82, 5.75+j*.07, 5.79+j*.07, 'wood', TRIM)
        for x in (5.54, 6.94):
            box(x-.079, x+.079, -5.51, -5.41, .72, 2.99, 'wood', TRIM)
            box(x-.106, x+.106, -5.54, -5.4, .74, .96, 'wood', TRIM)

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
