"""Goodwin Memorial Building. 2024 hip and cross gable, two separate porticoes.
West details from September Commons exterior, south from town's 1909 image.
North and east openings inferred. See the accompanying research for sources.
"""
from math import sin, cos, pi
from mesh import Mesh

NAME = 'goodwin_memorial'
IDS = ['ma-110300_899694']
BRICK = '#9b5833'
CREAM = '#ede7d6'
STONE = '#bbb5aa'
IRON = '#312f2e'
SLATE = '#656764'
GLASS = '#27323f'


def facade(lod, west, depth, toe):
    f = Mesh()
    B = f.box

    def plate(x,w,z,h,d,colour=CREAM,slot='paint',base=0):
        if slot=='glass' or min(w,h)<.06:
            f.poly([(x-w/2,-d,z),(x+w/2,-d,z),(x+w/2,-d,z+h),(x-w/2,-d,z+h)],slot,colour)
        else:
            B(x-w/2,x+w/2,-d,-base,z,z+h,slot,colour,skip='b')

    def arc(x,z,r,rise,width,d,colour,solid=False):
        n = 16 if not lod else 6
        def pt(i,a):
            return x+(r+a)*cos(i*pi/n),-d,z+(rise+a)*sin(i*pi/n)
        for i in range(n):
            f.poly([pt(i,0),pt(i+1,0),(x,-d,z)] if solid else
                   [pt(i,width),pt(i+1,width),pt(i+1,0),pt(i,0)],
                   'glass' if solid else 'stone',colour)

    def sash(x,w,z,h,arched=False):
        plate(x,w,z,h,.035,GLASS,'glass')
        plate(x,w+.27,z-.14,.14,.2,STONE,'stone')
        if arched:
            arc(x,z+h,w/2,w/2,0,.036,GLASS,True)
            arc(x,z+h,w/2,w/2,.16,.08,'#723b2f')
        if lod:
            plate(x,.051,z,h,.091)
            return
        for sign in (-1,1):
            plate(x+sign*w/2,.087,z,h,.115,CREAM)
        for dz in (0,h/2,h):
            plate(x,w,z+dz,.05,.099)
        for i in range(1,4):
            plate(x+w*(i/4-.5),.025,z,h,.075)
        if arched:
            for i in (1,3,5):
                plate(x,w,z+i*h/6,.025,.084)
            arc(x,z+h,w/2,w/2,.045,.095,CREAM)
            for i in range(1,6):
                f.tube((x,-.075,z+h),(x+w*.5*cos(i*pi/6),-.075,z+h+w*.5*sin(i*pi/6)),.016,n=5,color=CREAM)
            plate(x,.19,z+h+w/2,.32,.145,STONE,'stone')
            for sign in (-1,1):
                plate(x+sign*(w/2+.15),.29,z+h-.055,.115,.14,STONE,'stone')

    for sign in (-1,1):
        for x in ((2.76,5.55) if west else (3.92,)):
            sash(sign*x,.84,-.09,.58)
            sash(sign*x,1.04,1.73,1.84,True)
        if west:
            sash(sign*2.79,1.45,5.87,1.02)
        else:
            sash(sign*3.92,1.04,5.71,1.34)
    for x in ((-5.54,0,5.54) if west else (0,)):
        plate(x,1.62,5.89,.67,.071,CREAM,'stone')
        if not lod:
            plate(x,1.44,5.97,.5,.087,'#d1cabe','stone')
            for j in range(-4,5):
                plate(x+j*.14,.09,6.09+.013*j*j,.055,.104,CREAM,'stone')

    if west and not lod:
        # North end conduit, cutout and meter beside the basement light.
        plate(-7.47,.44,.02,.49,.21,'#676665','metal')
        f.tube((-7.47,-.2,.29),(-7.47,-.31,.29),.122,n=12,slot='metal',color='#aaa69b')
        for x in (-7.72,-7.23):
            f.tube((x,-.11,-.81),(x,-.11,.58),.034,n=6,slot='metal',color=IRON)
        f.tube((-7.72,-.11,.58),(-7.23,-.11,.58),.034,n=6,slot='metal',color=IRON)
        plate(0,5.62,7.09,.39,.064,'#d5cabb','stone')
    # Raised timber porch, with the centre open to the flight.
    floor = .96
    plate(0,3.83,-.91,floor+.75,depth,'#7c4435','brick')
    plate(0,3.98,floor-.16,.16,depth+.04,STONE,'stone')
    run = .285
    count = 9 if west else 10
    for i in range(count-1):
        y = depth+run*(count-1-i)
        top = toe+(floor-toe)*(i+1)/count
        start = len(f.v)
        B(-1.32,1.32,-y,-y+run,-.95,top,'stone',STONE,skip='bd')
        if not lod:
            B(-1.34,1.34,-y-.023,-y+.04,top-.04,top+.006,'stone','#d0cbc1')
        if not west and i < 3:
            # Ease out the crossfall over the lowest three nosings.
            for j in range(start,len(f.v)):
                x,y0,z = f.v[j]
                if z > -.94:
                    f.v[j] = (x,y0,z+x*.017*(3-i)/3)
    for sign in (-1,1):
        for dx in (1.41,1.88):
            x = sign*dx
            y = -depth+.27
            for z,w,h in ((.96,.44,.22),(3.72,.45,.16),(3.88,.5,.15)):
                B(x-w/2,x+w/2,y-w/2,y+w/2,z,z+h,'paint',CREAM)
            f.tube((x,y,1.18),(x,y,3.72),.169,.14,n=12 if not lod else 6,color=CREAM)
            if not lod:
                for z in (1.19,1.26,3.59,3.68):
                    f.tube((x,y,z),(x,y,z+.055),.186,n=12,color=CREAM)
        if lod:
            x = sign*1.24
            y = -depth-run*(count-1)
            low = toe+(floor-toe)/count+.86
            for yp,zp in ((y,low),(-depth,floor+.86)):
                f.tube((x,yp,zp-.92),(x,yp,zp),.045,n=5,color=IRON)
            f.tube((x,y,low),(x,-depth,floor+.86),.046,n=5,color=IRON)
        else:
            x = sign*1.24
            for i in range(count):
                y = -depth-run*(count-1-i)
                z = toe+(floor-toe)*(i+1)/count
                f.tube((x,y,z-.11),(x,y,z+.86),.023,n=6,slot='metal',color=IRON)
            for h in (.13,.86):
                f.tube((x,-depth-run*(count-1),toe+(floor-toe)/count+h),
                       (x,-depth,floor+h),.038,n=8,slot='metal',color=IRON)
    # Sidelights, elliptical fan and panelled leaf
    plate(0,2.39,floor,2.38,.066,CREAM)
    plate(0,1.04,floor+.02,2.2,.092,'#c4bdac','wood')
    plate(0,.79,2,.81,.104,GLASS,'glass')
    arc(0,3.34,1.19,.46,0,.085,GLASS,True)
    arc(0,3.34,1.19,.46,.1,.14,CREAM)
    for sign in (-1,1):
        plate(sign*.92,.31,1.35,1.87,.092,GLASS,'glass')
        plate(sign*.59,.1,floor+.01,2.4,.165)
        if not lod:
            for j in range(5):
                plate(sign*.92,.32,1.36+.39*j,.038,.114)
            plate(sign*.21,.36,1.1,.71,.109,CREAM,'wood')
            plate(sign*.21,.28,1.17,.57,.115,'#bcb49f','wood')
    if not lod:
        for z in (2.26,2.54):
            plate(0,.82,z,.035,.124)
        plate(0,.032,2.01,.79,.13)
        plate(.44,.078,1.83,.24,.145,'#9b7d44','metal')
        f.tube((.44,-.14,1.97),(.44,-.22,1.97),.037,n=8,slot='metal',color=IRON)
        f.tube((.44,-.22,1.97),(.3,-.22,1.97),.028,n=8,slot='metal',color=IRON)
        plate(0,.98,2.92,.065,.14,CREAM)
        for j in range(1,6):
            t = j*pi/6
            f.tube((0,-.1,3.35),(1.18*cos(t),-.1,3.35+.45*sin(t)),.018,n=5,color=CREAM)
        f.tube((0,-1,4.21),(0,-1,3.85),.025,color=IRON)
        f.tube((0,-1,3.85),(0,-1,3.61),.105,.074,slot='lit_glass',color='#ffe2ad')
    plate(0,4.46,4.03,.22,depth+.22)
    # Gable sections run out from the wall.
    def gable(width,base,peak,reach,col,slot):
        g = Mesh()
        g.extrude([(-width,base),(width,base),(0,peak)],0,reach,slot,col)
        g.f.pop()  # back cap buried in masonry
        f.add(g,yaw=-pi/2)
    gable(2.23,4.24,5.51,depth+.15,CREAM,'paint')
    gable(2.4,4.32,5.65,depth+.3,SLATE,'roof_slate')
    gable(2.23,4.31,5.53,depth+.33,CREAM,'paint')
    if not lod:
        arc(0,4.04,1.36,.54,0,depth+.345,'#635546',True)
        arc(0,4.04,1.36,.54,.12,depth+.35,CREAM)
    return f


def build(b,lod,m,pieces):
    a = Mesh()
    B = a.box
    B(-6.09,6.04,-7.98,8.84,-1.05,7.91,'brick',BRICK)
    for z,h,d,c in ((-.34,.14,.06,STONE),(7.51,.22,.12,'#cbc7b9'),(7.73,.23,.34,CREAM),(7.96,.23,.48,'#b8b7ad')):
        B(-6.09-d,6.04+d,-7.98-d,8.84+d,z,z+h,'stone',c)
    # Four measured slopes and southern transverse ridge
    sw,se,ne,nw = [(*p,8.19) for p in [(-6.15,-8.56),(6.65,-8.56),(6.65,9.12),(-6.15,9.12)]]
    u,v = (.25,-2.16,12.81),(.25,2.72,12.81)
    for face in ([sw,se,u],[se,ne,v,u],[ne,nw,v],[nw,sw,u,v]):
        a.poly(face,'roof_slate',SLATE)
    g = Mesh()
    g.extrude([(-3.75,8.14),(3.75,8.14),(0,11.1)],3.9,8.59,'roof_slate',SLATE)
    a.add(g,(.23,0,0),-pi/2)
    a.poly([(-3.42,-8.6,8.18),(3.88,-8.6,8.18),(.23,-8.6,11.05)],'brick',BRICK)
    for end in (-3.48,3.94):
        a.tube((end,-8.61,8.18),(.23,-8.61,11.09),.108,n=6,color=CREAM)
    a.add(facade(lod,True,1.7,-.58),(-6.09,.55,0),-pi/2)
    a.add(facade(lod,False,2.14,-.654),(.12,-7.98,0))
    for yaw,length,at,stations in ((pi,12.1,(0,8.84,0),[-3.94,0,3.94]),
                                    (pi/2,16.82,(6.04,.43,0),[-5.5,-2.7,2.7,5.5])):
        f = Mesh()
        for x in stations:
            for z,h in ((.35,.54),(1.78,2.24),(5.83,1.1)):
                f.box(x-.51,x+.51,-.044,0,z+.04,z+h-.04,'glass',GLASS,skip='b')
                f.box(x-.67,x+.67,-.17,0,z-.12,z,'stone',STONE,skip='b')
                if not lod:
                    for dx in (-.54,0,.54):
                        f.box(x+dx-.04,x+dx+.04,-.1,0,z+.02,z+h-.02,'paint',CREAM,skip='b')
                    for dz in (0,h/2,h):
                        f.box(x-.56,x+.56,-.118,-.04,z+dz,z+dz+.05,'paint',CREAM,skip='b')
        if not lod:
            for x in (-length/2+.25,length/2-.25):
                f.tube((x,-.12,-.72),(x,-.12,7.81),.073,n=8,slot='metal',color='#5e5049')
        a.add(f,at,yaw)
    if not lod:
        # Dentil course under the eave and twin snow rails above it.
        for j in range(108):
            y = -7.93+j*.155
            B(-6.34,-6.17,y,y+.07,7.59,7.74,'paint',CREAM)
            B(6.12,6.31,y,y+.07,7.59,7.74,'paint',CREAM)
        for x,z in ((-5.81,8.55),(-5.65,8.68)):
            a.tube((x,-7.55,z),(x,8.16,z),.028,n=6,slot='metal',color=IRON)
            for j in range(13):
                y = -7.4+1.28*j
                a.tube((x,y,z-.23),(x,y,z),.025,n=5,slot='metal',color=IRON)
    m.add(a,yaw=.037)
