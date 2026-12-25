"""Shared by the Greenway halls of Amherst College (not a landmark itself): one long hall with a folded roof, and the two links between halls.
Read (all four halls): four connected buildings round a courtyard, 295 beds, about 110,000 square feet, finished in 2016 (ArchDaily, Kyu Sung Woo
 Architects); Roman brick, raised bridges between the halls, jagged roof lines (Dezeen, summary of the search engine); "lounge bridges"
 (Amherst Magazine 2015, the same); stainless steel sun shades, perforated screens (the same).
Measured in the public laser scan of 14 May 2024: the folded roof (a valley along the hall, the south edge 2.1 m above it and sinking towards one
 end, both ends and the north edge turned up), rows of sun shades on the south side and at the ends every 2.8 m, which give the storeys, the
 bridge between Greenways C and Lee with a flat roof and ground under it, the low block between Greenways C and Biondi.
Invented: colour of the brick, width and rhythm of the windows, screens beside them, glass of the common rooms, doors, canopies, posts."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
NAME,IDS='cloud_newer_2_greencommon',[]
BK,BK2='#8a7565','#6f5d50';ZN='#80868a';ST='#bcc0c0';DK='#2f3335';RF='#a3a8a9';GLS='#42555d';GLZ=('#41545c','#4a5f67','#394c54','#526870');WO='#a07a55';MB=('roof_membrane','#b9bbb7')
FR=dict(C=(-45.51,2356.91,16.4,-16.0),L=(-72.63,2335.91,1.2,-15.5),B=(7.97,2353.49,16.1,-17.7),F=(-31.5,2308.03,.7,-12.2))   # map x, map south, turn, height of z=0
LINK=[(-12.0,3.0),(-6.6,3.0),(-6.6,18.5),(-12.0,18.5)]  # bridge C - Lee, frame of C
LOW=[(20.2,-9.2),(31.5,-9.2),(31.5,-4.95),(20.2,-1.4)];LOWROOF=[(20.0,-9.45),(31.6,-9.45),(31.6,-6.9),(38.4,-6.9),(20.0,-1.0)]     # block C - Biondi, frame of C

def move(P,a,b):
    """Points of the frame a in the frame b."""
    ax,ay,aa,_=FR[a];bx_,by,ba,_=FR[b];aa,ba=math.radians(aa),math.radians(ba);o=[]
    for u,v in P:x=ax+u*math.cos(aa)-v*math.sin(aa)-bx_;y=-ay+u*math.sin(aa)+v*math.cos(aa)+by;o.append((x*math.cos(ba)+y*math.sin(ba),-x*math.sin(ba)+y*math.cos(ba)))
    return o

def folded(vall,x=lambda u:u,xd=None,dv=0.):
    """Height of the folded roof. x: end coordinate (the hall as seen in Greenways C), xd: the same for the sinking south edge."""
    xd=xd or x
    def H(u,v):
        w=v+dv;return vall+max(0,.3*(w+1),.17*(-16-x(u)),.165*(x(u)-14),min(.4*(-w-2.7),.6-.11*(xd(u)-10)+.2*(-6-w)))
    return H

def hall(M_,lod,u0,u1,v0,v1,vall,H,roof,heads,g,cut=(),glass=(),entries=(),pits=()):
    """u0..v1 walls; roof: its four corners SW SE NE NW; heads: window heads of the storeys; cut: (side,a,b) where a link stands against the
    wall; glass: (side,a,b,head) glass fronts of common rooms; entries: (side,x,head,canopy)."""
    m=Mesh();T0=vall-.45;P=[((u0,v0),(u1,v0),'S'),((u1,v0),(u1,v1),'E'),((u1,v1),(u0,v1),'N'),((u0,v1),(u0,v0),'W')]
    for p0,p1,s in P:
        L=math.dist(p0,p1);t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;X=along(s,p0);gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4)
        no=[tuple(sorted((X(a),X(b)))) for k,a,b in cut if k==s];gl=[(*sorted((X(a),X(b))),h) for k,a,b,h in glass if k==s];ops=[];sh=[]
        for i,h in enumerate(heads):
            if s in 'SN':k=round(L/2.88);w=L/k;xs=[((j+.5)*w+(.28 if (j+i)%2 else -.28),1.55 if (j*2+i)%3 else .95) for j in range(k)]
            else:xs=[(L*.5,1.9),(L*.17,1.1),(L*.84,1.1)]
            for x,w_ in xs:
                a,b=x-w_/2,x+w_/2;lo=max(h-2.15,gz(x)+.45)
                if h-lo<1.2 or any(a<q_+.65 and b>p-.3 for p,q_ in no) or any(a<q_+.65 and b>p-.6 and abs(h-k)<.5 for p,q_,k in gl) or any(k==s and abs(x-X(u))<w_/2+2.1 and abs(h-e)<.9 for k,u,e,_ in entries):continue
                ops.append(W(x,w_,lo,h,bars=(1 if w_>1.5 else 0,0),glass=GLS,frame=DK,sill=False,head=None,depth=.22));sh.append((x,w_,lo,h))
        def fn(f,L):
            f.ends=(0,L);wall(f,L,-1.9,T0,BK,ops,lod,'brick')
            n=max(1,round(L/(6 if lod else 2)));Y=[L*i/n for i in range(n+1)];hh=[H(p0[0]+t[0]*x,p0[1]+t[1]*x)-.27 for x in Y]
            for a,b,c,d in zip(Y,Y[1:],hh,hh[1:]):f.poly([(a,0,T0),(b,0,T0),(b,0,d),(a,0,c)],'brick',BK)
            for a,b,h in gl:
                z0=round(max(gz(a),gz(b))+.12,2);curtain(f,a,b,z0,h+.1,max(2,round((b-a)/1.35)),(h-.5,),DK,GLZ,y=-.05,lod=lod,seed=int(a),depth=.1)
            for k,u,h,c in entries:
                if k!=s:continue
                x=X(u);z0=round(gz(x)+.1,2)
                if not any(a<x<b for a,b,_ in gl):curtain(f,x-1.5,x+1.5,z0,h+.1,3,(z0+2.45,),DK,GLZ,y=-.05,lod=lod,seed=2,depth=.1)
                if not lod:doors(f,x,z0,2.0,min(2.4,h-z0-.1),d=.12);bx(f,x-1.6,x+1.6,0,1.6,z0-.6,z0-.02,'#a9a7a0','concrete')
                if c:canopy(f,x-2.2,x+2.2,1.9,h+.2,ZN,.18)
            if lod:return
            for j,(x,w_,lo,h) in enumerate(sh):                         # perforated screen beside the window, sun shade over it
                bx(f,x-w_/2-.52,x-w_/2-.06,.0,.06,lo,h,ZN,'metal_panel')
                if s!='N':
                    for d in (.12,.36,.6):bx(f,x-w_/2-.6,x+w_/2+.2,d,d+.17,h+.1,h+.16,ST,'metal','')
                    for e in (x-w_/2-.5,x+w_/2+.08):bx(f,e,e+.04,0,.8,h+.02,h+.1,ST,'metal')
            bx(f,0,L,0,.05,heads[0]-2.62,heads[0]-2.5,BK2,'brick')
        face(m,p0,p1,fn)
    # ---- roof: a thin folded sheet
    (a,b,c,d)=roof;n,k=(8,5) if lod else (24,9);pt=lambda i,j:tuple((a[q_]*(1-i/n)+b[q_]*i/n)*(1-j/k)+(d[q_]*(1-i/n)+c[q_]*i/n)*j/k for q_ in (0,1))
    N={(i,j):(*pt(i,j),H(*pt(i,j))) for i in range(n+1) for j in range(k+1)};dn=lambda p:(p[0],p[1],p[2]-.3)
    for i in range(n):
        for j in range(k):
            A_,B_,C_,D_=N[i,j],N[i+1,j],N[i+1,j+1],N[i,j+1]
            for T in ((A_,B_,C_),(A_,C_,D_)):
                m.poly(list(T),'roof_membrane',RF)
                if not lod and (i in(0,n-1) or j in(0,k-1)):m.poly([dn(p) for p in T[::-1]],'metal_panel',ZN)
    for i in range(n):
        for p,q_ in ((N[i,0],N[i+1,0]),(N[i+1,k],N[i,k])):m.poly([dn(p),dn(q_),q_,p],'metal_panel',ZN)
    for j in range(k):
        for p,q_ in ((N[n,j],N[n,j+1]),(N[0,j+1],N[0,j])):m.poly([dn(p),dn(q_),q_,p],'metal_panel',ZN)
    for a0,a1,b0,b1,z in pits:m.box(a0,a1,b0,b1,vall-.2,z,'metal_panel',RF,'d')
    M_.add(m,recolor={'#8a5244':BK2})

def edges(poly):
    C=list(shp.geometry.polygon.orient(Polygon(poly)).exterior.coords);return list(zip(C,C[1:]))

def bridge(m,lod,key,poly,shut,g):
    """The three-storey bridge between Greenways C and Lee; shut(mid) is True on an edge where a wall or the other half stands."""
    z=FR[key][3];o=-16.0-z;Z=[2.75+o,5.75+o,8.6+o,11.55+o];top=12.05+o;P=shp.geometry.polygon.orient(Polygon(poly))
    for a,b in edges(poly):
        if shut(((a[0]+b[0])/2,(a[1]+b[1])/2)) or math.dist(a,b)<.05:continue
        def fn(f,L):
            for i,(p,r) in enumerate(zip(Z,Z[1:])):
                curtain(f,.01,L-.01,p+.42,r,max(1,round(L/1.3)),(p+1.4,),DK,GLZ,y=0,lod=lod,seed=i*3+int(L),depth=.08);bx(f,0,L,0,.1,p,p+.42,ZN,'metal_panel','')
                if not lod:
                    for j in range(max(1,round(L/1.3))):
                        if (j+i)%3==0:x=(j+.5)*L/max(1,round(L/1.3));bx(f,x-.5,x+.5,.12,.17,p+.44,r-.02,'#969c9e','metal_panel','')
            bx(f,0,L,0,.14,Z[-1],top,ZN,'metal_panel','')
        face(m,a,b,fn)
    flat(m,P,Z[0]+.01,'metal_panel',WO,up=False);flat(m,P,top-.06,*MB)

def lowblock(m,lod,key,poly,roof,shut,g):
    """Low glass block between Greenways C and Biondi with a roof that runs on over the door of Biondi."""
    o=-16.0-FR[key][3];R=shp.geometry.polygon.orient(Polygon(roof))
    for a,b in edges(poly):
        if shut(((a[0]+b[0])/2,(a[1]+b[1])/2)) or math.dist(a,b)<.05:continue
        def fn(f,L):
            q(f,0,L,-1.9,6.1+o,.0,BK2,'brick');z0=round(max(g(*a),g(*b),g((a[0]+b[0])/2,(a[1]+b[1])/2))+.3,2);n=max(2,round(L/1.4))
            curtain(f,.15,L-.15,z0,3.0+o,n,(),DK,GLZ,y=-.05,lod=lod,seed=1,depth=.1);curtain(f,.15,L-.15,3.35+o,5.95+o,n,(4.3+o,),DK,GLZ,y=-.05,lod=lod,seed=4,depth=.1)
        face(m,a,b,fn)
    flat(m,R,6.5+o,*MB);flat(m,R,6.1+o,'metal_panel',WO,up=False)
    for a,b in edges(roof):
        if not shut(((a[0]+b[0])/2,(a[1]+b[1])/2)):m.poly([(*a,6.1+o),(*b,6.1+o),(*b,6.5+o),(*a,6.5+o)],'metal_panel',ZN)

def ground(id_,key):
    r,z=outline(id_,FR[key][:2]);return turned_ground(r,[h-FR[key][3] for h in z],FR[key][2]),{id_:seat_of(z,FR[key][3])}
