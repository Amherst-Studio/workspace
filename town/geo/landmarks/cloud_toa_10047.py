"""South-facing green ranch. Rear fenestration inferred from the street sash."""
NAME = 'Recessed entry ranch'
IDS = ['toa-10047']
WALL = '#527c67'
ROOF = '#525961'
SIDING = 'clapboard'
from math import pi
from mesh import Mesh

TRIM = '#eeeae0'
GLASS = '#344045'
STONE = '#999489'


def build(b, lod, m, pieces):
    house = Mesh()
    box = house.box

    def window(x, y, z, width, height, panes=1, angle=0):
        frame = Mesh()
        block = frame.box
        w = width / 2
        block(-w, w, -.038, .016, 0, height, 'glass', GLASS)
        for side in (-w, w):
            block(side-.045, side+.045, -.11, .01, -.04, height+.04, 'paint', TRIM)
        for h in (0, height):
            block(-w-.06, w+.06, -.145, .018, h-.043, h+.043, 'paint', TRIM)
        for i in range(1, panes):
            u = -w + width*i/panes
            block(u-.032, u+.032, -.093, -.035, .02, height-.02, 'paint', TRIM)
        if not lod:
            block(-w, w, -.076, -.033, height*.49, height*.49+.035, 'paint', TRIM)
            block(-w-.085, w+.085, -.19, .025, -.09, -.038, 'wood', TRIM)
        house.add(frame, (x, y, z), angle)

    def door(x, y, floor, colour):
        box(x-.48, x+.48, y-.05, y+.01, floor, floor+2.1, 'wood', colour)
        for u in (x-.51, x+.51):
            box(u-.05, u+.05, y-.14, y+.02, floor-.02, floor+2.17, 'paint', TRIM)
        box(x-.58, x+.58, y-.15, y+.015, floor+2.09, floor+2.2, 'paint', TRIM)
        box(x-.59, x+.59, y-.21, y+.04, floor-.05, floor+.012, 'metal', STONE)
        if not lod:
            box(x-.36, x+.36, y-.068, y-.04, floor+.9, floor+1.93, 'glass', GLASS)
            for h in (.18, .83, 1.95):
                box(x-.41, x+.41, y-.092, y-.053, floor+h, floor+h+.05, 'paint', TRIM)
            box(x+.37, x+.415, y-.16, y-.055, floor+.85, floor+1.03, 'metal', '#ad9260')

    def gable(a, c, left, right, eave, ridge, cross=False):
        # Closed rake and two shingled slopes in ridge coordinates.
        roof = Mesh()
        mid = (left+right)/2
        roof.extrude([(left,eave-.06),(right,eave-.06),(mid,ridge-.06)],
                     a, c, SIDING, WALL)
        drop = .28*(ridge-eave)/(mid-left)
        for y, h, end, top in ((left-.28,eave-drop,mid,ridge),
                               (mid,ridge,right+.28,eave-drop)):
            roof.extrude([(y,h-.125),(end,top-.125),(end,top),(y,h)],
                         a-.23, c+.23, 'roof_asphalt', ROOF)
        for y in (left-.28, right+.28):
            roof.box(a-.24,c+.24,y-.035,y+.035,eave-drop-.17,eave-drop+.012,'paint',TRIM)
        if not lod:
            roof.box(a-.24,c+.24,mid-.085,mid+.085,ridge-.05,ridge+.035,'roof_asphalt',ROOF)
            for u in (a-.262,c+.262):
                for y in (left-.28,right+.28):
                    roof.extrude([(y,eave-drop-.19),(mid,ridge-.19),(mid,ridge+.018),(y,eave-drop+.018)],
                                 u-.032,u+.032,'paint',TRIM)
        house.add(roof, yaw=pi/2 if cross else 0)

    # The porch occupies the last strip of the forward gable.
    for a,c,l,r in [(-8.17,9.97,-3.32,5.19),(-8.94,-1.94,-6.66,-2.4)]:
        base = .16 if l == -3.32 else .18
        box(a,c,l,r,-.65 if a > -8.5 else -.68,base,'concrete',STONE)
        box(a,c,l,r,base,2.96 if a > -8.5 else 2.95,SIDING,WALL)
    gable(-8.17,9.97,-3.32,5.19,2.96,5.05)
    gable(-6.66,.94,.43,8.94,2.95,5.07,True)
    window(-4.84,-6.66,1.84,1.55,.46,2)
    window(3.47,-3.32,1.01,3.1,1.27,2)
    for x in (1.67,5.27):
        box(x-.185,x+.185,-3.409,-3.295,.94,2.35,'wood','#2c4137')
        if not lod:
            for j in range(18):
                h = 1+j*.072
                box(x-.17,x+.17,-3.425,-3.4,h,h+.022,'paint','#394d41')
    for x,w in [(-6.2,1.48),(-2.1,.78),(1.6,2.2),(5.0,1.2)]:
        window(x,5.19,1.12,w,1.15,2,pi)
    for y in (-.8,2.8):
        window(-8.17,y,1.28,1.58,.98,2,-pi/2)
    window(9.97,2.48,1.45,1.25,.76,2,pi/2)
    box(-1.95,-.43,-6.66,-3.3,2.73,2.95,'wood',TRIM)
    box(-.65,-.52,-6.48,-6.35,-.5,2.75,'paint',TRIM)
    box(-1.93,1.22,-4.72,-3.29,-.41,.145,'concrete',STONE)
    box(-1.93,-.45,-6.6,-4.71,-.42,.128,'concrete',STONE)
    door(.23,-3.32,.145,'#3a493f')
    # Single garage with a slightly falling concrete drive lip.
    box(6.45,9.43,-3.38,-3.3,-.024,2.31,'metal_panel','#dfdfcf')
    for x in (6.41,9.47):
        box(x-.05,x+.05,-3.46,-3.31,-.14,2.38,'paint',TRIM)
    box(6.32,9.56,-3.47,-3.31,2.3,2.42,'paint',TRIM)
    # Fan the drive lip to the three measured grades along its outer edge.
    for x,z,q in [(6.35,-.070,-.043),(7.95,-.043,-.005)]:
        a,b,c,d = (x,-5.12,z),(x+1.6,-5.12,q),(x+1.6,-3.31,-.02),(x,-3.31,-.02)
        for tri in [(a,b,c),(a,c,d)]:
            house.poly(tri,'concrete',STONE)
        house.poly([(x,-5.12,-.23),(x+1.6,-5.12,-.23),b,a],'concrete',STONE)
    for x,z,sign in [(6.35,-.070,-1),(9.55,-.005,1)]:
        side=[(x,-5.12,-.23),(x,-3.31,-.23),(x,-3.31,-.02),(x,-5.12,z)]
        house.poly(side[::sign],'concrete',STONE)
    box(5.3,5.86,.08,.72,3.7,5.61,'brick','#844f41')
    box(5.23,5.93,.01,.79,5.61,5.72,'stone',STONE)
    if not lod:
        for u in (-.26,.74):
            box(u-.02,u+.02,-3.488,-3.44,.26,2.24,'metal','#bdbcb4')
        box(.17,.29,-3.414,-3.38,.35,.81,'wood','#516053')
        for z in (.53,1.11,1.69):
            box(6.49,9.39,-3.4,-3.37,z,z+.02,'metal','#a5a89e')
        for x in (-7.98,9.78):
            box(x-.06,x+.06,5.18,5.32,-.24,2.85,'metal',TRIM)
        box(1.03,1.22,-3.55,-3.31,1.69,1.98,'metal','#403e34')
    m.add(house, yaw=-0.06638)
