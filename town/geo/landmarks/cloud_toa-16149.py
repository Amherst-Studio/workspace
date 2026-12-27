"""Mill-side conversion. Measured offset tower, broken slopes and lower west sheds.
Town photo establishes green clapboards, pale rake boards, tower lights and red
service leaf. West entry assignment inferred from mapped approaches. Rear designed.
Sources and side-by-side evidence in out/research/toa-16149.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'mill_conversion'
IDS = ['toa-16149']
ANGLE = 33.46
WALL, TILE = 'clapboard', 'roof_seam'
SIDING, ROOF, TRIM = '#30561e', '#737875', '#e7dfc6'
DOOR, GLASS, STONE = '#863832', '#243137', '#68645c'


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

    def sash(side, plane, u, z, w=.89, h=1.36, cols=2, rows=3):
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

    # The north pitch breaks twice as it runs down towards the water.
    span('x', -4.67, -1.53, [(-2.17, 4.27), (3.19, 7.66), (8, 4.46)], base=.12)
    span('x', -1.53, 7.11, [(-2.17, 4.29), (3.19, 7.68), (8, 4.48),
                             (11.68, 2.48)], base=.14)
    span('x', -2.51, 4.46, [(-9.2, 2.84), (-2.17, 4.23)], base=.15, lip=.14)
    span('x', 4.46, 7.11, [(-11.01, 2.43), (-2.17, 4.21)], base=.16, lip=.16)
    span('y', -8.85, -1.9, [(-9.2, 2.56), (-2.51, 4.19)], base=.09, lip=.18)
    span('x', -9.2, -4.67, [(-1.91, 2.58), (.81, 1.87)], base=-.58, lip=.13)
    box(-7.97, -2.51, -9.2, -8.84, -1.2, 2.41, WALL, SIDING)
    box(-8.04, -2.48, -9.34, -8.84, 2.41, 2.51, TILE, ROOF)
    # Square lantern above the long ridge. Each side gets its own light.
    box(-.49, 4.11, .17, 3.48, 5.35, 9.28, WALL, '#2c502d')
    house.extrude([(-.03, 9.28), (1.8, 9.69), (3.69, 9.28), (3.69, 9.16),
                   (1.8, 9.57), (-.03, 9.16)], -.7, 4.32, TILE, ROOF)
    for side, x in (('W', -.49), ('E', 4.11)):
        sash(side, x, 1.81, 8.15, 1.04, .57, 3, 2)
    for side, y in (('N', 3.48), ('S', .17)):
        for x in (.52, 3.12):
            sash(side, y, x, 7.89, .66, 1.05, 2, 2)
    for x in (-.53, 4.04):
        for y in (.12, 3.39):
            box(x, x+.12, y, y+.13, 7.11, 9.27, 'wood', TRIM)
    chimney(-2.6, -1.84, 3.8, 6.13, .61)
    # Enclosed lower range and west gable entrance facing the bridge.
    sash('W', -4.67, 3.12, 5.13, 1.08, 1.66)
    sash('W', -4.67, .17, 1.48, .69, .99, 2, 2)
    for y in (5.89, 7.07):
        sash('W', -4.67, y, 1.37, .96, 1.29)
    for y in (-6.53, -3.65):
        sash('W', -9.2, y, .71, 1.57, 1.21, 3, 2)
    for x in (-6.18, -4, -.45, 2.83):
        sash('S', -9.2, x, .94, 1.14, 1.23)
    sash('S', -11.01, 5.72, .97, 1.27, .95, 3, 2)
    for y in (-8.54, -5.87, -2.88, .2, 3.14, 6.36, 9.47):
        sash('E', 7.11, y, .93, 1.16, 1.32)
    for y in (.74, 3.18, 5.67):
        sash('E', 7.11, y, 3.79, 1.01, 1.34)
    for x in (-.22, 2.68, 5.84):
        sash('N', 11.68, x, .67, 1.37, 1.22, 3, 2)
    sash('W', -1.53, 9.68, .71, 1.63, 1.27, 3, 2)
    sash('N', 8, -3.09, 1.06, 1.58, 1.41, 3, 2)
    for x, y, z, w in [(-4.67, 2.92, .45, 1.76), (-9.2, -7.99, .19, 1.03)]:
        f = frame('W', x, y, z, w, 2.1, True)
        if w > 1.5:
            for a in (-.76, .07):
                f.box(a, a+.69, .067, .106, .16, 2, 'wood', '#42352b')
                f.box(a+.05, a+.64, .036, .062, 1.17, 1.9, 'glass', GLASS)
            f.box(-1.15, 1.15, -.28, .015, 2.21, 2.34, 'wood', TRIM)
        f.box(.26, .32, -.064, .11, .89, 1.14, 'metal', '#caab67')
        place(f, 'W', y, x, z)
    box(-7.16, -4.67, .81, 4.07, .19, .42, 'wood', '#8e7455')
    for x in (-7.05, -5.15):
        for y in (1, 3.96):
            box(x-.07, x+.07, y-.07, y+.07, -1.45, 1.36, 'wood', TRIM)
    for y in (1, 3.96):
        for h in (.63, 1.29):
            box(-7.15, -4.67, y-.08, y+.08, h, h+.085, 'wood', TRIM)
    for j in range(3):
        box(-7.16-.43*j, -7.59-.43*j, 2.23, 3.63, -.88, .37-.14*j, 'stone', STONE)
    box(-9.94, -9.2, -8.59, -7.41, -.41, .15, 'stone', STONE)
    if not lod:
        for y in (-1.83, 7.83):
            box(-4.77, -4.66, y, y+.13, .07, 4.21, 'wood', TRIM)
        for x in (-1.41, 6.95):
            box(x, x+.11, 11.69, 11.82, -.4, 2.24, 'metal', '#39473e')
        for j in range(12):
            x = -7+j*.19
            box(x, x+.043, 3.93, 4, .7, 1.29, 'wood', '#bba77c')
        box(-4.91, -4.66, 4.16, 4.38, 2.02, 2.32, 'lit_glass', '#e3be8a')
        for h in (1.98, 2.32):
            box(-4.95, -4.65, 4.13, 4.41, h, h+.05, 'metal', '#383631')
        for y in (-8.77, -1.98):
            box(-9.28, -9.19, y, y+.11, .13, 2.43, 'wood', TRIM)
        for z in (.53, 1.36, 1.94):
            box(-9.18, -9.12, -8.43, -8.11, z, z+.056, 'metal', '#3e3730')
        for j in range(6):
            box(-9.27, -9.19, -2.66, -2.14, 1.62+.082*j, 1.66+.082*j, 'wood', '#203a29')
        # Wide painted rake on the upper gable.
        for y, h in ((-2.17, 4.14), (8, 4.33)):
            house.extrude([(y, h), (3.19, 7.53), (3.19, 7.39), (y, h-.14)],
                          -4.89, -4.64, 'wood', TRIM)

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
