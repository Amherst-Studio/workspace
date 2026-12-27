"""1780 Colonial. Surveyed slate gambrel, unequal ell, rear barn and twin stacks.
East photo supplies five shuttered bays, paired sidelights and full entablature.
Unseen additions, porch posts, photovoltaic framing and rear openings interpreted.
Sources and side-by-side evidence in out/research/toa-16155.md.
"""
from math import pi, radians

import shapely
from mesh import Mesh

NAME = 'twin_stack_gambrel'
IDS = ['toa-16155']
ANGLE = 1.54
WALL, TILE = 'clapboard', 'roof_slate'
SIDING, ROOF, TRIM = '#d0c1a2', '#494749', '#cdc2a2'
DOOR, GLASS, STONE = '#c6b893', '#252b2c', '#996e5c'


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

    span('y', -1, 10.6, [(7.35, 5.72), (9.36, 8.69), (12.62, 10.16),
                         (16.12, 8.62), (18.33, 5.81)], base=.69, lip=.17)
    for y, top in ((1.14, 11.62), (8.35, 11.49)):
        chimney(12.44, y, 9.38, top, .92)
    # North ell under the green roof and the link down the side of the court.
    span('x', -.16, 7.35, [(2.5, 3.66), (4.57, 4.03), (7.48, 5.86), (10.6, 3.84)],
         cover='#536754', base=.34)
    span('x', -4.42, -.16, [(1.98, 2.45), (7.45, 5.83), (10.6, 3.81)],
         cover='#556858', base=.23)
    span('y', -1.33, 5.96, [(-6.52, 2.07), (-4.57, 2.32)],
         cover='#586456', base=.12, lip=.12)
    span('x', -16.62, -3.89, [(-14.2, 2.59), (-8.53, 3.85), (-8.27, 5.03),
                              (-4.95, 7.14), (-1.32, 4.83)],
         finish='#9b8b70', cover='#67666a', base=.17)
    # Shutter pairs flank four bays below and five above.
    for y in (1.02, 2.83, 4.81, 6.86, 8.64):
        for z in (1.53, 4.05):
            if y == 4.81 and z < 2:
                continue
            sash('E', 18.33, y, z, .93, 1.42)
            for s in (-1, 1):
                u = y+s*.74
                box(18.34, 18.42, u-.179, u+.179, z-.02, z+1.46, 'wood', '#92906d')
                if not lod:
                    for h in (.07, .68, 1.34):
                        box(18.42, 18.448, u-.17, u+.17, z+h, z+h+.064, 'wood', '#a19773')
                    for j in range(12):
                        box(18.421, 18.439, u-.13, u+.13, z+.12+j*.106, z+.149+j*.106,
                            'wood', '#7c765a')
    for side, y in [('S', -1), ('N', 10.6)]:
        for x in (9.54, 15.69):
            for z in (1.5, 4.1):
                sash(side, y, x, z, .87, 1.39)
        sash(side, y, 12.58, 7.17, .84, 1.31)
    for y in (.48, 1.79):
        sash('W', 7.35, y, 3.74, .79, 1.14)
    # Central entrance with dark side glazing and a stepped cap.
    f = frame('E', 18.33, 4.81, .88, 1.28, 2.17, True)
    for s in (-1, 1):
        f.box(s*.657, s*.894, -.034, .01, .02, 2.18, 'glass', GLASS)
        f.box(s*.91, s*1.1, -.17, .012, -.04, 2.26, 'wood', TRIM)
        if not lod:
            f.box(s*1.12, s*1.21, -.23, -.02, 1.48, 1.65, 'metal', '#403731')
            for z in (.18, .96, 1.63):
                f.box(s*.09, s*.49, .073, .108, z, z+.41, 'wood', '#b8ac8d')
    for w, z, r in ((1.18, 2.26, .22), (1.26, 2.4, .31), (1.36, 2.54, .42)):
        f.box(-w, w, -r, .01, z, z+.14, 'wood', TRIM)
    f.box(-.54, -.46, -.046, .11, .93, 1.13, 'metal', '#534332')
    place(f, 'E', 4.81, 18.33, .88)
    for j in range(3):
        box(18.33+.44*j, 18.77+.44*j, 3.64, 5.98, -.42, .85-j*.16, 'stone', '#978671')
    # Ell and barn.
    for x in (-3.06, -.97, 1.34, 3.62, 5.76):
        sash('N', 10.6, x, 1.17, .93, 1.41, 2)
    for x in (.94, 4.63, 6.16):
        sash('S', 2.5, x, 1.34, .91, 1.38)
    for y in (.07, 2.34, 4.79):
        sash('W', -6.52, y, .77, .74, .95, 2, 2)
    sash('S', 1.98, -2.17, .87, 1.71, 1.03, 4, 2)
    place(frame('S', 2.5, 2.71, .52, 1, 2.11, True), 'S', 2.71, 2.5, .52)
    box(.08, 7.23, 1.24, 2.5, .18, .48, 'wood', '#897158')
    for x in (.24, 1.87, 3.59, 5.31, 7.08):
        box(x-.064, x+.064, 1.31, 1.46, .48, 3.32, 'wood', TRIM)
    house.extrude([(1.13, 3.24), (2.54, 3.54), (2.54, 3.66), (1.13, 3.36)],
                  0, 7.31, 'roof_seam', '#576453')
    for j in range(3):
        box(1.95, 3.49, 1.24-j*.38, .86-j*.38, -.46, .32-j*.18, 'stone', STONE)
    for y in (-11.36, -4.79):
        sash('W', -16.62, y, 1.05, 1.12, 1.16, 2, 2)
    for x in (-14.62, -10.46, -6.28):
        sash('S', -14.2, x, 1.09, 1.27, .89, 3, 2)
        sash('N', -1.32, x, 2.91, 1.15, 1.12, 2, 2)
    sash('E', -3.89, -4.79, 4.47, 1.31, 1.43, 2, 2)
    for y in (-11.51, -5.48):
        g = frame('E', -3.89, y, .18, 3.19, 2.44, True)
        for j in range(0 if lod else 15):
            u = -1.45+j*.2
            g.box(u, u+.036, .03, .11, .08, 2.35, 'wood', '#87765c')
        place(g, 'E', y, -3.89, .18)
    for j in range(8):
        house.extrude([(-12.66, 3.02), (-9.68, 3.68), (-9.68, 3.74), (-12.66, 3.08)],
                      -14.21+j, -13.25+j, 'glass', '#425264')
    if not lod:
        for y in (-.98, 10.47):
            box(18.34, 18.46, y, y+.1, .29, 5.52, 'metal', TRIM)
        box(18.32, 18.49, -1.04, 10.67, 5.42, 5.54, 'wood', TRIM)
    sash('E', -4.57, .07, .78, 1.21, 1.02, 3, 2)
    if not lod:
        box(-16.66, -16.55, -14.34, -14.19, -.06, 2.38, 'metal', TRIM)
        for y in (-11.51, -5.48):
            for u in (-.15, .15):
                box(-3.96, -3.81, y+u, y+u+.04, 1.07, 1.43, 'metal', '#45413d')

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
