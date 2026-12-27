"""Former restaurant. Brick and gallery from card 1874. Scan monitor and plant. Invented shopfront."""
NAME = 'south_amherst_15182'
IDS = ['toa-15182']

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
            f(a-.08, c+.08, -.095, .14, z-.06, z+.025, 'concrete' if door else 'paint', trim)
            f(a-.07, c+.07, -.075, .14, h-.04, h+.09, 'paint', trim)
            if door:
                f(a+.045, c-.045, .03, .12, z+.03, z+.35, 'paint', leaf)
                f(a+.04, c-.04, .02, .12, z+.95, z+1.05, 'paint', leaf)
                f(c-.17, c-.14, -.08, .03, z+.92, z+1.24, 'metal', '#c5ad76')
                f(c-.36, c-.06, .01, .125, h-.15, h-.055, 'metal', '#787571')
                f(a-.06, c+.06, -.39, .01, -1.15, z-.05, 'concrete', '#a19c90')
                f(a-.32, a-.14, -.19, 0, h-.33, h-.04, 'lit_glass', '#f4ddb0')
                f(a-.36, a-.10, -.22, .01, h-.04, h+.025, 'metal', '#45413b')
            else:
                f(a, c, .03, .12, h-.44, h-.36, 'paint', trim)
                for j in range(1, kind):
                    u = a + (c-a)*j/kind
                    f(u-.042, u+.042, -.025, .13, z, h, 'paint', trim)
        house.add(face, (x, y, 0), turn * quarter)

    glass, trim, leaf = '#334754', '#dddbc4', '#44605c'
    wall = ('brick', '#995d47')
    elevation(6.36, -9.2, 1, 18, 3.63, [
        (1, 4.5, .61, 2.77, 3), (4.9, 7.5, .61, 2.77, 2),
        (8.57, 9.68, .14, 2.33, 'door'), (10.45, 13.9, .61, 2.77, 3),
        (14.33, 17.1, .61, 2.77, 2)], *wall)
    elevation(6.36, 8.8, 2, 15.06, 3.6, [(1.1,4.15,.75,2.68,3),
        (5.2,7.8,.75,2.68,2), (11,12,.23,2.37,'door')], *wall)
    elevation(-8.7, 8.8, -1, 18, 3.42, [(2,3.6,1.44,2.5,2),
        (7.1,8.3,.17,2.29,'door'),(13,15,1.44,2.5,2)], *wall)
    elevation(-8.7, -9.2, 0, 15.06, 3.55, [(2.3,3.5,.13,2.28,'door'),
        (6.7,8.8,1.6,2.55,2), (11.1,14,.74,2.68,3)], *wall)
    # Low-slope membrane drains west. The raised transverse ridge breaks the deck.
    deck = Mesh()
    deck.extrude([(-8.8,3.35),(6.5,3.51),(6.5,3.87),(-8.8,3.46)],
                 -8.87,9.28,'roof_membrane','#cdcac1')
    house.add(deck,yaw=-quarter)
    house.extrude([(-3,3.41), (2.3,3.41), (-.31,4.98)], -8.74,8.22,*wall)
    house.extrude([(-3,3.48),(-.31,4.96),(2.35,3.48),(2.35,3.65),
                   (-.31,5.13),(-3,3.65)], -8.99,8.37,'roof_seam','#515a59')
    box(6.34,8.28,-10.95,10.47,3.35,3.88,'roof_membrane','#c8c4bd')
    box(2.58,6.34,8.77,10.47,3.36,3.86,'roof_membrane','#c8c4bd')
    box(8.24,8.39,-10.96,10.48,3.1,3.74,'paint',leaf)
    box(8.39,8.44,-10.96,10.48,3.12,3.21,'paint',trim)
    box(8.43,8.55,-2.56,1.94,3.27,4.07,'paint','#a14e3e')
    box(8.55,8.6,-2.44,1.82,3.36,3.98,'paint','#e1d1a5')
    for y in (-10.46,-8.65,-4.57,-1.21,1.08,4.9,8.3,10.12):
        box(7.84,8.08,y-.12,y+.12,-.55,3.37,'metal_panel',leaf)
        if not lod:
            box(7.73,8.19,y-.23,y+.23,-.48,.52,'brick',wall[1])
            box(7.69,8.23,y-.26,y+.26,.52,.6,'concrete',trim)
    box(6.23,8.34,-10.98,10.51,-.65,.075,'concrete','#aba497')
    for x,y,w,d,h in [
            (3.97,-3.95,1.58,.90,4.98), (3.86,-2.85,1.73,1.01,4.91), (-.46,-4.17,1.73,1.64,4.79),
            (-3.33,-3.95,1.06,.67,4.86), (2.32,-3.65,1.39,.67,4.46),
            (-5.68,-2.03,1.62,.78,5.23), (-2.54,-2.19,1.26,1.02,5.23),
            (3.68,3.41,1.36,2.33,4.59), (2.29,3.05,1.64,1.44,4.43)]:
        box(x-w/2,x+w/2,y-d/2,y+d/2,3.44,h,'metal_panel','#938f84')
        if not lod:
            box(x-w/2-.06,x+w/2+.06,y-d/2-(.16 if x > 3 and y < -3 else .06),y+d/2+.06,h,h+.09,'metal','#bebbad')
            for j in range(8):
                u = h-.13-j*.077
                box(x-w*.38,x+w*.38,y-d/2-.04,y-d/2,u,u+.039,'metal','#4d5250')
    # Cap on the entrance axis has a steep peak over a square curb.
    box(4.83,6.47,-1.12,.67,4.37,5.29,'clapboard',trim)
    box(5.11,6.17,-.93,.15,5.29,5.9,'metal_panel',leaf)
    for turn in range(4):
        vent = Mesh()
        # A flared hip protects the louver blades.
        vent.poly([(-.83,-.83,5.88),(.83,-.83,5.88),(.52,-.52,6.07),
                   (-.52,-.52,6.07)],'roof_seam','#454d4d')
        vent.poly([(-.52,-.52,6.07),(.52,-.52,6.07),(0,0,7.08)],'roof_seam','#454d4d')
        if not lod:
            for j in range(6):
                z = 5.33+j*.093
                vent.box(-.45,.45,-.61,-.51,z,z+.053,'metal',trim)
        house.add(vent,(5.64,-.39,0),turn*quarter)
    # Smaller exhaust boxes on the south deck and make-up air plenums.
    box(-6.19,-5.34,-7.79,-6.88,3.48,4.52,'metal_panel','#88877c')
    box(-5.34,-4.71,-7.56,-7.17,3.52,4.71,'metal_panel','#a29d91')
    for x in (1.94,3.49):
        house.tube((x,-6.06,3.69),(x,-6.06,4.85),.21,slot='metal',color='#a7a496')
    box(4.31,4.74,2.46,3.02,3.71,4.52,'metal_panel','#8e8e80')
    # Ducts linking the exhaust fans with the roof units.
    box(-1.74,-.24,-3.36,-1.77,3.69,4.39,'metal_panel','#aaa699')
    box(-3.75,-2.77,-3.62,-2.55,3.55,4.34,'metal_panel','#969489')
    box(2.97,4.25,-5.09,-4.63,3.72,4.54,'metal_panel','#a19d93')
    for x,y in [(-6.1,-1.04)]:
        house.tube((x,y,4.15),(x,y,5.97),.37,slot='metal',color='#827e75')
        house.tube((x,y,5.97),(x,y,6.16),.42,.39,slot='metal',color='#b3aea5')
    if not lod:
        for y in (-8.8, -1.6, 8.44):
            box(-8.89,-8.69,y-.09,y+.09,-.27,3.42,'metal','#848680')
        for y in (-3.96,-2.78):
            box(-9.1,-8.7,y,y+1,.68,1.86,'metal_panel','#868786')
            for j in range(9):
                z = .8 + j*.1
                box(-9.15,-9.1,y+.09,y+.91,z,z+.044,'metal','#444946')
    m.add(house,yaw=math.radians(-16.37))
