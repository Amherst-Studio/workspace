"""Converted barn with brown shingle upper storey and attached garage.
South elevation from the parcel photo. Side and rear fenestration inferred."""
from mesh import Mesh
from math import pi

NAME='northampton_barn'
IDS=['toa-8964']


def build(b,lod,m,pieces):
    barn=Mesh()
    white='#f4f2e9'
    cedar='#765243'
    wood='#a5794e'
    roof='#c4b498'

    def block(x,X,y,Y,z,Z,c=white,slot='paint'):
        barn.box(x,X,y,Y,z,Z,slot,c)

    def body(x,X,y,Y,h):
        block(x,X,y,Y,-1.82,.62,'#756e64','stone')
        block(x,X,y,Y,.62,3.99,white,'clapboard')
        block(x-.035,X+.035,y-.035,Y+.035,3.99,h,cedar,'wall_shingle')
        block(x-.11,X+.11,y-.11,Y+.11,3.89,4.04,'#634332','wood')

    def pitch(x,X,y,Y,z,Z,across=False):
        def p(a,b,h):
            return (-b,a,h) if across else (a,b,h)
        barn.poly([p(x,y,z),p(X,y,Z),p(X,Y,Z),p(x,Y,z)],'roof_asphalt',roof)
        barn.poly([p(x,y,z-.145),p(x,Y,z-.145),p(X,Y,Z-.145),p(X,y,Z-.145)],'wood','#564234')
        for a,A,h,H in [(x,X,z,Z)]:
            for c in (y,Y):
                barn.tube(p(a,c,h-.07),p(A,c,H-.07),.103,n=4,color='#674932')
        for a,h in [(x,z),(X,Z)]:
            if h<max(z,Z):
                barn.tube(p(a,y,h-.07),p(a,Y,h-.07),.105,n=4,color='#674932')

    body(-8.23,5.74,-9.3,4.43,7.13)
    pitch(-9.7,-2.59,-6.12,8.66,6.86,13.09,True)
    pitch(-2.59,4.87,-6.12,8.66,13.09,6.54,True)
    for x,d in [(-8.265,-1),(5.775,1)]:
        barn.poly([(x,-9.335,7.12),(x,4.465,6.87),(x,-2.59,13.07)][::d],'wall_shingle',cedar)
    body(-3.08,5.58,4.43,11.51,6.41)
    pitch(-3.52,1.12,.87,11.96,6.04,10.1)
    pitch(1.12,6.02,.87,11.96,10.1,5.89)
    barn.poly([(-3.11,11.545,6.36),(1.12,11.545,10.1),(5.61,11.545,6.24)],'wall_shingle',cedar)
    body(5.74,8.29,-4.9,3.38,4.18)
    barn.extrude([(-4.94,4.11),(1.34,4.11),(1.34,6.57),(-4.94,6.57)],5.78,8.33,"wall_shingle",cedar)
    barn.extrude([(-4.94,6.57),(-3.43,6.57),(-3.43,8.5),(-4.94,6.76)],5.78,8.33,"wall_shingle",cedar)
    pitch(5.65,8.67,-3.64,1.53,10.1,8.46)
    pitch(-5.36,-3.33,-8.63,-5.74,6.35,8.71,True)
    pitch(1.24,3.69,-8.66,-5.74,4.56,4.27,True)
    def lintel(x):
        return 10.1-(x-5.65)*1.64/3.02-.08
    for y,sign in [(-3.43,1),(1.34,-1)]:
        barn.poly([(5.78,y,6.57),(8.33,y,6.57),(8.33,y,lintel(8.33)),(5.78,y,lintel(5.78))][::sign],"wall_shingle",cedar)
    for x,sign in [(5.78,-1),(8.33,1)]:
        barn.poly([(x,-3.43,6.57),(x,1.34,6.57),(x,1.34,lintel(x)),(x,-3.43,lintel(x))][::sign],"wall_shingle",cedar)
    barn.extrude([(1.34,4.12),(3.41,4.12),(3.41,4.22),(1.34,4.473)],5.77,8.32,"wall_shingle",cedar)
    # Rear cross dormer over the east pitch
    block(2.22,5.6,5.45,7.96,6.09,8.52,cedar,"wall_shingle")
    pitch(5.17,6.72,-5.91,-1.38,8.32,9.84,True)
    pitch(6.72,8.27,-5.91,-1.38,9.84,8.32,True)
    barn.poly([(5.6,5.45,8.52),(5.6,7.96,8.52),(5.6,6.72,9.76)],"wall_shingle",cedar)
    for x,h in [(-4.1,14),(2.22,14.36)]:
        block(x-.37,x+.37,-3.27,-1.97,11.6,h,'#905343','brick')
        block(x-.44,x+.44,-3.34,-1.9,h,h+.13,'#835346','brick')

    def sash(x,y,z,w=1,h=1.62,turn=0,c=white):
        win=Mesh()
        a=w/2
        win.box(-a-.094,a+.094,-.057,.01,-.12,h+.11,'paint',c,'b')
        win.box(-a,a,-.079,-.05,0,h,'glass','#373f40','b')
        if not lod:
            for s in (-a,a):
                win.box(s-.044,s+.044,-.14,-.051,-.03,h+.03,'paint',c)
            win.box(-a-.15,a+.15,-.2,-.045,-.14,-.04,'wood',c)
            win.box(-a-.12,a+.12,-.16,-.04,h+.04,h+.14,'paint',c)
            win.box(-a,a,-.11,-.07,h*.44,h*.44+.05,'paint',c)
            win.box(-.021,.021,-.1,-.075,0,h,'paint',c)
        barn.add(win,(x,y,z),turn)

    for x in (-6.42,-3.54,-.41,3.47):
        sash(x,-9.3,1.1,1.01,2.09)
    for x in (-6.42,3.5):
        sash(x,-9.335,4.72,1.04,1.85,c='#b39370')
    for y in (-7,-3.94,-.64,2.26):
        sash(-8.23,y,.83,turn=-pi/2)
        sash(-8.265,y,4.87,turn=-pi/2,c=wood)
    for y in (6.18,9.62):
        for x,t in [(-3.08,-pi/2),(5.58,pi/2)]:
            sash(x,y,1.13,turn=t)
            sash(x+.035*(1 if t>0 else -1),y,4.61,h=1.28,turn=t,c=wood)
    for x in (-1.8,1.08,3.94):
        sash(x,11.51,1.1,turn=pi)
        sash(x,11.545,4.58,h=1.43,turn=pi,c=wood)
    sash(1.1,11.545,7.03,.96,1.23,pi,wood)
    sash(5.6,6.72,7.12,.96,1.05,pi/2,wood)
    # Projecting gable above the long wood gallery
    block(-2.89,.45,-9.62,-7.06,6.79,8.03,cedar,'wall_shingle')
    barn.poly([(-2.89,-9.62,8.03),(.45,-9.62,8.03),(-1.22,-9.62,9.31)],'wall_shingle',cedar)
    pitch(-3.15,-1.22,-9.99,-6.7,7.88,9.39)
    pitch(-1.22,.71,-9.99,-6.7,9.39,7.88)
    sash(-1.22,-9.62,7.72,.91,.55,c=wood)
    block(-1.97,-.52,-9.45,-9.32,4.17,6.52,wood,'wood')
    block(-1.82,-.67,-9.49,-9.44,4.33,6.4,'#484039','glass')
    block(-1.26,-1.22,-9.51,-9.47,4.36,6.37,wood)
    block(-7.86,.2,-10.86,-9.31,3.89,4.17,wood,'wood')
    for z in (4.26,5.31):
        block(-7.9,.24,-10.89,-10.78,z,z+.09,wood,'wood')
    for x in (-7.81,-5.21,-2.61,.13):
        block(x-.073,x+.073,-10.91,-10.76,4.17,5.45,wood,'wood')
        barn.tube((x,-10.64,3.92),(x,-9.24,3.49),.067,n=5,color='#544339')
    for x in (-7.81,.13):
        for z in (4.26,5.31):
            block(x-.05,x+.05,-10.77,-9.32,z,z+.085,wood,'wood')
    if not lod:
        for j in range(1,49):
            x=-7.81+j*.162
            block(x-.029,x+.029,-10.86,-10.81,4.34,5.32,wood,'wood')
        for x in (-7.81,.13):
            for j in range(9):
                y=-10.63+j*.15
                block(x-.03,x+.03,y-.03,y+.03,4.34,5.32,wood,'wood')

    # Narrow sectional door on edge 4. Apron follows the nearly level shelf.
    block(5.8,8.23,-5.03,-4.89,.66,3.28,'#e6e2d9','metal_panel')
    for x in (5.78,8.25):
        block(x-.073,x+.073,-5.12,-4.86,.64,3.3)
    block(5.65,8.4,-5.17,-4.85,3.3,3.51)
    for x in (6.59,7.43):
        block(x-.24,x+.24,-5.049,-5.026,2.46,2.86,'#394346','glass')
    if not lod:
        for j in range(1,6):
            z=.67+j*.43
            block(5.86,8.17,-5.043,-5.028,z,z+.017,'#a6a59e','metal')
    for x,X,z,Z in [(5.75,7.01,.64,.61),(7.01,8.28,.61,.60)]:
        barn.poly([(x,-6.4,z),(X,-6.4,Z),(X,-5,.665),(x,-5,.665)],'concrete','#a7a49a')
    for x in (6.39,7.61):
        sash(x,-4.94,4.79,.51,.9,c=wood)
    for x,X,z,Z in [(5.75,7.01,.64,.61),(7.01,8.28,.61,.60)]:
        barn.poly([(x,-6.4,-.14),(X,-6.4,-.14),(X,-6.4,Z),(x,-6.4,z)],"concrete","#a7a49a")
    for x,z in [(5.75,.64),(8.28,.60)]:
        side=[(x,-6.4,-.14),(x,-5,-.14),(x,-5,.665),(x,-6.4,z)]
        barn.poly(side if x>7 else side[::-1],"concrete","#a7a49a")
    m.add(barn,yaw=.467169849)
