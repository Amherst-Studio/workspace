"""Football Performance Center of the university, north end of McGuirk Alumni Stadium, Hadley (ma-114682_903584): a long bow of dark stone panels.

READ (text only): finished in summer 2014, about 5,100 m2 on two floors, by Perkins+Will and HOK; it fills the north end of the stadium and takes up its forms;
 clad in stone panels that go with the old concrete; the panel maker names a composite stone in smooth dull graphite; weight room, locker rooms and sports
 medicine below; team auditorium, coaches' rooms and a room with a terrace over the field above; people can look into the building and through it to the field.
 No page found tells of a change to this building since; work on the stadium itself was being planned in December 2025.
MEASURED (2015 public laser scan): the metal roof that climbs from 8.3 m at the west end to 11.5 m in the middle and falls to 8.5 m in the east; the high part near the
 east end, floor 14.0 m, rim 14.8 to 15.7 m; the balcony all along the field side, floor 4.5 m, 2.3 m deep, with a rail to 5.5 m; the west wall, 1.9 m inside the outline.
MEASURED (record): the two arcs of the outline (radius 152 and 201 m).
INFERRED: the see-through middle with the main door on the side of the drive; large doors for the team on the field side; machines behind the rim of the high part.
INVENTED: spacing of panels and windows, pale stone on the lower floor, glass sizes, fins, louvres, lamps, posts and glass of the balcony, canopy, benches, bollards,
 bicycle stands. No team marks or names.
SEAT: the model keeps the heights of the scan; the game ground is .16 m lower.
"""
import os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_training';IDS=['ma-114682_903584'];A=0.;SEAT={'ma-114682_903584':-.16}
GRA='#53575a';GR2='#5e6265';PAL='#bdb9af';JD='#3c3f42';JL='#9d998f';TR='#8f9497';RF='#7f868a';FR='#34383b';CN='#b5b2aa';G0='#33464f';G1='#3f555e';G2='#2c3d46'
CNo,RN=(12.19,162.11),152.48;CS,RS=(14.89,185.66),201.21;FL=.12;F2=4.52
def arc(c,r,a0,a1,n):return [(c[0]+r*math.sin(math.radians(a)),c[1]-r*math.cos(math.radians(a))) for a in np.linspace(a0,a1,n+1)]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.16)
    no=arc(CNo,RN,14.36,-22.1,13);so=arc(CS,RS,-19.2,10.39,14);P=no+so                   # counter-clockwise, from the north-east corner
    pl=[(.090,0,12.78),(.072,-.016,12.0),(.045,-.012,11.72),(.004,-.006,11.42),(-.035,-.006,11.62),(-.061,-.007,12.02),(-.078,-.006,12.52)]
    main=Body(shp.geometry.Polygon(P).buffer(.22,join_style=2),pl,slot='roof_seam',color=RF,trim=TR,thick=.42)
    hi=[(30.4,-11.9)]+[p for p in arc(CS,198.25,4.9,10.6,3) if 31<p[0]<50]+[(53,-9.0),(53,8.1)]+[p for p in arc(CNo,159.35,14.2,6.9,3) if 31<p[0]<50]+[(30.4,3.9)]
    Z=tile(P,[('high',shp.geometry.Polygon(hi),14.0,dict(par=1.2,copeslot='metal',inner=GR2))],('main',0,dict(bodies=[main])))
    pane=lambda x,w,z0,z1,v=1,h=1,c=G0,**k:shop(x,w,z0,z1,v,h,FR,**{**dict(glass=c,depth=.2),**k})
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];mu,mv=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2;out=nb is None
        if L<.5:return dict(color=GRA,slot='concrete',ops=[])
        if n=='high':
            if not out:
                if s=='S' and L>4:o=[pane(L/2,L-1.6,11.4,13.6,3,0,G1)]
                elif s=='N' and L>4:o=[pane(L/2,L-2.2,11.6,13.5,3,0,G2)]
                elif s=='W' and L>8:o=[pane(L*t,2.6,11.4,13.6,1,0,(G0,G1)[i%2]) for i,t in enumerate((.17,.39,.61,.83))]
            elif s=='E' and L>8:
                o=[pane(L*t,2.4,F2+.4,F2+2.7,1,0,(G0,G1,G2)[i%3]) for i,t in enumerate((.14,.38,.62,.86))]+[pane(L*t,2.4,9.6,12.6,1,1,(G1,G2)[i%2]) for i,t in enumerate((.14,.38,.62,.86))]
                o+=[door(L*.5,.32,1.9,2.3,'#4b5053',FR)]+[pane(L*t,2.0,1.6,3.3,1,0,G2) for t in (.14,.86)]
        elif not out:return dict(color=GRA,slot='concrete',ops=[])
        else:
            t=min(main.z(*p0),main.z(*p1))-.75;c=(G0,G1,G2)[int(abs(mu)//7.5)%3];mid=-13<mu<18;we=mu<-37
            if s=='N' and L>5:
                k=int(round((mu+50)/7.6))
                if mid:o=[pane(L*(i+.5)/2,L/2-.35,.36 if not(-2<mu<6) else 3.05,min(F2-.35,4.1),2,1 if not(-2<mu<6) else 0,c) for i in range(2)]+[pane(L*(i+.5)/2,L/2-.35,F2+.25,t,2,3,(G1,G0,G2)[(k+i)%3]) for i in range(2)]+([door(L*(i+.5)/2,FL,2.0,2.55,'#4b5053',FR,True) for i in range(2)] if -2<mu<6 else [])
                elif we:o=[pane(L*(i+.5)/2,L/2-.5,.36,3.9,2,1,(G0,G1)[i]) for i in range(2)]+[pane(L*(i+.5)/2,L/2-.5,F2+.7,t-.2,2,1,(G2,G0)[i]) for i in range(2)]
                else:
                    o=[pane(L*(i+.5)/3,1.9,2.3,3.7,1,0,(G0,G2)[(i+k)%2]) for i in range(3)]+[pane(L*(i+.5)/3,1.9,F2+.8,F2+3.0,1,1,(G1,G0,G2)[(i+k)%3]) for i in range(3)]
                    if k%3==0:o[1:2]=[door(L/2,FL,1.9,2.3,'#4b5053',FR)]
            elif s=='S' and L>5:
                k=int(round((mu+50)/7.5));o=[pane(L*(i+.5)/2,L/2-(.35 if mid else .9),F2+.25,t,2,2 if not mid else 3,(G1,G0,G2)[(k+i)%3]) for i in range(2)]
                if k%3==1:o[0:1]=[door(L*.25,F2+.02,1.9,2.4,'#4b5053',FR,True,nostep=True),pane(L*.25,2.6,F2+2.75,t,1,1,G1)]
                if mid:o+=[pane(L*(i+.5)/2,L/2-.35,.36,3.75,2,1,(G0,G2)[(k+i)%2]) for i in range(2)]
                elif k%4==2:o+=[door(L*.5,FL,3.2,3.1,'#4b5053',FR)]+[pane(L*t_,1.3,1.6,3.3,0,0,G2) for t_ in (.14,.86)]
                else:o+=[pane(L*(i+.5)/3,1.8,2.0,3.5,1,0,(G2,G0)[(i+k)%2]) for i in range(3)]
            elif s=='W' and L>8:
                o=[pane(L*(i+.5)/6,L/6-.5,.36 if i not in(2,) else 3.05,3.95,1,1 if i!=2 else 0,(G0,G1,G2)[i%3]) for i in range(6)]+[pane(L*(i+.5)/6,L/6-.5,F2+.3,t,1,1,(G1,G2,G0)[i%3]) for i in range(6)]+[door(L*2.5/6,FL,2.0,2.55,'#4b5053',FR,True)]
            elif s=='E' and L>3:o=[pane(L*.5,min(2.2,L-1.2),1.6,3.3,1,0,G2),pane(L*.5,min(2.2,L-1.2),F2+.5,F2+2.8,1,1,G0)]
        def dress(f,L,o):
            if lod:return
            t=min(at(f.top,.1),at(f.top,L-.1,False));lw=at(f.low,L/2);x0,x1=f.ends
            if out:
                joints(f,o,1.26,.55,F2-.35,JL);joints(f,o,1.26,F2+.1,t-.5 if n=='main' else t-.25,JD);band(f,o,F2-.33,F2-.05 if s=='S' else F2-.02,TR,.07,'metal')
                H=[(1.55,JL),(2.95,JL),(6.1,JD),(7.7,JD)]+[(h,JD) for h in (9.3,10.9,12.5,14.1) if h<t-.6]
            else:joints(f,o,1.26,lw+.1,t-.25,JD);H=[(h,JD) for h in (10.9,12.5,14.1) if h>lw+.2]
            for h,cc in H:
                cut=sorted((w['x0']-.03,w['x1']+.03) for w in o if w['z0']<h+.03 and w['z1']>h-.03);x=x0
                for p,q_ in cut+[(x1,x1)]:
                    if p-x>.4:q(f,x,p,h-.015,h+.015,.022,cc,'metal')
                    x=max(x,q_)
            if n=='main' and s in 'NS' and L>5:
                for x in (.0,):bx(f,x-.11,x+.11,0,.32 if s=='N' else .2,F2+.02,t-.35,TR,'metal','b')      # upright fin between two bays
                if not(-13<mu<18) and s=='N':louvre(f,L*.5,1.2,.75,1.35) if not any(w['x0']<L*.5+.7 and w['x1']>L*.5-.7 and w['z0']<1.5 for w in o) else None
            for w in o:
                if w.get('door') and w['z0']<1 and not(s=='N' and -2<mu<6) and s!='W':pack(f,(w['x0']+w['x1'])/2,w['z1']+.22)
            if n=='main' and s=='N' and mu>38:gas(f,L*.8);meter(f,L*.64,n=2)
        return dict(color=GRA,slot='concrete',ops=o,base=(F2-.33,'concrete',PAL) if out else None,extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    # ---- balcony over the field side
    N=14 if not lod else 7;a=arc(CS,RS-.02,-18.9,10.35,N);q_=arc(CS,RS+2.12,-18.9,10.35,N);zt,zb=F2-.02,F2-.36
    for i in range(N):
        p,r,r2,p2=a[i],a[i+1],q_[i+1],q_[i]
        m.poly([(*p2,zt),(*r2,zt),(*r,zt),(*p,zt)],'concrete',CN);m.poly([(*p,zb),(*r,zb),(*r2,zb),(*p2,zb)],'concrete',shade(CN,.85));m.poly([(*p2,zb),(*r2,zb),(*r2,zt),(*p2,zt)],'concrete',CN)
        if lod:continue
        (x0,y0),(x1,y1)=p2,r2
        d=math.dist(p2,r2);ux,uy=(x1-x0)/d,(y1-y0)/d;ins=lambda t,k:(x0+ux*t-uy*k,y0+uy*t+ux*k)
        def rail(f,L):
            for e in range(4):
                xa,xb=L*e/4+.03,L*(e+1)/4-.03;f.poly([(xa,-.09,zt+.08),(xb,-.09,zt+.08),(xb,-.09,zt+.92),(xa,-.09,zt+.92)],'glass','#647c82');f.poly([(xb,-.1,zt+.08),(xa,-.1,zt+.08),(xa,-.1,zt+.92),(xb,-.1,zt+.92)],'glass','#647c82')
                f.box(L*e/4-.025,L*e/4+.025,-.13,-.06,zt,zt+.95,'metal',FR,'d')
            f.box(0,L,-.14,-.05,zt+.95,zt+1.0,'metal',TR,'')
        face(m,p2,r2,rail)
        m.tube((*ins(.0 if i else .25,.45),g(*ins(0,.45))-.6),(*ins(.0 if i else .25,.45),zb),.17,n=12,slot='concrete',color=CN,caps=False)
        for t in (.3,.7):k=ins(d*t,1.1);m.box(k[0]-.1,k[0]+.1,k[1]-.1,k[1]+.1,zb-.04,zb-.0,'lit_glass','#efe6c4','u')
    for p,r in ((q_[0],a[0]),(a[-1],q_[-1])):m.poly([(*r,zb),(*p,zb),(*p,zt),(*r,zt)][::1],'concrete',CN);m.poly([(*p,zb),(*r,zb),(*r,zt),(*p,zt)],'concrete',CN)
    # ---- door canopy on the side of the drive
    C=arc(CNo,RN-3.0,-4.6,-.4,2);D=arc(CNo,RN-.02,-4.6,-.4,2);zc=3.0
    # the inner side of this bow is the north side: smaller radius = away from the wall
    pts=[C[0],C[1],C[2],D[2],D[1],D[0]];area=sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1]))
    if area<0:pts=pts[::-1]
    m.poly([(*p,zc+.28) for p in pts],'metal',TR);m.poly([(*p,zc) for p in pts][::-1],'metal_panel','#d9d6cc')
    for p,r in zip(pts,pts[1:]+pts[:1]):m.poly([(*p,zc),(*r,zc),(*r,zc+.28),(*p,zc+.28)],'metal',TR)
    if lod:return
    for p in (C[0],C[2]):
        c_=(p[0]*.94+C[1][0]*.06,p[1]-.35);m.tube((*c_,g(*c_)-.5),(*c_,zc),.1,n=10,slot='metal',color=FR,caps=False)
    for a_ in (-9.5,-7.5,2.4,4.4):
        u,v=(CNo[0]+(RN-3.4)*math.sin(math.radians(a_)),CNo[1]-(RN-3.4)*math.cos(math.radians(a_)));z=g(u,v)
        m.box(u-1.1,u+1.1,v-.24,v+.24,z+.38,z+.46,'wood','#97795a','');[m.box(u+t-.1,u+t+.1,v-.2,v+.2,z-.2,z+.38,'concrete',CN,'du') for t in (-.8,.8)]
    for a_ in np.arange(-5.4,.6,.9):
        u,v=CNo[0]+(RN-5.2)*math.sin(math.radians(a_)),CNo[1]-(RN-5.2)*math.cos(math.radians(a_));z=g(u,v);m.tube((u,v,z-.2),(u,v,z+.95),.08,n=10,slot='metal',color=TR)
    for a_ in (10.2,10.6,11.0,11.4):                                    # bicycle stands
        u,v=CNo[0]+(RN-3.0)*math.sin(math.radians(a_)),CNo[1]-(RN-3.0)*math.cos(math.radians(a_));z=g(u,v)
        for y in (-.4,.4):m.tube((u,v+y,z-.15),(u,v+y,z+.82),.028,n=5,slot='metal',color=TR,caps=False)
        m.tube((u,v-.42,z+.82),(u,v+.42,z+.82),.028,n=5,slot='metal',color=TR)
    # ---- behind the rim of the high part
    for u,v,w,d,h in ((35.0,-5.6,3.4,2.2,1.2),(41.2,-4.4,3.8,2.4,1.35),(47.0,-6.8,2.6,2.0,1.2),(38.0,1.0,2.8,2.0,1.1),(45.6,1.6,3.0,2.0,1.2)):unit(m,u,v,14.0,w,d,h)
    hatch(m,33.0,1.6,14.0);pipes(m,((48.8,-2.0),(43.0,-9.0),(35.0,-9.4)),14.0)
draw.angle=A
build=turned(draw)
