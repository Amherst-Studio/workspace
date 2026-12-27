"""1870 connected farmhouse. Three measured roof levels and shallow window bay.
Town oblique gives the east lights, south entrance, chimney and enclosed porch.
Northern service entry, shed joinery and porch glazing subdivisions inferred.
Sources and side-by-side evidence in out/research/toa-16172.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'orchard_farmhouse'
IDS = ['toa-16172']
ANGLE = -.7
WALL, TILE = 'clapboard', 'roof_asphalt'
SIDING, ROOF, TRIM = '#d9dcd2', '#926c59', '#e5e4d7'
DOOR, GLASS, STONE = '#bfc5b5', '#304046', '#858174'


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

    span('x', 2.65, 13.19, [(-4.42, 3.66), (-.53, 6.76), (3.74, 3.57)], base=.64)
    span('x', -2.22, 2.65, [(-4.44, 3.18), (-2, 3.61), (.52, 5.25), (3.74, 3.14)], base=.54)
    span('x', -6.52, -2.22, [(-1.6, 3.72), (.52, 5.22), (3.74, 3.11)],
         finish='#c4cbc3', base=.39, lip=.15)
    span('x', -17.89, -6.52, [(-1.6, 2.62), (.41, 4.06), (2.63, 2.68)],
         finish='#b7bbaa', cover='#735444', base=.11, lip=.17)
    chimney(7.84, -.62, 5.96, 8.15, .87)
    for y in (-2.39, -.41, 1.66):
        sash('E', 13.19, y, 1.45, .86, 1.49)
    sash('E', 13.19, -.41, 4.26, .91, 1.55)
    sash('S', -4.42, 10.62, 1.42, .88, 1.55)
    for x in (2.66, 13.04):
        box(x, x+.14, -4.47, -4.4, .65, 3.55, 'wood', TRIM)
    # Projecting three-light bay with a shallow pent roof.
    span('x', 3.66, 5.52, [(-5.06, 3.22), (-4.39, 3.54)], base=.86, lip=.14)
    for x in (3.99, 4.59, 5.19):
        sash('S', -5.06, x, 1.26, .43, 1.76, 1, 1)
    for x in (-1.61, -.71, .19, 1.09, 1.99):
        sash('S', -4.44, x, 1.23, .74, 1.45, 1, 1)
    for y in (-3.82, -2.96, -2.1):
        sash('W', -2.22, y, 1.26, .67, 1.37, 1, 1)
    for x in (-5.27, -3.91, 3.7, 5.78, 9.24, 11.35):
        sash('N', 3.74, x, 1.38, .83, 1.36)
    for x in (-16.63, -12.06, -10.72, -8.01):
        sash('S', -1.6, x, .82, .94, 1.26, 2)
    for x in (-16.08, -12.54, -8.46):
        sash('N', 2.63, x, 1.26, 1.36, .81, 3, 1)
    sash('W', -17.89, .46, 1.01, 1.29, 1.03, 2)
    for side, plane, x, z in [('S', -4.42, 7.36, .96), ('N', 3.74, .78, .76),
                              ('S', -1.6, -14.42, .18)]:
        f = frame(side, plane, x, z, 1.04, 2.1, True)
        f.box(-.35, .35, .04, .095, .94, 1.85, 'glass', GLASS)
        if not lod:
            for u in (-.36, .03):
                f.box(u, u+.33, .076, .104, .13, .74, 'wood', '#a4ae9f')
            f.box(-.73, .73, -.153, .01, 2.22, 2.31, 'wood', TRIM)
            f.box(.33, .42, -.058, .11, .79, .96, 'metal', '#382f23')
        place(f, side, x, plane, z)
        step = Mesh()
        for j in range(4):
            step.box(-.64, .64, -.84-j*.33, -(.84+(j-1)*.33) if j else 0,
                     -1.04, -.036-j*.165, 'stone', STONE)
        place(step, side, x, plane, z)
    if not lod:
        box(11.95, 12.06, -4.56, -4.42, .34, 3.4, 'metal', TRIM)
        box(8.18, 8.36, -4.61, -4.4, 2.3, 2.59, 'lit_glass', '#efd4a1')
        box(8.16, 8.38, -4.65, -4.4, 2.59, 2.68, 'metal', '#393732')
        box(-7.19, -6.75, 2.63, 2.82, .93, 1.41, 'metal', '#76766c')
        box(3.88, 13.25, -4.59, -4.4, 3.38, 3.49, 'wood', TRIM)
    for x in (-5.53, -4.19, -2.97):
        sash('S', -1.6, x, 1.27, .87, 1.32, 2)
    if not lod:
        for x in (6.81, 7.92):
            house.tube((x, -5.15, .52), (x, -5.15, 1.79), .032, slot='metal', color='#464640')
            house.tube((x, -6.15, .17), (x, -6.15, 1.28), .032, slot='metal', color='#464640')
            house.tube((x, -5.11, 1.81), (x, -6.18, 1.27), .036, slot='metal', color='#464640')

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
