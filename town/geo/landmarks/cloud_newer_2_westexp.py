"""West Experiment Station, University of Massachusetts Amherst: brick house of 1886-87, taken down in 2015 and put up again beside the Physical
Sciences Building. Read: built 1886-87 as laboratory of the Hatch Experiment Station, architect Emory A. Ellsworth (Digital Amherst); looks like a
 house in the Queen Anne style (Historic Buildings of Massachusetts); brick and stone facade put back round a new steel frame, 12,300 square
 feet, joined to the new building at basement and street level (UMass).
Measured in the public laser scan of 14 May 2024: house with a hipped roof (eaves 8.6 m, ridge 12.1 m), two chimneys (12.8 m), round corner turret
 with a pointed roof (12.9 m), gabled porch 4.5 m deep, lower wing behind with a sloped roof edge on both sides, five stacks (8.6 m), a ridge of
 skylights and two machines, flat back part at 5.7 m, link to the Physical Sciences Building (4.6 m), ground 2.5 m lower at the north-west.
The building stands at the place it has in the scan, about 1 m west of the outline of the record.
Inferred: two storeys and an attic in the house, one storey over a basement behind; slate on the roof.
Invented: colour of brick and stone, number and shape of the windows, bands, posts of the porch, doors, panes of the link."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
NAME,IDS='cloud_newer_2_westexp',['ma-115466_905263']
ORIGIN=(-964.84,-366.63);ZERO=-25.0;A=40.0;SHIFT=(0.,0.)
_r,_z=outline(IDS[0],ORIGIN);SEAT={IDS[0]:seat_of(_z,ZERO)}
g=lambda u,v:-2.5 if v>7.5 and u<2 else -.1 if v>-3 and u>0 else 0. if v<4 else -1.2
BR='#94503f';BR2='#7a4032';BS='#8f7a69';SL='#55595e';TR='#e4dfd0';DK='#33383a';GLS='#3f5058';CU='#6c7074';GLZ=('#3d5158','#465c64','#364950','#4e656d')

def walls(m,lod,P,z0,z1,win,skip=(),plinth=.75,band=(),slot='brick',col=BR):
    """Brick walls round the open or closed run of points P; win(i,L) gives the openings of the i-th wall."""
    for i,(a,b) in enumerate(zip(P,P[1:])):
        if i in skip:continue
        def fn(f,L):
            f.ends=(0,L);o=win(i,L);wall(f,L,z0,z1,col,o,lod,slot)
            if lod:return
            E=sorted((w['x0']-.02,w['x1']+.02) for w in o if w['z0']<plinth);c=0
            for p,r in E+[(L,L)]:bx(f,c,p,0,.09,z0,plinth,BS,'stone');c=r
            for z in band:bx(f,0,L,0,.05,z,z+.2,BS,'stone')
        face(m,a,b,fn)
AW=dict(frame=TR,glass=GLS,bars=(1,1),depth=.2);SQ=dict(AW,head='flat')

def draw(M_,b,lod,pieces):
    m=Mesh();x0,x1,y0,y1=-8.3,5.2,-13.8,-3.9
    # ---- the house of 1887
    def win(i,L):
        n=[4,3,0,3][i]
        if not n:return []
        o=[]
        for k in range(n):
            x=(k+.5)*L/n
            if i==0 and k==3:continue                                       # the turret stands here
            if i==0 and k in(1,2):x=(3.55,8.95)[k-1]
            if i==3 and k==1:continue                                       # the chimney
            if not(i==1 and k==0):o.append(W(x,1.05,5.35,7.55,arch=True,stonearch=False,**AW))
            if not(i==1 and k==0):o.append(W(x,1.15,1.35,3.75,**SQ))
        if i==0:o.append(W(6.25,1.0,5.35,7.55,arch=True,**AW));o.append(W(6.25,1.6,.75,3.35,door=True,leaf='#5a3b2a',frame=TR,glass=GLS,depth=.3))
        return o
    walls(m,lod,[(x0,y0),(4.9,y0)],-1.4,8.9,lambda i,L:win(0,x1-x0),band=(4.55,));walls(m,lod,[(x1,-13.3),(x1,y1),(x0,y1),(x0,y0)],-1.4,8.9,lambda i,L:win(i+1,L),band=(4.55,))
    hip(m,x0,x1,y0,y1,8.92,.64,99,over=.55,color=SL,lod=lod,trim=TR)
    if not lod:
        for s_,(u0,u1,v0,v1) in dict(S=(x0,x1,y0-.18,y0),N=(x0,x1,y1,y1+.18),W=(x0-.18,x0,y0,y1),E=(x1,x1+.18,y0,y1)).items():m.box(u0,u1,v0,v1,8.35,8.6,'wood',TR,'')
        m.tube((-2.95,-8.85,12.1),(-.15,-8.85,12.1),.09,n=6,slot='metal',color=CU)
    for u,v,w,d,zt,z0 in ((-8.25,-9.1,.8,1.5,12.8,-1.),(4.75,-9.1,.9,1.5,12.8,9.0)):               # chimneys: the western one stands out from the wall
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,z0,zt-.35,'brick',BR2,'du');m.box(u-w/2-.1,u+w/2+.1,v-d/2-.1,v+d/2+.1,zt-.35,zt-.1,'brick',BR,'');m.box(u-w/2+.12,u+w/2-.12,v-d/2+.12,v+d/2-.12,zt-.1,zt+.08,'stone',BS,'d')
    # ---- corner turret
    c=(3.75,-12.75);R=2.0;n=12;Q=[(c[0]+R*math.cos(math.radians(k*30-15)),c[1]+R*math.sin(math.radians(k*30-15))) for k in range(n+1)]
    ins=lambda p:x0<p[0]<x1-.02 and y0+.02<p[1]<y1
    for k,(a,b_) in enumerate(zip(Q,Q[1:])):
        if ins(a) and ins(b_):continue
        def fn(f,L):
            f.ends=(0,L);see=k in(7,8,9,10,11,0,1);o=[W(L/2,.68,5.35,7.55,**SQ),W(L/2,.68,1.35,3.75,**SQ)] if see and k%2==1 or k in(8,10,0) else []
            wall(f,L,-1.4,8.9,BR,o,lod,'brick')
            if not lod:
                bx(f,0,L,0,.09,-1.4,.75,BS,'stone')
                for z in (4.55,):bx(f,0,L,0,.05,z,z+.2,BS,'stone')
                bx(f,0,L,0,.12,8.3,8.75,TR,'wood')
        face(m,a,b_,fn)
    m.lathe([(R+.45,8.62),(R*.62,10.6),(.1,12.75),(0,12.9)],n=n if not lod else 8,center=c,slot='roof_slate',color=SL,smooth=False)
    if not lod:m.lathe([(R+.45,8.62),(R-.02,8.6)][::-1],n=n,center=c,slot='wood',color=TR,smooth=False)
    if not lod:m.lathe([(0,12.8),(.13,12.95),(.05,13.1),(.03,13.5),(0,13.55)],n=6,center=c,slot='metal',color=CU)
    # ---- porch with a gable
    a,b_,c0,c1=-4.25,.2,-18.2,y0;zf=.62
    m.box(a+.1,b_-.1,c0+.1,c1,-.6,zf,'stone',BS,'d')
    for i in range(3):m.box(-3.0,-1.05,c0-.25-.3*i,c0+.1 if i==0 else c0+.05-.3*i,-.6,zf-.16*(i+1),'stone','#a39a8c','db')
    e=4.35;r=5.95;mid=(a+b_)/2;ov=.25
    for s_,u in ((-1,a-ov),(1,b_+ov)):
        P_=[(u,c0-ov,e),(mid,c0-ov,r),(mid,c1,r),(u,c1,e)];m.poly(P_ if s_<0 else P_[::-1],'roof_slate',SL)
    m.poly([(a,c0,e+.05),(b_,c0,e+.05),(mid,c0,r-.05)],'wall_shingle','#8a5b47');flat(m,Polygon([(a-ov,c0-ov),(b_+ov,c0-ov),(b_+ov,c1),(a-ov,c1)]),e-.02,'wood',TR,up=False)
    m.box(a,b_,c0,c0+.25,e-.4,e-.03,'wood',TR,'');m.box(a,a+.25,c0+.25,c1,e-.4,e-.03,'wood',TR,'');m.box(b_-.25,b_,c0+.25,c1,e-.4,e-.03,'wood',TR,'')
    for u in (a+.2,-3.15,-.9,b_-.2):m.box(u-.11,u+.11,c0+.02,c0+.24,zf,e-.4,'wood',TR,'du')
    if not lod:
        for u0,u1 in ((a+.31,-3.26),(-.79,b_-.31)):
            for z in (zf+.15,zf+.85):m.box(u0,u1,c0+.1,c0+.16,z,z+.07,'wood',TR,'lr')
            for k in range(6):x=u0+(k+.5)*(u1-u0)/6;m.box(x-.025,x+.025,c0+.105,c0+.155,zf+.22,zf+.85,'wood',TR,'du')
        for u in (a+.1,b_-.16):
            for z in (zf+.15,zf+.85):m.box(u,u+.06,c0+.24,c1,z,z+.07,'wood',TR,'fb')
            for k in range(14):v=c0+.3+(k+.5)*(c1-c0-.3)/14;m.box(u+.005,u+.055,v-.025,v+.025,zf+.22,zf+.85,'wood',TR,'du')
    # ---- wing behind the house: sloped roof edges, flat middle; and the flat part at the back
    def wn(i,L):
        if i==0:return [W(x,1.1,1.5,3.9,**SQ) for x in (1.3,4.25,7.2,9.1)]
        if i==2:return [W(x,1.5,1.2,3.9,**dict(SQ,bars=(2,1))) for x in (1.6,4.0,6.4)]
        if i==3:return []
        if i==4:return [W(x,1.5,1.2,3.9,**dict(SQ,bars=(2,1))) for x in (1.6,4.0,6.4)]+[W(x,1.5,-1.8,-.2,**dict(SQ,bars=(2,0))) for x in (1.6,4.0,6.4)]
        if i==6:return [W(x,1.1,1.5,3.9,**SQ) for x in (1.2,2.8,5.65,8.3)]
        return []
    P=[(6.9,y1),(6.9,6.3),(7.2,6.3),(7.2,14.3),(-9.2,14.3),(-9.2,6.3),(-9.7,6.3),(-9.7,y1)]
    P1=[P[0],P[1]];walls(m,lod,P1,-1.4,5.25,lambda i,L:wn(0,L))
    walls(m,lod,[P[1],P[2]],-1.4,6.0,lambda i,L:[],plinth=.75)
    walls(m,lod,[P[2],P[3]],-1.4,6.0,lambda i,L:wn(2,L))
    walls(m,lod,[P[3],(1.2,14.3)],-1.4,6.0,lambda i,L:[W(L/2,1.5,1.2,3.9,**dict(SQ,bars=(2,1)))]);walls(m,lod,[(1.2,14.3),(-3.4,14.3)],4.4,6.0,lambda i,L:[],plinth=4.4)
    walls(m,lod,[(-3.4,14.3),P[4]],-3.6,6.0,lambda i,L:[W(x,1.5,1.2,3.9,**dict(SQ,bars=(2,1))) for x in (1.6,4.2)]+[W(x,1.5,-1.8,-.2,**dict(SQ,bars=(2,0))) for x in (1.6,4.2)],plinth=.1)
    walls(m,lod,[P[4],P[5]],-3.6,6.0,lambda i,L:wn(4,L),plinth=.1)
    walls(m,lod,[P[5],P[6]],-3.6,6.0,lambda i,L:[]);walls(m,lod,[P[6],P[7]],-3.2,5.25,lambda i,L:wn(6,L));walls(m,lod,[P[7],(x0,y1)],-1.4,4.99,lambda i,L:[]);walls(m,lod,[(x1,y1),P[0]],-1.4,4.99,lambda i,L:[])
    mb=('roof_membrane','#b9bbb7');flat(m,Polygon([(-6.6,y1),(3.8,y1),(3.8,6.3),(-6.6,6.3)]),5.72,*mb);flat(m,Polygon([(-8.95,6.3),(6.95,6.3),(6.95,14.05),(-8.95,14.05)]),5.7,*mb)
    for a0,a1,b0,b1 in ((-9.24,-8.95,6.34,14.34),(6.95,7.24,6.34,14.34),(-8.95,6.95,14.05,14.34)):m.box(a0,a1,b0,b1,5.66,6.06,'metal','#8d8478','d')
    for s_,out,inn in ((-1,-10.05,-6.6),(1,7.25,3.8)):                      # sloped roof edges: slate outside, a low wall inside
        o=lambda P_:P_ if s_>0 else P_[::-1]
        m.poly(o([(out,y1,5.18),(out,6.5,5.18),(inn,6.5,7.42),(inn,y1,7.42)]),'roof_slate',SL);m.poly(o([(inn,y1,7.42),(inn,6.5,7.42),(inn,6.5,5.7),(inn,y1,5.7)]),'metal_panel',CU)
        m.poly(([(out,6.5,5.18),(inn,6.5,7.42),(inn,6.5,5.18)] if s_>0 else [(inn,6.5,5.18),(inn,6.5,7.42),(out,6.5,5.18)])[::-1],'metal_panel',CU)
        m.poly(o([(out,y1,4.95),(out,6.5,4.95),(out,6.5,5.18),(out,y1,5.18)]),'wood',TR)
        w0=x0 if s_<0 else x1;h=5.18+abs(w0-out)*2.24/3.45;m.poly(o([(w0,y1,5.0),(out,y1,5.0),(out,y1,5.18),(w0,y1,h)]),'metal_panel',CU)
        wl=-9.7 if s_<0 else 6.9;lo_,hi_=sorted((out,wl));flat(m,box(lo_,y1,hi_,6.5),4.96,'wood',TR,up=False)
    for u,v in ((-9.35,2.05),(-9.35,-.75),(-9.35,-3.2),(6.6,1.7),(6.6,-1.0)):   # brick stacks that stand out from the side walls
        m.box(u-.55,u+.55,v-.5,v+.5,-3. if u<0 else -1.2,8.35,'brick',BR2,'du');m.box(u-.62,u+.62,v-.57,v+.57,8.35,8.6,'stone',BS,'')
    m.poly([(-2.7,6.2,6.3),(-2.7,y1,6.3),(-.85,y1,7.25),(-.85,6.2,7.25)],'metal_panel',CU)
    m.poly([(-.85,y1,5.72),(-.85,6.2,5.72),(-.85,6.2,7.25),(-.85,y1,7.25)],'glass',GLZ[1]);m.poly([(-2.7,6.2,5.72),(-2.7,y1,5.72),(-2.7,y1,6.3),(-2.7,6.2,6.3)],'metal_panel',CU);m.poly([(-.85,6.2,5.72),(-2.7,6.2,5.72),(-2.7,6.2,6.3),(-.85,6.2,7.25)],'metal_panel',CU)
    unit(m,-5.5,-4.4,-1.8,-.2,5.7,8.0,lod=lod,louvre=False);unit(m,1.4,2.6,-2.6,.4,5.7,8.0,lod=lod,louvre=True)
    # ---- link to the Physical Sciences Building
    for p,r_ in (((1.2,14.3),(1.2,18.5)),((-3.4,18.5),(-3.4,14.3))):
        def fn(f,L):
            z0=.3 if p[0]>0 else -2.3;q(f,0,L,z0-1.6,z0,0,BS,'stone');curtain(f,.01,L-.01,z0,4.2,3,(2.6,) if z0>0 else (-.2,.3,2.6),DK,GLZ,y=0,lod=lod,seed=2,depth=.08);bx(f,0,L,0,.1,4.2,4.62,DK,'metal_panel','')
        face(m,p,r_,fn)
    flat(m,box(-3.4,14.3,1.2,18.5),4.6,*mb)
    M_.add(m,recolor={'#8a5244':BR2,'#7f4033':BR2,STONE:BS,STONE2:BS})
draw.angle=A
build=turned(draw)
