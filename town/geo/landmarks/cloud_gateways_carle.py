"""Eric Carle Museum of Picture Book Art, West Bay Road, Amherst (toa-377): white, low and long, with four curved roofs over a flat one.

READ (text only): opened November 2002, about 4,000 m2 by Juster Pope Frazier; white stucco outside; plaster, glass, metal, wood, and bluestone floors that run on
 from the inside to the terraces; a lobby with windows 20 feet high; three galleries, an art studio, a theatre, a reading library, a shop; an old apple orchard
 round it. No page found tells of a change to the building since 2015; a meadow with paths was laid out beside it.
MEASURED (2015 public laser scan): flat roof 5.8 m with a rim at 6.25 m; west curved roof 9.2 m at the outer wall, 9.3 m at the top, 7.0 m at its inner edge; the east one the
 same the other way round, 9.3 to 7.1 m; the one over the lobby, 9.1 m at the north edge, falling in a curve to 6.8 m at the south wall; the one over the south wing,
 9.15 to 6.5 m; two flat canopies on the east, 4.9 m; the low flat-topped yard on the east, 3.0 m; the terrace at .6 m along the north wall, the court at .55 m in the south.
MEASURED (record): the outline and the two flights of steps on the east.
INFERRED: main door in the recess of the south court, where the wall is 6.8 m high and can hold the tall windows; theatre in the south wing; galleries behind the
 mostly closed outer walls; studio and library towards the terrace; a lower storey in the north-east, where the ground falls 1.5 m.
INVENTED: size and place of all other windows and doors, joints in the stucco, grey metal of roofs and frames, sunshades, lamps, benches, planters, roof machines,
 posts of the canopies, coloured picture panels (plain dots of colour, no real picture), blank sign boards.
SEAT: the model keeps the heights of the scan; the game ground is .30 m higher.
"""
import os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_carle';IDS=['toa-377'];A=-3.0;SEAT={'toa-377':.30}
WHT='#ece9e0';JNT='#c9c6bc';TR='#d3d6d5';RF='#8d9698';FR='#8b9395';BLU='#66717a';FND='#8c8e8c';G0='#33464f';G1='#3f555e';G2='#2c3d46';FL=.62;SL=.83   # floor; foot of the tall windows (.2 m above the highest ground)
DOT=('#d8483a','#e59a2f','#f0cf45','#5aa05a','#3f7fb5','#7a5a9c')

def chords(P,ax):
    """Planes of a curved roof through the points P (position, height); ax 0: position along u, 1: along v."""
    o=[]
    for (a,z0),(b,z1) in zip(P,P[1:]):
        s=(z1-z0)/(b-a);o.append((s,0,z0-s*a) if ax==0 else (0,s,z0-s*a))
    return o

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,.30);H=dict(slot='roof_seam',color=RF,trim=TR,thick=.24)
    PW=[(-43.6,9.13),(-39.5,9.3),(-36.5,9.24),(-33,9.0),(-30,8.76),(-27,8.4),(-24,7.9),(-19.4,6.93)];PE=[(22.0,7.03),(24,7.82),(25.5,8.36),(27,8.79),(28.5,9.1),(30.5,9.28),(33,9.31),(35.6,9.1)]
    PL=[(-8.75,6.62),(-7.5,7.47),(-6,8.17),(-4.5,8.76),(-3,9.04),(-1.2,9.13),(-.0,9.05)];PT=[(-38.45,6.45),(-37.5,7.3),(-36,8.22),(-34.5,8.8),(-33,9.06),(-31.2,9.15),(-30.0,9.07)]
    west=Body((-43.6,-19.4,-1.45,18.25),chords(PW,0),**H);east=Body((22.0,35.68,-1.3,18.2),chords(PE,0),**H)
    lob=Body((-14.15,17.0,-8.95,0.02),chords(PL,1),**H);the=Body((-32.35,-13.2,-38.45,-30.0),chords(PT,1),**H)
    pk=dict(par=.42,copeslot='metal',inner=WHT)
    Z=[('west',(-43.26,-19.6,-1.13,17.93),0,dict(bodies=[west])),('east',(22.2,35.34,-.97,17.9),0,dict(bodies=[east])),('lobby',(-13.95,16.8,-8.6,-.18),0,dict(bodies=[lob])),
       ('theatre',(-32.03,-13.53,-38.3,-30.2),0,dict(bodies=[the])),('c1',(35.28,37.85,17.85,23.7),0,dict(void=True)),('c2',(35.37,37.84,-13.56,-8.29),0,dict(void=True))]
    Z=tile(R,Z,('flat',5.8,pk))
    glass=lambda x,w,z0,z1,v=1,h=1,c=G0,**k:shop(x,w,z0,z1,v,h,FR,**{**dict(glass=c,depth=.18),**k})
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L;out=nn in(None,'c1','c2');dots=[];mid=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2;shade_=[]
        if L<.6:return dict(color=WHT,slot='stucco',ops=[],base=(FL-.02,'concrete',FND) if out else None)
        if not out:                                                    # walls above the flat roof
            if n=='lobby' and s=='N':o=[glass(X(u),3.3,6.5,8.55,2,0,G1) for u in np.arange(-12.1,16,3.85)]
            elif n=='theatre' and s=='N':o=[glass(X(u),2.6,6.6,8.3,2,0,G1) for u in np.arange(-30,-14,3.65)]
            elif n in('west','east') and L>8 and s in 'EW':o=[]
        elif n=='lobby' and s=='S' and L>8:                           # tall glass wall of the lobby with the main door
            w=L/5;o=[glass(w*(i+.5),w-.32,FL+2.65 if i==2 else SL,6.2,2,3 if i!=2 else 2,(G0,G1,G2)[i%3]) for i in range(5)]+[W(w*2.5,2.0,FL,FL+2.45,door=True,frame=FR,leaf='#5a676c',depth=.18,sill=False,head=None)]
        elif n=='west' and s=='W':
            o=[glass(X(v),1.1,SL,8.3,0,5,G1) for v in (.45,16.35)]+[glass(X(v),2.4,7.2,8.45,1,0,G0) for v in (3.6,6.7,9.8,12.9)];dots=[(X(8.3),11.4)]
        elif n in('west','east') and s in 'NS':
            a=lo+L*.5
            if L>9:o=[glass(X(c),2.4,SL,4.3,1,2,(G0,G2)[i%2]) for i,c in enumerate([lo+L*t for t in ((.12,.31,.5,.69,.88) if n=='west' else (.2,.5,.8))])]+[glass(X(c),1.7,5.6,6.6,1,0,G1) for c in [lo+L*t for t in (.31,.5,.69)] if n=='west']
            elif L>1.6:o=[glass(L/2,min(1.6,L-.8),SL,4.3,0,2)]
        elif n=='east' and s=='E':
            o=[glass(X(v),1.1,SL,8.3,0,5,G1) for v in (.6,)]+[glass(X(v),2.4,7.2,8.45,1,0,G0) for v in (3.7,6.8,9.9,13.0)]+[door(X(16.4),FL,1.1,2.2,'#5a676c',FR,True)]+[glass(X(v),2.2,FL+.8,2.9,1,0,G2) for v in (5.3,11.4)]
        elif n=='theatre':
            if s=='W':o=[glass(X(v),.7,1.5,6.0,0,3,G1) for v in (-36.2,-34.2,-32.2)]
            elif s=='E':o=[door(X(-35.7),FL,1.8,2.3,'#5a676c',FR),glass(X(-32.4),1.2,FL+.8,3.0,0,1)]
        elif n=='flat':
            if s=='N' and L>25:                                       # studio, library and gallery towards the terrace
                for i,u in enumerate(np.arange(-17.4,15.5,3.62)):
                    if .3<X(u)-1.5 and X(u)+1.5<L-.3:
                        if i in(3,6):o+=[door(X(u),FL,1.8,2.3,'#5a676c',FR,True,nostep=True),glass(X(u),2.0,FL+2.42,4.4,1,0,G1)]
                        else:o.append(glass(X(u),2.9,SL,4.4,2,2,(G0,G1,G2)[i%3]))
                        shade_.append((X(u),3.2))
            elif s=='S' and mid[1]>-15 and mid[0]<5 and L>10:         # shop and cafe on the court
                w=(L-1.0)/5
                for i in range(5):o.append(glass(.5+w*(i+.5),w-.7,SL,3.9,2,1,(G1,G0,G2)[i%3])) if i!=3 else o.extend([door(.5+w*3.5,FL,1.8,2.3,'#5a676c',FR,True,nostep=True),glass(.5+w*3.5,1.9,FL+2.42,3.9,1,0,G1)])
                shade_=[(.5+w*(i+.5),w-.4) for i in range(5)]
            elif s=='W' and L>12 and mid[0]<-20:o=[glass(X(v),1.0,FL+.9,4.3,0,2,(G0,G2)[i%2]) for i,v in enumerate(np.arange(-27.6,-3,3.5))]
            elif s=='E' and L>12 and mid[0]<0:o=[glass(X(v),1.9,SL,3.9,1,1,(G0,G1,G2)[i%3]) for i,v in enumerate((-28,-24.6,-21.2,-17.8,-15.2)) if X(v)>1.2];dots=[]
            elif s=='W' and mid[0]>10 and mid[1]<0 and L>12:o=[glass(X(v),1.9,SL,3.9,1,1,(G1,G0,G2)[i%3]) for i,v in enumerate((-24.6,-21.0,-17.4,-13.8,-10.4))]
            elif s=='S' and mid[1]<-24 and mid[0]>10:o=[glass(X(u),2.0,FL+.8,3.2,1,0,(G0,G2)[i%2]) for i,u in enumerate((19.2,22.7,29.6,33.0))]+[door(X(26.1),FL,1.8,2.3,'#6e787b',FR)]
            elif s=='S' and mid[1]<-38:o=[glass(X(u),.7,1.4,4.6,0,2,G1) for u in (-29.2,-26.2,-19.4,-16.4)]+[door(X(-22.8),FL,1.8,2.3,'#6e787b',FR)]
            elif s=='W' and mid[1]>18:o=[glass(X(v),2.2,FL+.8,3.6,1,1,(G0,G1)[i%2]) for i,v in enumerate((20.4,24.2,28.0,31.8,35.6))]+[glass(X(v),1.6,-.75,.05,1,0,G2) for v in (31.8,35.6)]+[door(X(28.4),-.85,1.1,1.0,'#6e787b',FR)][:0]
            elif s=='N' and mid[1]>30:o=[glass(X(u),2.2,FL+.8,3.6,1,1,(G0,G2)[i%2]) for i,u in enumerate((18.8,22.3,25.8,29.3,32.8))]+[glass(X(u),1.6,-.7,.1,1,0,G2) for u in (18.8,22.3,25.8,29.3)]
            elif s=='E' and mid[1]>18:o=[door(X(v),FL,1.6,2.25,'#5a676c',FR,v<25,nostep=True) for v in (21.6,31.7)]+[glass(X(v),2.0,FL+.8,3.4,1,1,G0) for v in (26.0,28.8,35.0)]
            elif s=='E' and mid[1]<0 and mid[0]>30:
                o=[glass(X(v),1.8,FL+.8,3.2,1,0,(G0,G1)[i%2]) for i,v in enumerate((-24.6,-21.6,-6.4,-3.2)) if lo+1.1<v<hi-1.1]+([door(X(-10.9),FL,1.8,2.3,'#5a676c',FR,True,nostep=True)] if lo<-12<hi or lo<-10.9<hi else [])
            elif L>2.2 and s in 'NS':o=[glass(L/2,min(2.0,L-1.0),FL+.8,3.2,1,0,G0)]
        o=[w for w in o if w['x0']>.15 and w['x1']<L-.15]
        def dress(f,L,o):
            if lod:return
            t=min(at(f.top,.1),at(f.top,L-.1,False))
            if out:
                joints(f,o,3.6,FL,t-.3 if n=='flat' else min(t-.35,6.3),JNT);x0,x1=f.ends
                for z in (4.75,):
                    cut=sorted((w['x0']-.06,w['x1']+.06) for w in o if w['z0']<z<w['z1']);x=x0
                    for p,q_ in cut+[(x1,x1)]:
                        if p-x>.7:q(f,x,p,z-.015,z+.015,.007,JNT,'metal')
                        x=max(x,q_)
                for x,w in shade_:
                    bx(f,x-w/2,x+w/2,.05,.95,4.56,4.62,TR,'metal','')
                    for t_ in (-1,1):f.tube((x+t_*(w/2-.15),-.02,5.3),(x+t_*(w/2-.15),-.9,4.62),.018,n=5,slot='metal',color=FR,caps=False)
                for x,_ in dots:
                    for i in range(6):                                 # a row of plain coloured panels
                        cx=x-3.9+i*1.56;P=[(cx+.55*math.cos(a*math.pi/9),-.03,3.3+.55*math.sin(a*math.pi/9)) for a in range(18)];f.poly(P,'paint',DOT[i])
                        for a in range(18):
                            (xa,_,za),(xb,_,zb)=P[a],P[(a+1)%18];f.poly([(xa,0,za),(xb,0,zb),(xb,-.03,zb),(xa,-.03,za)],'paint',shade(DOT[i],.8))
                for w in o:
                    if w.get('door') and not(n=='lobby'):lamp(f,w['x1']+.35,w['z0']+2.05) if w['x1']+.7<L and not any(k is not w and k['x0']<w['x1']+.6 and k['x1']>w['x1']+.1 and k['z0']<w['z0']+2.4 for k in o) else pack(f,(w['x0']+w['x1'])/2,w['z1']+.18) if not any(k['z0']>w['z1']-.1 and k['x0']<w['x1']<k['x1']+1 for k in o) else None
                if n=='theatre' and s=='W':grille(f,.8,.9);meter(f,1.7,n=2)
                if n=='flat' and s=='S' and mid[1]<-24 and mid[0]>10:gas(f,1.0)
            elif n in('west','east') and s in 'EW' and L>8:
                for x in bays(L,5,.6):louvre(f,x,1.3,6.35,6.75)
        return dict(color=WHT if out else TR,slot='stucco' if out else 'metal_panel',ops=o,base=(FL-.02,'concrete',FND) if out else None,extra=dress)
    B=stand(m,Z,lod,-2.2,look,cope=TR,g=g)
    # ---- canopies on the east
    for (u0,u1,v0,v1) in ((35.4,37.95,17.95,23.75),(35.4,37.9,-13.6,-8.25)):
        m.box(u0,u1,v0,v1,4.55,4.9,'metal_panel',TR,'l');zg=min(g(u1+.3,v0),g(u1+.3,v1));m.box(u0,u1,v0,v1,-1.2,FL-.02,'concrete',BLU,'dl')
        for v in (v0+.35,v1-.35):m.tube((u1-.3,v,FL-.02),(u1-.3,v,4.55),.09,n=10,slot='metal',color=FR)
        if lod:continue
        if v0>0:
            for i in range(4):zz=FL-.02-(i+1)*(FL-.02-zg)/5;m.box(u1+i*.3,u1+(i+1)*.3,21.6,23.0,-1.2,zz,'concrete',BLU if i%2 else shade(BLU,1.08),'dl')
            balustrade(m,(u1-.05,v0+.1),(u1-.05,21.5),FL-.02,1.0,FR,.16,'metal')
        for v in (v0+1.6,v1-1.6):m.box(u0+.9,u0+1.6,v-.12,v+.12,4.52,4.55,'lit_glass','#efe6c4','u')
    # second pair of steps, north-east
    zg=g(37.9,31.7)
    if not lod:
        m.box(35.22,37.0,30.6,32.8,-2.2,FL-.02,'concrete',BLU,'dl');k=8
        for i in range(k-1):zz=FL-.02-(i+1)*(FL-.02-zg)/k;m.box(37.0+i*.3,37.0+(i+1)*.3,30.75,32.65,-2.2,zz,'concrete',BLU if i%2 else shade(BLU,1.08),'dl')
        for v in (30.72,32.68):
            m.tube((35.4,v,FL+.93),(37.0,v,FL+.93),.028,n=5,slot='metal',color=FR,caps=False);m.tube((37.0,v,FL+.93),(39.1,v,zg+.95),.028,n=5,slot='metal',color=FR,caps=False)
            for u,z in ((35.5,FL),(37.0,FL),(39.05,zg)):m.tube((u,v,z-.1),(u,v,z+.94),.024,n=5,slot='metal',color=FR,caps=False)
    # ---- walled yard with a flat top on the east (machines)
    m.box(35.4,38.15,-20.25,-14.35,-1.0,2.96,'stucco',WHT,'dl');m.box(35.4,38.22,-20.32,-14.28,2.96,3.06,'metal',TR,'l')
    if not lod:face(m,(38.15,-20.25),(38.15,-14.35),lambda f,L:[louvre(f,L*t,1.5,.9,2.6) for t in (.2,.5,.8)])
    # ---- terrace in the north, court in the south
    m.box(-23.5,16.3,17.95,23.7,-1.0,FL-.03,'concrete',BLU,'d')
    m.box(4.55,16.6,-19.0,-8.62,.0,FL-.03,'concrete',BLU,'d');m.box(-13.48,4.55,-19.0,-13.86,.0,FL-.03,'concrete',BLU,'d')
    if lod:return
    for u in (-19.5,-10.5,-1.5,7.5):m.box(u,u+2.6,22.9,23.4,FL+.36,FL+.44,'wood','#97795a','');[m.box(u+t,u+t+.18,22.95,23.35,FL-.03,FL+.36,'concrete','#b9b9b4','du') for t in (.2,2.2)]
    for u in (-11.0,-5.5,0.0):
        m.box(u-1.0,u+1.0,-18.6,-17.6,FL-.03,FL+.45,'concrete','#b9b9b4','d');m.box(u-.86,u+.86,-18.46,-17.74,FL+.45,FL+.95,'paint','#5d7a4c','d')
    for u in (6.6,14.5):m.box(u-.9,u+.9,-11.2,-10.75,FL+.36,FL+.44,'wood','#97795a','');[m.box(u+t-.09,u+t+.09,-11.15,-10.8,FL-.03,FL+.36,'concrete','#b9b9b4','du') for t in (-.7,.7)]
    # ---- roof
    for u,v,w,d,h in ((-14.0,12.8,2.6,1.9,1.0),(-16.6,3.8,2.2,1.6,1.0),(26.0,30.0,2.6,1.9,1.0),(26.5,-13.0,3.0,2.0,1.1),(-25.0,-15.0,2.8,2.0,1.1)):unit(m,u,v,5.8,w,d,h)
    for u,v in ((2.0,9.0),(10.0,9.0),(-6.0,9.0)):skylight(m,u,v,1.6,1.6,lambda x,y:5.82)
    hatch(m,20.0,-20.5,5.8);pipes(m,((19.5,27.0),(31.0,24.0),(-28.5,-22.0),(-17.0,-8.0),(30.0,-20.0)),5.8);fan(m,22.5,-7.0,5.8);fan(m,-18.0,-22.0,5.8)
draw.angle=A
build=turned(draw)
