"""Marsh House, Amherst College (toa-9714): a long white Greek Revival house: a two-storey body with its ridge along the street, a
cross block at the east end with a temple front of tall columns, dormers, and a one-storey room at the back.

READ (a page on historic buildings of Massachusetts, text only): about 1835, by the builder Robert Cutler; Greek Revival; the monumental
 portico of columns was added in 1929 by the architect Karl S. Putnam and gives it a temple-like look; now the college's arts house.
MEASURED (2015 public laser scan): the west part, eaves 7.9 m and ridge 10.7 m; the middle, 7.5 and 10.2 m; the east block, eaves 7.7 m
 and ridge 10.3 m along the other axis; three small dormers to the north, two to the south, two small and one wide to the east, tops 9.5 to
 9.8 m; the flat back room 4.7 m; chimneys of 12.3, 12.0 and 11.7 m; the ground, 1.8 m lower at the south-east corner.
MEASURED (record): the outline, a small porch on the north side and steps on the east side.
INFERRED: the portico stands at the north end of the east block, towards Lessey Street, under the end of its roof (the scan sees only the
 roof, and the outline runs along its columns); four columns; wooden boards.
INVENTED: the kind of columns, colours, window sizes and panes, shutters, door frames, the glazed back room, cellar windows, lamps, meters,
 vents, downspouts and equipment.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_3_common import *

NAME='cloud_downtown_3_marsh';IDS=['toa-9714'];A=11.7
SEAT={'toa-9714':-.23}   # the model keeps the heights of the scan; the game ground here is that much lower
WL='#e6e3d8';TR='#f1efe7';RF='#5a5c5e';SHU='#2c3b34';DR='#23302b';BRK='#8d5a4a';BS='#a39c8f'
G0={0:[-.15,.23,.18,-.05],1:[-.05,-.52],2:[-.52,-.68,-1.04,-1.35],3:[-1.35,-1.04,-.71,-.41],4:[-.41,-.09,.25,.41,.45,.45,.11],5:[.11,.06,-.15]}
U0,U1=7.35,16.17;PV=4.72;F0=.92;C=(U0+U1)/2

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.23)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.24)
    west=Body((-19.0,-1.9,-5.4,7.3),[S_(-5.04,7.85,.485),N_(6.96,7.87,.485)],**H)
    mid=Body((-2.0,11.7,-5.4,7.3),[S_(-5.04,7.5,.47),N_(6.96,7.45,.47)],**H)
    east=Body((U0-.35,U1+.35,-8.7,7.3),[W_(U0,7.7,.585),E_(U1,7.7,.585)],**H)
    hs=[mid,east];D=[]
    for sd,c,w,fr,bk,ev,rg,kd in (('N',.35,1.5,5.55,1.6,8.95,9.65,'gable'),('N',3.8,1.5,5.55,1.6,8.95,9.65,'gable'),('N',6.5,1.4,5.55,1.6,8.95,9.6,'gable'),('S',-.05,1.5,-3.6,.6,8.95,9.65,'gable'),('S',5.7,1.5,-3.6,.6,8.95,9.65,'gable'),
            ('E',-5.95,1.5,15.25,12.6,8.95,9.6,'gable'),('E',-1.4,1.5,15.25,12.6,8.95,9.6,'gable'),('E',2.45,4.2,15.25,12.3,9.6,9.86,'shed')):
        r,d=dormer(sd,c,w,fr,bk,ev,rg,H,kd,.16);D.append(('dorm',r,0,dict(bodies=[d]+hs)))
    Z=tile(R,D+[('portico',(U0,17,PV,8),0,dict(open=True,bodies=[east])),('east',(U0,17,-9,PV),0,dict(bodies=[east,mid])),
                ('sun',(-2.1,U0,-9,-5.04),4.42,dict(par=.3)),('mid',(-2.0,U0,-5.04,8),0,dict(bodies=[mid,east]))],('west',0,dict(bodies=[west])))
    XE=[-6.9,-4.3,-1.7,.9,3.4]
    P=Plan(g,TR,dict(west=[(1.7,3.55),(4.85,6.5)],mid=[(1.7,3.55),(4.8,6.4)],east=[(1.7,3.55),(4.85,6.5)],dorm=[(8.55,9.05,.8,(1,1))],sun=[(1.5,3.75,1.35,(2,2))]),
        at={('west','N'):[-17.2,-14.95,-12.7,-10.45,-5.75,-3.45],('west','S'):[-17.2,-14.8,-10.4,-7.9,-5.4,-3.1],('west','W'):[-3.2,.95,5.1],('mid','N'):[-.4,1.9,4.2,6.4],('mid','S'):[-.9,1.5,3.9,6.2],
            ('east','E'):XE,('east','S'):[8.7,11.76,14.8],('east','N'):[8.75,14.8],('sun','S'):[-.9,.8,2.5,4.2,5.9],('sun','W'):[-6.7],('dorm','N'):[.35,3.8,6.5],('dorm','S'):[-.05,5.7],('dorm','E'):[-5.95,-1.4,1.2,2.45,3.7]},
        doors=[('east','N',C,1.3,2.45,DR,dict(z0=F0,nostep=True,lights=1)),('west','N',-8.1,1.0,2.2,DR,dict(z0=.86,nostep=True)),('west','S',-12.6,1.0,2.15,'#46524b',{}),('east','E',-5.9,1.0,2.15,'#46524b',{}),('sun','W',-7.4,.95,2.1,'#46524b',{}) ],
        more=[('east','N',C,4.85,6.5,1.02,(2,2)),('west','W',.95,8.45,9.65,1.0,(2,2)),('east','S',C,8.2,9.5,1.0,(2,2)),('east','S',10.2,8.2,9.0,.7,(1,1)),('east','S',13.3,8.2,9.0,.7,(1,1)),('west','N',-8.1,4.85,6.5,1.0,(2,2))],
        w=1.02,bars=(2,2),case=TR,depth=.1,edge=.65,low=dict(west=.7,mid=.7,east=.62,sun=.62))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None
        if n=='dorm' and nn=='dorm' or n!='dorm' and nn=='dorm':return None
        o=P.ops(z,nb,L,s,p0,p1);X=P.X;G=P.G
        if n=='dorm':return dict(color=WL,slot='clapboard',ops=[dict(w,depth=.07) for w in o] if nb is None or s in 'NSE' else [])
        por=nn=='portico'
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;lo=at(f.low,L/2);tp=min(at(f.top,.02),at(f.top,L-.02,False))
            if n=='sun':
                if nb is None:trimmed(f,L,o,TR,.66);bx(f,a,c,0,.1,4.02,4.36,TR,'wood','')
                if s=='S':[bx(f,X(t)-.13,X(t)+.13,0,.09,.8,4.02,TR,'wood','b') for t in (0,1.65,3.35,5.05)];spout(f,.3,4.0,TR)
                return
            if (nb is None or por) and L>1.5:
                gab=(n,s) in(('west','W'),('east','S'));zt=7.62 if gab else (6.98 if por else tp-.02)
                trimmed(f,L,o,TR,.74)
                if por:bx(f,a,c,0,.06,6.6,7.0,TR,'wood','')
                else:
                    bx(f,a,c,0,.07,zt-.62,zt-.2,TR,'wood','');bx(f,a,c,0,.16,zt-.2,zt-.03,TR,'wood','')
                shutters(f,[w for w in o if not w.get('door') and 1.5<w['z1']-w['z0'] and w['x1']-w['x0']>.9],SHU)
            if por and s=='N':surround(f,X(C),1.3,F0,2.45,TR,'flat',.76);[lamp(f,X(C)+t,2.95) for t in (-1.85,1.85)]
            if n=='west' and s=='N':surround(f,X(-8.1),1.0,.86,2.2,TR,'flat');spout(f,X(-18.35),7.0,TR);spout(f,X(-2.3),7.0,TR)
            if n=='mid' and s=='N':spout(f,X(U0-.35),6.7,TR)
            if n=='west' and s=='S':lamp(f,X(-12.6)-.8,G(X(-12.6))+2.1);spout(f,X(-18.35),7.0,TR);meter(f,X(-16.0),n=2);condenser(f,X(-6.8))
            if n=='east' and s=='E':lamp(f,X(-5.9)+.8,G(X(-5.9))+2.15);spout(f,X(-8.0),6.9,TR);spout(f,X(4.35),6.9,TR);hood(f,X(-3.0),1.4)
        return dict(color=WL,slot='clapboard',ops=o,base=(.66,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-2.3,look,cope=TR,g=g)
    # portico: deck, columns, beam, gable
    floor(m,(U0,U1,PV-.02,6.9),F0-.03,-1.2,'#8f8c84','stone',BS)
    cols=[U0+.5+(U1-U0-1.0)*i/3 for i in range(4)];VC=6.38
    for u in cols:pillar(m,u,VC,F0-.03,6.98,.36,TR,lod,n=16)
    m.box(U0+.03,U1-.03,VC-.36,VC+.36,6.98,7.56,'wood',TR,'d');m.box(U0-.06,U1+.06,VC-.46,VC+.46,7.56,7.72,'wood',TR,'du')
    face(m,(U1,VC+.3),(U0,VC+.3),lambda f,L:f.poly([(.12,0,7.72),(L-.12,0,7.72),(L/2,0,7.65+.585*L/2)],'clapboard',WL))
    for u in (U0+.1,U1-.1):m.box(u-.09,u+.09,PV+.01,VC-.3,6.98,7.56,'wood',TR,'d')
    m.poly([(U0+.1,VC,7.5),(U1-.1,VC,7.5),(U1-.1,PV,7.5),(U0+.1,PV,7.5)],'wood',TR)
    flight(m,(C+2.7,6.92),(C-2.7,6.92),F0-.03,g(C,8.2),rail=None if lod else IRON)
    # the small porch of the record on the north side of the west part
    floor(m,(-9.3,-6.9,6.93,8.2),.84,-1.,'#8f8c84','stone',BS);m.box(-9.4,-6.8,6.9,8.3,3.55,3.8,'wood',TR,'');flat(m,box(-9.5,6.9,-6.7,8.4),lambda u,v:3.86-.05*(v-7),'roof_membrane',TAR) if not lod else None
    for u in (-9.1,-7.1):pillar(m,u,8.0,.84,3.55,.13,TR,lod,n=10)
    flight(m,(-7.3,8.2),(-8.9,8.2),.84,g(-8.1,9.4),rail=None if lod else IRON)
    stack(m,-2.4,4.45,8.4,12.25,.95,1.3,lod,BRK,2);stack(m,5.45,6.42,7.3,12.0,1.5,.8,lod,BRK,2);stack(m,-12.55,5.85,7.9,11.7,.7,.7,lod,BRK,1);stack(m,-12.55,-4.0,7.9,11.7,.7,.7,lod,BRK,1)
    if lod:return
    vents(m,B,((-15.5,2.6),(-5.5,-1.0),(9.8,-4.6)));plant(m,4.6,-6.6,4.44,1.4,1.0,.6,lod)
draw.angle=A
build=turned(draw)
