"""Condominium. 1820 town record, measured gable, ell and lean-to. Designed Federal-period exterior and later entries."""
NAME = 'south_amherst_15284'
IDS = ['toa-15284']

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
        if lod:
            f(0, length, 0, .1, sill, height, material, color, skip='blr')
            for a, c, z, h, kind in openings:
                face.poly([(a,-.02,z),(c,-.02,z),(c,-.02,h),(a,-.02,h)], 'glass', glass)
            house.add(face, (x, y, 0), turn * quarter)
            return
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
            for u in (a, c):
                f(u-.045, u+.045, -.055, .135, z, h, 'paint', trim)
            f(a-.08, c+.08, -.095, .14, z-.06, z+.025, 'concrete' if door else 'paint', trim)
            f(a-.07, c+.07, -.075, .14, h-.04, h+.09, 'paint', trim)
            if not door and turn == 1 and x > 8 and kind != 'small':
                for u in (a-.32,c+.09):
                    f(u,u+.23,-.07,0,z,h,'wood','#334e48')
                    for v in (z+.09, h-.57):
                        f(u+.04,u+.19,-.09,-.07,v,v+.46,'wood','#426358')
            if door:
                f(a+.045, c-.045, .03, .12, z+.03, z+.84, 'paint', leaf)
                f(a+.04, c-.04, .02, .12, z+.95, z+1.05, 'paint', leaf)
                f(c-.17, c-.14, -.08, .03, z+.92, z+1.24, 'metal', '#c5ad76')
                f(c-.36, c-.06, .01, .125, h-.15, h-.055, 'metal', '#787571')
                f(a-.06, c+.06, -.39, .01, -1.15, z-.05, 'concrete', '#a19c90')
                f(a-.32, a-.14, -.19, 0, h-.33, h-.04, 'lit_glass', '#f4ddb0')
                f(a-.36, a-.10, -.22, .01, h-.04, h+.025, 'metal', '#45413b')
            else:
                mid = (z+h)/2
                f(a,c,.018,.13,mid-.039,mid+.039,'paint',trim)
                for u in (a+(c-a)/3, c-(c-a)/3):
                    f(u-.014,u+.014,.06,.125,z+.03,h-.04,'paint',trim)
                for v in ((z+mid)/2,(mid+h)/2):
                    f(a,c,.042,.11,v-.016,v+.016,'paint',trim)
        house.add(face, (x, y, 0), turn * quarter)

    glass, trim, leaf = '#354552', '#eee6d4', '#5c3431'
    main = ('clapboard','#d8cfad')
    ell = ('clapboard','#c4bea4')

    def windows(xs,z):
        return [(u-.46,u+.46,z,z+1.43,'sash') for u in xs]

    # Five bays on the road. The little enclosed entry has its own low roof.
    elevation(9.12,-7.14,1,13.38,6.55,
              windows([1.49,4.01,9.36,11.88],1.04)+windows([1.49,4.01,6.69,9.36,11.88],4.07),*main)
    elevation(10.65,-1.62,1,2.36,3.14,[(.65,1.71,.47,2.65,'door')],*main,sill=-1.07)
    for y,x,turn in [(-1.62,9.12,0),(.74,10.65,2)]:
        elevation(x,y,turn,1.53,3.12,[(.42,1.11,1.06,2.47,'small')],*main)
    house.extrude([(-1.88,3.01),(.99,3.01),(-.45,3.87)],9.1,10.84,*main)
    house.extrude([(-1.95,2.95),(-.45,3.84),(1.06,2.95),(1.06,3.115),
                   (-.45,4),(-1.95,3.115)],9.1,10.96,'roof_asphalt','#737473')
    for j in range(3):
        box(10.69+.36*j,11.05+.36*j,-1.54,.66,-.6,.4-.15*j,'stone','#a49c8f')
    if not lod:
        for y in (-1.41,.53):
            for x,h in [(10.85,1.28),(11.58,.98)]:
                house.tube((x,y,.08),(x,y,h),.032,slot='metal',color='#343c3c')
            house.tube((10.85,y,1.28),(11.58,y,.98),.037,slot='metal',color='#343c3c')
            box(10.64,10.77,y-.07,y+.07,.45,3.02,'paint',trim)
            box(10.61,10.8,y-.12,y+.12,2.78,3.03,'paint',trim)
    elevation(-2.85,-7.14,0,11.97,6.55,windows([2.1,5.6,9.85],1.06)+
              windows([2.1,5.6,9.85],4.08),*main)
    elevation(9.12,6.24,2,11.97,6.55,windows([2,9.48],1.03)+windows([2,9.48],4.05),*main)
    elevation(-2.85,6.24,-1,5.52,6.55,windows([1.4,3.9],4.61),*main)
    roof = Mesh()
    roof.extrude([(-2.85,6.54),(9.12,6.54),(3.15,10.22)],-6.24,7.14,*main)
    roof.extrude([(-3.18,6.32),(3.15,10.2),(9.48,6.32),(9.48,6.52),
                  (3.15,10.4),(-3.18,6.52)],-6.52,7.46,'roof_asphalt','#707378')
    roof.extrude([(1.17,8.26),(5.02,8.26),(3.15,9.46)],-10.18,-6.24,*main)
    roof.extrude([(.99,8.14),(3.15,9.45),(5.24,8.14),(5.24,8.29),
                  (3.15,9.6),(.99,8.29)],-10.36,-6.21,'roof_asphalt','#696e74')
    house.add(roof,yaw=-quarter)
    elevation(5.02,10.18,2,3.85,8.27,windows([1.92],1.07)+windows([1.92],4.48),*main)
    for x,y,turn in [(1.17,10.18,-1),(5.02,6.24,1)]:
        elevation(x,y,turn,3.94,8.27,windows([1.83],4.11),*main)
    # Lower cross wing, single-storey north shed.
    elevation(-9.86,-7.14,0,7.01,6.52,windows([1.54,4.98],1.06)+windows([1.54,4.98],4.04),*ell)
    elevation(-9.86,.72,-1,7.86,6.52,windows([1.85,5.92],.86)+windows([1.85,5.92],3.91),*ell)
    elevation(-2.85,.72,2,7.01,6.52,windows([1.6,5.31],4.81),*ell,sill=4.12)
    house.extrude([(-7.14,6.5),(.72,6.5),(-3.23,8.31)],-9.86,-2.85,*ell)
    house.extrude([(-7.4,6.34),(-3.23,8.32),(1,6.34),(1,6.53),
                   (-3.23,8.51),(-7.4,6.53)],-10.07,.55,'roof_asphalt','#777979')
    elevation(-2.85,6.18,2,7.01,3.36,[(.86,1.91,.32,2.49,'door')]+windows([3.55,5.66],.89),*ell)
    elevation(-9.86,6.18,-1,5.46,3.36,windows([2.47],.83),*ell)
    house.extrude([(.71,3.35),(6.18,3.35),(.71,4.39)],-9.86,-2.85,*ell)
    house.extrude([(.67,4.33),(6.46,3.19),(6.46,3.38),(.67,4.52)],-10.1,-2.84,'roof_seam','#6c7575')
    if not lod:
        for x in (-2.85,9.13):
            for y in (-7.14,6.24):
                box(x-.09,x+.09,y-.086,y+.086,-.39,6.54,'wood',trim)
            box(x-.19,x+.19,-7.26,6.39,6.18,6.49,'wood',trim)
        for y in (-7.22,):
            for x in (1.92,4.34):
                box(x-.39,x+.39,y-.05,y+.05,7.13,8.47,'paint',trim)
                box(x-.31,x+.31,y-.07,y+.07,7.22,8.38,'glass',glass)
                box(x-.33,x+.33,y-.09,y+.09,7.76,7.82,'wood',trim)
        for y in (1.18,4.96):
            box(-10.12,-9.86,y,y+.7,.55,1.5,'metal_panel','#89877b')
            house.tube((-10,y+.35,1.5),(-10,y+.35,3.42),.038,slot='metal',color='#716f69')
        for y in (-.69,-.22):
            box(10.622,10.68,y-.19,y+.19,.62,1.17,'wood','#734136')
            box(10.68,10.708,y-.145,y+.145,.68,1.11,'wood','#65312b')
        for x in (-9.86,-2.85):
            box(x-.074,x+.074,-7.21,-7.07,-.42,6.5,'wood',trim)
        for x in (1.17,5.02):
            box(x-.07,x+.07,10.1,10.24,-.38,8.28,'wood',trim)
        box(2.52,3.72,10.17,10.24,6.87,7.94,'wood',trim)
        for j in range(8):
            z = 6.98+j*.111
            box(2.62,3.62,10.24,10.29,z,z+.068,'metal','#646354')
    m.add(house,yaw=math.radians(-6.12))
