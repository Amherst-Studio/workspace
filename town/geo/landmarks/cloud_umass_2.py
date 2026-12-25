"""Helpers of the umass-2 batch (not a landmark itself): the parts of earlier batches it uses, and classical trim for the old campus buildings."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *
from cloud_apartments import crown

NAME,IDS='cloud_umass_2',[]      # so that building every file in this folder stays harmless

def along(g,p0,p1):
    """Ground height as a function of x along the wall p0-p1."""
    L=math.dist(p0,p1);return lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)

def hoodmould(f,o,color,d=.2,slot='stone'):
    """Moulded shelf on two consoles over an opening."""
    a,c,z=o['x0'],o['x1'],o['z1'];bx(f,a-.12,c+.12,0,.05,z,z+.22,color,slot,'bu')
    bx(f,a-.26,c+.26,0,d,z+.32,z+.42,color,slot,'b');bx(f,a-.2,c+.2,0,d*.7,z+.22,z+.32,color,slot,'bu')
    for x in (a-.12,c+.12):bx(f,x-.07,x+.07,0,d*.65,z-.12,z+.22,color,slot,'bu')

def balustrade(f,x0,x1,d,z0,h,color,slot='stone',step=.24,piers=(),w=.18):
    """Stone balustrade; its middle stands d metres out from the wall."""
    bx(f,x0,x1,d-w/2,d+w/2,z0,z0+.1,color,slot,'');bx(f,x0,x1,d-w/2-.02,d+w/2+.02,z0+h-.12,z0+h,color,slot,'')
    n=max(1,round((x1-x0)/step))
    for x in bays(x1-x0,n):
        x+=x0
        if any(abs(x-p)<.2 for p in piers):continue
        m_=z0+.1+(h-.22)*.38
        f.tube((x,-d,z0+.1),(x,-d,m_),.045,.075,6,slot,color,False);f.tube((x,-d,m_),(x,-d,z0+h-.12),.075,.04,6,slot,color,False)
    for p in piers:bx(f,p-.17,p+.17,d-w/2-.04,d+w/2+.04,z0,z0+h+.04,color,slot,'d')

def ionic(f,x,d,z0,z1,r,color,slot='stone'):
    """Ionic column: base, shaft, scrolls and a thin top slab."""
    bx(f,x-r*1.4,x+r*1.4,d-r*1.4,d+r*1.4,z0,z0+.12,color,slot,'d');f.tube((x,-d,z0+.12),(x,-d,z0+.26),r*1.28,r*1.08,12,slot,color,False)
    f.tube((x,-d,z0+.26),(x,-d,z1-.3),r,r*.84,12,slot,color,False)
    for s in (-1,1):f.tube((x+s*r*.95,-d-r*1.0,z1-.2),(x+s*r*.95,-d+r*1.0,z1-.2),.13,n=8,slot=slot,color=color)
    bx(f,x-r*.95,x+r*.95,d-r*.92,d+r*.92,z1-.3,z1-.08,color,slot,'');bx(f,x-r*1.3,x+r*1.3,d-r*1.15,d+r*1.15,z1-.08,z1,color,slot,'')

def modillions(m,ring,z0,z1,proj,color,step=.7,w=.2,slot='stone',skip=()):
    """Brackets under a projecting cornice, all round an outline."""
    for i in range(len(ring)):
        if i in skip:continue
        p,q_=ring[i],ring[(i+1)%len(ring)]
        def fn(f,L):
            for x in bays(L,max(1,round(L/step))):bx(f,x-w/2,x+w/2,0,proj,z0,z1,color,slot,'bu')
        face(m,p,q_,fn)

def landing(f,x,w,z,zg,d,color=STONE,rail=False):
    """Stone landing in front of a door with steps down to the ground."""
    bx(f,x-w/2,x+w/2,0,d,zg-.5,z,color,'concrete','bd')
    if z-zg>.1:stair(f,x,w,z,zg,d,rail,color)

def baserow(ops,X,g,z1,w=.95,h=.62,frame=FRAME,glass='#2f3f47'):
    """Cellar windows under the first floor wherever the ground leaves room."""
    for x in X:
        if z1-h>g(x)+.15:ops.append(W(x,w,z1-h,z1,bars=(1,0),head=None,sill=False,frame=frame,glass=glass,depth=.16))

def tileribs(m,P,zf,axis,color,step=.42,r=.055,slot='roof_slate'):
    """Raised rows of roof tiles on a plane zf(u,v) over the polygon P, running up the slope along axis 'u' or 'v'."""
    g=S.geometry.polygon.orient(Polygon(P));x0,y0,x1,y1=g.bounds;a,b,lo,hi=(x0,x1,y0,y1) if axis=='v' else (y0,y1,x0,x1)
    n=max(1,int((b-a)/step));o=(b-a-(n-1)*step)/2 if n>1 else (b-a)/2
    for i in range(n):
        t=a+o+i*step;ln=S.LineString([(t,lo-1),(t,hi+1)] if axis=='v' else [(lo-1,t),(hi+1,t)]).intersection(g)
        for s in getattr(ln,'geoms',[ln]):
            if s.is_empty or s.length<.25:continue
            c0,c1=s.coords[0],s.coords[-1];e=(r,0) if axis=='v' else (0,r);A,B=[(*c,zf(*c)) for c in (c0,c1)]
            L=lambda p,k:(p[0]-e[0]*k,p[1]-e[1]*k,p[2]);T=lambda p:(p[0],p[1],p[2]+r*1.1)
            for q_ in ([L(A,1),L(B,1),T(B),T(A)],[T(A),T(B),L(B,-1),L(A,-1)]):
                (x,y,z),(x2,y2,z2),(x3,y3,z3)=q_[0],q_[1],q_[2];N=(x2-x)*(y3-y)-(y2-y)*(x3-x);m.poly(q_ if N>0 else q_[::-1],slot,color)

def caps(m,a,b,color,r=.13,slot='roof_slate'):
    """Round ridge or hip tiles between two points."""
    m.tube(a,b,r,n=6,slot=slot,color=color,caps=True)

def tow(m,pts,d,slot,color):
    """One flat piece, turned so that it faces the direction d."""
    n=[0,0,0]
    for (a,b,c),(x,y,z) in zip(pts,pts[1:]+pts[:1]):n[0]+=(b-y)*(c+z);n[1]+=(c-z)*(a+x);n[2]+=(a-x)*(b+y)
    m.poly(pts if n[0]*d[0]+n[1]*d[1]+n[2]*d[2]>0 else pts[::-1],slot,color)

def hipdormer(m,P,hw,df,ze,zr,k,back,lod,front,slot,roof,cheek,o=.22,cheekslot='roof_slate',trim='#e6e0d0',rf=None):
    """Hip-roofed dormer. P(t,d) -> (u,v): t along the eaves, d outwards. hw half width of the front, df where the front stands, ze eaves,
    zr ridge, k slope of its front, back(z) = d where the main roof has the height z, rf(d) the main roof's height; front(f,L) draws the front wall."""
    up=(0,0,1);p=lambda t,d,z:(*P(t,d),z);O=P(0,0);w=hw+o;de=df+o;tip=de-(zr-ze)/k;out=(P(0,1)[0]-O[0],P(0,1)[1]-O[1],0);sd=(P(1,0)[0]-O[0],P(1,0)[1]-O[1],0)
    for s in (1,-1):
        S_=(s*sd[0],s*sd[1],0);tow(m,[p(s*w,de,ze),p(s*w,back(ze),ze),p(0,back(zr),zr),p(0,tip,zr)],up,slot,roof)
        tow(m,[p(s*hw,df,rf(df)),p(s*hw,back(ze-.02),ze-.02),p(s*hw,df,ze-.02)],S_,cheekslot,cheek)
        if not lod:tow(m,[p(s*w,de,ze-.16),p(s*w,back(ze-.16),ze-.16),p(s*w,back(ze),ze),p(s*w,de,ze)],S_,'wood',trim)
    tow(m,[p(-w,de,ze),p(w,de,ze),p(0,tip,zr)],up,slot,roof)
    if not lod:
        tow(m,[p(-w,de,ze-.16),p(w,de,ze-.16),p(w,de,ze),p(-w,de,ze)],out,'wood',trim);tow(m,[p(-w,de,ze-.16),p(w,de,ze-.16),p(w,df,ze-.16),p(-w,df,ze-.16)],(0,0,-1),'wood',trim)
    a,c=P(-hw,df),P(hw,df)
    if (c[0]-a[0])*(-out[1])+(c[1]-a[1])*out[0]<0:a,c=c,a
    face(m,a,c,front)

def flatwin(f,x,w,z0,z1,glass,trim,arch=False,bars=(1,2),lod=0,d=.03,slot='wood'):
    """Window set on the face of a wall that is no rectangle (gable ends): frame, glass and bars in front of the brick."""
    def shape(e):
        h,r=w/2+e,w/2+e
        if not arch:return [(x-h,z0-e),(x+h,z0-e),(x+h,z1+e),(x-h,z1+e)]
        zs=z1-w/2;return [(x-h,z0-e),(x+h,z0-e)]+[(x+r*math.cos(math.pi*i/8),zs+r*math.sin(math.pi*i/8)) for i in range(9)]
    I,O=shape(0),shape(.12);f.poly([(a,-d,b) for a,b in I],'glass',glass)
    if lod:return
    n=len(I)
    for i in range(n):
        j=(i+1)%n;a,b,c,e=O[i],O[j],I[j],I[i];f.poly([(a[0],-d-.04,a[1]),(b[0],-d-.04,b[1]),(c[0],-d-.04,c[1]),(e[0],-d-.04,e[1])],slot,trim)
        f.poly([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],-d-.04,b[1]),(a[0],-d-.04,a[1])],slot,trim)
    zt=z1-(w/2 if arch else 0)
    for i in range(1,bars[0]+1):t=x-w/2+w*i/(bars[0]+1);q(f,t-.022,t+.022,z0,zt if arch else z1,d+.02,trim,slot)
    for i in range(1,bars[1]+1):t=z0+(zt-z0)*i/(bars[1]+(0 if arch else 1));q(f,x-w/2,x+w/2,t-.022,t+.022,d+.035,trim,slot)
    bx(f,x-w/2-.2,x+w/2+.2,0,.14,z0-.24,z0-.12,trim,slot,'b')
