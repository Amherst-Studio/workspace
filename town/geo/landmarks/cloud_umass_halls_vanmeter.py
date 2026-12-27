"""Van Meter House (Van Meter Hall), UMass Amherst, toa-10753: a long brick residence hall of 1957 on the east hill.

MEASURED (2015 public laser scan): wings with a gable roof, eave 12.15, ridge 15.86 m; the two cross gables near the ends (11.6 m wide,
 .7 m proud) to the same ridge; the centre pavilion (19 x 15.3 m) with a 45 degree hipped roof from 15.2 to a flat deck at 19.75,
 10 x 6.2 m, with a rail round it; the two-stage octagonal cupola to 29.65 m; the low polygonal bay on the west, roof 4.9 m.
MEASURED (record): the outline. Ground: about 1.35 m on the east front, -1.25 on the west, from the ground file.
FOUND (umass.edu/living, Central Area page; Wikimedia Commons "Ralph A. Van Meter House", both looked at): red brick, cream trim,
 grey slate, small-pane sash windows, five floors in the pavilion and four in the wings on the east front, stone band over the ground
 floor, three dormers on each long face of the pavilion, lattice rail, cupola with copper roofs and spire, half-round louvres in the
 wing roofs, two-storey bay window with copper roof and iron balcony over the main door, a side door with balcony window in a wing,
 on the west the cream bay with fluted posts, iron rail, and three window strips with cream panels, dark green downpipes.
INFERRED: front = east (road, parking and main door); bay spacing; the mirrored door in the other wing; the basement row on the west.
MADE UP: both end walls, the doors on the west side, the steps and lamps.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_halls_central_common import *

NAME='cloud_umass_halls_vanmeter';IDS=['toa-10753'];A=103.2
FL=[1.45+2.75*k for k in range(-1,5)]                      # basement, ground (east door), 1..4
ROW={k:(FL[k+1]+.72,FL[k+1]+2.22) for k in range(-1,5)}
ZE,ZR,VC=12.15,15.86,-.15                                  # wing eave, ridge, ridge line
PE,PD=15.2,19.75                                           # pavilion eave and deck
VS={'wing':(-6.6,6.3),'cross':(-7.3,6.82),'pav':(-7.8,7.5)}
UP,UC0,UC1,UN,US=9.5,39.0,50.65,57.6,-57.75

def ground(u,v):
    e=1.38 if u<48 else 1.38-(u-48)*.093
    t=min(1,max(0,(v+6.5)/13));return e+(-1.27-e)*t

def span(m,p0,p1,z1,cols,lod,doors=(),z0=-1.6,k=0,extra=None,skipbase=False,rows=(-1,0,1,2,3),band=True,cornice=True,color=BRICK):
    """One wall from p0 to p1. cols: (x, rows or None, width). doors: (x, width, z0, z1)."""
    L=math.dist(p0,p1)
    def gz(x):return ground(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
    def fn(f,L):
        ops=[]
        for x,rr,w in cols:
            for r in (rows if rr is None else rr):
                a,b=ROW[r]
                if a<gz(x)+.22 or b>z1-.1:continue
                if any(abs(x-d[0])<(w+d[1])/2+.3 and a<d[3]+.5 and b>d[2] for d in doors):continue
                ops.append(W(x,a,b,w))
        ops+=[W(x,a,b,w,door=True) for x,w,a,b in doors]
        wall(f,L,z0,z1,color,ops,lod)
        if cornice:eave(f,0,L,z1,lod)
        if band:
            a,b=4.22,4.46
            if lod:q(f,0,L,a,b,.025,STONE,'stone')
            else:
                t=0
                for x0,x1 in sorted((o['x0']-.1,o['x1']+.1) for o in ops if o['z0']<b and o['z1']>a)+[(L,L)]:
                    if x0-t>.05:bx(f,t,x0,0,.05,a,b,STONE,'stone','b')
                    t=x1
        if extra:extra(f,L,gz)
        for i,(x,y,z) in enumerate(f.v):f.v[i]=(x,y,max(z,gz(min(L,max(0,x)))-1.2))     # not deep under the slope
    face(m,p0,p1,fn)

def sidedoor(f,x,z):
    """East wing entrance: framed door, lamps, balcony window over it."""
    surround(f,x,1.25,z,z+2.55,.34);lantern(f,x-1.2,z+1.9);lantern(f,x+1.2,z+1.9)
    bx(f,x-1.1,x+1.1,0,1.1,z-.5,z,CONC,'concrete','bd');bx(f,x-1.1,x+1.1,1.1,1.42,z-.6,z-.14,STONE,'stone','bd')
    balcony(f,x,2.6,4.82,.7,.95)
    bx(f,x-.15,x+.15,0,.09,ROW[1][1]+.08,ROW[1][1]+.42,CREAM2,'paint','b')
    for s in (-1,1):bx(f,x+s*.78-.1,x+s*.78+.1,0,.05,4.82,ROW[1][1]+.1,CREAM,'paint','b')

def wings(m,lod):
    for s in (-1,1):                                       # south (-1) and north (+1)
        a,b=sorted((s*UP,s*UC0))
        cu=[UP+(UC0-UP)*(i+.5)/8 for i in range(8)]
        door=s*cu[3]
        # east
        cols=[(s*u-a,None if abs(s*u-door)>.1 else (1,2,3),1.18) for u in cu]
        def ex(f,L,gz,x=door-a):
            if not lod:
                sidedoor(f,x,1.5)
                for t in (cu[1],cu[5]):downpipe(f,s*(t+1.84)-a,gz(s*(t+1.84)-a)-.1,ZE-.4)
        cols+= [] if lod else []
        span(m,(a,VS['wing'][0]),(b,VS['wing'][0]),ZE,cols,lod,[(door-a,1.25,1.5,3.95)],extra=ex)
        if not lod:
            face(m,(a,VS['wing'][0]),(b,VS['wing'][0]),lambda f,L:wallover(f,door-a))
        # west, outer to inner as seen from west
        a2,b2=sorted((s*UP,s*UC0),reverse=True)
        cols=[(a2-s*u,(-1,1,2,3) if i==1 else None,1.18) for i,u in enumerate(cu) if i!=4]+[(a2-s*cu[1],(0,),2.1)]
        x4=a2-s*cu[4]
        cols.append((x4,(0,1,2,3),1.18))
        def ew(f,L,gz,x=x4):
            if lod:return
            z=gz(x)+.05;surround(f,x,1.1,z,z+2.2,.22);lantern(f,x+1.05,z+1.7)
            bx(f,x-.9,x+.9,0,1.0,z-.35,z+.02,CONC,'concrete','bd')
            for t in (cu[2],cu[6]):downpipe(f,a2-s*(t+1.84),gz(a2-s*(t+1.84))-.1,ZE-.4)
        span(m,(a2,VS['wing'][1]),(b2,VS['wing'][1]),ZE,cols,lod,[(x4,1.1,ground(s*cu[4],6.3)+.05,ground(s*cu[4],6.3)+2.25)],extra=ew)
        # cross pavilions
        L=UC1-UC0
        for side,(va,vb) in (('e',(VS['cross'][0],VS['wing'][0])),('w',(VS['cross'][1],VS['wing'][1]))):
            u0,u1=sorted((s*UC0,s*UC1))
            if side=='w':u0,u1=u1,u0
            def ec(f,L,gz):
                if lod:
                    f.poly([(0,-.0,ZE),(L,-.0,ZE),(L/2,0,ZR-.08)],'brick',BRICK)
                    return
                f.poly([(0,0,ZE),(L,0,ZE),(L/2,0,ZR-.08)],'brick',BRICK);lunette(f,L/2,12.75,.95)
            span(m,(u0,va),(u1,va),ZE,[(x,None,1.18) for x in bays(L,3,.6)],lod,extra=ec)
            for u_ in (s*UC0,s*UC1):                        # the .7 m returns
                out=(u_==s*UC0 and s<0) or (u_==s*UC1 and s>0)
                right=u_>(s*(UC0+UC1)/2)                   # outward is +u
                p0,p1=((u_,min(va,vb)),(u_,max(va,vb))) if right else ((u_,max(va,vb)),(u_,min(va,vb)))
                span(m,p0,p1,ZE,[],lod,cornice=False,band=False)
        # end blocks
        u0,u1=sorted((s*UC1,s*(UN if s>0 else -US)));v0,v1=VS['wing']
        cu2=bays(u1-u0,2,.2)
        span(m,(u0,v0),(u1,v0),ZE,[(x,None,1.18) for x in cu2],lod)
        span(m,(u1,v1),(u0,v1),ZE,[(x,None,1.18) for x in cu2],lod)
        # end walls with gables
        ue=UN if s>0 else US
        p0,p1=((ue,v0),(ue,v1)) if s>0 else ((ue,v1),(ue,v0))
        def en(f,L,gz,s=s):
            f.poly([(0,0,ZE),(L,0,ZE),(L/2,0,ZR-.08)],'brick',BRICK)
            if lod:return
            lunette(f,L/2,12.75,.9)
            downpipe(f,.35,gz(.35)-.1,ZE-.4);downpipe(f,L-.35,gz(L-.35)-.1,ZE-.4)
            z=gz(L/2)+.06;surround(f,L/2,1.2,z,z+2.25,.25);lantern(f,L/2+1.15,z+1.8)
            bx(f,L/2-1,L/2+1,0,1.1,z-.45,z+.01,CONC,'concrete','bd')
        L=v1-v0;xm=L/2;zd=ground(ue,(v0+v1)/2)+.06
        span(m,p0,p1,ZE,[(x,None,1.18) for x in (2.2,xm,L-2.2)],lod,[(xm,1.2,zd,zd+2.25)],extra=en,band=True,cornice=False)

def wallover(f,x):
    pass

def pavilion(m,lod):
    ve,vw=VS['pav'];L=2*UP
    east=[(UP+u,None,1.18) for u in (-6.9,-3.45,3.45,6.9)]+[(UP,(0,3,4),1.18)]
    def ee(f,L,gz):
        c=UP
        if lod:
            bx(f,c-1.75,c+1.75,0,1.0,4.3,9.9,CREAM,'paint','bd');q(f,c-1.2,c+1.2,5.1,6.5,1.03,GL[0],'glass');q(f,c-1.2,c+1.2,7.8,9.2,1.03,GL[1],'glass')
            bx(f,c-2.6,c+2.6,0,1.3,4.05,4.3,STONE,'stone','b');q(f,c-2.5,c+2.5,4.3,5.3,1.28,IRON,'metal')
            return
        surround(f,c,1.7,1.5,3.85,.45)
        for s in (-1,1):                                    # deep posts carrying the balcony, and lamps
            bx(f,c+s*2.0-.22,c+s*2.0+.22,0,.95,1.3,1.55,STONE,'stone','bd')
            f.tube((c+s*2.0,-.72,1.55),(c+s*2.0,-.72,4.05),.13,.11,10,'paint',CREAM,False)
            bx(f,c+s*2.0-.18,c+s*2.0+.18,.54,.9,3.9,4.05,CREAM2,'paint','u')
            lantern(f,c+s*1.45,3.0)
        bx(f,c-1.9,c+1.9,0,1.2,1.0,1.5,CONC,'concrete','bd');bx(f,c-1.9,c+1.9,1.2,1.55,.9,1.36,STONE,'stone','bd')
        bx(f,c-2.6,c+2.6,0,1.35,4.05,4.3,CREAM2,'paint','b');rail(f,c-2.54,c+2.54,1.29,4.3,1.0,.85)
        for s in (-1,1):f.tube((c+s*2.54,0,5.27),(c+s*2.54,-1.29,5.27),.025,n=4,slot='metal',color=IRON,caps=False)
        for p in (ROW[3],):                                 # the framed window above the bay
            bx(f,c-.88,c-.69,0,.07,p[0]-.1,p[1]+.1,CREAM,'paint','b');bx(f,c+.69,c+.88,0,.07,p[0]-.1,p[1]+.1,CREAM,'paint','b')
            bx(f,c-.95,c+.95,0,.09,p[1]+.1,p[1]+.32,CREAM,'paint','b');bx(f,c-.14,c+.14,0,.12,p[1]+.02,p[1]+.45,CREAM2,'paint','b')
        oriel(f,c)
        for x in (.35,L-.35):downpipe(f,x,gz(x)-.1,PE-.4)
    span(m,(-UP,ve),(UP,ve),PE,east,lod,[(UP,1.7,1.5,3.85)],extra=ee,rows=(-1,0,1,2,3,4))
    west=[(UP+u,None,1.18) for u in (-6.9,6.9)]+[(UP+u,(1,2,3,4),1.18) for u in (-3.45,0,3.45)]+[]
    def ew(f,L,gz):
        for x in (UP-3.45,UP,UP+3.45):                      # cream panels between the windows of the middle strips
            for r in (1,2,3):
                a,b=ROW[r][1]+.1,ROW[r+1][0]-.1
                if lod:q(f,x-.68,x+.68,a-.1,b+.1,.035,CREAM,'paint');continue
                q(f,x-.68,x+.68,a,b,.03,CREAM,'paint');q(f,x-.5,x+.5,a+.17,b-.17,.045,CREAM2,'paint')
        if not lod:
            for x in (.35,L-.35):downpipe(f,x,gz(x)-.1,PE-.4)
    span(m,(UP,vw),(-UP,vw),PE,west,lod,extra=ew,rows=(-1,0,1,2,3,4))
    # returns and the walls over the wing roofs
    for s in (-1,1):
        u=s*UP
        for va,vb in ((ve,VS['wing'][0]),(VS['wing'][1],vw)):
            p0,p1=((u,va),(u,vb)) if s>0 else ((u,vb),(u,va))
            span(m,p0,p1,PE,[],lod,cornice=not lod)
        p0,p1=((u,VS['wing'][0]),(u,VS['wing'][1])) if s>0 else ((u,VS['wing'][1]),(u,VS['wing'][0]))
        span(m,p0,p1,PE,[],lod,z0=ZE-.3,band=False)

def oriel(f,c):
    """Two-storey three-sided bay over the main door."""
    P=[(c-1.85,0),(c-1.15,-1.0),(c+1.15,-1.0),(c+1.85,0)]
    for (ax,ay),(bx_,by) in zip(P,P[1:]):
        g=Mesh();L=math.dist((ax,ay),(bx_,by))
        for a,b,col in ((4.3,5.0,CREAM),(6.55,7.72,CREAM),(9.3,9.9,CREAM)):q(g,0,L,a,b,0,col,'paint')
        for a,b in ((5.0,6.55),(7.72,9.3)):
            q(g,0,.14,a,b,0,CREAM,'paint');q(g,L-.14,L,a,b,0,CREAM,'paint');q(g,.14,L-.14,a,b,-.07,GL[1],'glass')
            n=5 if L>1.8 else 2
            for i in range(1,n):t=.14+(L-.28)*i/n;q(g,t-.018,t+.018,a,b,-.05,CREAM,'paint')
            for i in (1,2,3):t=a+(b-a)*i/4;q(g,.14,L-.14,t-(.03 if i==2 else .015),t+(.03 if i==2 else .015),-.045,CREAM,'paint')
        for a,b in ((5.15,5.0),(6.62,6.55)):pass
        bx(g,-.02,L+.02,0,.07,9.62,9.9,CREAM2,'paint','b');bx(g,0,L,0,.05,6.95,7.1,CREAM2,'paint','b');q(g,.2,L-.2,7.2,7.55,.02,CREAM2,'paint')
        f.add(g,at=(ax,ay,0),yaw=math.atan2(by-ay,bx_-ax))
    T=[(c-2.0,0,9.9),(c-1.22,-1.14,9.9),(c+1.22,-1.14,9.9),(c+2.0,0,9.9)];R=[(c-1.3,0,10.45),(c-.8,-.4,10.45),(c+.8,-.4,10.45),(c+1.3,0,10.45)]
    for i in range(3):f.poly([T[i],T[i+1],R[i+1],R[i]],'roof_seam',COPPER)
    f.poly(R,'roof_seam',COPPER)

def westbay(m,lod):
    """The low cream bay of the lounge on the west side."""
    P=[(4.5,7.5),(4.5,9.3),(2.9,11.0),(-2.9,11.0),(-4.5,9.45),(-4.5,7.5)];top=4.9
    for i,(a,b) in enumerate(zip(P,P[1:])):
        def fn(f,L,i=i):
            if lod:
                q(f,0,L,-1.6,top,0,CREAM,'paint')
                if L>1.7:q(f,.3,L-.3,2.0,3.9,.03,'#6d7a7c','glass');q(f,.3,L-.3,-.6,.45,.03,'#56646a','glass')
                return
            q(f,0,L,-1.6,-.6,0,CONC,'concrete')
            n=2 if L>4 else 1
            if L<1.9:n=1
            xs=[L/2] if L<4 else [L*.19,L*.5,L*.81];w=min(1.45,L-.7)
            zs=((-.6,.45),(2.0,3.9))
            cuts=sorted({0,L,*[x+s*w/2 for x in xs for s in (-1,1)]})
            for u0,u1 in zip(cuts,cuts[1:]):
                win=any(abs((u0+u1)/2-x)<w/2 for x in xs)
                if not win:q(f,u0,u1,-.6,top,0,CREAM,'paint');continue
                for z0,z1 in ((.45,2.0),(3.9,top)):q(f,u0,u1,z0,z1,0,CREAM,'paint')
                for z0,z1 in zs:
                    q(f,u0,u1,z0,z1,-.08,GL[2],'glass')
                    for j in range(1,5):t=u0+(u1-u0)*j/5;q(f,t-.016,t+.016,z0,z1,-.065,CREAM,'paint')
                    nh=6 if z1-z0>1.5 else 3
                    for j in range(1,nh):t=z0+(z1-z0)*j/nh;h=.035 if j*2==nh else .016;q(f,u0,u1,t-h,t+h,-.06,CREAM,'paint')
                q(f,u0+.12,u1-.12,.75,1.7,.02,CREAM2,'paint')
                bx(f,u0-.05,u1+.05,0,.09,1.9,2.0,CREAM2,'paint','b')
            for x in (.12,L-.12):                            # fluted posts at the corners
                for t in (-.07,0,.07):bx(f,x+t-.022,x+t+.022,0,.045,.55,4.2,CREAM2,'paint','bd')
            bx(f,0,L,0,.08,4.25,4.4,CREAM2,'paint','b');bx(f,-.06,L+.06,0,.2,4.68,4.9,CREAM,'paint','b')
            rail(f,.08,L-.08,.04,4.9,1.0,1.1)
        face(m,a,b,fn) if False else face(m,b,a,fn) if area(P)<0 else face(m,a,b,fn)
    m.poly([(x,y,top-.02) for x,y in (P if area(P)>0 else P[::-1])],'roof_membrane','#77736c')

def area(P):return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(P,P[1:]+P[:1]))/2

def roofs(m,lod):
    s_=(ZR-ZE)/6.45;over=.38;ze=ZE-over*s_
    for s in (-1,1):
        a,b=sorted((s*8.4,s*((UN if s>0 else -US)+.3)))
        for side in (-1,1):
            v=VC+side*(6.45+over)
            p=[(a,v,ze),(b,v,ze),(b,VC,ZR),(a,VC,ZR)];m.poly(p if side<0 else p[::-1],'roof_slate',SLATE)
        # cross gable roof
        uc=s*(UC0+UC1)/2;hw=(UC1-UC0)/2;sl=(ZR-ZE)/hw;v0,v1=VS['cross'][0]-.35,VS['cross'][1]+.35
        for side in (-1,1):
            u=uc+side*(hw+.3);z=ZE-.3*sl
            p=[(u,v1,z),(u,v0,z),(uc,v0,ZR+.015),(uc,v1,ZR+.015)];m.poly(p if side<0 else p[::-1],'roof_slate',SLATE2)
        for vv,face_ in ((v0,-1),(v1,1)):                    # raking boards of the cross gables
            for side in (-1,1):
                u=uc+side*(hw+.3);z=ZE-.3*sl
                p=[(u,vv,z-.3),(uc,vv,ZR-.285),(uc,vv,ZR+.015),(u,vv,z)]
                if (side>0)==(face_<0):p=p[::-1]
                m.poly(p,'paint',CREAM)
                if not lod:
                    d=vv-face_*.35;p=[(u,vv,z-.3),(uc,vv,ZR-.285),(uc,d,ZR-.285),(u,d,z-.3)]
                    if (side>0)!=(face_<0):p=p[::-1]
                    m.poly(p[::-1],'paint',CREAM2)
        # end rakes
        ue=(UN if s>0 else US)+.3*s
        for side in (-1,1):
            v=VC+side*(6.45+over)
            p=[(ue,v,ze-.3),(ue,VC,ZR-.3),(ue,VC,ZR),(ue,v,ze)]
            if (side<0)==(s>0):p=p[::-1]
            m.poly(p,'paint',CREAM)
            if not lod:
                d=ue-s*.3;p=[(ue,v,ze-.3),(ue,VC,ZR-.3),(d,VC,ZR-.3),(d,v,ze-.3)]
                if (side<0)!=(s>0):p=p[::-1]
                m.poly(p,'paint',CREAM2)
        if not lod:
            a,b=sorted((s*9.5,s*((UN if s>0 else -US)+.3)));m.box(a,b,VC-.09,VC+.09,ZR-.02,ZR+.1,'metal','#6b7270','d')
            for u in (15.5,31.0):
                for side in (-1,1):dormer_lunette(m,s*u,side,s_)
    # soffits of the wing eaves
    if not lod:
        for s in (-1,1):
            a,b=sorted((s*UP,s*UC0))
            for side,wv in ((-1,VS['wing'][0]),(1,VS['wing'][1])):
                v=VC+side*(6.45+over);p=[(a,v,ze),(b,v,ze),(b,wv,ze),(a,wv,ze)];m.poly(p if side>0 else p[::-1],'paint',CREAM2)
                p=[(a,v,ze-.1),(b,v,ze-.1),(b,v,ze),(a,v,ze)];m.poly(p if side<0 else p[::-1],'metal',PIPE)
    # pavilion: hipped roof up to the deck
    o=.4;e=[(-UP-o,-7.8-o),(UP+o,-7.8-o),(UP+o,7.5+o),(-UP-o,7.5+o)];t=[(-4.95,-3.25),(4.95,-3.25),(4.95,2.95),(-4.95,2.95)];z=PE-.1
    for i in range(4):
        j=(i+1)%4;m.poly([(*e[i],z),(*e[j],z),(*t[j],PD),(*t[i],PD)],'roof_slate',SLATE)
        if not lod:
            m.poly([(*e[i],z-.14),(*e[j],z-.14),(*e[j],z),(*e[i],z)],'metal',PIPE)
    m.poly([(*p,z-.14) for p in e[::-1]],'paint',CREAM2)
    m.poly([(*p,PD) for p in t],'roof_membrane','#6d6b66')

def dormer_lunette(m,u,side,sl):
    """Half-round attic louvre with a curved hood on a wing roof."""
    wv=VC+side*6.45;r=.8;d0=1.1;z0=ZE+d0*sl-.05;n=8
    p0,p1=((u-2,wv-side*d0),(u+2,wv-side*d0)) if side<0 else ((u+2,wv-side*d0),(u-2,wv-side*d0))
    def fn(f,L):
        x=2;P=[(x+r*math.cos(math.pi*i/n),z0+r*math.sin(math.pi*i/n)) for i in range(n+1)]
        lunette(f,x,z0+.12,r-.12,n,.02)
        f.poly([(a,0,b) for a,b in P],'paint',CREAM)
        R=r+.22;O=[(x+R*math.cos(math.pi*i/n),z0+R*math.sin(math.pi*i/n)) for i in range(n+1)]
        for i in range(n):
            (a,za),(b,zb)=O[i],O[i+1];ya=(za-z0)/sl+.15;yb=(zb-z0)/sl+.15
            f.poly([(a,-.14,za),(b,-.14,zb),(b,yb,zb),(a,ya,za)][::-1],'roof_slate',SLATE2)
            f.poly([(O[i][0],-.14,O[i][1]),(P[i][0],-.14,P[i][1]),(P[i+1][0],-.14,P[i+1][1]),(O[i+1][0],-.14,O[i+1][1])][::-1],'paint',CREAM)
    face(m,p0,p1,fn)

def dormer(m,p0,p1,x,lod):
    """Small hipped dormer on a face of the pavilion roof. p0->p1: the wall below, x along it."""
    def fn(f,L):
        d=.85;z0=PE+d-.1;z1=z0+1.55;a,b=x-.68,x+.68;yb=d+(z1-z0)
        f.poly([(a,d,z0),(b,d,z0),(b,d,z1),(a,d,z1)],'paint',CREAM)
        if not lod:
            q(f,x-.42,x+.42,z0+.22,z1-.15,-d+.02,GL[0],'glass')
            for t in (-.14,.14):q(f,x+t-.016,x+t+.016,z0+.22,z1-.15,-d+.035,CREAM,'paint')
            for t in (.25,.5,.75):zz=z0+.22+(z1-z0-.37)*t;q(f,x-.42,x+.42,zz-.018,zz+.018,-d+.045,CREAM,'paint')
        else:q(f,x-.42,x+.42,z0+.22,z1-.15,-d+.03,GL[0],'glass')
        f.poly([(a,yb,z1),(a,d,z0),(a,d,z1)],'roof_slate',SLATE2);f.poly([(b,d,z0),(b,yb,z1),(b,d,z1)],'roof_slate',SLATE2)
        a-=.16;b+=.16;yf=d-.16;rz=z1+.5;yr=yf+.55;ye=d+rz-z0
        f.poly([(a,yf,z1),(b,yf,z1),(x,yr,rz)],'roof_slate',SLATE)
        f.poly([(a,yb,z1),(a,yf,z1),(x,yr,rz),(x,ye,rz)],'roof_slate',SLATE)
        f.poly([(b,yf,z1),(b,yb,z1),(x,ye,rz),(x,yr,rz)],'roof_slate',SLATE)
        if not lod:q(f,a,b,z1-.14,z1,-yf,CREAM,'paint');f.poly([(a,d,z1-.14),(b,d,z1-.14),(b,yf,z1-.14),(a,yf,z1-.14)][::-1],'paint',CREAM2)
    face(m,p0,p1,fn)

def octagon(r,u=0,v=-.15):return [(u+r*math.cos(math.pi/8+k*math.pi/4),v+r*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)]
def drum(m,r,z0,z1,col,slot='paint',top=True):
    P=octagon(r)
    for i in range(8):
        j=(i+1)%8;m.poly([(*P[i],z0),(*P[j],z0),(*P[j],z1),(*P[i],z1)],slot,col)
    if top:m.poly([(*p,z1) for p in P],slot,col);m.poly([(*p,z0) for p in P[::-1]],slot,col)
def glazing(m,r,w,z0,z1,arch,lod,nv=2,nh=4):
    P=octagon(r)
    for i in range(8):
        a,b=P[i],P[(i+1)%8]
        def fn(f,L):
            x=L/2;zs=z1-w/2 if arch else z1
            A=[(x+w/2*math.cos(math.pi*k/6),zs+w/2*math.sin(math.pi*k/6)) for k in range(7)] if arch else []
            f.poly([(x-w/2,-.02,z0),(x+w/2,-.02,z0),(x+w/2,-.02,zs)]+[(c,-.02,d) for c,d in A[1:-1]]+[(x-w/2,-.02,zs)],'glass',GL[1])
            if lod:return
            for k in range(1,nv+1):t=x-w/2+w*k/(nv+1);q(f,t-.015,t+.015,z0,zs,.035,CREAM,'paint')
            for k in range(1,nh+1):t=z0+(zs-z0)*k/(nh+1);q(f,x-w/2,x+w/2,t-.015,t+.015,.045,CREAM,'paint')
            for c,d in ((x-w/2-.07,x-w/2),(x+w/2,x+w/2+.07)):q(f,c,d,z0,zs,.05,CREAM,'paint')
            q(f,x-w/2-.07,x+w/2+.07,z0-.08,z0,.055,CREAM,'paint')
            if arch:
                for k in range(6):
                    o=lambda j:(x+(w/2+.07)*math.cos(math.pi*j/6),zs+(w/2+.07)*math.sin(math.pi*j/6))
                    f.poly([(o(k)[0],-.05,o(k)[1]),(o(k+1)[0],-.05,o(k+1)[1]),(A[k+1][0],-.05,A[k+1][1]),(A[k][0],-.05,A[k][1])],'paint',CREAM)
            else:q(f,x-w/2-.07,x+w/2+.07,z1,z1+.08,.055,CREAM,'paint')
        face(m,a,b,fn)

def cupola(m,lod):
    drum(m,2.15,PD,20.6,CREAM2);drum(m,1.95,20.6,21.95,CREAM,top=False);drum(m,2.08,21.95,22.12,CREAM2)
    drum(m,1.72,22.12,23.95,CREAM,top=False);glazing(m,1.72,.82,22.3,23.8,False,lod,2,4)
    drum(m,1.98,23.95,24.18,CREAM)
    def cap(prof):
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            A,B=octagon(r0),octagon(r1)
            for i in range(8):
                j=(i+1)%8
                m.poly([(*A[i],z0),(*A[j],z0),(*B[j],z1),(*B[i],z1)] if r1>.01 else [(*A[i],z0),(*A[j],z0),(*B[0][:0],0,-.15,z1)],'roof_seam',COPPER)
    cap([(2.05,24.18),(1.65,24.45),(1.42,24.9),(1.3,25.15)])
    drum(m,1.15,25.15,25.3,CREAM2,top=False);drum(m,1.08,25.3,26.55,CREAM,top=False);glazing(m,1.08,.5,25.4,26.45,True,lod,1,2)
    drum(m,1.3,26.55,26.75,CREAM)
    cap([(1.24,26.75),(1.15,27.15),(.78,27.55),(.25,27.75)] if not lod else [(1.24,26.75),(.95,27.35),(.25,27.75)])
    m.tube((0,-.15,27.75),(0,-.15,29.65),.09 if lod else .12,.025,4 if lod else 6,'metal',PIPE,False)
    if not lod:
        m.lathe([(0,27.8),(.24,28.0),(0,28.2)],8,(0,-.15),'metal',PIPE)
        m.lathe([(0,29.5),(.09,29.6),(0,29.7)],6,(0,-.15),'metal','#8d7c46')

def deckrail(m,lod):
    C=[(-4.9,-3.2),(4.9,-3.2),(4.9,2.9),(-4.9,2.9)]
    for i in range(4):
        a,b=C[i],C[(i+1)%4]
        def fn(f,L,i=i):
            n=4 if L>8 else 2
            if lod:
                q(f,0,L,PD+.85,PD+1.0,0,CREAM,'paint');q(f,0,L,PD+.05,PD+.2,0,CREAM,'paint')
                return
            bx(f,0,L,-.05,.05,PD+.92,PD+1.03,CREAM,'paint','');bx(f,0,L,-.04,.04,PD+.1,PD+.18,CREAM,'paint','')
            for k in range(n+1):
                x=L*k/n
                if k<n:
                    bx(f,x-.09,x+.09,-.09,.09,PD,PD+1.22,CREAM,'paint','d')
                    f.lathe([(.04,PD+1.22),(.11,PD+1.34),(0,PD+1.5)],6,(x,0),'paint',CREAM)
                    w=L/n;m_=3
                    for j in range(m_):
                        u0,u1=x+w*j/m_,x+w*(j+1)/m_
                        for za,zb,yy in ((PD+.18,PD+.92,.012),(PD+.92,PD+.18,-.012)):
                            h=.04;p=[(u0,-yy,za),(u1,-yy,zb),(u1,-yy,zb+h),(u0,-yy,za+h)]
                            f.poly(p,'paint',CREAM);f.poly(p[::-1],'paint',CREAM)
        face(m,a,b,fn)

def draw(m,b,lod,pieces):
    wings(m,lod);pavilion(m,lod);westbay(m,lod);roofs(m,lod)
    for x in (-3.45,0,3.45):
        dormer(m,(-UP,VS['pav'][0]),(UP,VS['pav'][0]),UP+x,lod);dormer(m,(UP,VS['pav'][1]),(-UP,VS['pav'][1]),UP+x,lod)
    dormer(m,(UP,VS['pav'][0]),(UP,VS['pav'][1]),7.65,lod);dormer(m,(-UP,VS['pav'][1]),(-UP,VS['pav'][0]),7.65,lod)
    cupola(m,lod);deckrail(m,lod)
draw.angle=A
build=turned(draw)
