"""Town photograph shows the brick east elevation. Roof arrays from aerial. Rear bays inferred."""
NAME = 'Brick ranch with a solar hip'
IDS = ['toa-10076']
WALL = '#cdb998'
ROOF = '#dad6c6'
SIDING = 'brick'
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

    box(-7.2,8.34,-4.94,3.72,-.78,.23,'concrete',STONE)
    box(-7.2,8.34,-4.94,3.72,.23,3.12,SIDING,WALL)
    box(-7.19,-3.15,3.71,7.35,-.6,3.03,SIDING,WALL)
    gable(2.35,7.35,3.15,7.19,3.02,3.85,True)
    # Hip planes and continuous boxed soffit.
    box(-7.51,8.65,-5.25,4.03,2.84,3.005,'paint',TRIM)
    a,b,c,d = [(-7.53,-5.27,2.99),(8.67,-5.27,2.99),
               (8.67,4.05,2.99),(-7.53,4.05,2.99)]
    l,r = (-2.87,-.61,4.87),(4.01,-.61,4.87)
    for plane in [(a,b,r,l),(b,c,r),(c,d,l,r),(d,a,l)]:
        house.poly(plane,'roof_asphalt',ROOF)
    # Stepped array on the east slope and two short banks beyond the ridge.
    def panel(x, y, width, depth):
        def corner(u,v):
            return (u,v,4.96-abs(v+.61)*1.88/4.66)
        house.poly([corner(x,y),corner(x+width,y),corner(x+width,y+depth),
                    corner(x,y+depth)],'glass','#2f3640')
    for row,count in enumerate((10,8,6)):
        for i in range(count):
            panel(-4.38+row*.99+i*.99,-4.43+row*1.02,.96,.99)
    for i in range(4):
        panel(-1.35+i*.97,.35,.94,.89)
    # The rear strip stops above the valley. Its corners follow the west pitch.
    for i in range(4):
        y = 2.87+i*.91
        house.poly([(-6.91,y,3.22),(-6.05,y,3.57),(-6.05,y+.88,3.57),
                    (-6.91,y+.88,3.22)],'glass','#323a44')
    # High returns at the south hip end, well outside the stepped bank.
    box(-7.32,-6.66,-2.87,-1.59,2.65,5.32,'brick','#955f50')
    box(-7.38,-6.60,-2.93,-1.53,5.32,5.43,'stone',STONE)
    window(-4.16,-4.94,.98,3.48,1.54,2)
    door(-.47,-4.94,.23,'#f0e9cf')
    for x in (2.75,6.52):
        window(x,-4.94,1.02,1.2,1.51)
        for side in (-1,1):
            u=x+.89*side
            box(u-.22,u+.22,-5.025,-4.925,.96,2.59,'paint','#eee6cb')
            if not lod:
                for j in range(16):
                    z=1.02+.094*j
                    box(u-.195,u+.195,-5.05,-5.02,z,z+.024,'wood',TRIM)
    # Entrance on the rising half of the lawn.
    box(-1.38,.45,-6.12,-4.91,-.46,.23,'concrete',STONE)
    box(-1.47,.54,-6.46,-6.11,-.45,.063,'concrete',STONE)
    for x in (-.86,2.1,6.08):
        window(x,3.72,1.14,1.55,1.31,2,pi)
    for y in (-2.8,.78):
        window(8.34,y,1.19,1.43,1.28,2,pi/2)
    window(-7.2,-.32,1.41,1.64,.94,2,-pi/2)
    window(-5.16,7.35,1.04,1.99,1.42,2,pi)
    if not lod:
        for x in (-5.07,-3.25):
            box(x-.022,x+.022,-5.058,-4.974,1.01,2.5,'paint',TRIM)
        for x in (-7.08,8.23):
            box(x-.05,x+.05,-5.09,-4.93,-.38,2.9,'metal',TRIM)
        box(.29,.46,-5.19,-4.92,1.85,2.13,'metal','#594934')
    m.add(house, yaw=1.45339)
