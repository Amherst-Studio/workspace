"""One-storey house of 2005 with a garage wing, North Amherst. Outside only.

MEASURED (laser scan of 2015): the steep west wing (ridge 8.2 m north-south, 45 degrees); the main ridge 8.6 m east-west; the lower ends
at 7.1 m; the shallow roof over the south side (5.3 to 3.9 m); the small south gable (6.55 m); the chimney near the east end; the
stepped plan of the north side.
FOUND: MassGIS aerial 2023 (grey shingle roof, driveway from the north-west reaching the west wing, walk along the north side, small
slab on the south). Assessor record: ranch, 2005. No photograph from the ground was used.
INFERRED: the garage is in the north end of the west wing; the front door is at the step in the north wall.
MADE UP: all colours of the walls and doors, every window, both doors, the garage doors, lamps and steps.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_north_amherst_homes_common import *

NAME,IDS='cloud_north_amherst_ranch',['toa-5276']
ANGLE=7.5
SEAT={'toa-5276':-0.18}

SID='#c3bda9';WHITE='#e2e0d8';ROOF='#85868a';DOOR='#44525e';STONE='#9d9a93';FF=.4;FOOT=-.7

wz=lambda u:8.2-abs(u+8.25)                                       # west wing
mn=lambda v:8.6-.73*(v-2.7)                                       # main roof, north slope
ms=lambda v:8.6-.75*(2.7-v) if v>=-1.73 else 5.28-.28*(-1.73-v)   # main roof, south slope and the shallow part below it
en=lambda v:7.1-.72*(v-1.0)                                       # lower end roofs, north slope
es=lambda v:7.1-.667*(1.0-v)
cg=lambda u:6.55-1.0*abs(u-4.2)                                   # south gable

def draw(m,lod):
    def high(u,v):
        """Under side of the roof over a point of the outline."""
        if u<=-3.89:return wz(u)-.16
        if v<=-1.73:z=ms(v)
        elif (u<-2.3 and v<=5.8) or u>10.1 or (u<-2.3):z=en(v) if v>1 else es(v)
        else:z=mn(v) if v>2.7 else ms(v)
        if v<0 and 1.5<u<6.9:z=max(z,cg(u))
        return z-.16
    def wl(a,b,ops=(),cor=(False,False),top=None):
        L=math.dist(a,b);n=max(1,int(L/.4))
        ks=sorted({i*L/n for i in range(n+1)}|{x for x in (abs(a[0]-4.2),abs(a[0]-4.2+2.606),abs(a[0]-4.2-2.606)) if abs(a[1]-b[1])<.01 and 0<x<L})
        T=top or [(x,high(a[0]+(b[0]-a[0])*min(max(x,.01),L-.01)/L,a[1]+(b[1]-a[1])*min(max(x,.01),L-.01)/L)) for x in ks]
        wall(m,a,b,FOOT,T,SID,ops,lod,'clapboard',corners=cor,trim=WHITE)
    def W(x,w=1.0,z0=1.35,z1=2.75,n=1):return O(x,w,z0,z1,lights=n,cols=2,rows=1,trim=WHITE)
    # ------------------------------------------------ walls, counter-clockwise
    A=(-12.3,-9.3);B=(-3.9,-9.3);C=(-3.9,-6.5);D=(12.7,-6.5);E=(12.7,5.3);F=(10.1,5.3);G=(10.1,7.4);H=(9.1,7.4)
    I=(9.1,9.2);J=(-.5,9.2);K=(-.5,7.4);L_=(-2.3,7.4);M=(-2.3,5.5);N=(-3.9,5.5);P=(-3.9,6.3);Q=(-12.3,6.3)
    wl(A,B,[W(2.4),W(6.0),O(4.2,.8,5.2,6.3,'louvre',trim=WHITE)],(True,True))
    wl(B,C)
    wl(C,D,[W(2.2,1.8,n=2),O(8.1,1.8,FF+.02,2.55,'french',lights=2,cols=1,rows=1,trim=WHITE),W(12.0,1.8,n=2),W(15.1,1.0)],(False,True))
    wl(D,E,[W(2.6,1.0),W(6.2,1.0),W(9.4,1.0)],(False,True))
    wl(E,F);wl(F,G,cor=(False,True));wl(G,H);wl(H,I,cor=(False,True))
    wl(I,J,[W(2.2,1.8,n=2),W(4.9,.9,1.8,2.75),W(7.4,1.8,n=2)],(False,True))
    wl(J,K);wl(K,L_,[O(.8,1.45,FF,FF+2.15,'door',leaf=DOOR,side=.34,trim=WHITE)],(False,True))
    wl(L_,M);wl(M,N,[W(.9,.8)]);wl(N,P)
    wl(P,Q,[O(x,2.7,.06,2.34,'garage',leaf=WHITE,trim=WHITE) for x in (2.3,6.1)]+[O(4.2,1.3,4.1,5.4,cols=2,rows=1,trim=WHITE)],(True,True))
    wl(Q,A,[W(3.0),W(7.8,1.8,n=2),W(12.6)])
    # ------------------------------------------------ roofs
    R=lambda pts,edges,f:roof(m,[(u,v,f(u,v)) for u,v in pts],ROOF,edges,lod,t=.17,trim=WHITE)
    W1=lambda u,v:wz(u)
    R([(-12.65,-9.65),(-8.25,-9.65),(-8.25,6.65),(-12.65,6.65)],(0,2,3),W1)
    R([(-8.25,-9.65),(-3.6,-9.65),(-3.6,6.65),(-8.25,6.65)],(0,1,2),W1)
    MN=lambda u,v:mn(v);MS=lambda u,v:ms(v);EN=lambda u,v:en(v);ES=lambda u,v:es(v)
    R([(10.2,2.7),(-2.35,2.7),(-2.35,7.7),(-.8,7.7),(-.8,9.5),(9.4,9.5),(9.4,7.7),(10.2,7.7)],(1,2,3,4,5,6,7),MN)
    R([(-2.35,-1.73),(10.2,-1.73),(10.2,2.7),(-2.35,2.7)],(1,3),MS)
    # lower ends
    R([(-7.15,1.0),(-2.2,1.0),(-2.2,5.8),(-3.69,5.8)],(2,),EN)
    R([(-5.33,-1.73),(-2.2,-1.73),(-2.2,1.0),(-7.15,1.0)],(),ES)
    R([(10.1,1.0),(13.0,1.0),(13.0,5.7),(10.1,5.7)],(1,2),EN)
    R([(10.1,-1.73),(13.0,-1.73),(13.0,1.0),(10.1,1.0)],(1,),ES)
    # shallow roof over the south side
    R([(-3.9,-6.85),(13.0,-6.85),(13.0,-1.73),(-5.33,-1.73)],(0,1),MS)
    # south gable
    CG=lambda u,v:cg(u)
    R([(1.48,-6.9),(4.2,-6.9),(4.2,-.03),(2.93,-1.73)],(0,),CG)
    R([(4.2,-6.9),(6.92,-6.9),(5.47,-1.73),(4.2,-.03)],(0,),CG)
    # gable ends of the upper roof and of the lower ends
    def vg(u,face_,pts):
        P_=[(u,v,z) for v,z in pts];n=sum(P_[i][1]*P_[(i+1)%len(P_)][2]-P_[(i+1)%len(P_)][1]*P_[i][2] for i in range(len(P_)))
        m.poly(P_ if (n>0)==(face_>0) else P_[::-1],'clapboard',SID)
    vg(10.1,1,[(-1.73,ms(-1.73)-.16),(1.0,6.9),(5.3,en(5.3)-.16),(5.3,mn(5.3)-.16),(2.7,8.44)])
    vg(-2.3,-1,[(-1.73,ms(-1.73)-.16),(1.0,6.9),(5.5,en(5.5)-.16),(5.5,mn(5.5)-.16),(2.7,8.44)])
    # ------------------------------------------------ chimney chase, roof vents
    m.box(6.7,7.4,-.35,.35,6.0,9.0,'clapboard',SID,'d');m.box(6.62,7.48,-.43,.43,9.0,9.1,'metal','#6d7073','')
    if not lod:
        m.tube((7.05,0,9.1),(7.05,0,9.35),.12,.12,8,'metal','#3b3d40')
        for u,v in ((1.0,4.6),(2.0,4.4)):m.tube((u,v,mn(v)-.05),(u,v,mn(v)+.3),.06,.06,6,'metal','#34363a')
    # ------------------------------------------------ front step, patio, lamps, gutters
    m.box(-2.05,-.55,7.43,8.6,FOOT,FF-.04,'concrete',STONE,'d')
    m.box(-2.05,-.55,8.6,8.92,FOOT,.19,'concrete',STONE,'d')
    m.box(2.6,6.6,-9.0,-6.53,FOOT,.14,'concrete',STONE,'d')
    m.box(3.3,5.9,-7.1,-6.53,.14,.27,'concrete',STONE,'d')
    if not lod:
        lamp(m,-2.298,6.45,2.15,-1,0);lamp(m,-8.1,6.29,2.85,0,1);lamp(m,5.45,-6.51,2.2,0,-1)
        for a,b in (((-3.66,-9.6),(-3.66,-6.95)),((-3.9,-6.93),(12.95,-6.93)),((-.7,9.57),(9.3,9.57))):
            z=(wz(a[0]) if a[0]<-3.5 and b[0]<-3.5 else ms(a[1]) if a[1]<0 else mn(9.5))-.12
            plank(m,(*a,z),(*b,z),.12,.11,WHITE)

build=turn(draw,ANGLE)
