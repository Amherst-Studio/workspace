"""Card 2065: three upper sashes, paired lowers and post porch.
Rear enclosed addition from B24. Back and end openings conjectural."""
from math import pi
from mesh import Mesh

NAME = 'east_cross_hip'
IDS = ['toa-8980']


def build(b, lod, m, pieces):
    house = Mesh()
    frame = '#f5f2e9'
    siding = '#e5e2dc'
    shingles = '#d0cfcd'

    def block(x,X,y,Y,z,Z,c=frame,s='paint'):
        house.box(x,X,y,Y,z,Z,s,c)

    # Hip slopes meet along the broken east-west crest.
    block(-7.94,9.49,-4.9,4.02,-1.65,5.93,siding,'clapboard')
    block(-7.93,.05,4.01,5.08,-1.64,5.93,siding,'clapboard')
    block(.04,4.19,4.0,4.84,-1.63,5.92,siding,'clapboard')
    def hip(l,r,f,g,h,x,X,y,H):
        ring=[(l,f,h),(r,f,h),(r,g,h),(l,g,h)]
        A,B,C,D=ring
        U,V=(x,y,H),(X,y,H)
        for face in [[A,B,V,U],[B,C,V],[C,D,U,V],[D,A,U]]:
            house.poly(face,'roof_asphalt',shingles)
        block(l,r,f,g,h-.23,h,frame)
    hip(-8.17,9.69,-5.12,4.24,5.99,-3.48,5.02,-.55,8.99)
    hip(-8.15,4.37,-5.10,5.26,6.02,-3.31,-2.09,.12,9.25)
    block(-2.99,-2.27,2.72,3.48,6.48,8.84,'#905649','brick')
    block(-3.04,-2.22,2.67,3.53,8.84,8.98,'#a19e97','stone')
    block(4.02,4.59,.4,.96,7.55,9.88,'#b97a59','brick')
    block(3.96,4.65,.34,1.02,9.88,10.02,'#88867b','stone')

    def sash(x,y,z,angle=0,w=.89):
        panel=Mesh()
        def bar(l,r,f,t,u,v,c=frame,s='paint'):
            panel.box(l,r,f,t,u,v,s,c)
        d=w/2
        bar(-d,d,-.026,.012,0,1.39,'#293339','glass')
        for k in (-d,d):
            bar(k-.053,k+.053,-.14,.025,-.06,1.46)
        for k in ((0,1.39) if lod else (0,.71,1.39)):
            bar(-d,d,-.11,-.023,k-.035,k+.035)
        if not lod:
            bar(-d-.093,d+.093,-.19,.013,-.084,-.03)
            for k in (-w/6,w/6):
                bar(k-.014,k+.014,-.058,-.018,.704,1.38)
            bar(-d+.01,d-.01,-.068,-.036,1.05,1.075)
        house.add(panel,(x,y,z),angle)

    for x in (-6.42,-3.15,.14,3.44,7.11):
        sash(x,-4.9,4.16)
    for x in (-6.82,-5.81,-.35,.66,3.51,7.04):
        sash(x,-4.9,.96)
    for z in (.92,3.94):
        for y in (-2.41,1.52):
            sash(9.49,y,z,pi/2)
            sash(-7.94,y,z,-pi/2)
        for x in (5.8,8.08):
            sash(x,4.02,z,pi)
        sash(2.18,4.84,z,pi)
    for x in (-6.41,-3.3,-.9):
        sash(x,5.08,4.03,pi)

    # Porch deck and tapered shed canopy. Clear opening opposite the walk.
    block(-5.19,-1.59,-6.04,-4.88,-.52,.22,'#898579','wood')
    block(-5.24,-1.54,-6.10,-4.87,.22,.29)
    for x in (-4.99,-2.91,-1.77):
        block(x-.083,x+.083,-5.94,-5.77,.28,3.47)
        for z in (.29,3.28):
            block(x-.125,x+.125,-5.98,-5.73,z,z+.14)
    house.extrude([(-6.19,3.35),(-4.84,3.35),(-4.84,3.91),(-6.19,3.55)],-5.44,-1.38,'paint',frame)
    house.extrude([(-6.23,3.54),(-4.86,3.90),(-4.86,4),(-6.23,3.64)],-5.48,-1.34,'roof_asphalt','#a49da1')
    block(-4.58,-3.57,-4.96,-4.88,.29,2.67,'#8d8276','wood')
    block(-4.46,-3.69,-4.99,-4.93,1.55,2.46,'#334143','glass')
    for x in (-4.63,-3.52):
        block(x-.065,x+.065,-5.09,-4.89,.29,2.73)
    block(-4.73,-3.42,-5.12,-4.87,2.68,2.78)
    block(-3.71,-3.64,-5.06,-4.92,1.22,1.34,'#786440','metal')
    block(-3.28,-3.14,-5.1,-4.88,1.94,2.29,'#3d3934','metal')
    block(-3.26,-3.16,-5.13,-5.06,2.01,2.22,'#ffe7bc','lit_glass')
    # Low rear sunroom
    block(-7.19,.05,5.05,6.50,-1.59,3.56,'#bdb9af','clapboard')
    house.extrude([(5.01,3.52),(6.65,3.52),(6.65,3.69),(5.01,3.96)],-7.32,.15,'roof_asphalt',shingles)
    for x in (-6.32,-5.05,-3.78,-2.51,-1.24):
        sash(x,6.50,.94,pi,1.1)
    for x in (-7.83,9.38):
        block(x-.075,x+.075,-5,-4.85,-.92,5.82)
        if not lod:
            house.tube((x,-5.04,-.93),(x,-5.04,5.86),.047,color='#8c8983')
    m.add(house,yaw=1.902)
