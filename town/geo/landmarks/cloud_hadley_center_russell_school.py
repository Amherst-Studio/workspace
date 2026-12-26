"""Russell School (first Hopkins Academy), Russell Street at Middle Street, Hadley (ma-110212_899609): the brick school of 1894.

FOUND: built 1894 as Hopkins Academy, later the Russell School (town building audit and structural report of 2013, hadleyma.org,
 russellschoolassessment.pdf; russellschoolhadley.com; ahfboston.com/projects/russell-school/). Brick on a granite base, hipped slate
 roof with a flat top, wood trim, a tower over the north entrance.
SEEN (pictures of every side: the 360 degree tour of 2023 at panorambles.com/tours/russell_school/, the photographs of the audit of
 2013 and of the AHF page, a postcard): north front with two wide round-headed bays, four narrow windows and the three-storey tower
 with its arched porch, stone tablet, two double windows and three blind arches on every face; east and west sides with two tall bays
 (window, white panelled spandrel, fan-light window), a columned porch with a gridded doorway; south with three tall bays, arched
 windows, a high pair over the fire door and the rusty fire stair; bracketed white cornice; grey granite base; basement door west.
MEASURED (2015 public laser scan): roof eaves 10.15 m, slope .74, flat top 14.8 m, the roof's edges (which lie 1.1 m south of the
 record outline; walls set inside them), tower pyramid top 16.75 m, chimney 17.25 m, both porch roofs 5.7 m, the fire stair's reach.
 Openings and storey heights taken from the straight views of the tour and checked against the floor plan of the 2013 audit.
INFERRED: window heights within about .3 m, the sizes of openings seen only at a slant, the basement windows of the south side.
INVENTED: colours' exact values, bar patterns in detail, the inside of the porch ceiling, meters, vents, the lamps' shape,
 the length of the iron lattice fence.
SEAT: 0; the ground is near the floor line on the north and east and falls about 1 m to the west. No street number is modelled.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_russell_school';IDS=['ma-110212_899609'];A=1.55;SEAT={'ma-110212_899609':0.}

BRK='#ab5937';BRK2='#984a2d';BRKD='#864229';STN='#818075';STN2='#959384';STEP='#a19e8f';WHT='#dedcd2';WHT2='#cbc9bf'
SL='#777c79';DECK='#4a4644';GL=('#243038','#2c3b45','#1f2a31','#34434c');IRON='#2a2b2c';RUST='#784636';DOOR='#2b3238'

W0,E0,S0,N0=-10.05,10.15,-10.95,7.2          # brick faces
ZW,ZB=2.3,9.0                                 # top of the granite, top of the brick
EU0,EU1,EV0,EV1,ZE,SLP=-10.9,11.05,-11.8,8.0,10.15,.74
ZD=14.8
TU0,TU1,TF,TBk=-2.55,2.95,10.55,5.05         # tower walls
TC=(TU0+TU1)/2;TV=7.8;TZ=13.55               # tower roof centre, top of its brick
PF=1.55                                       # porch floors

def fx(f,x0,x1,z0,z1,d,color,slot='wood'):q(f,x0,x1,z0,z1,d,color,slot)

# ------------------------------------------------------------ brick wall with real holes
def H(c,w,z0,z1,arch=False,d=.2):return dict(c=c,w=w,z0=z0,z1=z1,arch=arch,d=d)

def top_of(h,x):
    if not h['arch']:return h['z1']
    r=h['w']/2;return h['z1']-r+math.sqrt(max(0,r*r-(x-h['c'])**2))

def arcpts(h,n=10,grow=0):
    r=h['w']/2;zs=h['z1']-r
    return [(h['c']-(r+grow)*math.cos(math.pi*i/n),zs+(r+grow)*math.sin(math.pi*i/n)) for i in range(n+1)]

def wall(f,x0,x1,z0,z1,holes,color,slot='brick',d=0,reveal=True,n=10):
    """Wall from x0 to x1, z0 to z1 (z0 may be a function of x), with rectangular or round-headed holes and their reveals."""
    lo=z0 if callable(z0) else (lambda x:z0)
    cuts={x0,x1}
    for h in holes:
        a,b=h['c']-h['w']/2,h['c']+h['w']/2
        cuts|={a,b}
        if h['arch']:cuts|={p[0] for p in arcpts(h,n)}
    if callable(z0):
        k=max(1,int((x1-x0)/2.5));cuts|={x0+(x1-x0)*i/k for i in range(k)}
    cuts=sorted(c for c in cuts if x0-1e-6<=c<=x1+1e-6)
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        za,zb=lo(a),lo(b);hs=sorted((h for h in holes if h['c']-h['w']/2<a+.002 and h['c']+h['w']/2>b-.002),key=lambda h:h['z0'])
        def piece(p,r,s,t):
            if s-p<.002 and t-r<.002:return
            P=[(a,-d,p),(b,-d,r),(b,-d,t),(a,-d,s)]
            if s-p<.002:P=P[:3]
            elif t-r<.002:P=[P[0],P[1],P[3]]
            f.poly(P,slot,color)
        for h in hs:
            ha,hb=max(za,h['z0']),max(zb,h['z0'])
            piece(za,zb,ha,hb);za,zb=top_of(h,a),top_of(h,b)
        piece(za,zb,max(z1,za),max(z1,zb))
    if not reveal:return
    for h in holes:
        a,b=h['c']-h['w']/2,h['c']+h['w']/2;D=h['d'];col=shade(color,.82);zs=h['z1']-h['w']/2 if h['arch'] else h['z1']
        f.poly([(a,-d,h['z0']),(a,D,h['z0']),(a,D,zs),(a,-d,zs)][::-1],slot,col)
        f.poly([(b,-d,h['z0']),(b,D,h['z0']),(b,D,zs),(b,-d,zs)],slot,col)
        f.poly([(a,-d,h['z0']),(b,-d,h['z0']),(b,D,h['z0']),(a,D,h['z0'])],'stone',STN2)
        T=arcpts(h,n) if h['arch'] else [(a,h['z1']),(b,h['z1'])]
        for (p,s),(r,t) in zip(T,T[1:]):f.poly([(p,-d,s),(p,D,s),(r,D,t),(r,-d,t)],slot,col)

def ring(f,h,t0,t1,d,color,slot='brick',n=8,side=True):
    """Raised band round the head of an arch: between radius r+t0 and r+t1, d proud."""
    A_=arcpts(h,n,t0);B_=arcpts(h,n,t1)
    for i in range(n):
        a,b,c,e=A_[i],A_[i+1],B_[i+1],B_[i]
        f.poly([(a[0],-d,a[1]),(b[0],-d,b[1]),(c[0],-d,c[1]),(e[0],-d,e[1])][::-1],slot,color)
        f.poly([(e[0],-d,e[1]),(c[0],-d,c[1]),(c[0],0,c[1]),(e[0],0,e[1])][::-1],slot,shade(color,.85))
        if side and t1-t0>.2:f.poly([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],-d,b[1]),(a[0],-d,a[1])][::-1],slot,shade(color,.75))

def hood(f,h,color=BRK2):
    """The two brick orders over a round-headed bay, with their springing blocks."""
    ring(f,h,.03,.26,.05,color);ring(f,h,.30,.46,.1,shade(color,.93),side=False)
    zs=h['z1']-h['w']/2
    for s in (-1,1):
        x=h['c']+s*(h['w']/2+.26)
        bx(f,x-.25,x+.25,0,.13,zs-.2,zs,BRK2,'brick','b')

# ------------------------------------------------------------ windows
def glass(f,h,a,b,z0,z1,D,k=0):
    if not h['arch']:fx(f,a,b,z0,z1,-D,GL[k%4],'glass')

def frame(f,a,b,z0,z1,D,t=.07,color=WHT,sill=True):
    bx(f,a,a+t,-D,-D+.08,z0,z1,color,'wood','bldu');bx(f,b-t,b,-D,-D+.08,z0,z1,color,'wood','brdu')
    bx(f,a+t,b-t,-D,-D+.077,z1-t,z1,color,'wood','blr')
    if sill:bx(f,a+t,b-t,-D,-D+.095,z0,z0+t*1.2,color,'wood','blr')

def sash(f,a,b,z0,z1,D,cols=3,rows=2,color=WHT,k=0):
    """One double-hung window: small panes above, two large lights below."""
    a+=.012;b-=.012;z0+=.012;z1-=.012
    fx(f,a,b,z0,z1,-D,GL[k%4],'glass')
    frame(f,a,b,z0,z1,D,.065)
    zm=z0+(z1-z0)*.5
    bx(f,a+.065,b-.065,-D,-D+.055,zm-.035,zm+.035,color,'wood','blr')
    for i in range(1,cols):
        x=a+(b-a)*i/cols;fx(f,x-.012,x+.012,zm+.035,z1-.065,-D+.018,color)
    for j in range(1,rows):
        z=zm+(z1-zm)*j/rows;fx(f,a+.065,b-.065,z-.012,z+.012,-D+.02,color)
    x=(a+b)/2;fx(f,x-.012,x+.012,z0+.08,zm-.035,-D+.018,color)

def lights(f,c,w,z0,z1,D,n,k=0,**kw):
    """n double-hung windows side by side."""
    for i in range(n):
        a=c-w/2+w*i/n;sash(f,a,a+w/n,z0,z1,D,k=k+i,**kw)

def fanhead(f,h,D,kind,k=0):
    """The half round above the springing: sunburst (sides) or straight grid (front)."""
    r=h['w']/2;c=h['c'];zs=h['z1']-r
    P=arcpts(h,10);f.poly([(c+r,D,zs)]+[(x,D,z) for x,z in P[::-1][1:]],'glass',GL[k%4])
    for i in range(10):
        a=arcpts(h,10,-.09);b=arcpts(h,10,0)
        f.poly([(a[i][0],D-.07,a[i][1]),(a[i+1][0],D-.07,a[i+1][1]),(b[i+1][0],D-.07,b[i+1][1]),(b[i][0],D-.07,b[i][1])][::-1],'wood',WHT)
        f.poly([(a[i][0],D,a[i][1]),(a[i+1][0],D,a[i+1][1]),(a[i+1][0],D-.07,a[i+1][1]),(a[i][0],D-.07,a[i][1])],'wood',WHT2)
    bx(f,c-r+.012,c+r-.012,-D,-D+.09,zs-.06,zs+.07,WHT,'wood','b')
    def spoke(x0,z0,x1,z1,t,d):
        L=math.hypot(x1-x0,z1-z0) or 1;px,pz=-(z1-z0)/L*t,(x1-x0)/L*t
        f.poly([(x0-px,d,z0-pz),(x1-px,d,z1-pz),(x1+px,d,z1+pz),(x0+px,d,z0+pz)],'wood',WHT)
    if kind=='fan':
        for i in range(1,10):
            t=math.pi*i/10;spoke(c-math.cos(t)*r*.3,zs+.06+math.sin(t)*r*.3,c-math.cos(t)*(r-.08),zs+math.sin(t)*(r-.08),.012,D-.018-.0005*(i%2))
        for rr in (.3,.68):
            for i in range(8):
                a,b=math.pi*i/8,math.pi*(i+1)/8
                spoke(c-math.cos(a)*r*rr,zs+.05+math.sin(a)*r*rr,c-math.cos(b)*r*rr,zs+.05+math.sin(b)*r*rr,.014,D-.03)
    else:
        for i in range(1,8):
            x=c-r+2*r*i/8;thick=.035 if i in(3,5) else .012
            x=c-r/3 if i==3 else c+r/3 if i==5 else x
            zt=zs+math.sqrt(max(0,r*r-(x-c)**2))-.08
            if zt>zs+.1:fx(f,x-thick,x+thick,zs+.07,zt,-D+.025+(.008 if thick>.02 else 0),WHT)
        for z in (zs+r*.36,zs+r*.68):
            hw=math.sqrt(r*r-(z-zs)**2)-.09;fx(f,c-hw,c+hw,z-.012,z+.012,-D+.018,WHT)

def panels(f,a,b,z0,z1,D,n=2):
    """White boarded spandrel with raised panels and a moulded course with small blocks at its head."""
    d=-D+.06;fx(f,a,b,z0,z1,d,WHT)
    bx(f,a,b,d,d+.1,z1-.14,z1,WHT,'wood','blr');bx(f,a,b,d,d+.075,z0,z0+.1,WHT,'wood','blr')
    k=max(1,int((b-a)/.5))
    for i in range(k):
        x=a+(b-a)*(i+.25)/k;bx(f,x,x+(b-a)/k*.5,d,d+.07,z1-.23,z1-.14,WHT2,'wood','bu')
    mid=(z0+.1+z1-.3)/2
    for zz0,zz1 in ((z0+.2,mid-.08),(mid+.08,z1-.34)):
        if zz1-zz0<.15:continue
        for i in range(n):
            x0=a+(b-a)*i/n+.12;x1=a+(b-a)*(i+1)/n-.12
            for p,r,s,t in ((x0,x1,zz0,zz0+.035),(x0,x1,zz1-.035,zz1),(x0,x0+.035,zz0+.035,zz1-.035),(x1-.035,x1,zz0+.035,zz1-.035)):
                bx(f,p,r,d,d+.022,s,t,WHT2,'wood','b')

def archwindow(f,h,n,kind,k=0):
    """Round-headed window filling hole h: n double-hung below the springing and the head above."""
    r=h['w']/2;zs=h['z1']-r;D=h['d']
    if zs>h['z0']+.1:lights(f,h['c'],h['w'],h['z0'],zs-.05,D,n,k,cols=3,rows=2)
    fanhead(f,h,D,kind,k)

def stonesill(f,c,w,z,d=.09,color=STN2):
    bx(f,c-w/2-.1,c+w/2+.1,0,d,z-.17,z,color,'stone','b')

def lintel(f,c,w,z,color=STN2,h=.3):
    bx(f,c-w/2-.14,c+w/2+.14,0,.07,z,z+h,color,'stone','b')

def flatwin(f,c,w,z0,z1,D,n,k=0,sillc=True):
    lights(f,c,w,z0,z1,D,n,k)
    if sillc:stonesill(f,c,w,z0)

def soldier(f,c,w,z,h=.36):
    """Brick flat arch over a square window: upright bricks, slightly proud."""
    k=int((w+.2)/.13)
    for i in range(k):
        x=c-w/2-.1+(w+.2)*i/k;fx(f,x+.01,x+(w+.2)/k-.01,z+.005,z+h,.012+.002*(i%2),BRK2,'brick')

# ------------------------------------------------------------ bays
def baysspec(c,w,gz0,gz1,uz0,top,gwn=2,kind='fan',small=False):
    """A tall bay: one brick recess from the ground-floor sill to the arch head."""
    return dict(H(c,w,gz0,top,True),kind=kind,gz1=gz1,uz0=uz0,gwn=gwn,small=small)

def tallbay(f,h,lod,k=0):
    c,w,D=h['c'],h['w'],h['d'];a,b=c-w/2,c+w/2
    if h['small']:                                   # three little windows between two panelled fields
        panels(f,a,b,h['z0'],3.2,D,3);lights(f,c,w,3.25,4.02,D,3,k,cols=2,rows=2)
        bx(f,a,b,-D,-D+.1,3.14,3.25,WHT,'wood','blr');panels(f,a,b,4.07,h['uz0'],D,3);bx(f,a,b,-D,-D+.09,4.02,4.07,WHT,'wood','blr')
    else:
        lights(f,c,w,h['z0'],h['gz1'],D,h['gwn'],k,cols=3,rows=3)
        panels(f,a,b,h['gz1'],h['uz0'],D,2 if w<2.4 else 3)
    u=dict(h,z0=h['uz0'])
    archwindow(f,u,h['gwn'] if h['kind']=='grid' else 2,h['kind'],k+1)
    hood(f,h)

def stonebase(f,x0,x1,L,holes,g,p0,p1,zt=ZW,proud=.2):
    """Granite below the brick: rock-faced courses, a dressed water table, sunk windows."""
    zlo=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)-.3
    hs=[dict(h,d=.14) for h in holes]
    wall(f,x0,x1,zlo,zt-.16,hs,STN,'stone',d=proud,reveal=False)
    for h in hs:
        a,b=h['c']-h['w']/2,h['c']+h['w']/2;col=shade(STN,.85)
        f.poly([(a,-proud,h['z0']),(a,h['d'],h['z0']),(a,h['d'],h['z1']),(a,-proud,h['z1'])][::-1],'stone',col)
        f.poly([(b,-proud,h['z0']),(b,h['d'],h['z0']),(b,h['d'],h['z1']),(b,-proud,h['z1'])],'stone',col)
        f.poly([(a,-proud,h['z0']),(b,-proud,h['z0']),(b,h['d'],h['z0']),(a,h['d'],h['z0'])],'stone',STN2)
        f.poly([(a,-proud,h['z1']),(a,h['d'],h['z1']),(b,h['d'],h['z1']),(b,-proud,h['z1'])],'stone',col)
    # rock-faced blocks, a little out of the face, in courses
    z=zt-.16;row=0
    while z>-1.5:
        hh=.36 if row%2 else .42;z0=z-hh;x=x0+(.25 if row%2 else .05)+(row*.37)%.5;i=0
        while x<x1-.3:
            bw=1.25+((i*7+row*3)%5)*.32;e=min(x+bw,x1-.02)
            if z0>max(zlo(x),zlo(e))+.3 and not any(h['c']-h['w']/2-.05<e and h['c']+h['w']/2+.05>x and h['z0']-.05<z and h['z1']+.05>z0 for h in holes):
                col=shade(STN,(.9,1.0,1.08,.95,1.12)[(i*3+row)%5])
                bx(f,x+.015,e-.015,proud,proud+.025+((i+row)%3)*.008,z0+.015,z-.015,col,'stone','b')
            x+=bw;i+=1
        z=z0;row+=1
    d1=proud+.07;e0=x0<0;e1=x1>L;a,b=(0 if e0 else x0),(L if e1 else x1);p,r=a-d1*e0,b+d1*e1;z0=zt-.16
    f.poly([(p,-d1,z0),(r,-d1,z0),(r,-d1,zt),(p,-d1,zt)],'stone',STN2)
    f.poly([(p,-d1,zt),(r,-d1,zt),(b,0,zt),(a,0,zt)],'stone',STN2)
    f.poly([(p,-d1,z0),(a,0,z0),(b,0,z0),(r,-d1,z0)],'stone',STN2)
    for x,out,end in ((a,p,not e0),(b,r,not e1)):
        if end:
            P=[(x,0,z0),(x,-d1,z0),(x,-d1,zt),(x,0,zt)];f.poly(P if x==a else P[::-1],'stone',STN2)

def cornice(f,x0,x1,lod,ext0=0,ext1=0,z=ZB,ov=.85,top=ZE):
    """White frieze, dentils, scrolled brackets and the deep boarded eave. ext: how far the ends run past the wall (mitres)."""
    a,b=x0,x1;h=top-z
    fx(f,a,b,z,z+h*.44,.05,WHT)
    if lod:
        f.poly([(a,-.05,z+h*.44),(b,-.05,z+h*.44),(b+ext1,-ov,top-.2),(a-ext0,-ov,top-.2)],'wood',WHT2)
        f.poly([(a-ext0,-ov,top-.2),(b+ext1,-ov,top-.2),(b+ext1,-ov,top),(a-ext0,-ov,top)],'wood',WHT);return
    bx(f,a,b,0,.085,z-.04,z+.06,WHT,'wood','b')
    y=z+h*.44
    def slab(d0,d1,s,t,color):
        e0=d1/ov*ext0;e1=d1/ov*ext1
        f.poly([(a-e0,-d1,s),(b+e1,-d1,s),(b+e1,-d1,t),(a-e0,-d1,t)],'wood',color)
        f.poly([(a-d0/ov*ext0,-d0,s),(b+d0/ov*ext1,-d0,s),(b+e1,-d1,s),(a-e0,-d1,s)][::-1],'wood',shade(color,.93))
        f.poly([(a-e0,-d1,t),(b+e1,-d1,t),(b+d0/ov*ext1,-d0,t),(a-d0/ov*ext0,-d0,t)][::-1],'wood',color)
    slab(.05,.12,y,y+.09,WHT)
    k=max(1,int((b-a)/.46))
    for i in range(k):
        x=a+(b-a)*(i+.25)/k;bx(f,x,x+.18,.05,.17,y+.09,y+.2,WHT,'wood','bud')
    slab(.05,.2,y+.2,y+.28,WHT)
    slab(.05,ov-.07,top-.24,top-.12,WHT)
    slab(ov-.16,ov,top-.12,top,WHT2)
    k=max(1,round((b-a)/.8))
    for i in range(k+1):
        x=a+.1+(b-a-.2)*i/k
        bx(f,x-.075,x+.075,.05,ov-.2,top-.45,top-.24,WHT,'wood','bu')

# ------------------------------------------------------------ porches
def column(m,u,v,z0,z1,r=.15):
    m.box(u-r*1.4,u+r*1.4,v-r*1.4,v+r*1.4,z0,z0+.09,'wood',WHT,'d')
    m.lathe([(r*1.3,z0+.09),(r*1.3,z0+.16),(r*1.05,z0+.22),(r,z0+.9),(r*.84,z1-.26),(r*.95,z1-.2)],7,(u,v),'paint',WHT)
    for s in (-1,1):
        m.tube((u+s*r*.95,v-r*1.15,z1-.14),(u+s*r*.95,v+r*1.15,z1-.14),.075,n=5,slot='paint',color=WHT)
    m.box(u-r*1.35,u+r*1.35,v-r*1.35,v+r*1.35,z1-.08,z1,'wood',WHT,'u')

def stair(m,o,dirv,width,z0,z1,g,run=.3,rails=True):
    """Granite steps from the floor z1 down to the ground, starting at o (middle of the top edge) toward dirv."""
    dx,dy=dirv;sx,sy=-dy,dx;n=max(1,math.ceil((z1-g)/.19));rise=(z1-g)/n;w=width/2
    for i in range(n-1):
        t0,t1=i*run,(i+1)*run;z=z1-rise*(i+1);e=w+.05*(i%2)
        xs=sorted((o[0]+dx*t0+sx*e,o[0]+dx*t1-sx*e));ys=sorted((o[1]+dy*t0+sy*e,o[1]+dy*t1-sy*e))
        m.box(*xs,*ys,g-.35,z-.05,'stone',shade(STN,1.05),'du')
        m.box(*xs,*ys,z-.05,z,'stone',shade(STEP,.97+.04*(i%2)),'d')
    if not rails:return
    L=(n-1)*run
    for s in (-1,1):
        P=lambda t,z:(o[0]+dx*t+sx*s*(w-.12),o[1]+dy*t+sy*s*(w-.12),z)
        zt=lambda t:z1-rise*(t/run)
        for t in [0.05]+[run*i+run*.5 for i in range(1,n-1,2)]+[L-.05]:
            zz=z1-rise*min(n-1,int(t/run)+1)
            m.tube(P(t,zz),P(t,zt(t)+.9),.022,n=5,slot='metal',color=IRON,caps=False)
        for dz in (.9,.2):m.tube(P(0,zt(0)+dz),P(L,zt(L)+dz),.028,n=5,slot='metal',color=IRON)

def porch(m,lod,g,side,v0,v1,wallu):
    """Columned porch on the east (side 1) or west (side -1): granite base and piers, Ionic columns, flat bracketed roof at 5.7 m."""
    s=side;out=wallu+s*2.6;vc=(v0+v1)/2
    U=lambda a,b:sorted((a,b))
    x0,x1=U(wallu+s*.2,out-s*.45);gz=min(g(out,v0),g(out,v1),g(wallu,v0))-.3
    m.box(x0,x1,v0+.3,v1-.3,gz,PF-.1,'stone',STN,'d');m.box(x0,x1,v0+.3,v1-.3,PF-.1,PF,'concrete',STEP,'d')
    for vv in (v0+.3,v1-.95):
        p,r=U(out-s*.75,out-s*.05)
        m.box(p,r,vv+.02,vv+.63,gz,2.28,'stone',STN,'du' if not lod else 'd')
        if not lod:m.box(p-.06,r+.06,vv-.06,vv+.71,2.28,2.42,'stone',STN2,'')
    cu=out-s*.4
    for vv,inw in ((v0+.62,1),(v1-.62,-1)):
        if lod:
            m.box(cu-.15,cu+.15,vv-.15,vv+.15,2.42,4.8,'paint',WHT,'du');continue
        for du,dv in ((0,0),(0,inw*.48)):
            column(m,cu+du,vv+dv,2.42 if dv==0 else 2.42,4.8)
        column(m,wallu+s*.3,vv+inw*.02,PF,4.8,.14)
    p,r=U(wallu,out)
    m.box(p,r,v0+.3,v1-.3,4.8,5.35,'wood',WHT,'u' if not lod else '')
    if lod:return
    p,r=U(wallu,out+s*.3)
    m.box(p,r,v0,v1,5.47,5.62,'wood',WHT,'');p2,r2=U(wallu,out+s*.34)
    m.box(p2,r2,v0-.04,v1+.04,5.62,5.7,'wood',WHT2,'');m.box(min(p,r)+.05,max(p,r)-.05,v0+.05,v1-.05,5.7,5.72,'roof_membrane',DECK,'d')
    k=int((v1-v0)/.22)
    for i in range(k):
        vv=v0+.2+(v1-v0-.4)*i/k;a_,b_=U(out,out+s*.09);m.box(a_,b_,vv,vv+.11,5.36,5.469,'wood',WHT,'u')
    for vv in (v0+.3,v1-.3):
        k=int(2.4/.22)
        for i in range(k):
            a_,b_=U(wallu+s*(.2+i*.22),wallu+s*(.31+i*.22));y0,y1=sorted((vv,vv+(-.09 if vv<vc else .09)));m.box(a_,b_,y0,y1,5.36,5.469,'wood',WHT,'u')
    # hanging lamp
    lu=wallu+s*1.3;m.tube((lu,vc,4.8),(lu,vc,4.25),.012,n=5,slot='metal',color=IRON,caps=False)
    m.lathe([(0,3.9),(.11,3.95),(.15,4.2),(.2,4.24),(.04,4.34)],6,(lu,vc),'metal',IRON,False)

def doorway(f,c,z0,lod,w=3.3,top=4.7):
    """White entrance: double glazed doors, gridded side lights and top light (in a recess of depth .2 already cut)."""
    D=.2;a,b=c-w/2,c+w/2;dz=z0+2.25
    fx(f,a,b,z0,top,-D,WHT)
    if lod:fx(f,c-.85,c+.85,z0,dz,-D+.02,DOOR,'glass');return
    def grid(x0,x1,s,t,nx,nz):
        fx(f,x0,x1,s,t,-D+.015,GL[2],'glass')
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx;fx(f,x-.018,x+.018,s,t,-D+.028,WHT)
        for j in range(nz+1):
            z=s+(t-s)*j/nz;fx(f,x0,x1,z-.018,z+.018,-D+.04,WHT)
    for p,r in ((a+.12,c-.98),(c+.98,b-.12)):
        grid(p,r,z0+.85,dz,4,7)
        bx(f,p+.08,r-.08,-D,-D+.035,z0+.15,z0+.68,WHT2,'wood','b')
    grid(a+.12,c-.98,dz+.12,top-.12,4,3);grid(c-.86,c+.86,dz+.12,top-.12,9,3);grid(c+.98,b-.12,dz+.12,top-.12,4,3)
    for p,r in ((c-.86,c-.01),(c+.01,c+.86)):
        fx(f,p+.09,r-.09,z0+.14,dz-.1,-D+.02,GL[0],'glass')
        for x0_,x1_,s,t in ((p,p+.08,z0,dz-.01),(r-.08,r,z0,dz-.01),(p+.08,r-.08,z0,z0+.14),(p+.08,r-.08,dz-.09,dz-.01),(p+.08,r-.08,z0+1.0,z0+1.05)):
            bx(f,x0_,x1_,-D,-D+.06,s,t,'#b9bdbc','metal','b')
    for x in (c-.17,c+.11):bx(f,x,x+.06,-D+.06,-D+.11,z0+.9,z0+1.3,IRON,'metal','')
    for x in (a+.012,b-.112,c-.98,c+.88):bx(f,x,x+.1,-D,-D+.09,z0,top-.01,WHT,'wood','b')
    bx(f,a+.1,b-.1,-D,-D+.075,dz,dz+.1,WHT,'wood','blr')
    bx(f,a+.012,b-.012,-D,0.05,z0-.12,z0+.012,STN2,'stone','b')

# ------------------------------------------------------------ the model
def draw(m,bb,lod,pieces):
    ringp=uv(bb['ring'],A);g=ground(IDS[0],ringp,0.)
    def side(p0,p1,holes,bays_,bholes,extra=None,doors=(),ext=(1,1),corn=True):
        L=math.dist(p0,p1)
        def fn(f,L):
            zb=ZW
            if lod:
                stonebase_lod(f,L,p0,p1,ext)
                fx(f,0,L,ZW,ZB,0,BRK,'brick')
                for h in holes+bays_:
                    fx(f,h['c']-h['w']/2,h['c']+h['w']/2,h['z0'],h['z1'] if not h['arch'] else h['z1']-h['w']*.12,.03,GL[1],'glass')
                for h in bholes:fx(f,h['c']-h['w']/2,h['c']+h['w']/2,h['z0'],h['z1'],.24,GL[2],'glass')
                if corn:cornice(f,0,L,lod,*[e*.85 for e in ext])
                return
            wall(f,0,L,ZW,ZB,holes+bays_,BRK)
            for i,h in enumerate(bays_):tallbay(f,h,lod,i)
            stonebase(f,-.2*ext[0],L+.2*ext[1],L,bholes,g,p0,p1)
            for i,h in enumerate(bholes):
                a_,b_=h['c']-h['w']/2,h['c']+h['w']/2
                if h.get('door'):
                    fx(f,a_,b_,h['z0'],h['z1'],-.14,'#b9b7ae');bx(f,a_+.15,b_-.15,-.14,-.11,h['z0']+1.0,h['z1']-.2,GL[2],'glass','b')
                    bx(f,b_-.28,b_-.2,-.11,-.07,h['z0']+1.0,h['z0']+1.12,IRON,'metal','b')
                else:
                    n=h.get('n',2)
                    for j in range(n):
                        p=a_+(b_-a_)*j/n;sash(f,p,p+(b_-a_)/n,h['z0'],h['z1'],.14,cols=3,rows=2,k=i+j)
                bx(f,a_-.2,b_+.2,.2,.28,h['z1'],min(h['z1']+.24,ZW-.17),STN2,'stone','b')
            if corn:cornice(f,0,L,lod,*[e*.85 for e in ext])
            if extra:extra(f,L)
            # weathering: splash at the foot of the granite, rain marks under some sills
            gz=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
            k=max(1,round(L/3.5));d_=.262
            for i in range(k):
                x0,x1=L*i/k+.02,L*(i+1)/k-.02;za,zb=gz(x0),gz(x1)
                ta,tb=za+.16+.07*math.sin(x0*2.1),zb+.16+.07*math.sin(x1*2.1)
                if any(h['c']-h['w']/2<x1 and h['c']+h['w']/2>x0 and h['z0']<max(ta,tb)+.02 for h in bholes):continue
                f.poly([(x0,-d_,za-.3),(x1,-d_,zb-.3),(x1,-d_,tb),(x0,-d_,ta)],'stone',shade(STN,.72))
            for i,h in enumerate((holes+bays_)[:3]):
                for j,off in enumerate((-.32,.27)):
                    x=h['c']+off*h['w'];low=h['z0']-.62-.13*((i+j)%3)
                    if h['z0']<3 or any(o is not h and abs(o['c']-x)<o['w']/2+.1 and o['z1']>low and o['z0']<h['z0']-.2 for o in holes+bays_):continue
                    fx(f,x,x+.07+.03*j,low,h['z0']-.2,.012,shade(BRK,.86),'brick')
        face(m,p0,p1,fn)
    def stonebase_lod(f,L,p0,p1,ext):
        za=g(*p0)-.3;zc=g(*p1)-.3
        x0,x1=-.2*ext[0],L+.2*ext[1]
        f.poly([(x0,-.2,za),(x1,-.2,zc),(x1,-.2,ZW),(x0,-.2,ZW)],'stone',STN)
        f.poly([(x0,-.2,ZW),(x1,-.2,ZW),(L,0,ZW),(0,0,ZW)],'stone',STN2)

    BW=lambda x,w,z0,z1,n=2,**k:dict(H(x,w,z0,z1),n=n,**k)
    # ---- east side (x = v - S0)
    X=lambda v:v-S0
    bays_=[baysspec(X(v),2.05,2.45,4.45,6.05,8.45) for v in (-8.6,-5.5)]
    pair=[H(X(-2.45),2.05,3.4,4.45),H(X(-2.45),2.05,7.3,8.35)]
    top=H(X(2.15),2.05,6.3,8.45,True);door=H(X(2.15),3.3,PF,4.7)
    def ex_e(f,L):
        for h in pair:flatwin(f,h['c'],h['w'],h['z0'],h['z1'],.2,2,1);soldier(f,h['c'],h['w'],h['z1'])
        archwindow(f,top,2,'fan',2);hood(f,top);stonesill(f,top['c'],top['w'],top['z0']);doorway(f,door['c'],PF,lod)
        bx(f,.3,.85,.02,.05,3.1,3.75,WHT,'metal','b');face_sign(f,.575,3.42)
        spout_(f,X(6.9),.1,9.3)
    side((E0,S0),(E0,N0),pair+[top,door],bays_,[BW(X(-8.6),1.75,.25,1.1),BW(X(-5.5),1.75,.25,1.1)],ex_e)
    # ---- west side (x = N0 - v)
    X=lambda v:N0-v
    bays_=[baysspec(X(v),2.05,2.45,4.45,6.05,8.45) for v in (-8.6,-5.5)]
    one=H(X(-2.3),1.9,6.2,8.4,True);top=H(X(1.65),2.05,6.3,8.45,True);door=H(X(1.65),3.3,PF,4.7)
    def ex_w(f,L):
        for h in (one,top):archwindow(f,h,2,'fan',1);hood(f,h);stonesill(f,h['c'],h['w'],h['z0'])
        doorway(f,door['c'],PF,lod);spout_(f,X(6.9),-.6,9.3)
    side((W0,N0),(W0,S0),[one,top,door],bays_,[BW(X(-8.6),1.8,-.45,1.55),BW(X(-5.5),1.8,-.45,1.55),dict(BW(X(-2.2),1.1,-.95,1.3,1),door=True),BW(X(5.9),1.0,.2,1.2,1)],ex_w)
    # ---- south (x = u - W0)
    X=lambda u:u-W0
    bays_=[baysspec(X(u),2.05,2.45,4.45,6.05,8.45) for u in (-7.9,5.15,8.15)]
    s2=H(X(-4.5),2.05,6.2,8.45,True);s2g=H(X(-4.5),2.05,2.45,4.45)
    s3=H(X(-.9),2.0,7.45,8.55);s3d=H(X(-.9),1.1,5.4,7.2);s4=H(X(2.15),2.15,6.1,8.45,True)
    def ex_s(f,L):
        for h in (s2,s4):archwindow(f,h,2,'fan',3);hood(f,h);stonesill(f,h['c'],h['w'],h['z0'])
        flatwin(f,s2g['c'],s2g['w'],s2g['z0'],s2g['z1'],.2,2,0);lintel(f,s2g['c'],s2g['w'],s2g['z1'])
        flatwin(f,s3['c'],s3['w'],s3['z0'],s3['z1'],.2,2,2);soldier(f,s3['c'],s3['w'],s3['z1'],.3)
        c=s3d['c'];fx(f,c-.55,c+.55,5.4,7.2,-.2,WHT)
        for z in (5.55,6.35):bx(f,c-.4,c+.4,-.2,-.17,z,z+.65,WHT2,'wood','b')
        bx(f,c+.28,c+.36,-.2,-.13,6.3,6.4,IRON,'metal','b')
        spout_(f,X(5.6)-1.95,-.1,5.0,WHT)
        bx(f,X(3.6),X(3.95),.2,.32,1.0,1.5,'#9a9d9c','metal','b')
    side((W0,S0),(E0,S0),[s2,s2g,s3,s3d,s4],bays_,[BW(X(-7.9),1.8,.2,1.15),BW(X(-4.5),1.8,.2,1.15),BW(X(.6),1.1,.15,1.2,1),BW(X(5.15),1.8,.2,1.15),BW(X(8.15),1.8,.2,1.15)],ex_s)
    # ---- north, east of the tower (x = E0 - u) and west of it (x = TU0 - u)
    X=lambda u:E0-u
    nb=[baysspec(X(8.0),2.8,2.4,3.75,5.45,8.4,3,'grid')]
    nar=[H(X(4.1),.9,6.45,8.45),H(X(4.1),.9,3.2,4.85)]
    def ex_n(holes,sp=None):
        def fn(f,L):
            for h in holes:flatwin(f,h['c'],h['w'],h['z0'],h['z1'],.2,1,1);soldier(f,h['c'],h['w'],h['z1'],.3)
            if sp is not None:spout_(f,sp,.0,9.3,'#3b3a38')
        return fn
    side((E0,N0),(TU1,N0),nar,nb,[BW(X(8.0),2.8,.15,1.05,3),BW(X(4.1),.85,.15,1.0,1)],ex_n(nar,X(9.75)),ext=(1,0))
    X=lambda u:TU0-u
    nb=[baysspec(X(-7.9),2.8,2.4,3.75,5.45,8.4,3,'grid',True)]
    nar=[H(X(-3.75),.9,6.45,8.45),H(X(-3.75),.9,3.2,4.85)]
    side((TU0,N0),(W0,N0),nar,nb,[BW(X(-7.9),2.8,.15,1.05,3),BW(X(-3.75),.85,.15,1.0,1)],ex_n(nar),ext=(0,1))
    tower(m,lod,g)
    roofs(m,lod)
    porch(m,lod,g,1,-1.0,5.3,E0);porch(m,lod,g,-1,-1.45,4.75,W0)
    stair(m,(E0+2.15,2.15),(1,0),3.6,0,PF,g(13.5,2.15),rails=not lod) if not lod else m.box(E0+2.15,E0+3.6,.4,3.9,-.3,.8,'stone',STEP,'d')
    stair(m,(W0-1.35,4.45),(0,1),1.7,0,PF,g(W0-1.3,6.5),run=.29,rails=not lod) if not lod else m.box(W0-2.2,W0-.5,4.45,6.6,-1.0,.6,'stone',STEP,'d')
    fire(m,lod,g);fence(m,lod,g)

def face_sign(f,x,z):
    """The small dark plate on the sign board."""
    bx(f,x-.22,x+.22,.05,.062,z-.18,z+.18,'#2f3a52','metal','b')
    for dz in (-.08,.07):bx(f,x-.16,x+.16,.062,.07,z+dz-.035,z+dz+.035,'#d8d8d4','paint','b')

def spout_(f,x,z0,z1,color='#4b4844'):
    bx(f,x-.045,x+.045,.3,.39,z0,2.35,color,'metal','')
    bx(f,x-.04,x+.04,.07,.39,2.35,2.43,color,'metal','')
    bx(f,x-.045,x+.045,.07,.16,2.43,z1,color,'metal','')

def tower(m,lod,g):
    u0,u1,vf,vb=TU0,TU1,TF,TBk
    def faces(fn,p0,p1):face(m,p0,p1,fn)
    fz=lambda f,L,x:x
    front=((u1,vf),(u0,vf));east=((u1,N0),(u1,vf));west=((u0,vf),(u0,N0));back=((u0,vb),(u1,vb))
    W_=u1-u0;Lside=vf-N0
    arch=H(W_/2,2.75,PF,4.95,True,.38)
    sarch=lambda c:H(c,1.55,2.45,4.6,True,.38)
    up=[H(W_/2-1.18,1.7,6.65,8.85),H(W_/2+1.18,1.7,6.65,8.85)]
    bel=lambda L:[H(L/2+d,.98,11.4,13.2,True,.16) for d in (-1.47,0,1.47)]
    def upper(f,L,wins,x0=0):
        for h in wins:flatwin(f,h['c'],h['w'],h['z0'],h['z1'],.2,2 if h['w']>1.3 else 1,0,False);soldier(f,h['c'],h['w'],h['z1'],.38)
        if not lod:
            bx(f,-.07,L+.07,0,.09,6.42,6.64,BRK2,'brick','b');bx(f,-.05,L+.05,0,.06,9.85,10.05,BRK2,'brick','b')
    def belfry(f,L,holes):
        for i,h in enumerate(holes):
            a,b=h['c']-h['w']/2,h['c']+h['w']/2;zs=h['z1']-h['w']/2
            fx(f,a,b,h['z0'],zs,-h['d'],WHT2)
            f.poly([(b,h['d'],zs)]+[(x,h['d'],z) for x,z in arcpts(h,10)[::-1][1:]],'wood',WHT2)
            if not lod:
                ring(f,h,.02,.2,.06,BRK2,side=False)
                for k_ in range(1,5):
                    z=h['z0']+k_*.33;bx(f,a+.02,b-.02,-h['d'],-h['d']+.02,z,z+.03,WHT,'wood','b')
        if not lod:
            for x in (L/2-2.22,L/2-.735,L/2+.735,L/2+2.22):
                bx(f,max(0,x-.25),min(L,x+.25),0,.1,12.55,12.74,BRK2,'brick','b')
            bx(f,-.09,L+.09,0,.12,11.18,11.4,STN2,'stone','b');bx(f,-.06,L+.06,0,.07,10.95,11.18,BRK2,'brick','b')
            bx(f,-.05,L+.05,0,.06,13.45,13.55,BRK2,'brick','b')
    def top(f,L):
        cornice(f,0,L,lod,.6,.6,TZ,.66,14.25)
    for (p0,p1),kind in ((front,'f'),(east,'s'),(west,'s'),(back,'b')):
        def fn(f,L,kind=kind,p0=p0):
            holes=[]
            if kind=='f':
                holes=[arch]+up+bel(L);z0=ZW
            elif kind=='s':
                c=1.75 if p0==(u1,N0) else L-1.75
                holes=[sarch(c),H(c,1.1,6.65,8.85)]+bel(L+0) if False else [sarch(c),H(c,1.1,6.65,8.85)]
                z0=ZW
            else:
                holes=bel(L);z0=9.0
            sidebel=[]
            if kind=='s':
                # the belfry of a side runs the whole width of the tower, past the main wall
                sidebel=[]
            if lod:
                fx(f,0,L,z0,ZB if kind=='s' else TZ,0,BRK,'brick')
                for h in holes:fx(f,h['c']-h['w']/2,h['c']+h['w']/2,h['z0'],h['z1'],.03,WHT2 if h['z0']>11 else '#3a2a25' if h['z0']<5 else GL[1],'glass')
            else:
                if kind=='s':
                    wall(f,0,L,z0,ZB,holes,BRK)
                else:
                    wall(f,0,L,z0,TZ,holes,BRK)
                    if kind=='f':upper(f,L,up);belfry(f,L,bel(L))
                    else:belfry(f,L,holes)
                if kind=='s':upper(f,L,[holes[1]])
            if kind=='f':
                if not lod:
                    hood(f,arch);ring(f,arch,.5,.66,.06,BRK2,side=False)
                    for x0_,x1_ in ((-.05,L/2-1.38),(L/2+1.38,L+.05)):
                        bx(f,x0_,x1_,0,.075,3.36,3.58,BRK2,'brick','b')
                    bx(f,L/2-2.12,L/2+2.12,0,.06,5.95,6.4,STN2,'stone','b')
                    bx(f,L/2-1.95,L/2+1.95,.06,.07,6.02,6.33,STN,'stone','b')
                top(f,L)
            if kind=='b':top(f,L)
        faces(fn,p0,p1)
    # upper parts of the two sides, over the whole depth of the tower
    for p0,p1 in (((u1,vb),(u1,vf)),((u0,vf),(u0,vb))):
        def fn(f,L):
            hs=bel(L)
            if lod:
                fx(f,0,L,ZB,TZ,0,BRK,'brick')
                for h in hs:fx(f,h['c']-h['w']/2,h['c']+h['w']/2,h['z0'],h['z1'],.03,WHT2,'glass')
            else:wall(f,0,L,ZB,TZ,hs,BRK);belfry(f,L,hs)
            top(f,L)
        face(m,p0,p1,fn)
    # granite corner piers of the porch, sides of the granite base
    def pier(f,L,x0,x1,p0,p1):
        za=g(*p0)-.3
        fx(f,x0,x1,za,ZW-.16,.2,STN,'stone');bx(f,x0-.02,x1+.02,0,.27,ZW-.16,ZW+.02,STN2,'stone','b')
        if not lod:
            z=ZW-.18;row=0
            while z-.4>za+.2:
                x=x0+.02;i=0
                while x<x1-.15:
                    e=min(x1-.02,x+(.62,.45,.75)[(i+row)%3])
                    bx(f,x+.012,e-.012,.2,.225+((i+row)%3)*.008,z-.39,z-.015,shade(STN,(.92,1.06,1.0)[(i*2+row)%3]),'stone','b');x=e;i+=1
                z-=.4;row+=1
    face(m,front[0],front[1],lambda f,L:(pier(f,L,-.2,1.3,*front),pier(f,L,L-1.3,L+.2,*front),
                                         bx(f,-.2,-.18,0,.19,g(*front[0])-.3,ZW-.16,STN,'stone',''),bx(f,L+.18,L+.2,0,.19,g(*front[1])-.3,ZW-.16,STN,'stone','')))
    for p0,p1 in (east,west):
        def fn(f,L,p0=p0,p1=p1):
            fx(f,0,L,g(*p0)-.3,ZW,.18,STN,'stone');bx(f,0,L-.3 if p0[0]>0 else L,.0,.25,ZW-.16,ZW,STN2,'stone','b')
        face(m,p0,p1,fn)
    # ---- inside the entrance porch
    zc=5.3;iu0,iu1,iv0,iv1=u0+.38,u1-.38,N0+.12,vf-.38
    m.box(iu0,iu1,iv0,vf+.14,g(TC,vf)-.3,PF-.012,'stone',STEP,'df' if False else 'd')
    if lod:
        m.box(iu0,iu1,iv0-.02,iv0,PF,zc,'wood',WHT,'');return
    m.poly([(iu0,iv0,zc),(iu0,iv1,zc),(iu1,iv1,zc),(iu1,iv0,zc)],'wood',WHT2)
    def back_(f,L):
        wall(f,0,L,PF,zc,[H(L/2,3.5,PF,4.75)],BRK,d=0,reveal=False)
        doorway(f,L/2,PF,lod,3.5,4.75)
    face(m,(iu1,iv0+.0),(iu0,iv0+.0),back_)
    # inner faces of the three outer walls
    face(m,(iu0,iv1),(iu1,iv1),lambda f,L:wall(f,0,L,PF,zc,[H(TC-iu0,2.75,PF,4.95,True,.0)],BRK2,reveal=False))
    for p0,p1,c in (((iu0,iv0),(iu0,iv1),None),((iu1,iv1),(iu1,iv0),None)):
        def fn(f,L,p0=p0):
            cv=N0+1.75 if p0[0]>0 else N0+Lside-(Lside-1.75)
            x=(iv1-(N0+1.75)) if p0[0]>0 else (N0+1.75-iv0)
            wall(f,0,L,PF,zc,[H(x,1.55,2.45,4.6,True,.0)],BRK2,reveal=False)
        face(m,p0,p1,fn)
    # lamp in the arch
    lv=vf-.8;m.tube((TC,lv,zc),(TC,lv,4.45),.012,n=5,slot='metal',color=IRON,caps=False)
    m.lathe([(0,4.02),(.12,4.08),(.17,4.36),(.22,4.4),(.04,4.52)],6,(TC,lv),'metal',IRON,False)
    stair(m,(TC,vf+.14),(0,1),4.2,0,PF,g(TC,12.6),run=.29,rails=True)

def roofs(m,lod):
    e=.0;U0,U1,V0,V1=EU0,EU1,EV0,EV1;d=(ZD-ZE)/SLP
    a,b,c_,dd=(U0,V0),(U1,V0),(U1,V1),(U0,V1)
    A_,B_,C_,D_=(U0+d,V0+d),(U1-d,V0+d),(U1-d,V1-d),(U0+d,V1-d)
    for p,r,R,P in ((a,b,B_,A_),(b,c_,C_,B_),(c_,dd,D_,C_),(dd,a,A_,D_)):
        m.poly([(*p,ZE),(*r,ZE),(*R,ZD),(*P,ZD)],'roof_slate',SL)
    m.poly([(*A_,ZD),(*B_,ZD),(*C_,ZD),(*D_,ZD)],'roof_membrane',DECK)
    if not lod:
        for p,r in ((A_,B_),(B_,C_),(C_,D_),(D_,A_)):m.tube((*p,ZD+.02),(*r,ZD+.02),.07,n=5,slot='metal',color='#8d8f8a')
        for p,P in ((a,A_),(b,B_),(c_,C_),(dd,D_)):m.tube((*p,ZE+.03),(*P,ZD+.03),.055,n=4,slot='metal',color='#8d8f8a',caps=False)
    # tower roof: pyramid, then the shallow lip over the cornice
    cu,cv=TC,TV
    def sq(h,z):return [(cu-h,cv-h,z),(cu+h,cv-h,z),(cu+h,cv+h,z),(cu-h,cv+h,z)]
    P=sq(3.0,14.42);Q=sq(3.45,14.27);apex=(cu,cv,16.75)
    for i in range(4):
        j=(i+1)%4;m.poly([P[i],P[j],apex],'roof_slate',SL);m.poly([Q[i],Q[j],P[j],P[i]],'roof_slate',shade(SL,.93))
        m.poly([(Q[i][0],Q[i][1],14.2),(Q[j][0],Q[j][1],14.2),Q[j],Q[i]],'metal','#4a4c4a')
        if not lod:m.tube(P[i],apex,.05,n=4,slot='metal',color='#8d8f8a',caps=False)
    m.poly(sq(3.45,14.2)[::-1],'wood',WHT2)
    if not lod:m.lathe([(.1,16.68),(.13,16.85),(.04,16.95),(.02,17.35),(0,17.36)],6,(cu,cv),'metal','#55584f')
    # chimney
    m.box(-1.0,1.5,0,1.35,ZD-.1,16.85,'brick',BRK2,'du')
    if lod:m.box(-1.15,1.65,-.15,1.5,16.85,17.25,'brick',BRKD,'d');return
    m.box(-1.08,1.58,-.08,1.43,16.85,17.02,'brick',BRKD,'');m.box(-1.15,1.65,-.15,1.5,17.02,17.2,'brick',BRK2,'');m.box(-1.03,1.53,-.03,1.38,17.2,17.25,'concrete','#7e7a74','d')
    for x in (-.55,.25,1.05):m.box(x-.22,x+.22,.45,.9,17.25,17.27,'paint','#1c1a19','d')

def fire(m,lod,g):
    """The rusty iron stair on the south wall: door landing, a flight to the east, a half landing, a flight back to the ground."""
    y0=S0-.12;hi,mid=5.35,3.55;col=RUST
    def deck(u0,u1,v0,v1,z):
        m.box(u0,u1,v0,v1,z-.09,z,'metal',col,'')
    deck(-1.55,-.2,y0-1.0,y0,hi);deck(2.85,3.9,y0-2.05,y0,mid)
    def flight(ua,za,ub,zb,v0,v1):
        n=max(2,round(abs(za-zb)/.21))
        if lod:
            m.poly([(ua,v0,za),(ub,v0,zb),(ub,v1,zb),(ua,v1,za)] if ub>ua else [(ub,v0,zb),(ua,v0,za),(ua,v1,za),(ub,v1,zb)],'metal',col);return
        for i in range(1,n):
            x=ua+(ub-ua)*(i-.5)/n;z=za+(zb-za)*i/n;m.box(x-.15,x+.15,v0+.04,v1-.04,z-.035,z,'metal',shade(col,.85),'')
        for v in (v0,v1):
            m.tube((ua,v,za-.1),(ub,v,zb-.1),.07,n=4,slot='metal',color=col,caps=False)
            m.tube((ua,v,za+.95),(ub,v,zb+.95),.03,n=4,slot='metal',color=col,caps=False)
            for i in range(0,n+1,2):
                x=ua+(ub-ua)*i/n;z=za+(zb-za)*i/n;m.tube((x,v,z),(x,v,z+.95),.013,n=3,slot='metal',color=col,caps=False)
    flight(-.2,hi,2.85,mid,y0-.95,y0-.05)
    gz=g(-1.2,S0-1.5);flight(2.85,mid,-1.6,gz+.15,y0-1.95,y0-1.05)
    posts=[(-1.5,y0-.95,hi),(-.25,y0-.95,hi),(2.9,y0-2.0,mid),(3.85,y0-2.0,mid),(2.9,y0-.1,mid),(3.85,y0-.1,mid)]
    for u,v,z in posts:m.tube((u,v,g(u,v)-.3),(u,v,z-.05),.055,n=4,slot='metal',color=col,caps=False)
    if lod:return
    def rl(a,b,z):
        L=math.dist(a,b);k=max(1,round(L/.28))
        m.tube((*a,z+.95),(*b,z+.95),.03,n=4,slot='metal',color=col,caps=False)
        for i in range(k):
            x=a[0]+(b[0]-a[0])*i/k;y=a[1]+(b[1]-a[1])*i/k;m.tube((x,y,z),(x,y,z+.95),.012,n=3,slot='metal',color=col,caps=False)
    rl((-1.55,y0-.05),(-1.55,y0-.97),hi);rl((-1.55,y0-.97),(-.25,y0-.97),hi)
    rl((3.87,y0-.05),(3.87,y0-2.02),mid);rl((3.87,y0-2.02),(2.87,y0-2.02),mid);rl((2.87,y0-.05),(3.87,y0-.05),mid)
    for u,v,z in posts[2:4]:m.tube((u,v,1.0),(u,y0-.1,z-.1),.03,n=4,slot='metal',color=col,caps=False)
    # heat pump on its stand
    m.box(.95,2.0,S0-.75,S0-.38,.65,1.55,'metal','#c9cac5','')
    m.box(1.03,1.63,S0-.765,S0-.75,.76,1.44,'metal','#6f7473','b')
    for u in (1.02,1.9):m.box(u,u+.05,S0-.72,S0-.4,g(1.5,S0-.6)-.2,.65,'metal','#c9cac5','d')
    m.tube((-3.0,S0-.1,.1),(-3.0,S0-.1,5.2),.06,n=6,slot='metal',color='#c9cac5')

def fence(m,lod,g):
    """Iron lattice rail round the sunken ground west of the front."""
    v=8.9;u0,u1=-15.6,-10.5;col='#4a3c36'
    if lod:return
    k=6;U=[u0+(u1-u0)*i/k for i in range(k+1)]
    for i,u in enumerate(U):
        z=g(u,v);m.box(u-.035,u+.035,v-.035,v+.035,z-.3,z+1.12,'metal',col,'d')
        if i<k:
            b=U[i+1];zb=g(b,v)
            for dz in (.2,1.05):m.tube((u,v,z+dz),(b,v,zb+dz),.025,n=4,slot='metal',color=col,caps=False)
            for j in range(3):
                a_,c_=u+(b-u)*j/3,u+(b-u)*(j+1)/3;za=z+(zb-z)*j/3;zc=z+(zb-z)*(j+1)/3
                m.tube((a_,v+.015,za+.2),(c_,v+.015,zc+1.05),.012,n=3,slot='metal',color=col,caps=False)
                m.tube((a_,v-.015,za+1.05),(c_,v-.015,zc+.2),.012,n=3,slot='metal',color=col,caps=False)

draw.angle=A
build=turned(draw)
