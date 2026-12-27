"""Gas mart. B24 gables and tower, card 4264 storefront. Designed service sides."""
NAME = 'south_amherst_15218'
IDS = ['toa-15218']

import math
from mesh import Mesh


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box
    quarter = math.pi / 2

    def elevation(x, y, turn, length, height, openings, material, color, sill=-1.2):
        """Cut the wall around the scheduled lights, in metres along the face."""
        face = Mesh()
        f = face.box
        edges = sorted({0, length, *[u for left, right, *_ in openings for u in (left, right)]})
        for a, c in zip(edges, edges[1:]):
            z = sill
            for left, right, bottom, head, *_ in sorted(openings, key=lambda r: r[2]):
                if left <= a and c <= right:
                    if bottom > z:
                        f(a, c, 0, .16, z, bottom, material, color, skip='blr')
                    z = head
            if height > z:
                f(a, c, 0, .16, z, height, material, color, skip='blr')
        for a, c, z, h, kind in openings:
            center = (a + c) / 2
            door = kind == 'door'
            f(a, c, .13, .17, z, h, 'glass', glass)
            if lod:
                continue
            for u in (a, c):
                f(u-.045, u+.045, -.055, .135, z, h, 'paint', trim)
            f(a-.04, c+.04, -.095, .14, z-.06, z+.025, 'concrete' if door else 'paint', trim)
            f(a-.04, c+.04, -.075, .14, h-.04, h+.09, 'paint', trim)
            if door:
                f(a+.045, c-.045, .03, .12, z+.03, z+.35, 'paint', leaf)
                f(a+.04, c-.04, .02, .12, z+.95, z+1.05, 'paint', leaf)
                u = a+.14 if 9.3 < a < 9.4 else c-.17
                f(u, u+.03, -.08, .03, z+.92, z+1.24, 'metal', '#c5ad76')
                f(c-.36, c-.06, .01, .125, h-.15, h-.055, 'metal', '#787571')
                f(a-.06, c+.06, -.39, .01, -1.15, z-.05, 'concrete', '#a19c90')
                if turn == -1:
                    continue
                f(a-.32, a-.14, -.19, 0, h-.33, h-.04, 'lit_glass', '#f4ddb0')
                f(a-.36, a-.10, -.22, .01, h-.04, h+.025, 'metal', '#45413b')
            else:
                f(a, c, .045, .12, h-.60, h-.54, 'paint', trim)
                for j in range(1, kind):
                    u = a + (c-a)*j/kind
                    f(u-.027, u+.027, .02, .13, z, h, 'metal', trim)
        house.add(face, (x, y, 0), turn * quarter)

    trim, glass, leaf = '#e9e6dc', '#354354', '#733c40'
    vinyl = ('clapboard', '#d6cbbc')
    elevation(-7, 9.3, -1, 18.6, 3.72, [
        (2.35, 8.15, .88, 3.02, 5), (8.24, 9.25, .18, 2.43, 'door'),
        (9.35, 10.36, .18, 2.43, 'door'), (10.45, 16.25, .88, 3.02, 5)], *vinyl)
    elevation(7, -9.3, 1, 18.6, 3.72, [(2, 4, 1.5, 2.58, 2),
        (11.2, 12.3, .07, 2.22, 'door'), (15, 16.8, 1.6, 2.58, 2)], *vinyl)
    elevation(-7, -9.3, 0, 14, 3.72, [(1, 4.4, .88, 3.02, 3),
        (8.9, 10, .1, 2.22, 'door')], *vinyl)
    elevation(7, 9.3, 2, 14, 3.72, [(2, 4, 1.6, 2.65, 2), (10, 13, .9, 3, 3)], *vinyl)
    box(-7.12, -6.99, -1.08, 1.08, 2.48, 3.02, 'glass', glass)
    box(-7.27, -7, -1.10, 1.10, 3.02, 3.12, 'paint', trim)
    for y in (-.88,.88):
        box(-7.42,-7.24,y-.14,y+.14,3,3.15,'metal','#585451')
        box(-7.41,-7.26,y-.11,y+.11,2.95,3,'lit_glass','#f0dcb2')
    roof = Mesh()
    roof.extrude([(-7, 3.71), (7, 3.71), (0, 7.14)], -9.3, 9.3, *vinyl)
    roof.extrude([(-7.42, 3.48), (0, 7.12), (7.42, 3.48), (7.42, 3.68),
                  (0, 7.32), (-7.42, 3.68)], -9.61, 9.61, 'roof_asphalt', '#747274')
    house.add(roof, yaw=quarter)
    house.extrude([(-4, 4.08), (4, 4.08), (0, 6.16)], -5.98, -1.85, *vinyl)
    house.extrude([(-4.3, 3.9), (0, 6.14), (4.3, 3.9), (4.3, 4.09),
                   (0, 6.33), (-4.3, 4.09)], -6.18, -1.85, 'roof_asphalt', '#747274')
    box(-6.11, -5.92, -4, 4, 4.12, 4.29, 'paint', trim)
    box(-6.12, -6, -.65, .65, 4.56, 5.54, 'paint', '#9c3540')
    box(-.9, .9, -.9, .9, 6.68, 8.64, 'clapboard', trim)
    box(-1, 1, -1, 1, 8.54, 8.73, 'paint', '#e4dece')
    for j in range(4):
        side = Mesh()
        side.poly([(-1.13,-1.13,8.73), (1.13,-1.13,8.73), (0,0,10.05)],
                  'roof_slate', '#555662')
        side.box(-.55,.55,-.93,-.89,7.59,8.38,'metal','#737373')
        if not lod:
            for k in range(6):
                h = 7.62 + k*.13
                side.box(-.54,.54,-.97,-.93,h,h+.048,'paint',trim)
        house.add(side, yaw=j*quarter)
    if not lod:
        for x in (-7.04, 7.04):
            for y in (-9.1, 9.1):
                box(x-.07,x+.07,y-.07,y+.07,-.32,3.61,'metal',trim)
            box(x-.13,x+.13,-9.43,9.43,3.46,3.62,'paint',trim)
        for y in (-9.33, 9.33):
            box(-.72,.72,y-.06,y+.06,4.59,5.57,'metal','#817e76')
            for k in range(8):
                h = 4.64 + k*.12
                box(-.7,.7,y-.09,y+.09,h,h+.038,'paint',trim)
        for y in (-7.5, -2, 2, 7.5):
            house.tube((-7.78,y,-.35),(-7.78,y,1.03),.095,color='#b94537')
        for y in (-3.1, -2, -.9):
            box(7,7.44,y,y+.82,.4,1.67,'metal_panel','#918c7f')
            for k in range(6):
                h = .58 + .1*k
                box(7.44,7.49,y+.08,y+.74,h,h+.04,'metal','#575551')
    m.add(house, yaw=math.radians(-10.9))
