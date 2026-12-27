"""Most Holy Redeemer Church (Roman Catholic), Russell Street, Hadley (ma-109917_899701): a low square hall of 1973 under a big brown hip roof
with a metal cap, and an L-shaped low wing to the north round a green court.

FOUND: the name and the address street (parish bulletins at parishesonline.com; the parish was made in 1998 of Holy Rosary and St. John's).
 One front photograph, the head of those bulletins: buff brick walls, a deep dark boarded band under the eaves, brown shingles, a pale standing
 seam pyramid with a dark curb, the glass entrance between two brick piers, a narrow slot beside it, dark letters on the left wall, a white
 statue on the right. Aerials of 2021 and 2025 (MassGIS): roof colours, cap, the entrance canopy, the walks, the fenced yard.
MEASURED (2015 public laser scan): the hall's four roof planes at .578, apex 13.0; the cap; the wing gable (ridge 5.24) and the north block's
 hip (ridge 6.43); the flat entrance canopy, top 3.17, about 8.6 by 3.7 m.
INFERRED: walls set back .35 m under the roof edges; the band from 2.95 m; the entrance faces south, to the drop-off loop, away from Route 9.
MADE UP: every window and door on the west, east, north and court sides, the division of the entrance glass, canopy posts, the statue's form,
 lamps, spouts, meters, units, the height and posts of the yard fence (which is also drawn shorter than on the aerial).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *
import letters as LT
from shapely.ops import unary_union

NAME='cloud_hadley_route9_west_church_1973';IDS=['ma-109917_899701'];A=3.65;SEAT={'ma-109917_899701':0.}
BR='#c8bd9d';FA='#817b73';RF='#8a6a5c';MET='#b4beb7';FR='#3f3d39';LF='#4a4440';PALE='#cfc9bb';GL=('#26343a','#33454b','#1f2c33','#2d3b3d','#3b4a4c')
Z0=2.95;IN=.35;UC,VC=-1.63,-9.34;CH=4.15;APEX=13.1;CK=.55

def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    H=dict(slot='roof_asphalt',color=RF,trim=FA,thick=.2)
    HP=[(-16.8,-20.29),(-13.45,-20.29),(-13.45,-23.66),(9.22,-23.66),(9.22,-19.89),(13.31,-19.89),(13.31,2.41),(11.62,2.41),(11.62,5.49),(-13.39,5.49),(-13.39,1.98),(-16.8,1.98)]
    hall=Body(HP,[(.578,0,13.96),(-.578,0,12.07),(0,.578,18.35),(0,-.578,7.55)],**H)
    cor=Body((3.4,12.2,3.0,26.0),[(.578,0,.50),(-.578,0,10.0)],**H)
    nor=Body((-7.0,12.2,19.85,32.4),[(.578,0,6.55),(0,-.578,21.45),(0,.578,-8.6),(-.578,0,10.0)],**H)
    bod=[hall,cor,nor]
    hin=Polygon(HP).buffer(-IN,join_style=2)
    cin=box(3.9,4.9,11.45,20.8);nin=box(-6.65,20.35,11.45,32.05)
    U=unary_union([hin,cin,nin]).simplify(.02)
    ring=list(U.exterior.coords)[:-1]
    ZZ=tile(ring,[('hall',list(hin.exterior.coords)[:-1],0,dict(bodies=bod)),('cor',(3.9,11.45,4.9,20.35),0,dict(bodies=bod))],('nor',0,dict(bodies=bod)))
    VS=-23.66+IN;EC=-1.4
    def pane(x,w,z0,z1,v=0,h=0,i=0,**k):return shop(x,w,z0,z1,v,h,FR,glass=GL[i%5],**k)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];ext={}
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.12<c<hi-w/2-.12
        if n=='hall' and s=='S' and L>15:
            # the entrance: five bays of dark glass between the piers, a pair of doors in the second and fourth
            for i in range(5):
                c=EC-3.2+1.6*i
                if i in(1,3):
                    o+=[door(X(c)+t,0.02,.72,2.15,LF,FR,True) for t in(-.39,.39)]+[pane(X(c),1.5,2.32,2.86,1,0,i)]
                else:o+=[pane(X(c),1.45,.32,2.86,0,1,i)]
            o+=[pane(X(3.33),.42,.32,2.86,0,2,2)]
        elif n=='hall' and s=='S' and L>2:o=[pane(L/2,.55,.6,2.75,0,1,1)]
        elif n=='hall' and s=='W' and L>10:
            o=[pane(X(c),.62,.55,2.78,0,2,i) for i,c in enumerate((-16.6,-13.2,-9.8,-6.4)) if inside(c,.62)]
            if inside(-1.6,2.0):o+=[door(X(-1.6)+t,0.02,.9,2.15,LF,FR,True) for t in(-.48,.48)]
        elif n=='hall' and s=='E' and L>10:
            o=[pane(X(c),.62,.55,2.78,0,2,i+1) for i,c in enumerate((-16.4,-12.9,-5.9,-2.4)) if inside(c,.62)]
        elif n=='hall' and s=='N' and L>10:
            o=[door(X(-10.6)+t,0.02,.9,2.15,LF,FR,True) for t in(-.48,.48)]+[pane(X(c),1.5,.9,2.3,2,0,i) for i,c in enumerate((-7.0,-3.6,-.2)) if inside(c,1.5)]
        elif n=='hall' and L>2:o=[pane(L/2,.55,.6,2.6,0,1,3)]
        elif n=='cor' and s=='W' and L>6:
            o=[pane(X(c),1.6,.85,2.2,2,1,i) for i,c in enumerate((8.0,11.2,17.6)) if inside(c,1.6)]+([door(X(14.4),0.02,.95,2.15,LF,FR,True)] if inside(14.4,.95) else [])
        elif n in('cor','nor') and s=='E' and L>4:
            if inside(7.6,2.0):o+=[door(X(7.6)+t,0.02,.9,2.15,LF,FR,True) for t in(-.48,.48)]
            o+=[pane(X(c),1.5,.95,2.2,2,1,i) for i,c in enumerate((11.3,14.6,18.0,23.2,26.4,29.4)) if inside(c,1.5) and abs(c-7.6)>2]
        elif n=='nor' and s=='N' and L>5:
            o=[pane(X(c),1.5,.95,2.15,2,1,i) for i,c in enumerate((-4.3,-1.1,5.5,8.7)) if inside(c,1.5)]+([door(X(2.2),0.02,1.0,2.15,LF,FR,False)] if inside(2.2,1.0) else [])
        elif n=='nor' and s=='W' and L>5:o=[pane(X(c),1.3,.95,2.2,1,1,i) for i,c in enumerate((23.4,29.0)) if inside(c,1.3)]
        elif n=='nor' and s=='S' and L>5:
            o=[pane(X(c),1.5,.9,2.2,2,1,i) for i,c in enumerate((-4.6,1.2)) if inside(c,1.5)]+([door(X(-1.7),0.02,.95,2.15,LF,FR,True)] if inside(-1.7,.95) else [])
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        for w in o:
            if w.get('door'):w['nostep']=True
        def dress(f,L,o):
            if lod or L<.6:return
            splash(f,o,BR,'brick')
            for w in o:
                if w.get('door'):
                    x=(w['x0']+w['x1'])/2;bx(f,w['x0']-.04,w['x1']+.04,0,.35,f.g(x)-.3,max(.015,f.g(x)+.03),PAD,'concrete','bd')
                    hx=w['x1']-.14 if (w['x0']+w['x1'])/2%1.6<.8 else w['x0']+.14
                    bx(f,hx-.025,hx+.025,-.11,-.04,.95,1.35,'#c8c9c6','metal','b');bx(f,w['x0']+.05,w['x1']-.05,-.12,-.08,.2,.28,'#8f9290','metal','b')
                elif w['x1']-w['x0']>.3 and w['z0']>.4:
                    bx(f,w['x0']-.05,w['x1']+.05,0,.07,w['z0']-.1,w['z0'],PALE,'concrete','b');streaks(f,w['x0'],w['x1'],w['z0']-.1,BR,'brick',seed=int(w['x0']*7),n=2)
            if n=='hall' and s=='S' and L>15:
                for u in(EC-4.25,EC+4.25):bx(f,X(u)-.26,X(u)+.26,0,.22,f.g(X(u))-.3,3.0,shade(BR,.96),'brick','bdu')
                for u in(EC-5.0,EC+5.0):pack(f,X(u),2.25)
                # one dark metal frame: everything between the glass panes and doors, so no brick shows inside it
                x0,x1=X(EC-3.99),X(EC+3.99)
                for z0_,z1_ in((f.g((x0+x1)/2)-.1,.32),(.32,2.17),(2.17,2.32),(2.32,2.86),(2.86,3.0)):
                    cut=[w for w in o if w['z0']<z1_-.01 and w['z1']>z0_+.01]
                    for a,b_ in free(f,cut,x0,x1,z0_,z1_,.012):
                        if z0_>=.32 or not any(w.get('door') and w['x0']<b_ and w['x1']>a for w in o):q(f,a,b_,z0_,z1_,.012,FR,'metal')
            elif n=='hall' and s=='W' and L>10:
                for c in(-18.3,-4.2):
                    if .5<X(c)<L-.5:spout(f,X(c),Z0,FA)
                pack(f,X(.1),2.45)
            elif n=='hall' and s=='E' and L>10:
                meter(f,X(-9.6),n=2);gas(f,X(-8.3));condenser(f,X(-19.0+.9));hood(f,X(-.6),1.9)
                for c in(-14.6,-4.2):spout(f,X(c),Z0,FA)
            elif n=='cor' and s=='E' and L>4:
                if .5<X(9.0)<L-.5:pack(f,X(9.1),2.0)
            elif n=='cor' and s=='W' and L>6:spout(f,X(19.6),None,FA);hood(f,X(9.6),1.9)
            elif n=='nor' and s=='N' and L>5:
                pack(f,X(3.3),2.1);meter(f,X(-6.0))
                for x in(.3,L-.3):spout(f,x,None,FA)
            elif n=='nor' and s=='W' and L>5:hood(f,L/2,1.8)
        return dict(color=BR,slot='brick',ops=o,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=FA,g=g)

    # ---- the deep boarded band under the hall's eaves, and its soffit
    C=HP;hb=[hall]
    for p0,p1 in zip(C,C[1:]+C[:1]):
        def band_(f,L,p0=p0,p1=p1):
            R=profile(hb,p0,p1,-.19)
            for a,e in R:
                x0,x1=a[0],e[0]
                if x1-x0<.02:continue
                f.poly([(x0,.012,Z0),(x1,.012,Z0),(x1,.012,e[1]),(x0,.012,a[1])],'clapboard',FA)
            if lod:return
            bx(f,0.01,L-.01,-.012,.02,Z0-.03,Z0+.07,shade(FA,.75),'wood','bud')
        face(m,p0,p1,band_)
    for p in parts(Polygon(HP).difference(hin)):
        for t in shp.constrained_delaunay_triangles(p.simplify(.005)).geoms:
            if t.area>1e-4:flat(m,t,lambda u,v:Z0+.004,'wood',shade(FA,.8),up=False)

    # ---- the metal cap: a dark curb and a low four-sided seamed pyramid
    zm=13.01-.578*CH-.05;zc=APEX-CK*CH
    P=[(UC-CH,VC-CH),(UC+CH,VC-CH),(UC+CH,VC+CH),(UC-CH,VC+CH)];apex=(UC,VC,APEX)
    for i in range(4):
        a,c=P[i],P[(i+1)%4];m.poly([(*a,zm),(*c,zm),(*c,zc),(*a,zc)],'metal',shade(FA,.8))
        m.poly([(*a,zc),(*c,zc),apex],'metal_panel',shade(MET,(1.0,.94,.9,1.05)[i]))
        if lod:continue
        dx,dy=(c[0]-a[0])/(2*CH),(c[1]-a[1])/(2*CH);nx,ny=dy,-dx            # nx,ny: outward
        for k in range(1,10):
            t=k/10*2*CH;d=CH-min(t,2*CH-t)                                   # a seam runs up the slope to the hip
            x,y=a[0]+dx*t,a[1]+dy*t;top=(x-nx*(CH-d),y-ny*(CH-d))
            s=.025;m.poly([(x-dx*s,y-dy*s,zc+.03),(x+dx*s,y+dy*s,zc+.03),(top[0]+dx*s,top[1]+dy*s,APEX-CK*d+.03),(top[0]-dx*s,top[1]-dy*s,APEX-CK*d+.03)],'metal',shade(MET,.8))
        m.tube((a[0],a[1],zc+.02),(UC,VC,APEX+.02),.05,n=5,slot='metal',color=shade(MET,.85),caps=False)

    # ---- the canopy before the doors
    u0,u1,v0,v1=-5.6,3.0,-27.4,-23.68
    m.box(u0,u1,v0,v1,2.92,3.12,'metal',FR,'')
    m.box(u0+.15,u1-.15,v0+.15,v1-.1,3.12,3.17,'glass','#56666a','d')
    for u in(u0+.2,u1-.2):m.tube((u,v0+.2,g(u,v0+.2)-.3),(u,v0+.2,2.92),.08,n=8,slot='metal',color=FR,caps=False)
    if not lod:
        for k in range(1,6):u=u0+(u1-u0)*k/6;m.box(u-.03,u+.03,v0+.1,v1-.05,3.17,3.2,'metal',FR,'d')
        m.box(EC-4.4,EC+4.4,v0+.1,VS+.02,g(EC,v0)-.4,max(g(EC+t,v_) for t in(-4,0,2.6) for v_ in(v0,VS))+.03,'concrete','#b0aca2','d')
    # ---- the fenced yard at the north-east corner
    F=[(-.1,32.4),(-.1,38.2),(11.9,38.2),(11.9,32.4)]
    for a,c in zip(F,F[1:]):
        n_=max(1,round(math.dist(a,c)/2.4))
        for i in range(n_):
            p=[(a[0]+(c[0]-a[0])*j/n_,a[1]+(c[1]-a[1])*j/n_) for j in(i,i+1)];z=min(g(*p[0]),g(*p[1]))
            def panel(f,L,z=z):
                q(f,0,L,z+.08,z+1.4,0,'#d8d6ce','paint');f.poly([(L,.04,z+.08),(0,.04,z+.08),(0,.04,z+1.4),(L,.04,z+1.4)],'paint','#d0cec6')
                if not lod:bx(f,0,L,-.04,.06,z+1.4,z+1.48,'#e0ded6','paint','bfu')
            face(m,p[0],p[1],panel)
            if not lod:m.box(p[0][0]-.07,p[0][0]+.07,p[0][1]-.07,p[0][1]+.07,z-.3,z+1.56,'paint','#e0ded6','d')
    m.box(1.0,2.0,33.8,34.8,g(1.5,34.3)-.3,g(1.5,34.3)+.9,'metal_panel','#a7aaa4','d')
    if lod:return
    # ---- letters on the left wall and the white figure on the right
    LT.sign(m,'MOST HOLY REDEEMER CHURCH',-9.65,VS,1.95,min(.34,5.9/LT._layout('MOST HOLY REDEEMER CHURCH','sans')[0]),depth=.04,color='#38332e')
    u,v=6.3,VS-.75;z=g(u,v);W_='#e4e2db'
    m.box(u-.34,u+.34,v-.3,v+.3,z-.3,z+.42,'stone','#b5b0a4','d')
    for z0_,z1_,r0,r1 in((.42,.62,.3,.25),(.62,1.2,.25,.17),(1.2,1.5,.17,.21),(1.5,1.66,.21,.09),(1.66,1.74,.07,.1),(1.74,1.86,.11,.1),(1.86,1.94,.1,.04)):
        m.tube((u,v,z+z0_),(u,v,z+z1_),r0,r1,10,'paint',W_,caps=z0_ in(.42,1.86))
    for s_ in(-1,1):m.tube((u+s_*.19,v,z+1.52),(u+s_*.04,v-.19,z+1.32),.055,.04,6,'paint',shade(W_,.94))
    # ---- roofs
    vents(m,B,[(-5.6,28.3),(1.0,23.6),(9.6,13.5),(6.0,9.6)],.35,.07)
draw.angle=A
build=turned(draw)
