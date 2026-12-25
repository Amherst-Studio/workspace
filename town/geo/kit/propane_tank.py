# 1.5 m horizontal propane tank: a 0.52 m cylinder with domed ends on two saddle cradles, with a valve on top. Axis along X, set 0.45 m off the wall; z=0 is the ground.
import math
NAME='propane_tank';SIZE=(1.5,.8);KIND='unit'
R=.26;HALF=.63;DOME=.12;Y=-.45;Z=.36
TANK='#c9ccc7';CRADLE='#3d4245';VALVE='#8b9196'
def prof(seg):
    P=[]
    for k in range(seg+1):
        t=math.pi/2*(1-k/seg);P.append((R*math.cos(t),-(HALF+DOME*math.sin(t))))
    for k in range(seg+1):
        t=math.pi/2*k/seg;P.append((R*math.cos(t),HALF+DOME*math.sin(t)))
    return P
def lathe_x(m,P,n,slot,color):
    """Turn a profile about the vertical axis, then lay it along X at (Y,Z). The map (x,y,z)->(z,x,y) is a rotation, so faces keep their orientation."""
    T=type(m)();T.lathe(P,n=n,center=(0,0),slot=slot,color=color)
    i0=len(m.v);m.v+=[(z,x+Y,y+Z) for x,y,z in T.v]
    m.f+=[(tuple(k+i0 for k in idx),sl,co,sm) for idx,sl,co,sm in T.f]
def cradles(m):
    for s in(-1,1):m.box(s*.40,s*.52,Y-.2,Y+.2,0,.12,'metal',CRADLE,skip='d')
def lod0(m):
    lathe_x(m,prof(4),12,'paint',TANK)
    m.tube((0,Y,Z+R-.04),(0,Y,Z+R+.06),.05,n=10,slot='metal',color=VALVE)          # valve collar
    m.box(-.05,.05,Y-.04,Y+.04,Z+R+.06,Z+R+.10,'metal',VALVE,skip='bd')            # valve handle
    cradles(m)
def lod1(m):
    E=HALF+DOME;r=.17
    lathe_x(m,[(r,-E),(R,-HALF),(R,HALF),(r,E)],6,'paint',TANK)
    for s in(-1,1):                                   # flat end caps, hexagons matching the lathe's corners
        P=[(s*E,Y+r*math.cos(i*math.pi/3),Z+r*math.sin(i*math.pi/3)) for i in range(6)]
        n=(P[1][1]-P[0][1])*(P[2][2]-P[0][2])-(P[1][2]-P[0][2])*(P[2][1]-P[0][1])
        m.poly(P if n*s>0 else P[::-1],'paint',TANK)
    for s in(-1,1):m.box(s*.40,s*.52,Y-.2,Y+.2,0,.12,'metal',CRADLE,skip='dbu')
