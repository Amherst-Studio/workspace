"""Lederle Graduate Research Center, UMass Amherst: tower (toa-4422) and low-rise (toa-4419).
The records call both 'Goessmann Laboratory'; position, height and plan say they are Lederle.

KNOWN (measured, USGS QL1 lidar of 2015 and the record rings):
 tower: pinwheel plan turned 23.4 degrees; main roof 70.8 m, north arm 75.2, penthouse and south parapet block 80.9,
 lift core 79.8, stair shafts 70.8-80.9, cooling fans to 85.4; arm ends are solid piers about 3.5-4 m wide with the field
 between them set back about 0.9 m; horizontal lines every 2.2 m (4.4 m storey) with a 1.5 m gap in the returns (read as
 ribbon windows) on the north and west arms, none on the south arm; an enclosed bridge to the low-rise, top 9 m.
 low-rise: roof 12.2 m, projecting horizontal ledges near 4 m and 8.2 m, ground floor set back, proud uprights about
 every 6.7 m on top, stair towers 14.9 m, roof plant screen 18.4 m, a barrel rooflight or tank on the north bar.
READ (Wikipedia, YouMass snippet): 16 storeys, 1966-1972, Campbell, Aldrich & Nulty, unadorned poured concrete.
INFERRED: window heights and sills from the lidar lines; the blank south arm with slit windows; bridge glazing.
ART PASS: deep precast fins on every arm field and ribs on wide end walls (the brief asks for strong vertical and grid relief;
not checked against a photo), pale concrete, blinds, deeper unbroken low-rise bands, ground-level vents, lamps and conduits.
INVENTED: fins, ribs, blinds, all colours, mullion spacing, doors, canopies, steps, louvres, ducts, dock, roof details. No photo was seen.
"""
import math
from mesh import Mesh
from shapely.geometry import Polygon

NAME='lederle'
IDS=['toa-4422','toa-4419']
TOWER=(-1042.68,432.06)                      # tower origin, map x and north
YAW=math.atan2(.3977,.9175)

CON='#c0beb5';PIER='#c6c3ba';SPAN='#a6a196';LEDGE='#cfccc2';STAIN='#948c7c';DARK='#6f6a60';SHADE='#8a8475'
LIFT='#c3c0b7';STREAK='#b3afa4';BLIND='#a8a596';WALL='stucco'       # smooth cast concrete on the tower, so the board lines do not fight the verticals
GLASS='#2c3940';GLASS2='#36444c';FRAME='#45464a';DOOR='#3b4448';STEEL='#8a8d8e';ROOF='#6f6d69';PLANT='#9a9c9b'
FL=4.4;BASE=-2.2

def face(m,p0,p1,fn):
    """Draw in wall coordinates: x along p0->p1 (left to right from outside), -y outward, z up."""
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='concrete'):
    """Flat quad facing out, d metres outward of the wall plane."""
    f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='concrete',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)
def cap(m,pts,z,color,slot='roof_membrane'):
    m.poly([(x,y,z) for x,y in pts],slot,color)
def rect(u0,u1,v0,v1):return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
def prism(m,pts,z0,z1,color,slot='concrete',top=True,bottom=False,skip=(),topcol=ROOF):
    for i,a in enumerate(pts):
        b=pts[(i+1)%len(pts)]
        if i in skip:continue
        m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color)
    if top:cap(m,pts,z1,topcol,'roof_membrane' if topcol==ROOF else slot)
    if bottom:m.poly([(x,y,z0) for x,y in reversed(pts)],slot,color)

# ---------------------------------------------------------------- tower walls
def solid(m,p0,p1,z1,lod,color=PIER,z0=BASE,joints=True,ribs=True):
    """Blank poured concrete, in storey lifts of two close tones with recessed-looking joint lines."""
    def fn(f,L):
        if ribs and L>=8:                                    # wide blank walls: precast ribs above the base
            n=round(L/3.3);a=max(z0,9.0)
            for i in range(1,n):
                x=i*L/n
                if lod:q(f,x-.16,x+.16,a,z1-.6,.05,LEDGE)
                else:bx(f,x-.16,x+.16,0,.34,a,z1-.6,LEDGE,WALL,'b')
        if lod:q(f,0,L,z0,z1,0,color,WALL);return
        z=z0;k=0
        while z<z1-.01:
            n=min(z1,(math.floor((z+.01)/FL)+1)*FL)
            if z1-n<.6:n=z1
            q(f,0,L,z,n,0,color if k%2 or color!=PIER else LIFT,WALL)
            if joints and n<z1-.5:q(f,.04,L-.04,n-.05,n+.05,.006,SHADE)
            if n-z>2 and L>1.5:                              # rain streaks below the lift joints
                for j in range(int(L//3.5)+1):
                    h=(j*37+k*11+int(L*3))%13;x=.3+h/13*(L-.9)
                    if h<3:q(f,x,x+.12+(h%3)*.14,n-.5-(h%5)*.22,n-.07,.005,STREAK,WALL)
            z=n;k+=1
        if z0<0:                                             # what a walker sees: damp base, lamp, intake, conduit
            q(f,0,L,z0,.55,.012,SPAN)
            if 2.8<L<8:
                bx(f,L*.82-.13,L*.82+.13,0,.2,2.7,2.95,'#d8d4c4','metal')
                bx(f,L*.82-.02,L*.82+.02,0,.075,2.95,8.6,DARK,'metal','bd')
                if int(L*5)%2:
                    q(f,L*.2,L*.2+1.1,5.3,6.4,.012,DARK,'metal_panel')
                    for j in range(4):bx(f,L*.2+.04,L*.2+1.06,.012,.06,5.42+j*.24,5.48+j*.24,STEEL,'metal','blr')
            elif L>=8:
                n=round(L/3.3)
                for i in range(n):
                    x=(i+.5)*L/n
                    if i%3==1:continue
                    q(f,x-.95,x+.95,5.4,7.2,.012,DARK,'metal_panel')
                    for j in range(5):bx(f,x-.9,x+.9,.012,.07,5.55+j*.33,5.63+j*.33,STEEL,'metal','blr')
    face(m,p0,p1,fn)

def ribbons(m,p0,p1,top,lod,glass=True,ground=True,z0=BASE):
    """The set-back field of an arm: spandrels, ledges and recessed ribbon windows, one band a storey."""
    def fn(f,L):
        floors=[k for k in range(int(top//FL)) if k*FL+3.2<top-.5]
        if lod:
            q(f,0,L,z0,top,0,SPAN)
            for k in floors[2:]:
                if glass:q(f,.2,L-.2,k*FL+1.4,k*FL+2.9,.03,GLASS,'glass')
                else:q(f,.2,L-.2,k*FL+2.95,k*FL+3.15,.03,LEDGE)
            n=max(1,round(L/(4.1 if glass else 2.6)))
            for i in range(1,n):q(f,i*L/n-.2,i*L/n+.2,9.0,top-.93,.05,LEDGE)
            q(f,.4,L-.4,1,7.6,.018,GLASS,'glass');return
        z=z0
        def wall(a,b,col):
            if b-a>.001:q(f,0,L,a,b,0,col)
        nb=max(1,round(L/(4.1 if glass else 2.6)));bw=L/nb
        for k in floors:
            b=k*FL
            if k<2:continue
            s,h=b+1.4,b+2.9
            if k==2:z=max(z,9.0)
            if glass:
                wall(z,s,SPAN)
                # reveal and glass
                f.poly([(0,0,s),(L,0,s),(L,.36,s),(0,.36,s)],'concrete',LEDGE)
                f.poly([(0,.36,h),(L,.36,h),(L,0,h),(0,0,h)],'concrete',SHADE)
                f.poly([(0,.36,s),(0,.36,h),(0,0,h),(0,0,s)],'concrete',SHADE)
                f.poly([(L,0,s),(L,0,h),(L,.36,h),(L,.36,s)],'concrete',SHADE)
                q(f,0,L,s,h,-.36,GLASS if (k*7)%3 else GLASS2,'glass')
                for i in range(nb):
                    x=i*bw
                    if i:bx(f,x-.16,x+.16,-.36,.0,s,h,PIER,skip='bud')
                    bx(f,x+bw/2-.035,x+bw/2+.035,-.36,-.3,s,h,FRAME,'metal','bud')
                    v=(i*7+k*3+int(L))%9                       # drawn blinds, never the same two floors running
                    if v<4:q(f,x+.18,x+(bw/2-.05 if v<2 else bw-.18),h-.3-v*.27,h-.01,-.35,BLIND,'paint')
                z=h
                bx(f,0,L,0,.18,s-.18,s,LEDGE,skip='blr')
                bx(f,0,L,0,.25,h,h+.24,LEDGE,skip='blr')
                for i in range(nb):                              # weather streaks under the sill
                    x=i*bw+.5+((i*13+k*5)%7)*.35
                    if x+.5<L:q(f,x,x+.22+((i+k)%3)*.12,s-.85-((i*k)%4)*.12,s-.2,.005,STAIN)
            else:
                wall(z,b+3.1,SPAN if k%2 else CON);z=b+3.1
                bx(f,0,L,0,.14,b+2.95,b+3.12,LEDGE,skip='blr')
                q(f,.05,L-.05,b+.88,b+.97,.006,SHADE)
                for i in (0,nb-1):                               # a few slit windows only, mid bay
                    x=(i+.5)*bw
                    q(f,x-.3,x+.3,b+1.2,b+2.8,.008,DARK)
                    q(f,x-.2,x+.2,b+1.3,b+2.7,.016,GLASS,'glass')
        wall(z,top,PIER)
        for i in range(1,nb):                                    # deep precast fins, the tower's vertical grain
            bx(f,i*bw-.17,i*bw+.17,0,.62 if glass else .5,9.0,top-.93,LEDGE,WALL,'b')
        # two-storey base with a projecting belt at 8.8 m
        bx(f,0,L,0,.75,8.5,9.0,LEDGE,skip='b')
        if ground:
            wall(z0,.9,SHADE);wall(3.5,5.2,SPAN);wall(7.6,9.0,SPAN)
            for a,b in ((.9,3.5),(5.2,7.6)):
                for i in range(nb):
                    x0,x1=i*bw+.35,(i+1)*bw-.35
                    wall_x=(i*bw,x0),(x1,(i+1)*bw)
                    for c,d in wall_x:q(f,c,d,a,b,0,PIER)
                    q(f,x0,x1,a,b,-.3,GLASS,'glass')
                    f.poly([(x0,0,a),(x1,0,a),(x1,.3,a),(x0,.3,a)],'concrete',LEDGE)
                    f.poly([(x0,.3,b),(x1,.3,b),(x1,0,b),(x0,0,b)],'concrete',SHADE)
                    f.poly([(x0,.3,a),(x0,.3,b),(x0,0,b),(x0,0,a)],'concrete',SHADE)
                    f.poly([(x1,0,a),(x1,0,b),(x1,.3,b),(x1,.3,a)],'concrete',SHADE)
                    for t in (1,2):
                        x=x0+(x1-x0)*t/3;bx(f,x-.03,x+.03,-.3,-.24,a,b,FRAME,'metal','bud')
        else:wall(z0,9.0,SPAN)
    face(m,p0,p1,fn)

def field(m,p0,p1,a,b,depth,top,lod,glass=True,ground=True,parapet=True):
    """A long arm face p0->p1: solid end piers of width a and b, the middle set back by depth."""
    L=math.dist(p0,p1);t=((p1[0]-p0[0])/L,(p1[1]-p0[1])/L);n=(t[1],-t[0])
    at=lambda s,d=0:(p0[0]+t[0]*s+n[0]*d,p0[1]+t[1]*s+n[1]*d)
    solid(m,p0,at(a),top,lod);solid(m,at(L-b),p1,top,lod)
    solid(m,at(a),at(a,-depth),top,lod,CON,joints=False);solid(m,at(L-b,-depth),at(L-b),top,lod,CON,joints=False)
    ribbons(m,at(a,-depth),at(L-b,-depth),top,lod,glass,ground)
    lid=lambda z:[(*at(a,-depth),z),(*at(a),z),(*at(L-b),z),(*at(L-b,-depth),z)]
    m.poly(lid(top-.015),'concrete',LEDGE);m.poly(lid(top-.05)[::-1],'concrete',LEDGE)      # seen from above, and from the ground
    if lod==0:face(m,at(a),at(L-b),lambda f,w:bx(f,0,w,-.3,.0,top-.9,top-.004,PIER,skip='bu'))

def parapet(m,pts,z,h,lod,col=LEDGE):
    for i,p in enumerate(pts):
        r=pts[(i+1)%len(pts)]
        def fn(f,L):
            if lod:f.poly([(L,.3,z),(0,.3,z),(0,.3,z+h),(L,.3,z+h)],'concrete',col);return
            f.poly([(L,.3,z),(0,.3,z),(0,.3,z+h),(L,.3,z+h)],'concrete',SHADE)
            f.poly([(0,0,z+h),(L,0,z+h),(L-.3,.3,z+h),(.3,.3,z+h)],'metal',STEEL)
        face(m,p,r,fn)

def louvre(m,p0,p1,s0,s1,z0,z1,lod):
    def fn(f,L):
        q(f,s0,s1,z0,z1,.02,DARK,'metal_panel')
        if lod:return
        z=z0+.12
        while z<z1-.15:bx(f,s0+.08,s1-.08,.02,.1,z,z+.07,STEEL,'metal','blr');z+=.3
    face(m,p0,p1,fn)

def doors(m,p0,p1,s,lod,n=2,z=0,canopy=True,wide=1.0):
    def fn(f,L):
        w=n*wide
        q(f,s-w/2-.12,s+w/2+.12,z,z+2.75,.03,FRAME,'metal')
        for i in range(n):
            x=s-w/2+i*wide
            q(f,x+.06,x+wide-.06,z+.1,z+2.1,.045,DOOR,'metal')
            q(f,x+.16,x+wide-.16,z+.9,z+1.95,.06,GLASS,'glass')
            if not lod:bx(f,x+wide-.2,x+wide-.15,.045,.12,z+.95,z+1.25,STEEL,'metal')
        q(f,s-w/2,s+w/2,z+2.18,z+2.68,.045,GLASS2,'glass')
        if canopy:
            bx(f,s-w/2-.8,s+w/2+.8,0,1.8,z+3.0,z+3.35,LEDGE)
            if not lod:
                for x in (s-w/2,s+w/2):bx(f,x-.12,x+.12,.5,.74,z+2.97,z+3.0,'#d8d4c4','metal',skip='u')
    face(m,p0,p1,fn)

def fan(m,u,v,r,z0,z1,lod):
    n=8 if lod else 14
    m.lathe([(r*.92,z0),(r*.92,z1-1.0),(r,z1-.7),(r,z1)],n,(u,v),'metal_panel',PLANT)
    m.lathe([(r,z1),(r*.82,z1)],n,(u,v),'metal',STEEL,False)
    m.lathe([(r*.82,z1),(r*.82,z1-.5),(0,z1-.5)],n,(u,v),'metal',FRAME,False)

# ---------------------------------------------------------------- tower
def tower(m,lod):
    # north arm: 17 storeys, a penthouse in the middle of its roof
    field(m,(14.05,9),(14.05,31.1),3.2,3.1,.9,75.2,lod)
    field(m,(-5.5,31.1),(-5.5,9),3.1,3.2,.9,75.2,lod)
    solid(m,(-5.5,9),(14.05,9),75.2,lod)
    solid(m,(14.05,31.1),(10.65,31.1),75.2,lod)
    solid(m,(7.3,31.1),(.3,31.1),75.2,lod,z0=70.8)
    cap(m,rect(-5.5,14.05,9,31.1),74.3,ROOF)
    parapet(m,[(-5.5,9),(14.05,9),(14.05,31.1),(-5.5,31.1)],74.3,.9,lod)
    pent=rect(.3,10,9.4,30.6)
    for i,p in enumerate(pent):solid(m,p,pent[(i+1)%4],80.9,lod,PIER,74.3,ribs=False)
    cap(m,pent,80.6,ROOF);parapet(m,pent,80.6,.3,lod)
    for s in (2.0,7.8,13.6):louvre(m,(10,9.4),(10,30.6),s,s+4.6,75.6,79.4,lod);louvre(m,(.3,30.6),(.3,9.4),s,s+4.6,75.6,79.4,lod)
    # north stair shafts and the windowed slot between them
    for u0,u1,z in ((-5.5,.3,75.2),(7.3,10.65,74.2)):
        solid(m,(u1,31.1),(u1,42.75),z,lod);solid(m,(u1,42.75),(u0,42.75),z,lod);solid(m,(u0,42.75),(u0,31.1),z,lod)
        cap(m,rect(u0,u1,31.1,42.75),z-.35,ROOF)
        parapet(m,rect(u0,u1,31.104,42.75),z-.35,.35,lod)
        for k in range(2,16):face(m,(u1,42.75),(u0,42.75),lambda f,L,k=k:q(f,L/2-.3,L/2+.3,k*FL+1.4,k*FL+2.9,.012,GLASS,'glass'))
    ribbons(m,(7.29,36.9),(.31,36.9),70.8,lod,ground=False)
    cap(m,rect(.3,7.3,31.1,36.9),70.8,ROOF)
    doors(m,(7.29,36.9),(.31,36.9),3.5,lod,n=2)
    # west arm: 16 storeys
    field(m,(-25.6,-12.25),(-.75,-12.25),3.4,5.2,.9,70.8,lod)
    field(m,(-.75,7.45),(-25.6,7.45),5.2,3.4,.9,70.8,lod,ground=False)
    solid(m,(-25.6,7.45),(-25.6,-12.25),70.8,lod)
    cap(m,rect(-25.6,-.75,-12.25,7.45),70.3,ROOF);parapet(m,rect(-25.6,-.75,-12.25,7.45),70.3,.5,lod)
    # west stair shaft
    for u0,u1,v0,v1,z in ((-31.9,-25.62,1.0,4.2,74.2),(-31.9,-25.62,-5.2,1.0,70.8)):
        solid(m,(u0,v1),(u0,v0),z,lod)
        if v1>2:solid(m,(u1,v1),(u0,v1),z,lod)
        solid(m,(u0,v0),(u1,v0),z,lod,z0=BASE if v0<0 else 70.8)
        cap(m,rect(u0,u1,v0,v1),z,ROOF)
    solid(m,(-25.62,1.0),(-25.62,4.2),74.2,lod,z0=70.8)
    for k in range(2,16):
        face(m,(-31.9,4.2),(-31.9,-5.2),lambda f,L,k=k:q(f,6.3,7.0,k*FL+1.2,k*FL+2.9,.012,GLASS,'glass'))
    # hub and lift core
    cap(m,rect(-.75,1.5,-8.5,7.4),70.7,ROOF);cap(m,rect(1.5,9.7,-8.5,-5),70.7,ROOF)
    solid(m,(9.7,-8.5),(9.7,-5),70.7,lod,CON)
    solid(m,(1.5,7.4),(-.75,7.4),70.7,lod,CON)
    solid(m,(1.5,-5),(11.65,-5),79.8,lod,PIER)
    solid(m,(11.65,-5),(11.65,7.25),79.8,lod,PIER)
    solid(m,(11.65,7.25),(1.5,7.25),79.8,lod,CON)
    solid(m,(1.5,7.25),(1.5,-5),79.8,lod,CON,z0=70.7)
    core=rect(1.5,11.65,-5,7.25);cap(m,core,79.4,ROOF);parapet(m,core,79.4,.4,lod)
    for k in range(2,17):                                 # a single stack of lobby windows in the core
        face(m,(11.65,-5),(11.65,7.25),lambda f,L,k=k:(q(f,5.2,7.0,k*FL+.9,k*FL+3.1,.008,DARK),
             q(f,5.32,6.04,k*FL+1.02,k*FL+2.98,.016,GLASS,'glass'),q(f,6.16,6.88,k*FL+1.02,k*FL+2.98,.016,GLASS2,'glass')))
    # south arm: the service side, nearly blind
    field(m,(19.62,-33),(19.62,-8.5),3.8,3.8,.82,77.4,lod,glass=False)
    field(m,(-1.7,-8.5),(-1.7,-33),3.8,3.8,.9,77.4,lod,glass=False,ground=False)
    solid(m,(-1.7,-33),(3.0,-33),77.4,lod);solid(m,(12.5,-33),(19.62,-33),77.4,lod)
    solid(m,(6.2,-33),(12.5,-33),77.4,lod,z0=70.8)
    solid(m,(19.62,-8.5),(-1.7,-8.5),77.4,lod)
    cap(m,rect(-1.7,19.62,-33,-8.5),76.2,ROOF);parapet(m,rect(-1.7,19.62,-33,-8.5),76.2,1.2,lod)
    for u0,u1 in ((.5,2.5),(15.5,17.0)):prism(m,rect(u0,u1,-28.5,-12.4),76.2,79.7,PIER,topcol=LEDGE)
    north=rect(-1.2,19.1,-12.4,-9.0)
    for i,p in enumerate(north):solid(m,p,north[(i+1)%4],80.9,lod,PIER,76.2)
    cap(m,north,80.9,ROOF)
    for u in (4.3,7.4,10.5,13.6):fan(m,u,-14.1,1.45,76.2,85.4,lod)
    fan(m,6,-23.8,1.3,76.2,85.0,lod);fan(m,10.6,-29,1.1,76.2,84.4,lod)
    if not lod:
        for z in (82.4,84.6):
            for v in (-12.55,-15.65):m.tube((2.9,v,z),(15.0,v,z),.09,n=6,slot='metal',color=FRAME)
        for u in (2.9,15.0):
            for v in (-12.55,-15.65):m.tube((u,v,76.2),(u,v,84.6),.11,n=6,slot='metal',color=FRAME)
    prism(m,rect(9.5,14,-26,-21.6),76.2,81.5,PLANT,'metal_panel')
    louvre(m,(9.5,-26),(14,-26),.4,4.1,77.8,80.9,lod)
    if not lod:
        for u in (4.3,7.4,10.5,13.6):m.tube((u,-16,77.2),(u,-21,77.2),.45,n=8,slot='metal',color=STEEL)
    # the blind sides of the south arm at walking height: plant room doors, intake louvres, lamps, pipes
    for p0,p1 in (((-.8,-12.3),(-.8,-29.2)),((18.8,-29.2),(18.8,-12.3))):
        if not lod:louvre(m,p0,p1,1.2,3.7,1.1,3.9,0);louvre(m,p0,p1,9.0,11.6,1.1,3.9,0);louvre(m,p0,p1,13.0,15.6,4.6,7.4,0)
        doors(m,p0,p1,6.4,lod,n=2,canopy=False)
        if not lod:
            def fn(f,L):
                for x in (4.7,8.1):bx(f,x-.16,x+.16,.14,.36,2.9,3.25,'#d8d4c4','metal')
                for x in (.5,12.3,16.4):f.tube((x,-.2,-1),(x,-.2,8.5),.09,n=6,slot='metal',color=DARK,caps=False)
                bx(f,4.6,8.2,0,1.2,-1.2,.04,SPAN)
            face(m,p0,p1,fn)
    # south stair shaft and entrance bay
    sh=rect(3.0,6.2,-40.6,-33)
    solid(m,sh[0],sh[1],80.9,lod);solid(m,sh[1],sh[2],80.9,lod);solid(m,sh[3],sh[0],80.9,lod)
    solid(m,sh[2],sh[3],80.9,lod,z0=76.2);cap(m,sh,80.9,ROOF)
    solid(m,(6.2,-38.8),(12.5,-38.8),70.8,lod,CON);solid(m,(12.5,-38.8),(12.5,-33),70.8,lod,CON)
    cap(m,rect(6.2,12.5,-38.8,-33),70.8,ROOF)
    for k in range(1,16):
        face(m,(6.2,-38.8),(12.5,-38.8),lambda f,L,k=k:(q(f,1.3,5.0,k*FL+1.0,k*FL+3.0,.012,GLASS,'glass'),
             None if lod else bx(f,1.2,5.1,0,.2,k*FL+.82,k*FL+1.0,LEDGE),None if lod else bx(f,3.1,3.2,.012,.07,k*FL+1.0,k*FL+3.0,FRAME,'metal')))
        face(m,(3.0,-40.6),(6.2,-40.6),lambda f,L,k=k:q(f,1.35,1.85,k*FL+1.3,k*FL+2.9,.012,GLASS,'glass'))
    # entrance: stoop, three steps, doors, canopy, rails
    doors(m,(6.2,-38.8),(12.5,-38.8),3.15,lod,n=3,z=.45)
    m.box(6.0,12.7,-41.2,-38.8,-1.2,.45,'concrete',SPAN,'b')
    if not lod:
        for i in range(2):m.box(6.0,12.7,-41.2-.32*(i+1),-41.2-.32*i,-1.2,.3-.15*i,'concrete',LEDGE,'bd')
        for u in (6.15,9.35,12.55):
            for v,z in ((-41.9,0),(-39.1,.45)):m.tube((u,v,z-.1),(u,v,z+1.0),.035,n=6,slot='metal',color=FRAME)
            m.tube((u,-41.9,1.0),(u,-39.1,1.45),.04,n=6,slot='metal',color=FRAME)
    # west end: service landing over the fall of the ground, with its stair
    m.box(-34.0,-31.9,-3.6,.8,-2.2,.1,'concrete',SPAN,'r')
    doors(m,(-31.9,4.2),(-31.9,-5.2),5.6,lod,n=2,z=.1)
    if not lod:
        for i in range(9):m.box(-34.0,-31.9,-3.6-.3*(i+1),-3.6-.3*i,-2.2,.1-.18*(i+1),'concrete',LEDGE,'bd')
        for u in (-33.95,-31.98):
            for v in (-3.5,-1.4,.7):m.tube((u,v,.1),(u,v,1.15),.03,n=6,slot='metal',color=FRAME)
            m.tube((u,-3.5,1.15),(u,.7,1.15),.04,n=6,slot='metal',color=FRAME)
    # the back: louvres, ducts and pipes at the foot of the north and west arms
    for s in (6.6,12.2,17.8):louvre(m,(-.75,7.45-.9),(-25.6,7.45-.9),s-5,s-1.2,1.0,4.2,lod)
    doors(m,(-5.95,6.55),(-22.2,6.55),13.2,lod,n=2,canopy=False)
    if not lod:
        for u in (-21,-19.9):
            m.tube((u,7.1,-1),(u,7.1,8.4),.38,n=8,slot='metal',color=STEEL)
        for u in (-24.6,-3.0):m.tube((u,7.56,-1),(u,7.56,70.3),.09,n=6,slot='metal',color=DARK,caps=False)

# ---------------------------------------------------------------- low-rise
OUT=[(31.85,-25.3),(91.18,-25.3),(91.18,-.7),(83.26,-.7),(83.26,87.74),(53.95,87.74),(53.95,-.7),(31.85,-.7)]
def inset(d):
    p=Polygon(OUT).buffer(-d,join_style=2)
    c=list(p.exterior.coords)[:-1]
    return c if p.exterior.is_ccw else c[::-1]

def edges(pts):return [(pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts))]

def lowrise(m,lod):
    # deep concrete bands on the outline, with glass and walls set back between them
    for z0,z1,col in ((3.45,4.95,LEDGE),(7.45,8.95,LEDGE),(10.95,12.45,PIER)):
        prism(m,OUT,z0,z1,col,top=False,bottom=True)
        cap(m,OUT,z1 if z1<12 else 12.22,LEDGE if z1<12 else ROOF,'concrete' if z1<12 else 'roof_membrane')
    parapet(m,OUT,12.22,.23,lod)
    for z0,z1 in ((4.95,7.45),(8.95,10.95)):
        prism(m,inset(1.0),z0,z1,GLASS,'glass',top=False)
        for a,b in edges(inset(.75)):
            def fn(f,L,z0=z0,z1=z1):
                bx(f,0,L,-.25,0,z0,z0+.75,SPAN,skip='bdlr')
                if lod:return
                n=max(1,round(L/6.7));w=L/n
                for i in range(n):
                    for t in (1,2,3):
                        x=i*w+w*t/4;bx(f,x-.035,x+.035,-.25,-.17,z0+.75,z1,FRAME,'metal','bud')
                    q(f,i*w+.7+(i*3%5)*.5,i*w+1.1+(i*3%5)*.5,z0+.08,z0+.72,.005,STAIN)
                for i in range(1,n):bx(f,i*w-.2,i*w+.2,-.25,.1,z0+.75,z1,PIER,skip='bud')
            face(m,a,b,fn)
    # ground floor set back behind square columns
    for a,b in edges(inset(1.5)):
        def fn(f,L):
            n=max(1,round(L/6.7));w=L/n
            q(f,0,L,-1.2,.5,0,SHADE);q(f,0,L,3.0,3.6,0,SPAN)
            for i in range(n):
                x0,x1=i*w,(i+1)*w
                if i%4==3:                                    # solid bay with a vent
                    q(f,x0,x1,.5,3.0,0,CON)
                    if not lod:
                        q(f,x0+1,x0+2.8,1.6,2.6,.01,DARK,'metal_panel')
                        for j in range(3):bx(f,x0+1.05,x0+2.75,.01,.07,1.75+j*.27,1.82+j*.27,STEEL,'metal','blr')
                    continue
                q(f,x0,x0+.5,.5,3.0,0,CON);q(f,x1-.5,x1,.5,3.0,0,CON)
                q(f,x0+.5,x1-.5,.5,3.0,-.2,GLASS,'glass')
                if lod:continue
                f.poly([(x0+.5,0,.5),(x1-.5,0,.5),(x1-.5,.2,.5),(x0+.5,.2,.5)],'concrete',LEDGE)
                f.poly([(x0+.5,.2,.5),(x0+.5,.2,3.0),(x0+.5,0,3.0),(x0+.5,0,.5)],'concrete',SHADE)
                f.poly([(x1-.5,0,.5),(x1-.5,0,3.0),(x1-.5,.2,3.0),(x1-.5,.2,.5)],'concrete',SHADE)
                for t in (1,2):
                    x=x0+.5+(w-1)*t/3;bx(f,x-.035,x+.035,-.2,-.13,.5,3.0,FRAME,'metal','bud')
        face(m,a,b,fn)
    # columns and the uprights that climb past every band
    for a,b in edges(OUT):
        def fn(f,L):
            n=max(1,round(L/6.7));w=L/n
            for i in range(1,n):
                x=i*w
                bx(f,x-.28,x+.28,-.6,-.06,-1.2,3.6,PIER,skip='bud')
                for z0,z1 in ((4.95,7.45),(8.95,10.95)):bx(f,x-.17,x+.17,-.65,.02,z0,z1,PIER,skip='bud')
        face(m,a,b,fn)
    # stair towers
    for u0,u1,v0,v1 in ((75.6,83.6,84.2,88.55),(52.1,56.0,51.0,58.8),(89.4,92.95,-7.0,-.12)):
        r=rect(u0,u1,v0,v1)
        for i,p in enumerate(r):solid(m,p,r[(i+1)%4],14.9,lod,PIER,-1.2)
        cap(m,r,14.65,ROOF);parapet(m,r,14.65,.25,lod)
    for k in range(3):
        face(m,(52.1,58.8),(52.1,51.0),lambda f,L,k=k:q(f,3.4,4.4,k*4.1+1.3,k*4.1+3.4,.012,GLASS,'glass'))
        face(m,(92.95,-7.0),(92.95,-.12),lambda f,L,k=k:q(f,2.9,3.9,k*4.1+1.3,k*4.1+3.4,.012,GLASS,'glass'))
    doors(m,(52.1,58.8),(52.1,51.0),1.5,lod,n=1)
    doors(m,(92.95,-7.0),(92.95,-.12),3.45,lod,n=2)
    # main door on the court side, under the first band, and one on the south front
    for a,b,s in (((53.95,42),(53.95,26),8.0),((54,-25.3),(70,-25.3),8.0)):
        def fn(f,L):
            q(f,s-4,s+4,0,3.6,-1.44,FRAME,'metal')
            for i in range(8):
                x=s-4+i
                q(f,x+.06,x+.94,.08,2.2 if i in(2,3,4,5) else 3.45,-1.42,GLASS2,'glass')
                if i in(2,3,4,5) and not lod:
                    q(f,x+.06,x+.94,2.35,3.45,-1.42,GLASS,'glass')
                    bx(f,x+.78,x+.84,-1.42,-1.34,.95,1.25,STEEL,'metal')
            bx(f,s-4.6,s+4.6,0,2.6,3.55,3.95,PIER)
            if not lod:
                for x in (s-2.5,s,s+2.5):bx(f,x-.3,x+.3,1.0,1.5,3.5,3.55,'#e4dfc8','metal',skip='u')
            for x in (() if lod else (s-4.3,s+4.3)):bx(f,x-.15,x+.15,2.1,2.4,-.2,3.55,SHADE,skip='ud')
            bx(f,s-4.6,s+4.6,-1.44,2.8,-1.2,.06,SPAN)
        face(m,a,b,fn)
    # north end (the back): dock, roller doors, ducts
    def dock(f,L):
        for x in (4.0,9.0):
            q(f,x,x+3.4,1.0,3.5,-1.46,STEEL,'metal_panel')
            if not lod:
                for j in range(8):q(f,x+.05,x+3.35,1.3+j*.27,1.34+j*.27,-1.45,DARK,'metal')
        bx(f,3.4,13.2,-1.5,.2,-1.2,1.0,SPAN)
        if not lod:
            for x in (4.2,7.0,9.2,12.0):bx(f,x,x+.4,.2,.35,.45,.95,'#2e2e30','metal')
            bx(f,16.4,19.6,-1.0,.1,-.3,1.7,PLANT,'metal_panel')
            for j in range(5):bx(f,16.6,19.4,.1,.14,.1+j*.3,.17+j*.3,DARK,'metal')
            for x in (2.2,14.6,24.5):
                f.tube((x,1.3,-1),(x,1.3,3.6),.1,n=6,slot='metal',color=DARK,caps=False)
                bx(f,x+.5,x+.85,-1.5,-1.32,2.9,3.2,'#d8d4c4','metal')
    face(m,(83.26,87.74),(53.95,87.74),dock)
    # roof plant: screened penthouse, rooflight vault, units and ducts
    out=rect(55.6,75.0,-6.6,8.0)
    for i,p in enumerate(out):
        a,b=p,out[(i+1)%4]
        def fn(f,L):
            q(f,0,L,12.2,18.4,0,PIER);f.poly([(L,.7,12.2),(0,.7,12.2),(0,.7,18.4),(L,.7,18.4)],'concrete',SHADE)
            f.poly([(0,0,18.4),(L,0,18.4),(L-.7,.7,18.4),(.7,.7,18.4)],'concrete',LEDGE)
            if lod:return
            n=round(L/2.4)
            for k in range(1,n):q(f,k*L/n-.05,k*L/n+.05,12.5,18.1,.006,SHADE)
        face(m,a,b,fn)
    prism(m,rect(57.6,73,-3.8,4.6),12.2,16.6,PLANT,'metal_panel')
    for k,u in enumerate((60,63.5,67,70.5)):
        m.lathe([(.8,16.6),(.8,18.2),(.55,18.6),(0,18.6)],8 if lod else 12,(u,.6),'metal',STEEL)
        if not lod:m.tube((u,-2.2,16.6),(u,-2.2,18.9 if k%2 else 18.3),.22,n=8,slot='metal',color=DARK)
    n=5 if lod else 10
    pr=[(69.6-3.4*math.cos(math.pi*i/n),12.22+1.75*math.sin(math.pi*i/n)) for i in range(n+1)]
    for (a,za),(b,zb) in zip(pr,pr[1:]):m.poly([(a,52,za),(b,52,zb),(b,63,zb),(a,63,za)],'roof_seam',PLANT,True)
    m.poly([(a,52,z) for a,z in pr],'metal_panel',STEEL)
    m.poly([(a,63,z) for a,z in pr][::-1],'metal_panel',STEEL)
    for u0,u1,v0,v1,z in ((56.5,59.8,77,82,13.3),(68,71,66,69,13.7),(71.8,73.6,19.5,23,14.4),(65,66.6,9.5,18,13.2),(67.5,70,9.5,15,13.3),
                          (70.4,72,9.5,15,13.0),(69.5,71.5,-21,-15,13.0),(77,80.5,36,40,13.5),(60,63,30,33,13.4)):
        prism(m,rect(u0,u1,v0,v1),12.2,z,PLANT,'metal_panel',topcol=STEEL)
    if not lod:
        for u,v in ((60,70),(77,70),(61,46),(76,20),(45,-12),(83,-14),(62,-16),(40,-6)):
            m.lathe([(.35,12.2),(.35,12.7),(.6,12.75),(.6,12.9),(0,13.05)],8,(u,v),'metal',STEEL)
    # enclosed bridge to the tower, on one pier
    u0,u1,v0,v1=11.75,31.82,-7.9,-4.4
    for z0,z1 in ((4.6,5.6),(8.2,9.0)):
        m.box(u0,u1,v0,v1,z0,z1,'concrete',LEDGE,'lr')
    for a,b in (((u0,v0+.15),(u1,v0+.15)),((u1,v1-.15),(u0,v1-.15))):
        def fn(f,L):
            q(f,0,L,5.6,8.2,0,GLASS,'glass')
            n=round(L/2.5)
            if not lod:
                for k in range(n+1):bx(f,max(0,k*L/n-.07),min(L,k*L/n+.07),0,.1,5.6,8.2,PIER,skip='bud')
        face(m,a,b,fn)
    m.box(21.2,22.2,-6.9,-5.4,-1.2,4.6,'concrete',SPAN,'ud')

def build(b,lod,m,pieces):
    t=Mesh()
    if b['id']=='toa-4422':tower(t,lod)
    else:lowrise(t,lod)
    ox,oy=b['origin'][0],-b['origin'][1]
    m.add(t,at=(TOWER[0]-ox,TOWER[1]-oy,0),yaw=YAW)
