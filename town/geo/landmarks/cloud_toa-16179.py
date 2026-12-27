"""1959 wood-shingled ranch. Three surveyed roof runs and mapped deck.
No matched elevation. Designed picture window, high bathroom lights,
recessed amber entrance and timber guard.
Sources and side-by-side evidence in out/research/toa-16179.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'brook_ranch'
IDS = ['toa-16179']
ANGLE = 46.14
WALL, TILE = 'wall_shingle', 'roof_asphalt'
SIDING, ROOF, TRIM = '#91755b', '#575959', '#e1d8be'
DOOR, GLASS, STONE = '#d18a3d', '#293e48', '#827d73'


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

    def sash(side, plane, u, z, w=.89, h=1.36, cols=1, rows=1):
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

    span('x', -7.62, -3.92, [(-2.15, 3.30), (.28, 5.07), (2.87, 3.4)], base=.47)
    span('x', -3.92, 3.65, [(-3.8, 3.38), (-.59, 5.67), (2.87, 3.39)], base=.38)
    span('x', 3.65, 8.34, [(-1.16, 2.68), (.69, 3.97), (2.87, 2.64)], base=.23)
    chimney(-4.14, -.48, 3.89, 5.93, .82)
    # Living room triptych and two shorter sliders on the projecting wing.
    for x, w in [(-2.92, .61), (-1.56, 1.85), (-.2, .61)]:
        sash('S', -3.8, x, .94, w, 1.72, 1, 2 if w < 1 else 1)
    sash('S', -3.8, 1.98, 1.49, 1.77, 1.15, 2)
    sash('W', -7.62, .32, 1.36, 2.2, 1.09, 3)
    sash('S', -2.15, -6.7, 1.32, .83, 1.32, 1, 2)
    for x, w, z in [(-6.2, 1.35, 1.5), (-3.1, .96, 1.91),
                    (-.6, 1.69, 1.43), (2.1, 1.33, 1.46), (6.1, 2.04, 1.15)]:
        sash('N', 2.87, x, z, w, 2.53-z, 2)
    sash('E', 8.34, .65, 1.16, 1.96, 1.14, 3)
    for x, y, z in [(-5.05, -2.15, .55), (4.83, -1.16, .39)]:
        leaf = frame('S', y, x, z, 1, 2.08, True)
        for j in range(3):
            h = 1.13+.28*j
            leaf.box(-.32, .31, .045, .105, h, h+.18, 'glass', GLASS)
        leaf.box(.31, .39, -.04, .11, .87, 1, 'metal', '#473a31')
        leaf.box(-.81, -.69, -.15, 0, 1.3, 1.66, 'lit_glass', '#ffd995')
        place(leaf, 'S', x, y, z)
    for j in range(4):
        box(-5.85, -4.24, -2.15-.41*j, -2.56-.41*j, -.68, .5-j*.178, 'stone', STONE)
    sash('S', -1.16, 6.96, 1.04, 1.54, 1.27, 2)
    box(3.66, 8.34, -3.28, -1.16, .12, .35, 'wood', '#926c47')
    for x in (3.77, 5.99, 8.24):
        box(x-.06, x+.06, -3.26, -3.14, -1.2, 1.26, 'wood', '#594034')
    for z in (.54, 1.24):
        box(3.66, 8.34, -3.28, -3.12, z, z+.074, 'wood', TRIM)
        box(8.15, 8.31, -3.12, -1.16, z, z+.074, 'wood', TRIM)
    if not lod:
        for j in range(28):
            x = 3.89+j*.156
            box(x, x+.045, -3.22, -3.17, .61, 1.24, 'wood', '#71503a')
        for x in (-7.48, 3.53, 8.22):
            box(x-.05, x+.05, 2.88, 2.98, .12, 2.45, 'metal', TRIM)
        box(-7.76, -7.62, 1.89, 2.29, 1.14, 1.67, 'metal', '#7a807b')
        # Dark pipe rail at the inset garden stair.
        for y, h in ((-2.45, 1.37), (-3.6, .87)):
            house.tube((-5.78, y, -.24), (-5.78, y, h), .033, slot='metal', color='#393333')
        house.tube((-5.78, -2.33, 1.42), (-5.78, -3.72, .82), .041, slot='metal', color='#393333')
        for x0, x1, y, z in ((-7.7, -4, -2.15, 3.04), (-4, 3.76, -3.8, 3.11),
                             (3.73, 8.4, -1.16, 2.39)):
            box(x0, x1, y-.18, y+.01, z, z+.11, 'wood', TRIM)
            box(x0+.12, x0+.22, y-.05, y, .38, z, 'wood', '#69503f')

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
