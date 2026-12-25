"""Draper Hall, UMass Amherst, toa-10806.

READ (text only, campus history pages and the campus magazine): built 1903 as the dining hall, later partly a women's dormitory, now offices;
 architects Ellsworth and Kirkpatrick; red brick; two balconies, one over the front entrance and a smaller one round the east corner;
 the east side once matched the west side. The one-storey annex to the north is another record.
MEASURED (2015 public laser scan): two wings and a south bar with ridges at 12.3 to 12.6 m and eaves at 9.45 m round a court that is filled
 at 5.8 m; the side pavilions; the south pavilion with eaves at 10.35 m; four long shed dormers, ten gabled dormers, two tall
 bulkheads (12.8 m), two chimneys (13.9 and 13.6 m); the landings at 1.95 m; the unit beside the west wing (2.6 m);
 the ground north of the east wing's landing, which is free up to the annex, so its steps go down to the east.
MEASURED (record): the outline, which is the eave line, the porches and the steps.
INFERRED: walls .45 m inside the eaves; first floor at 1.95 m over a basement; the front entrance is under the south gable, where the record
 has the widest steps, and its balcony stands in a recess there; the small balcony over the steps in the east corner.
INVENTED: windows, columns, rails, trim, brick bands, dormer cladding, doors, downpipes, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .20 m lower, so the seat is -.20.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_draper';IDS=['toa-10806'];A=6.6;SEAT={'toa-10806':-.2}
G={0:[0.07,-0.08],1:[-0.08,-0.07,-0.31],2:[-0.31,-0.2],3:[-0.2,-0.53,-0.62],4:[-0.62,-0.59,-0.54,-0.51,-0.41,-0.24],5:[-0.24,-0.17,-0.13],6:[-0.13,-0.05],7:[-0.05,-0.03],8:[-0.03,-0.02],
   9:[-0.02,0.01,0.02],10:[0.02,0.03],11:[0.03,-0.11],12:[-0.11,-0.1],13:[-0.1,-0.15],14:[-0.15,-0.04,-0.04],15:[-0.04,0.05],16:[0.05,-0.11],17:[-0.11,0.07]}
BRICK='#98553f';BRICK2='#7f4636';LIME='#c9c2b2';TRIM='#e9e5d8';ROOF='#585d61';GL=('#2f3f47','#374a53','#2a3840');LEAF='#46584f';CLAD='#d9d4c4';IRON_='#2f3335'
ZE=9.45;ZP=10.35;CT=5.78;RW,RE=-8.15,8.5
# eave line, counter-clockwise, with the gable tops on the north ends and the south pavilion
R=[(13.1,-8.0),(16.7,-8.0),(16.7,2.9),(13.3,2.9),(13.3,15.9),(RE,15.9),(3.7,15.9),(3.7,-2.3),(-3.3,-2.3),(-3.3,15.9),(RW,15.9),(-13.0,15.9),(-13.0,2.8),(-16.4,2.8),(-16.4,-8.0),(-13.0,-8.0),
   (-13.0,-13.4),(-4.9,-13.4),(-4.9,-18.1),(.2,-18.1),(5.3,-18.1),(5.3,-13.4),(13.1,-13.4)]
I_=.45
def wl(i):
    """Wall corner i: the eave corner moved in by I_ (the gable tops only move along v)."""
    p,a,c=R[i],R[i-1],R[(i+1)%len(R)];d=lambda s,t:((t[0]-s[0])/math.dist(s,t),(t[1]-s[1])/math.dist(s,t));u,v=d(a,p),d(p,c)
    n=lambda e:(-e[1],e[0]);x,y=n(u),n(v)
    return (p[0]+I_*(x[0]+(y[0] if abs(x[0]-y[0])>.5 else 0)),p[1]+I_*(x[1]+(y[1] if abs(x[1]-y[1])>.5 else 0)))
WL=[wl(i) for i in range(len(R))]
P=plane
GROUPS=[[('w',P((-13.0,0),ZE,'W',.6)),('e',P((-3.3,0),ZE,'E',.6)),('s',P((0,-13.4),ZE,'S',.6))],
        [('w',P((3.7,0),ZE,'W',.6)),('e',P((13.3,0),ZE,'E',.6)),('s',P((0,-13.4),ZE,'S',.6))],
        [('s',P((0,-13.4),ZE,'S',.58)),('n',P((0,-2.3),ZE,'N',.58)),('w',P((-13.0,0),ZE-.02,'W',.6)),('e',P((13.3,0),ZE-.02,'E',.6))],     # .02: no tie with the wings
       
        [('w',P((-16.4,0),ZE,'W',.6)),('n',P((0,2.8),ZE,'N',.51)),('s',P((0,-8.0),ZE,'S',.51)),('cut',(-60,0,-60*8.2+12))],
        [('e',P((16.7,0),ZE,'E',.6)),('n',P((0,2.9),ZE,'N',.51)),('s',P((0,-8.0),ZE,'S',.51)),('cut',(60,0,-60*8.5+12))],
        [('w',P((-4.9,0),ZP,'W',.39)),('e',P((5.3,0),ZP,'E',.39)),('cw',(60,0,60*4.9+ZP)),('ce',(-60,0,60*5.3+ZP)),('cut',(0,-60,-60*8+12))]]
def zr(x,y):return max(min(p[0]*x+p[1]*y+p[2] for _,p in G_) for G_ in GROUPS)
def edge(i):
    """Eave heights at both ends of edge i."""
    a,c=R[i],R[(i+1)%len(R)];L=math.dist(a,c);ux,uy=(c[0]-a[0])/L,(c[1]-a[1])/L;e=.004
    at=lambda s:zr(a[0]+ux*s-uy*e,a[1]+uy*s+ux*e)                # read a little inside the ends, where a neighbour's roof cannot count
    return 2*at(.1)-at(.2),2*at(L-.1)-at(L-.2)

def pane(f,x,w,z0,z1,lod,k=0):
    if lod:q(f,x-w/2,x+w/2,z0,z1,.03,GL[1],'glass');return
    q(f,x-w/2,x+w/2,z0,z1,.012,GL[k%3],'glass')
    for a,b,c,e in ((x-w/2-.09,x-w/2,z0,z1),(x+w/2,x+w/2+.09,z0,z1),(x-w/2-.09,x+w/2+.09,z1,z1+.1),(x-w/2-.12,x+w/2+.12,z0-.08,z0)):bx(f,a,b,0,.05,c,e,TRIM,'wood','b')
    z=(z0+z1)/2;q(f,x-w/2,x+w/2,z-.03,z+.03,.03,TRIM,'wood');q(f,x-.02,x+.02,z,z1,.026,TRIM,'wood')

def dormer(m,p0,p1,D,zb,zf,zk,lod,gable=False,wins=1):
    """Dormer with its front on p0-p1, D deep. Shed: roof from zf at the front to zk at the back; gabled: eaves zf, ridge zk."""
    def fn(f,L):
        h=L/2;o=.16;lap=[(0,0,zb),(L,0,zb),(L,0,zf)]+([(h,0,zk-.04)] if gable else [])+[(0,0,zf)];f.poly(lap,'wood',CLAD)
        for x,s in ((0,-1),(L,1)):
            c=[(x,0,zb),(x,D,zb),(x,D,zf if gable else zk),(x,0,zf)];f.poly(c if s>0 else c[::-1],'roof_slate',ROOF)
        if gable:
            sl=(zk-zf)/h;e=zf-o*sl
            f.poly([(-o,-o,e),(h,-o,zk),(h,D,zk),(-o,D,e)],'roof_slate',ROOF);f.poly([(h,-o,zk),(L+o,-o,e),(L+o,D,e),(h,D,zk)],'roof_slate',ROOF)
        else:
            sl=(zk-zf)/D;f.poly([(-o,-o-.05,zf-(o+.05)*sl),(L+o,-o-.05,zf-(o+.05)*sl),(L+o,D,zk),(-o,D,zk)],'roof_membrane','#6b6e6d')
        for x in bays(L,wins,.12):pane(f,x,min(1.0,L/wins-.7),zf-1.45,zf-.2,lod,round(x))
        if lod:return
        if gable:
            for a,b in (((-o,e),(h,zk)),((h,zk),(L+o,e))):
                f.poly([(a[0],-o,a[1]-.18),(b[0],-o,b[1]-.18),(b[0],-o,b[1]),(a[0],-o,a[1])],'wood',TRIM);f.poly([(a[0],0,a[1]-.18),(b[0],0,b[1]-.18),(b[0],-o,b[1]-.18),(a[0],-o,a[1]-.18)],'wood',TRIM)
        else:
            z=zf-(o+.05)*sl;f.poly([(-o,-o-.05,z-.2),(L+o,-o-.05,z-.2),(L+o,-o-.05,z),(-o,-o-.05,z)],'wood',TRIM);f.poly([(-o,0,z-.2),(L+o,0,z-.2),(L+o,-o-.05,z-.2),(-o,-o-.05,z-.2)],'wood',TRIM)
        for x in (.07,L-.07):bx(f,x-.07,x+.07,0,.04,zb,zf-.02,TRIM,'wood','bdu')
        if not gable:
            for j in range(1,wins):bx(f,L*j/wins-.05,L*j/wins+.05,0,.035,zb,zf-.2,TRIM,'wood','bdu')
    face(m,p0,p1,fn)

def railing(m,pts,z,h=.95):
    for j,(a,c) in enumerate(zip(pts,pts[1:])):
        L=math.dist(a,c);n=max(1,round(L/.16))
        m.tube((*a,z+h),(*c,z+h),.035,n=5,slot='metal',color=IRON_);m.tube((*a,z+.1),(*c,z+.1),.02,n=4,slot='metal',color=IRON_,caps=False)
        for i in range(j>0,n+1):                               # one post at each corner
            x,y=a[0]+(c[0]-a[0])*i/n,a[1]+(c[1]-a[1])*i/n;m.tube((x,y,z),(x,y,z+h),.03 if i in(0,n) else .011,n=4 if i in (0,n) else 3,slot='metal',color=IRON_,caps=False)

DOORS=[((-12.55,4.3),1.05,1.97),((12.85,3.75),1.05,1.97),((12.85,12.9),1.05,1.97),((-14.0,-7.55),1.0,.95),((14.4,-7.55),1.0,.95),((-15.95,-6.35),1.0,.95)]
F0,F1,F2=(.62,1.42),(2.75,4.85),(6.2,8.1)

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-.2)
    F=envelope(Polygon(R),GROUPS);pitched(m,F,lod,ROOF)
    n=len(R)
    for i in range(n):                                         # fascia, soffit and gutter
        a,c,s,t=R[i],R[(i+1)%n],WL[i],WL[(i+1)%n];za,zc=edge(i);d=.26
        m.poly([(*a,za-d),(*c,zc-d),(*c,zc),(*a,za)],'wood',TRIM)
        if lod:continue
        m.poly([(*s,za-d),(*t,zc-d),(*c,zc-d),(*a,za-d)],'wood',TRIM)
        if abs(za-zc)<.02:face(m,a,c,lambda f,L:bx(f,.02,L-.02,0,.12,za-.15,za-.02,'#7b8580','metal','b'))
    # ---- court roof and its north wall
    m.poly([(4.15,15.45,CT),(-3.75,15.45,CT),(-3.75,-2.75,CT),(4.15,-2.75,CT)],'roof_membrane','#8c8b86')
    def north(f,L):
        ga=along(g,(4.15,15.45),(-3.75,15.45));o=[W(L*.2,1.2,2.2,4.3,bars=(1,1),head='key',frame=TRIM,glass=GL[0]),W(L*.8,1.2,2.2,4.3,bars=(1,1),head='key',frame=TRIM,glass=GL[1]),W(L*.5,1.8,ga(L/2)+.15,ga(L/2)+2.6,door=True,head=None,frame=TRIM,leaf=LEAF)]
        wall(f,L,-1.4,6.05,BRICK,o,lod);f.poly([(L,.3,6.05),(0,.3,6.05),(0,.3,CT),(L,.3,CT)][::-1],'brick',BRICK2)
        if lod:q(f,0,L,6.0,6.1,.01,LIME,'stone');return
        bx(f,0,L,-.32,.08,6.05,6.17,LIME,'stone','');hood(f,L/2,2.6,ga(L/2)+2.75,1.3,'#7b8580');lamp(f,L/2+1.35,2.2)
    face(m,(4.15,15.45),(-3.75,15.45),north)
    # ---- walls
    for i in range(n):
        p0,p1=WL[i],WL[(i+1)%n];L=math.dist(p0,p1);za,zc=(z-.24 for z in edge(i));zt=min(za,zc);court=i in (6,7,8);ga=along(g,p0,p1) if not court else (lambda x:CT);front=i in (18,19)
        lo=CT if court else -1.3;k=max(1,round(L/2.75));ops=[];X=bays(L,k,.1);dr=[] if court or front else doors_on(DOORS,p0,p1,L)
        gab=abs(za-zc)>.3
        if not front:
            for j,x in enumerate(X):
                w=1.15 if L>2.2 else .75
                if L<1.2:continue
                for z0,z1,ww in ((*F0,.95),(*F1,w),(*F2,w)):
                    if z0<lo+.35 and court:continue
                    if any(abs(x-d)<ww/2+dw/2+.25 and z0<ds+2.5 and z1>ds-.1 for d,dw,ds in dr):
                        continue
                    ops.append(W(x,ww,z0,z1,bars=(1,1) if z0>1.5 else (1,0),head='key' if z0>1.5 else None,sill=z0>1.5,frame=TRIM,glass=GL[(j+int(z0))%3]))
            if not court:ops=clear(ops,p0,p1,g,.12)
            ops+=[W(x,w,z,z+2.2,door=True,head=None,frame=TRIM,leaf=LEAF) for x,w,z in dr]
        else:                                                  # south gable: a solid bay beside the recess, half a front each
            x=1.18 if i==18 else L-1.18;ops=[W(x,1.0,*r,bars=(1,1) if r[0]>1.5 else (1,0),head='key' if r[0]>1.5 else None,sill=r[0]>1.5,frame=TRIM,glass=GL[1]) for r in (F0,F1,F2)]
        def fn(f,L,i=i):
            if front:
                w=2.25;x0,x1=(0,w) if i==18 else (L-w,L)       # brick each side of the opening, and the beam over it
                h=Mesh();wall(h,w,-1.3,zt,BRICK,[dict(o,x0=o['x0']-x0,x1=o['x1']-x0) for o in ops],lod);f.add(h,at=(x0,0,0))
                a,c=(w,L) if i==18 else (0,L-w);q(f,a,c,8.55,zt,0,BRICK);f.poly([(a,0,8.55),(a,1.7,8.55),(c,1.7,8.55),(c,0,8.55)],'wood',TRIM)
                e=w if i==18 else L-w;c_=[(e,0,-1.3),(e,1.7,-1.3),(e,1.7,8.55),(e,0,8.55)];f.poly(c_ if i==18 else c_[::-1],'brick',BRICK)
            else:wall(f,L,lo,zt,BRICK,ops,lod)
            if gab or za!=zc:
                if abs(za-zc)>.02:f.poly([(0,0,zt),(L,0,zt),(L,0,zc)] if zc>za else [(0,0,zt),(L,0,zt),(0,0,za)],'brick',BRICK)
            if lod:return
            sp=[dict(x0=a_,x1=c_,z0=-9,z1=8.55) for a_,c_ in (((2.25,L),) if i==18 else ((0,L-2.25),) if i==19 else ())];oo=ops+sp
            if not court:belt(f,L,oo,1.72,1.9,.07,LIME,'stone')
            belt(f,L,oo,5.5,5.68,.05,BRICK2,'brick') if not court else None
            belt(f,L,oo,zt-.59 if not gab else 8.75,zt-.26 if not gab else 8.95,.07,TRIM,'wood')
            if not gab and L>2.5:brackets(f,L,zt-.26,zt-.03,.3,TRIM,.7,.12)
            if L>5 and not gab:spout(f,.45,(max(ga(.45)-.1,-.8) if not court else CT),zt-.3,'#7b8580')
            for x,w,z in dr:lamp(f,x+w/2+.3,z+1.8)
            if gab and not front:                              # louvre in the wing gables, half on each side of the ridge
                x=L if zc>za else 0;s=-1 if x else 1;a,c=sorted((x,x+s*.55));bx(f,a,c,0,.05,10.0,10.12,TRIM,'wood','b');bx(f,a,c,0,.05,11.2,11.32,TRIM,'wood','b')
                q(f,a,c,10.12,11.2,.012,'#5a5f5c','wood');e=x+s*.55;bx(f,min(e,e-s*.1),max(e,e-s*.1),0,.05,10.12,11.2,TRIM,'wood','b')
                g0,g1=(a+.11,c) if s<0 else (a,c-.11)
                for t in range(6):bx(f,g0,g1,.012,.045,10.18+t*.17,10.24+t*.17,'#b9b7ab','wood','b')
        face(m,p0,p1,fn)
    # ---- entrance recess with balcony and columns
    u0,u1=WL[18][0]+2.25,WL[20][0]-2.25;v0=WL[18][1];vb=v0+1.7;um=(u0+u1)/2
    def recess(f,L):
        o=[W(L/2,2.0,1.25,4.3,door=True,head=None,frame=TRIM,leaf=LEAF),W(L/2,1.5,5.75,8.0,door=True,head=None,frame=TRIM,leaf=LEAF)]+[W(L/2+s*1.75,.7,z0,z1,bars=(0,1),head=None,frame=TRIM,glass=GL[1]) for s in (-1,1) for z0,z1 in ((2.4,4.3),(6.3,8.0))]
        wall(f,L,0,8.55,BRICK,o,lod)
        if not lod:lamp(f,L/2-1.2,3.3);lamp(f,L/2+1.2,3.3)
    face(m,(u0,vb),(u1,vb),recess)
    m.poly([(u0,v0,1.22),(u1,v0,1.22),(u1,vb,1.22),(u0,vb,1.22)],'concrete',LIME)
    m.box(u0,u1,v0-.55,vb,5.35,5.7,'wood',TRIM,'')
    face(m,(u0,v0),(u1,v0),lambda f,L:(q(f,0,L,-1.3,1.22,0,BRICK),stair(f,L/2,4.0,1.22,g(um,v0),0,not lod,LIME)))
    if not lod:
        for u in (um-1.55,um+1.55):
            for z0,z1,r in ((1.22,5.35,.2),(5.7,8.55,.16)):
                m.tube((u,v0+.3,z0),(u,v0+.3,z1),r,r*.86,n=12,slot='wood',color=TRIM,caps=False)
                m.box(u-r-.09,u+r+.09,v0+.3-r-.09,v0+.3+r+.09,z0,z0+.14,'wood',TRIM,'d');m.box(u-r-.07,u+r+.07,v0+.3-r-.07,v0+.3+r+.07,z1-.12,z1,'wood',TRIM,'u')
        railing(m,[(u0+.05,v0),(u0+.05,v0-.45),(u1-.05,v0-.45),(u1-.05,v0)],5.7)
        r_=lambda f,L:f.tube((L/2,-.03,10.75),(L/2,.06,10.75),.62,n=20,slot='wood',color=TRIM)
        face(m,(u0,v0),(u1,v0),lambda f,L:(r_(f,L),f.tube((L/2,-.05,10.75),(L/2,.05,10.75),.48,n=20,slot='glass',color=GL[1]),bx(f,L/2-.02,L/2+.02,.05,.07,10.28,11.22,TRIM,'wood',''),bx(f,L/2-.47,L/2+.47,.05,.075,10.73,10.77,TRIM,'wood','')))
    # ---- dormers
    D=lambda *a,**k:dormer(m,*a,lod=lod,**k)
    D((-12.85,10.9),(-12.85,4.3),4.4,9.5,11.32,12.15,wins=4);D((12.65,3.9),(12.65,11.1),4.0,9.6,11.35,12.1,wins=4)
    D((-4.0,-1.6),(-4.0,11.5),4.3,9.6,11.35,12.1,wins=7);D((4.2,11.3),(4.2,-1.6),4.3,9.6,11.38,12.05,wins=7)
    for c in (-8.55,-6.0,5.95,8.55):D((c-1.2,-13.05),(c+1.2,-13.05),4.2,9.5,11.38,11.98,gable=True)
    for u,a in ((-12.85,1),(12.6,-1)):D((u,-9.1+a*1.05),(u,-9.1-a*1.05),4.0,9.5,11.42,11.95,gable=True)
    for u,a in ((-16.2,1),(16.35,-1)):D((u,-2.65+a*1.75),(u,-2.65-a*1.75),7.0,9.5,11.42,12.12,gable=True,wins=2)
    for c in (-2.42,2.5):D((c+1.55,-2.6),(c-1.55,-2.6),4.6,9.5,11.4,12.05,gable=True,wins=2)
    for u0,u1,e in ((-8.4,-6.35,1),(5.95,8.2,-1)):              # bulkheads: roof falls from the court side to the ridge
        v0,v1=12.05,14.45;zt=lambda u:12.8 if (u==u1)==(e>0) else 12.35
        C=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        for i in range(4):
            a,c=C[i],C[(i+1)%4];m.poly([(*a,10.2),(*c,10.2),(*c,zt(c[0])),(*a,zt(a[0]))],'metal_panel','#8e8f88')
        m.poly([(*c,zt(c[0])) for c in C],'roof_membrane','#6b6e6d')
        if not lod:
            a,c=((u1,v0),(u1,v1)) if e>0 else ((u0,v1),(u0,v0));face(m,a,c,lambda f,L:(pane(f,L*.3,.75,11.35,12.4,0,1),louvre(f,L*.74,.8,11.4,12.35),bx(f,0,L,0,.1,12.66,12.83,TRIM,'metal','')))
    for u0,u1,v0,v1,z in ((-.72,1.02,-3.62,-2.42,13.7),(-5.0,-3.86,7.4,9.6,13.4)):
        m.box(u0,u1,v0,v1,9.4,z,'brick',BRICK2,'d')
        m.box(u0-.08,u1+.08,v0-.08,v1+.08,z-.25,z+.05,'stone',LIME,'')
        if not lod:
            for t in (.28,.72):
                x,y=(u0+(u1-u0)*t,(v0+v1)/2) if u1-u0>v1-v0 else ((u0+u1)/2,v0+(v1-v0)*t);m.tube((x,y,z+.05),(x,y,z+.32),.17,n=8,slot='brick',color='#a8674f')
    # ---- landings, steps, the unit on the west side
    for x0,x1,y0,y1,s in ((-15.9,-12.55,2.8,5.5,'n'),(12.85,16.1,2.9,4.7,'e'),(12.85,14.7,11.2,14.5,'f')):
        m.box(x0,x1,y0,y1,-1.2,1.95,'brick',BRICK2,'d')
        a,c=((x1,y1),(x0,y1)) if s=='n' else ((x1,y0),(x1,y1));zg=g((a[0]+c[0])/2,(a[1]+c[1])/2);L=math.dist(a,c);W_=1.3
        face(m,a,c,lambda f,L:stair(f,W_/2+.4 if s=='n' else .72 if s=='f' else L/2,W_,1.95,zg,0,not lod,LIME))
        if not lod:
            m.box(x0,x1+.06 if x0>0 else x1,y0-.06,y1+.06,1.95,2.03,'stone',LIME,'')
            if s=='n' and x0<0:railing(m,[(x0+.08,y0+.05),(x0+.08,y1-.08),(x1-1.4,y1-.08)],2.03)
            elif s=='f':railing(m,[(x1-.08,y0+1.45),(x1-.08,y1-.08),(x0,y1-.08)],2.03);railing(m,[(x0,y0+.08),(x1-.08,y0+.08)],2.03)
            else:railing(m,[(x0,y0+.08),(x1-.08,y0+.08)],2.03);railing(m,[(x1-.08,y1-.08),(x0,y1-.08)],2.03)
    for p0,p1,x in (((-16.0,-7.55),(-12.5,-7.55),2.0),((12.6,-7.55),(16.3,-7.55),1.8),((-15.95,-5.3),(-15.95,-7.4),1.05)):
        zg=g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
        def st(f,L):
            bx(f,x-.95,x+.95,0,1.0,-1.0,.93,LIME,'concrete','b');stair(f,x,1.6,.93,zg,1.0,False,LIME)
            if not lod:hood(f,x,1.6,3.3,1.1,'#7b8580')
        face(m,p0,p1,st)
    if not lod:                                                # the small balcony in the east corner
        m.box(13.15,15.7,-8.95,-7.55,5.3,5.5,'wood',TRIM,'');railing(m,[(15.62,-7.6),(15.62,-8.87),(13.2,-8.87),(13.2,-7.95)],5.5)
        for u in (13.4,15.4):m.tube((u,-7.6,4.5),(u,-8.8,5.32),.06,n=4,slot='wood',color=TRIM)
    m.box(-15.4,-14.4,8.5,11.2,-.6,2.6,'metal_panel','#8f9693','d')
    if not lod:
        face(m,(-15.4,11.2),(-15.4,8.5),lambda f,L:(louvre(f,.75,1.0,.7,2.2),louvre(f,1.95,1.0,.7,2.2)));m.box(-15.55,-14.25,8.35,11.35,-.6,.12,'concrete','#aaa69b','d')
        for u,v in ((-1.2,3),(1.6,9)):m.tube((u,v,CT),(u,v,CT+.7),.2,n=8,slot='metal',color=METAL)
        m.box(-1.4,.6,5.2,7.0,CT,6.05,'metal_panel','#a3a8a6','d')
draw.angle=A
build=turned(draw)
