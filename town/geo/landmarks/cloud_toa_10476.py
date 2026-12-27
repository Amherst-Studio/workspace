"""East porch and triplet from the white elevation. Secondary elevations inferred."""
NAME = 'White cape on descending ground'
IDS = ['toa-10476']
WALL = '#e0e1d9'
ROOF = '#929394'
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
        block(-w, w, -.038, .016, 0, height, 'glass', GLASS, skip='b' if lod else '')
        for side in (-w, w):
            block(side-.045, side+.045, -.11, .01, -.04, height+.04, 'paint', TRIM, skip='b' if lod else '')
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

    # Deep rear foundation follows the large fall beyond the porch.
    box(-4.88,4.98,-5.84,5.86,-1.94,.47,'stone',STONE)
    box(-4.88,4.98,-5.84,5.86,.47,3.05,SIDING,WALL)
    gable(-5.84,5.86,-4.98,4.88,2.99,6.92,True)
    box(-.64,4.97,5.82,10.26,-2.24,.35,'stone','#85817c')
    box(-.64,4.97,5.82,10.26,.35,2.86,SIDING,WALL)
    gable(5.8,10.26,-4.97,.64,2.84,4.67,True)
    # Long shed dormer on the south, short transverse ridge to the north.
    dormer = Mesh()
    dormer.extrude([(-.46,3.03),(4.16,3.03),(4.16,5.24),(-.46,6.64)],
                   -4.42,4.9,SIDING,WALL)
    dormer.extrude([(4.32,5.19),(4.32,5.34),(.08,6.84),(.08,6.69)],
                   -4.56,5.02,'roof_asphalt',ROOF)
    house.add(dormer,yaw=pi/2)
    gable(1.44,4.98,-3.1,2.2,4.66,6.61)
    box(1.59,4.97,-3.1,2.2,2.98,4.68,SIDING,WALL)
    for x in (-1.78,-.58,.62):
        window(x,-5.84,3.87,.86,1.55)
    door(-1.65,-5.84,.595,'#49524b')
    window(1.27,-5.84,.97,1.84,1.63,2)
    # Open east porch, three supports and hipped leading edge.
    box(-4.87,3.45,-9.09,-5.82,.39,.595,'wood','#988c7d')
    for x in (-4.65,-.55,3.22):
        box(x-.12,x+.12,-8.99,-8.75,-.48,3.02,'paint',TRIM)
        box(x-.21,x+.21,-9.07,-8.67,-.51,.56,'stone',STONE)
        if not lod:
            for z in (.61,2.77):
                box(x-.156,x+.156,-9.03,-8.71,z,z+.12,'wood',TRIM)
    box(-5.02,3.62,-9.24,-5.81,2.88,3.05,'paint',TRIM)
    for a,c,d,e in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:
        p=[(-5.05,-9.27,3.03),(3.65,-9.27,3.03),(3.65,-5.78,3.03),(-5.05,-5.78,3.03),
           (-2.36,-6.32,3.58),(.96,-6.32,3.58),(.96,-5.79,3.58),(-2.36,-5.79,3.58)]
        house.poly([p[a],p[c],p[d],p[e]],'roof_asphalt',ROOF)
    # Shared nosing and walking height on both levels of detail.
    box(-2.52,-.86,-9.43,-9.08,-.34,.391,'concrete',STONE)
    box(-2.57,-.81,-9.46,-9.06,.378,.418,'stone','#adaba4')
    box(-5.01,3.61,-9.28,-9.19,2.846,2.982,'wood',TRIM)
    for y in (-3.41,-1.62,1.27,3.88):
        if abs(y)>3:
            window(-4.88,y,1.06,.85,1.58,1,-pi/2)
        window(-4.16,y,3.76,.79,1.21,1,-pi/2)
    window(4.98,-.41,3.61,1.77,1.51,2,pi/2)
    window(4.98,3.66,1.06,1.3,1.44,2,pi/2)
    window(2.02,10.26,1.04,1.95,1.21,2,pi)
    window(-3.06,5.86,1.13,1.24,1.18,2,pi)
    box(-6.57,-4.87,-1.64,2.18,-.58,2.96,SIDING,WALL)
    box(-6.7,-4.85,-1.78,2.33,2.93,3.16,'roof_asphalt',ROOF)
    window(-6.57,.22,1.15,1.98,1.39,3,-pi/2)
    box(1.3,1.91,-2.83,-2.1,5.24,7.12,'brick','#825848')
    if not lod:
        for x in (-1.78,-.58,.62):
            for dx in (-.145,.145):
                box(x+dx-.014,x+dx+.014,-5.934,-5.872,4.69,5.38,'paint',TRIM)
        # The white elevation shows an open porch and a ceiling fan.
        house.tube((-.08,-7.61,2.65),(-.08,-7.61,2.91),.035,slot='metal',color=TRIM)
        house.tube((-.08,-7.61,2.57),(-.08,-7.61,2.71),.134,slot='metal',color=TRIM)
        for j in range(4):
            blade = Mesh()
            blade.box(.1,.73,-.068,.068,0,.022,'wood','#d6d3be')
            house.add(blade,(-.08,-7.61,2.606),yaw=j*pi/2)
        for x in (-4.65,-.55,3.22):
            box(x-.174,x+.174,-9.044,-8.696,2.818,2.925,'wood',TRIM)
        for x in (-4.82,4.91):
            box(x-.052,x+.052,5.8,5.98,-1.55,2.93,'metal',TRIM)
    m.add(house, yaw=1.75924)
