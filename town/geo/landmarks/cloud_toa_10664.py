"""North gable and west flank from assessor image. Opposite windows inferred."""
NAME = 'Blue stepped farmhouse'
IDS = ['toa-10664']
WALL = '#487799'
ROOF = '#888989'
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

    # Lower service ell and tall street gable.
    box(-3.54,3.5,-7.39,2.45,-.76,.47,'stone',STONE)
    box(-3.54,3.5,-7.39,2.45,.47,5.48,SIDING,WALL)
    box(-3.53,3.51,2.44,7.23,-1.22,.42,'concrete',STONE)
    box(-3.53,3.51,2.44,7.23,.42,3.7,SIDING,WALL)
    gable(-7.39,2.45,-3.5,3.54,5.47,8.07,True)
    gable(2.43,7.23,-3.51,3.53,3.69,5.37,True)
    for x in (-1.71,1.6):
        window(x,-7.39,3.36,.89,1.94)
    window(-.06,-7.39,5.77,.61,1.12)
    window(.77,-7.39,1.06,2.54,1.53,3)
    door(-2.14,-7.39,.465,'#e0dfce')
    for y in (-5.08,.42):
        window(3.5,y,1.1,.94,1.92,1,pi/2)
        window(3.5,y,4.05,1.02,1.09,1,pi/2)
    for y in (3.39,6.1):
        window(3.51,y,1.12,.83,1.75,1,pi/2)
    for y in (-5.6,-1.2,1.34):
        window(-3.54,y,1.23,.96,1.6,1,-pi/2)
        window(-3.54,y,3.95,.88,1.19,1,-pi/2)
    window(-3.53,4.92,1.38,1.52,1.21,2,-pi/2)
    window(-1.84,7.23,1.24,1.48,1.36,2,pi)
    # Open shed porch, concrete feet and three rises at the walk.
    box(-3.51,3.48,-9.16,-7.37,.27,.465,'wood','#968875')
    for x in (-3.31,-1.04,3.29):
        box(x-.105,x+.105,-9.03,-8.82,-.35,2.78,'paint',TRIM)
        box(x-.17,x+.17,-9.09,-8.77,-.34,.34,'stone',STONE)
    box(-3.52,3.5,-9.08,-8.8,2.65,2.85,'wood',TRIM)
    house.extrude([(-9.38,2.71),(-7.36,3.12),(-7.36,3.26),(-9.38,2.85)],
                  -3.66,3.63,'roof_asphalt',ROOF)
    for j in range(2):
        box(-2.95,-1.37,-9.49-j*.32,-9.15-j*.32,-.33-j*.01,.296-j*.169,'concrete',STONE)
    for x in (-3.46,3.42):
        box(x-.065,x+.065,-7.47,-7.33,.44,5.46,'paint',TRIM)
    box(-.78,-.14,-1.81,-1.09,7.14,8.75,'brick','#804f43')
    box(-.86,-.06,-1.87,-1.03,8.75,8.85,'stone',STONE)
    house.tube((2.29,-2.86,5.7),(2.29,-2.86,8.31),.104,slot='metal',color=STONE)
    if not lod:
        for x in (-3.63,3.59):
            box(x-.061,x+.061,-7.46,-7.35,-.25,5.32,'metal',TRIM)
            box(x-.08,x+.08,-7.52,2.61,5.18,5.32,'metal',TRIM)
        for x in (-3.28,-1.09):
            box(x-.042,x+.042,-9.75,-9.67,-.26,1.03,'metal','#454345')
            house.tube((x,-9.71,1.04),(x,-8.9,1.48),.038,slot='metal',color='#454345')
        box(-1.02,3.32,-8.99,-8.88,1.22,1.31,'paint',TRIM)
        for i in range(25):
            x=-.87+.166*i
            box(x-.025,x+.025,-8.96,-8.91,.45,1.245,'wood',TRIM)
    m.add(house, yaw=3.07059)
