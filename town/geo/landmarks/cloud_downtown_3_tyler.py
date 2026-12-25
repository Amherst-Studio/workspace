"""Tyler House, Amherst College (toa-9841): a brick house with a steep flat-topped roof, a long dormer on each side, four end chimneys
and a lower wing to the west.

READ (the college's building list and housing pages, text only): built in 1932 for a fraternity, a dormitory named Tyler House since 1984.
 No page describes the outside.
MEASURED (2015 public laser scan): eaves 7.5 m, slopes of 50 degrees, flat top 11.3 m; on both long sides a dormer as long as the house,
 9.5 m; a pair of chimneys at each end, 13.6 m; the west wing, eaves 4.4 and 5.1 m, top 7.7 m, and its end chimney of 9.7 m; the low
 terrace along the east side; the ground, 1.5 m higher on the south than on the north-west.
MEASURED (record): the outline and the steps on the east side.
INFERRED: two floors and one in the roof, with a cellar that shows on the low sides; brick, because of the end walls with paired chimneys;
 the door in the middle of the east side, towards the street.
INVENTED: brick and trim colours, boards on the dormers, window sizes and panes, shutters, door frame, bands, side doors, lamps, meters,
 vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_tyler';IDS=['toa-9841'];A=22.6
SEAT={'toa-9841':-.71}   # the model keeps the heights of the scan; the game ground here is that much lower
BR='#9c5f4c';BR2='#8d5442';TR='#ebe7db';RF='#5f5d58';ST='#c9c2b1';DR='#6a2f2c';SHU='#2f3d46';BD='#dedacd'
G0={0:[-1.11,-.9,-.51],1:[-.51,-.69,-1.31],2:[-1.31,-.61],3:[-.61,.37,.34,.37,-.09],4:[-.09,-.09],5:[-.09,-.12],6:[-.12,-.28,-.48],7:[-.48,-.48],8:[-.48,-.62,-.79],9:[-.79,-.83,-1.11]}
C=2.24;F0=1.38                                   # middle of the long sides; ground floor

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.71)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.22)
    main=Body((-3.13,8.85,-10.05,14.53),[W_(-2.78,7.45,1.2),E_(8.5,7.45,1.2),(0,0,11.32)],**H)
    wing=Body((-15.0,-2.5,-10.1,-.35),[S_(-9.8,4.45,1.05),N_(-.7,5.05,1.03),(0,0,7.72)],**H)
    rw,dw=dormer('W',C,21.7,-2.2,.7,9.38,9.62,H,'shed',.2);re,de=dormer('E',C,21.7,7.9,5.0,9.38,9.62,H,'shed',.2)
    Z=tile(R,[('dormW',rw,0,dict(bodies=[dw,main])),('dormE',re,0,dict(bodies=[de,main])),('terrace',(8.5,10,-9.2,3.96),1.2,dict(par=.05,decks=('stone','#a7a193'),copeslot='stone')),
              ('main',(-2.78,8.5,-9.8,14.5),0,dict(bodies=[main]))],('wing',0,dict(bodies=[wing])))
    E7=[C+3.05*k for k in range(-3,4)]
    P=Plan(g,TR,dict(main=[(2.15,3.95),(5.15,6.85)],wing=[(2.1,3.85)],dormW=[(8.35,9.1,1.0,(2,1))],dormE=[(8.35,9.1,1.0,(2,1))]),
        at={('main','E'):E7,('main','W'):E7,('main','S'):[-.9,1.5,4.2,6.6],('main','N'):[-.9,1.5,4.2,6.6],('dormE','E'):E7,('dormW','W'):E7,('wing','S'):[-12.8,-10.3,-7.8,-5.3],('wing','N'):[-12.8,-10.3,-7.8,-5.2],('wing','W'):[-8.0,-2.4]},
        doors=[('main','E',C,1.2,2.35,DR,dict(z0=F0-.08,nostep=True,lights=1)),('main','W',6.82,1.0,2.15,'#4d4a45',{}),('main','N',2.86,1.05,2.2,DR,{}),('wing','S',-6.5,1.7,2.3,DR,{}),('wing','N',-9.05,1.0,2.15,'#4d4a45',{})],
        more=[('main',s,c,8.3,9.75,.95,(2,2)) for s in 'SN' for c in (1.75,3.95)]+[('main','W',6.82,3.9,5.75,1.0,(2,3)),('wing','W',-5.1,5.4,6.6,.95,(2,1))],
        w=1.05,bars=(2,2),sill=True,head='flat',depth=.14,edge=.7,low=dict(main=.95,wing=.95))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;o=P.ops(z,nb,L,s,p0,p1);X=P.X
        if n[:4]=='dorm':
            if nn and nn[:4]=='dorm':return None
            def dd(f,L,o):
                if not lod and L>5:bx(f,.05,L-.05,0,.06,9.14,9.3,TR,'wood','')
            return dict(color=BD,slot='clapboard',ops=[dict(w,sill=False,head=None,depth=.09,case=TR) for w in o],extra=dd)
        if n=='terrace':return dict(color='#a39d8f',slot='stone')
        if nn and nn[:4]=='dorm':return None
        def dress(f,L,o):
            if lod:return
            a,c=f.ends
            if n=='main':
                lo=at(f.low,L/2)
                if s in 'EW':entab(f,o,7.24,TR,.5,.34)
                elif L>8:                                                 # raking boards are the roof edge; a stone band at the eaves
                    belt(f,o,a,c,7.2,7.42,.05,ST)
                if lo<1.3:belt(f,o,a,c,1.12,1.3,.05,ST)
                if lo<4:belt(f,o,a,c,4.42,4.62,.045,ST)
                if s in 'EW':shutters(f,[w for w in o if w['z1']-w['z0']>1.65 and not w.get('door') and w['x1']-w['x0']<1.1 and w['x1']-w['x0']>.9 and not(s=='W' and abs((w['x0']+w['x1'])/2-X(6.82))<1.9)],SHU)
                if s=='E':
                    x=X(C)
                    if .8<x<L-.8:surround(f,x,1.2,F0-.08,2.35,TR,'pediment',True)
                    for v in (-7.95,12.95):
                        if .3<X(v)<L-.3:spout(f,X(v),6.9,TR,None if v>4 else 1.35)
                if s=='W':
                    for v in (0.6,12.95):spout(f,X(v),6.9,TR) if .3<X(v)<L-.3 else None
                    lamp(f,X(6.82)-.85,G_(X(6.82))+2.0) if .8<X(6.82)<L-.8 else None
                    meter(f,X(9.9),n=3) if .8<X(9.9)<L-.8 else None
                if s=='N':lamp(f,X(2.86)+.85,G_(X(2.86))+2.05)
            elif nb is None:
                belt(f,o,a,c,1.12,1.3,.05,ST)
                if s in 'SN':entab(f,o,at(f.top,L/2)-.24,TR,.42,.34)
                if s=='S':
                    for t in (-1.2,1.2):lamp(f,X(-6.5)+t,3.0)
                    spout(f,X(-14.2),4.1,TR)
                if s=='N':lamp(f,X(-9.05)+.85,G_(X(-9.05))+2.1);condenser(f,X(-6.5));hood(f,X(-11.6),1.6);spout(f,X(-14.2),4.7,TR)
        G_=P.G
        return dict(color=BR,slot='brick',ops=o,base=(1.12,'stone','#a29b8c'),extra=dress)
    B=stand(m,Z,lod,-1.9,look,cope='#a7a193',g=g)
    for v in (13.72,-9.24):
        for u in (1.35-.62,4.35+.62):stack(m,u+.25 if u<2 else u-.25,v,8.6,13.5,1.7,.8,lod,BR2,2)
    stack(m,-14.1,-5.0,6.9,9.65,.75,1.7,lod,BR2,1)
    if lod:return
    flight(m,(9.69,1.3),(9.69,3.2),1.25,g(11.3,2.24))
    vents(m,B,((1.2,8.6),(4.4,1.2),(2.7,-4.6),(-8.2,-6.0)));plant(m,2.86,5.2,11.32,1.5,1.2,.75,lod)
draw.angle=A
build=turned(draw)
