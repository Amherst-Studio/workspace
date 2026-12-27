"""Town card identifies arched side entry, twin garage, porch and chimney. Unseen openings inferred."""
NAME = 'Cape with paired red garage doors'
IDS = ['toa-10457']
WALL = '#c4b79a'
ROOF = '#858988'
SIDING = 'clapboard'
from math import pi, sin, cos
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

    # Garage gable with a side dormer and a lower link.
    box(-15.03,-7.28,-4.88,3.59,-1.31,.08,'concrete',STONE)
    box(-15.03,-7.28,-4.88,3.59,.08,3.52,SIDING,WALL)
    gable(-4.88,3.59,3.48,14.62,3.33,7.89,True)
    gable(-15.04,-9.21,-2.81,1.91,5.95,7.52)
    box(-15.02,-11.18,-2.81,1.91,3.47,5.83,SIDING,WALL)
    box(-7.3,.22,-4.86,4.9,-1.14,.14,'stone',STONE)
    box(-7.3,.22,-4.86,4.9,.14,3.8,SIDING,WALL)
    gable(-6.39,.32,-4.86,5.02,3.63,8.03)
    box(-4.92,-2.32,-3.94,-1.15,4.37,6.22,SIDING,WALL)
    house.extrude([(-4.14,6.13),(-.46,7.59),(-.46,7.74),(-4.14,6.28)],
                  -5.02,-2.19,'roof_asphalt',ROOF)
    box(-6.8,-.51,4.77,5.69,-.95,3.78,SIDING,WALL)
    box(-6.95,-.42,4.69,5.85,3.74,3.97,'roof_asphalt',ROOF)
    box(-4.83,.72,1.95,4.96,3.71,6.55,SIDING,WALL)
    house.extrude([(.21,7.79),(5.13,6.47),(5.13,6.67),(.21,7.99)],
                  -5.01,.82,'roof_asphalt',ROOF)
    # Tall transverse mass, lower chimney wing and stepped back wall.
    box(-1.41,7.13,-4.87,6.51,-1.26,.21,'stone',STONE)
    box(-1.41,7.13,-4.87,6.51,.21,5.96,SIDING,WALL)
    gable(-4.87,6.51,-7.13,1.41,5.91,9.75,True)
    # Broad high rear dormer and the return under its left cheek.
    box(-.33,2.91,3.18,5.29,5.8,8.71,SIDING,WALL)
    house.extrude([(3.03,8.83),(5.51,8.64),(5.51,8.83),(3.03,9.02)],
                  -.42,3.06,'roof_asphalt',ROOF)
    box(-1.49,.92,4.76,6.48,3.26,6.54,SIDING,WALL)
    box(4.32,10.39,-8.1,9,-1.02,.25,'stone',STONE)
    box(4.32,10.39,-8.1,9,.25,3.53,SIDING,WALL)
    gable(-8.1,9,-10.39,-4.32,3.52,6.36,True)
    box(5.38,10.38,-4.29,6.27,3.4,6.51,SIDING,WALL)
    rear = Mesh()
    rear.extrude([(-10.51,6.36),(-5.22,8.16),(-5.22,8.33),(-10.51,6.58)],
                 -4.39,6.39,'roof_asphalt',ROOF)
    rear.extrude([(-10.38,6.47),(-5.38,6.47),(-5.38,8.18)],
                 -4.29,6.27,SIDING,WALL)
    house.add(rear,yaw=pi/2)
    box(10.36,12.04,-2.3,4.57,-.91,3.47,SIDING,WALL)
    box(10.31,12.19,-2.45,4.72,3.44,3.73,'roof_asphalt',ROOF)
    # Each garage threshold descends independently along edge 11.
    for x,z,toe in [(-13.15,-.39,(-.599,-.529,-.464)),
                    (-9.91,-.28,(-.446,-.387,-.368))]:
        box(x-1.36,x+1.36,-4.951,-4.86,z,2.35,'wood','#ce1219')
        for u in (x-1.43,x+1.43):
            box(u-.07,u+.07,-5.04,-4.85,-.69,2.49,'paint',TRIM)
        box(x-1.51,x+1.51,-5.06,-4.84,2.35,2.51,'paint',TRIM)
        for j in (0,1):
            u = x-1.41+j*1.41
            a,c = (u,-6.74,toe[j]),(u+1.41,-6.74,toe[j+1])
            d,e = (u+1.41,-4.85,z),(u,-4.85,z)
            for face in [(a,c,d),(a,d,e),((u,-6.74,-.85),(u+1.41,-6.74,-.85),c,a)]:
                house.poly(face,'concrete',STONE)
        for sign in (-1,1):
            u=x+sign*1.41
            side=[(u,-6.74,-.85),(u,-4.85,-.85),(u,-4.85,z),(u,-6.74,toe[sign+1])]
            house.poly(side[::sign],'concrete',STONE)
        for i in range(4):
            u=x-1.18+i*.61
            box(u,u+.53,-4.98,-4.93,1.76,2.18,'glass',GLASS)
            if not lod:
                for v in (.11,.66,1.21):
                    box(u,u+.51,-4.97,-4.92,v,v+.46,'wood','#d51721')
    window(-9.18,-4.88,4.09,1.55,1.67,2)
    for x in (-10.89,-7.51):
        window(x,-4.88,4.09,.54,.79)
    door(-7.46,-4.88,.01,'#6f2f29')
    box(-8.06,-6.83,-5.84,-4.81,-.54,.01,'stone',STONE)
    box(-8.09,-6.8,-6.18,-5.83,-.52,-.17,'stone',STONE)
    # Porch and paired columns below the stepped roof.
    box(-6.85,4.32,-7.08,-4.82,-.77,.201,'stone',STONE)
    house.extrude([(-7.35,3.46),(-3.79,4.37),(-3.79,4.55),(-7.35,3.64)],
                  -7.68,4.44,'roof_asphalt',ROOF)
    box(-7.48,4.33,-7.24,-7.03,3.25,3.58,'paint',TRIM)
    for x in (-6.77,-3.53,1.38,4.08):
        # The masonry plinth carries a tapered painted shaft.
        def course(half, z):
            return [(x+u*half,-7.02+v*half,z) for u,v in
                    ((-1,-1),(1,-1),(1,1),(-1,1))]
        foot, head = course(.234,1.02), course(.142,3.29)
        for j in range(4):
            house.poly([foot[j-1],foot[j],head[j],head[j-1]],'paint',TRIM)
        house.poly(head,'paint',TRIM)
        if not lod:
            box(x-.29,x+.29,-7.31,-6.71,1.018,1.106,'paint',TRIM)
            box(x-.184,x+.184,-7.204,-6.836,3.165,3.31,'wood',TRIM)
        box(x-.28,x+.28,-7.29,-6.73,-.74,1.04,'stone','#ad9376')
    door(3.01,-4.87,.201,'#754239')
    box(2.13,3.76,-7.49,-7.07,-.85,.051,'stone',STONE)
    for x in (-5.61,-2.04,-.19):
        window(x,-4.86,.96,1.19,1.81,2)
    window(-3.62,-3.94,4.82,1.94,1.16,2)
    window(2.08,-4.87,5.01,2.74,1.69,3)
    for x in (5.63,9.09):
        window(x,-8.1,1.01,1.48,2.04,2)
        window(x,-8.1,3.85,.63,.73)
    box(6.78,7.94,-8.58,-7.85,-.71,6.81,'brick','#84493c')
    box(6.69,8.03,-8.67,-7.76,6.81,6.98,'stone',STONE)
    for x,y in [(-11,3.59),(-3.75,5.69),(1.24,6.51),(6.94,9)]:
        window(x,y,1.12,1.92,1.38,2,pi)
    window(12.04,.38,1.13,2.1,1.44,2,pi/2)
    window(-15.03,-.47,1.62,1.39,.79,2,-pi/2)
    if not lod:
        def arch(a):
            return (-7.46+.54*cos(a),-5.03,2.16+.41*sin(a))
        for j in range(12):
            house.tube(arch(j*pi/12),arch((j+1)*pi/12),.054,n=6,slot='paint',color=TRIM)
        for x in (-9.18,2.08):
            z=5.39 if x<0 else 6.29
            box(x-.75,x+.75,-4.987,-4.921,z,z+.045,'paint',TRIM)
        for x in (-10.89,-7.51):
            box(x-.021,x+.021,-4.988,-4.922,4.14,4.84,'paint',TRIM)
        # Narrow sidelights and transom visible under the porch roof.
        for x in (2.309,3.711):
            box(x-.105,x+.105,-4.939,-4.859,.44,2.26,'glass',GLASS)
            for z in (.55,1.92,2.18):
                box(x-.112,x+.112,-4.963,-4.927,z,z+.034,'wood','#754239')
        box(2.19,3.83,-4.934,-4.865,2.389,2.689,'glass',GLASS)
        for x in (2.19,2.47,3.01,3.55,3.83):
            box(x-.023,x+.023,-4.98,-4.922,2.39,2.71,'wood','#754239')
        box(2.15,3.87,-5.01,-4.855,2.68,2.74,'wood',TRIM)
        for j in range(41):
            x=-6.54+.18*j
            box(x-.022,x+.022,-7.09,-7.03,.18,1.09,'paint','#8f3935')
        box(-6.67,1.32,-7.14,-6.99,1.05,1.16,'wood','#843632')
    m.add(house, yaw=1.73363)
