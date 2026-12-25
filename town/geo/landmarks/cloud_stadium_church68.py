"""Church of 1968 with wide low roofs and a slim bell tower, west of the campus, Amherst (toa-9947).

READ: the record says church, 1968, one storey. No name in the record; three searches of public pages did not find which congregation it is
 or anything that says it is gone.
MEASURED (2015 public laser scan): main hall under a gable, ridge 9.3 m, slope one in three; lower roofs round three of its sides, 4.6 to
 3.0 m; second gabled hall to the south, ridge 7.6 m, eaves 5.8 m, its front stepping out 0.8 m in the middle; low east wing, ridge 4.35 m,
 with a cross gable near its end; small gable over the north side, 4.2 m; square tower 1.6 m wide and 12.9 m high beside the wing; ground.
MEASURED (record): the outline, which is the edge of the roofs; the walls stand 0.7 m behind it.
INFERRED: brick and deep eaves, usual for churches of those years; the tower holds a bell or is open at the top; the entrance is in the
 stepped-out front of the south hall, which faces the road.
INVENTED: the brick, colours, all windows and doors, the openings of the tower, wall panels, lamps, walks. No signs, names or crosses.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_stadium_common import *

NAME='cloud_stadium_church68';IDS=['toa-9947'];A=18.25
SEAT={'toa-9947':0.}
BR='#8f6350';BR2='#7a5344';WD='#6a5644';TR='#54473c';RF='#5e5b57';ST='#aaa598';PN='#b9ad94'
F=.12
def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,0.)
    K=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.26);N0=N_(6.15,9.3,.325)
    main=Body((-15.2,1.7,-3.3,25.4),[S_(6.15,9.3,.33),N0],**K);sw=Body((-20.2,-14.6,-3.55,25.4),[W_(-20.1,3.0,.35),N0],**K);se=Body((1.1,6.7,-6.,25.4),[E_(6.65,2.99,.35),N0],**K)
    nave=Body([(-14.25,-24.75),(-9.55,-24.75),(-9.55,-25.65),(-3.65,-25.65),(-3.65,-24.75),(.75,-24.75),(.75,1.3),(-14.25,1.3)],[W_(-6.7,7.62,.24),E_(-6.7,7.62,.24)],**K)
    wing=Body([(.4,-16.9),(6.1,-16.9),(6.1,-14.8),(31.,-14.8),(31.,-2.15),(.4,-2.15)],[S_(-8.6,4.36,.25),N_(-8.6,4.36,.25)],**K);cross=Body((17.8,29.75,-16.85,-.05),[W_(23.85,4.3,.25),E_(23.85,4.3,.25)],**K)
    porch=Body((-8.9,-4.1,19.5,25.45),[W_(-6.5,4.2,.33),E_(-6.5,4.2,.33)],**K)
    Z=tile(R,[('front',(-9.0,-4.2,-24.95,-24.05),0,dict(bodies=[nave])),('nave',(-13.55,.05,-24.05,-2.9),0,dict(bodies=[nave,main])),('hall',(-14.9,1.4,-2.9,19.935),0,dict(bodies=[main,nave,sw,se])),
              ('skirt',(-19.5,6.0,19.935,24.7),0,dict(bodies=[main,sw,se,porch])),('skirt',(-19.5,-14.9,-2.9,19.935),0,dict(bodies=[sw])),('skirt',(1.4,6.0,-2.9,19.935),0,dict(bodies=[se,wing])),
              ('cross',(18.5,29.05,-16.15,-.75),0,dict(bodies=[cross,wing])),('wing',(.05,30.3,-14.1,-2.9),0,dict(bodies=[wing,se])),('wing',(.05,5.4,-16.2,-14.1),0,dict(bodies=[wing]))],
           ('eave',0,dict(open=True,bodies=[main,sw,se,nave,wing,cross,porch])))
    tall=lambda x,z0,z1,w=.75,n=0:shop(x,w,z0,z1,n,max(1,round((z1-z0)/1.4)),TR)
    low=lambda x,w=1.9,z0=.95,h=1.45:shop(x,w,z0,z0+h,2 if w>1.4 else 1,0,TR)
    ext=lambda x,w=1.0,glass=False:door(x,F,w,2.2,WD,TR,glass)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave');pan=[]
        if n=='hall' and s in 'WE':o=[tall(X(v),4.95 if abs(v-6.15)<9 else 4.9,9.3-.33*abs(v-6.15)-.62,1.35,1) for v in (-.2,1.9,4.0,6.15,8.3,10.4,12.5)]
        elif n=='nave' and out and s in 'WE':
            o=[tall(X(v)+t,1.0,4.85,.7) for v in (-21.4,-17.2,-13.0,-8.8,-4.9) for t in (-.5,.5)] if s=='W' else [tall(X(v)+t,1.0,4.85,.7) for v in (-21.4,-18.9) for t in (-.45,.45)]
        elif n=='nave' and s=='E':o=[]
        elif n=='nave' and s=='S' and L>2:o=[tall(L*.5+t,1.0,4.85,.7) for t in (-.55,.55)]
        elif n=='front' and s=='S':
            o=[W(L/2,2.0,F,F+2.35,door=True,frame=TR,leaf=WD,depth=.2,sill=False,head=None)]+[shop(L/2+t,.95,F+.1,F+2.35,0,0,TR) for t in (-1.7,1.7)]+[shop(L/2+t,1.12,2.95,7.0-.24*(abs(t)+.6)-.1,0,3,TR) for t in (-1.8,-.6,.6,1.8)]
        elif n=='skirt' and out:
            if s=='N':
                o=[low(X(u)) for u in (-17.3,-13.9,-10.8,-2.2,.9,4.0)]+[W(X(-6.5),1.9,F,F+2.25,door=True,frame=TR,leaf=WD,depth=.2,sill=False,head=None),shop(X(-8.05),.7,F+.1,F+2.25,0,0,TR),shop(X(-4.95),.7,F+.1,F+2.25,0,0,TR)]
            elif s=='W':o=[low(X(v)) for v in (22.6,18.9,15.2,11.5,4.6,.9)]+[ext(X(8.1))]
            elif s=='E':o=[low(X(v)) for v in (22.6,18.9,15.2,8.1,4.4,.7)]+[ext(X(11.7))]
            elif L>3:o=[low(L/2,1.6)]
        elif n in('wing','cross') and out:
            if s=='S' and n=='wing' and L>8:o=[low(X(u)) for u in (7.8,10.4,15.6)]+[ext(X(13.1),1.0,True)]
            elif s=='S' and L>8:o=[low(X(u)) for u in (20.4,23.8,27.2)]
            elif s=='S':o=[low(L/2,1.6)]
            elif s=='N' and L>8:o=[low(X(u)) for u in ((8.0,11.,16.6) if n=='wing' else (20.4,23.8,27.2))]+([ext(X(13.8))] if n=='wing' else [])
            elif s=='E' and L>6:o=[low(X(v),1.6) for v in (-11.8,-5.2)]+[ext(X(-8.6),1.0,True)]
            elif s in 'WE' and L>2.2:o=[]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod or not out:
                return
            for v in o:                                              # wooden panel under the tall windows, stone lintel band
                if v.get('door'):pack(f,v['x1']+.42,2.05) if v['x1']+.7<L else None
            if n=='nave' and s=='W':
                piers(f,o,[X(v) for v in (-23.7,-19.3,-15.1,-10.9,-6.85,-3.2)],.46,-1,5.35,BR2,.22)
                for v in (-19.3,-10.9):spout(f,X(v)+.42,color=TR)
            if n=='nave' and s=='E':piers(f,o,[X(v) for v in (-23.7,-20.15,-17.3)],.46,-1,5.35,BR2,.22)
            if n=='nave' and s=='S' and L>2:piers(f,o,[.25,L-.25],.46,-1,5.35,BR2,.12)
            if n=='front' and s=='S':
                bx(f,L/2-2.3,L/2+2.3,0,1.9,2.55,2.77,TR,'wood','b')
                for t in (-2.15,2.15):bx(f,L/2+t-.09,L/2+t+.09,1.6,1.78,-.6,2.55,WD,'wood','bdu')
                bx(f,L/2-2.4,L/2+2.4,.0,3.2,-.9,F-.03,ST,'concrete','bd')
            if n=='skirt' and s=='W' and L>10:condenser(f,X(6.5));meter(f,X(2.7))
            if n=='wing' and s=='N' and L>8:gas(f,X(9.5))
            band(f,o,2.62,2.72,PN,.04,'concrete') if n in('skirt','wing','cross') and s in 'NSWE' and L>3 and min(at(f.top,x) for x in (0,L))>2.8 else None
        return dict(color=BR,slot='brick',ops=o,base=(.1,'concrete',ST),extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    # bell tower
    a0,a1,c0,c1=4.6,6.2,-16.65,-15.05;top=12.9
    if lod:m.box(a0,a1,c0,c1,-1.2,top,'brick',BR2,'d');return
    m.box(a0,a1,c0,c1,-1.2,9.7,'brick',BR2,'d')
    for u in (a0,a1-.34):
        for v in (c0,c1-.34):m.box(u,u+.34,v,v+.34,9.7,12.6,'brick',BR2,'du')
    m.box(a0-.08,a1+.08,c0-.08,c1+.08,12.6,top,'concrete',ST,'');m.box(a0-.05,a1+.05,c0-.05,c1+.05,9.62,9.76,'concrete',ST,'')
    um,vm=(a0+a1)/2,(c0+c1)/2;m.lathe([(.36,10.9),(.34,11.05),(.24,11.35),(.2,11.7),(.05,11.82)],12,(um,vm),'metal','#8a7a4e');m.box(um-.8+.1,um+.7,vm-.04,vm+.04,11.82,11.95,'wood',WD,'')
    for i in range(3):                                              # narrow slots down two sides
        z=2.2+i*2.4
        for y,t in ((c0-.012,1),(c1+.012,-1)):P=[(um-.13,y,z),(um+.13,y,z),(um+.13,y,z+1.5),(um-.13,y,z+1.5)];m.poly(P if t>0 else P[::-1],'glass','#2b3940')
    vents(m,B,((-3.,14.),(12.,-6.),(-10.,-16.)))
draw.angle=A
build=turned(draw)
