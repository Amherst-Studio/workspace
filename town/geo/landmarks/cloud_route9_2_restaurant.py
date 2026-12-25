"""Free-standing 1970s restaurant off Northampton Road by University Drive, Amherst (toa-16782): one low building under a
broad hipped roof with a small raised gable at each end of the ridge.

READ (business listings, text only): a restaurant serves at this corner in 2026. That it is this building is inferred. No page
 describes the building.
MEASURED (2015 public laser scan): ridge 7.4 m, all four slopes one in three, eaves 3.7 m, the two small gables at the ends of the
 ridge, the gabled porch on the south (4.25 m), the roof carried down to 3.2 m over a strip on the north, the low lean-to on
 the east (2.9 m), about eight small things on the roof.
MEASURED (record): the outline, built 1973, one storey.
INFERRED: the outline is the roof edge and the walls stand 0.6 m inside it; the door is under the gabled porch; the kitchen is on the
 west, away from the street.
INVENTED: brick, stucco, timber and all colours, every window and door, the porch posts, fans, meters, bins, lamps. The sign panel is
 blank. Trees hide the north-west corner in the scan.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_restaurant';IDS=['toa-16782'];A=34.13
SEAT={'toa-16782':-.35}   # the model keeps the heights of the scan; the game ground here is that much lower
STU='#c8b999';BRK='#8a5a48';TIM='#574034';RF='#625449';FL=.5;FR='#4a3a30'
SL=.336;VR=.35;ZR=7.45

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.35);H=dict(slot='roof_asphalt',color=RF,trim=TIM)
    S0,N0=S_(VR,ZR,SL),N_(VR,ZR,SL);lean=box(13.45,-2.93,14.7,8.24)
    hipr=Body(Polygon(R).difference(lean).difference(box(-6.4,-17,-2.1,-11.37)),[S0,N0,E_(12.8,3.78,.33),W_(-13.1,3.92,.33)],thick=.24,**H)
    gab=Body((-7.1,6.5,-3.85,4.55),[S0,N0],thick=.2,**H)
    por=Body((-6.28,-2.2,-16.58,-8.2),[W_(-4.24,4.28,.37),E_(-4.24,4.28,.37)],thick=.24,**H)
    le=Body((12.85,14.62,-2.93,8.24),[E_(14.62,2.82,.14)],thick=.18,**H)
    Z=tile(R,[('gab',(-6.75,6.15,-3.85,4.55),0,dict(bodies=[gab,hipr])),('house',(-13.45,12.85,-10.75,11.0),0,dict(bodies=[hipr])),('lean',(12.85,14.45,-2.75,8.05),0,dict(bodies=[le]))],('eave',0,dict(open=True,bodies=[hipr,por,le])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];P=[]
        if n=='gab':
            return dict(color=TIM,slot='board_batten',extra=lambda f,L,o:None if lod or s not in 'EW' else louvre(f,L/2,1.7,6.15,6.95))
        if nn=='gab':return None
        if nn not in(None,'eave'):return dict(color=STU,slot='stucco')
        G=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        big=lambda x,w=2.3,v=2:shop(x,w,FL+.75,3.02,v,0,FR)
        dr=lambda x,w=1.0,glass=False,**k:door(x,FL,w,2.15,'#4c3b33',FR,glass,**k)
        if n=='house':
            if s=='S':
                P=[X(-13.45+3.757*i) for i in range(8)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                P=[p for p in P if not X(-6.2)<p<X(-2.2)]
                o=[big(c) for i,c in enumerate(C) if i!=2]+[W(X(-4.24),1.9,FL,3.0,door=True,frame=FR,leaf='#6b2f28',depth=.3,sill=False,head=None),shop(X(-5.75),.75,FL+.4,2.75,0,0,FR),shop(X(-2.73),.75,FL+.4,2.75,0,0,FR)]
            elif s=='E':
                P=[X(v) for v in (-10.75,-6.9,-3.1,8.2,11.0)];o=[big(X(-8.85)),big(X(-5.0)),big(X(9.6),1.7,1)]
            elif s=='N':
                P=[X(12.85-3.757*i) for i in range(8)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                o=[big(C[0]),big(C[1]),big(C[2]),dr(C[3]-.8),shop(C[3]+.8,1.0,1.7,2.9,0,0,FR),shop(C[4],1.8,1.9,2.9,1,0,FR),dr(C[5],1.8),shop(C[6],1.8,1.9,2.9,1,0,FR)]
            else:
                P=[X(v) for v in (11.0,6.65,2.3,-2.05,-6.4,-10.75)];C=[(a+c)/2 for a,c in zip(P,P[1:])]
                o=[shop(C[0],1.8,1.9,2.9,1,0,FR),dr(C[1]+.7),shop(C[2],1.8,1.9,2.9,1,0,FR),shop(C[3],1.8,1.9,2.9,1,0,FR),big(C[4])]
        else:
            o=[shop(X(v),1.1,1.5,2.35,1,0,FR) for v in (6.4,-1.1)]+[dr(X(2.6),nostep=False)] if s=='E' else []
            o=[dict(v,z1=2.5) if v.get('door') else v for v in o]
        def dress(f,L,o):
            if lod:return
            for v in o:
                if v.get('door') and not(n=='house' and s=='S'):stoop(f,v)
            if n=='house':
                piers(f,o,P,.24,-1.0,3.5 if s in 'EW' else 3.6,TIM,.07,'wood');band(f,o,FL+.62,FL+.74,TIM,.08,'wood');band(f,o,3.06,3.2,TIM,.05,'wood')
            if n=='house' and s=='W':
                gas(f,C[1]-1.3);meter(f,C[2]-1.6,n=2);hood(f,C[2]+1.5,2.4,.4);pack(f,C[1]+.7,2.75);condenser(f,C[3]);condenser(f,C[3]+1.35)
            if n=='house' and s=='N':
                pack(f,C[3]-.8,2.75);pack(f,C[5],2.75);dumpster(f,X(-13.45+1.2)-.6,.9);bin_(f,C[4],.5,f.g(C[4],.5));bin_(f,C[4]+.75,.5,f.g(C[4],.5))
            if n=='house' and s=='S':
                for t in (-1.3,1.3):lamp(f,X(-4.24)+t,2.45)
                bench(f,X(-7.6),.12,f.g(X(-7.6),.4))
            if n=='lean':
                if s=='E':pack(f,X(2.6)+.9,2.2)
        return dict(color=STU if n=='house' else BRK,slot='stucco' if n=='house' else 'brick',ops=o,base=(FL+.62,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-1.0,look,g=g)
    # the porch: slab, brick piers, a tie beam with a blank sign in the gable
    z0=FL-.02;m.box(-6.1,-2.38,-16.4,-10.75,-.7,z0,'concrete',PAD,'d')
    for u in (-5.95,-2.53):
        for v in (-16.25,-12.6):m.box(u-.2,u+.2,v-.2,v+.2,z0,3.36,'brick',BRK,'du')
    m.box(-6.1,-2.38,-16.42,-16.1,3.1,3.36,'wood',TIM,'')
    m.poly([(-6.05,-16.3,3.36),(-2.43,-16.3,3.36),(-4.24,-16.3,4.03)],'board_batten',STU);m.poly([(-2.43,-16.29,3.36),(-6.05,-16.29,3.36),(-4.24,-16.29,4.03)],'board_batten',STU)
    if lod:return
    f=Mesh();sign(f,0,3.42,1.5,.34,'#cfc6ae',.06,TIM);m.add(f,at=(-4.24,-16.3,0))
    zg=g(-4.24,-17.2)
    if z0-zg>.06:flight(m,(-5.7,-16.4),(-2.78,-16.4),z0,zg)
    for u,v,k in ((.4,2.7,.42),(4.8,3.3,.42),(-4.2,2.4,.36),(5.4,1.4,.3),(-5.0,-2.6,.3)):zz=height(B,u,v);fan(m,u,v,zz-.1,.8,k)
    vents(m,B,((2.6,4.2),(-1.0,-1.8),(-9.6,2.0),(8.4,-3.0)))
draw.angle=A
build=turned(draw)
