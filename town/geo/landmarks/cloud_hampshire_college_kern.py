"""R.W. Kern Center, Hampshire College (record ma-115070_897741). Opened 2016: NEWER THAN THE LASER SCAN, which shows only
its building site, so nothing here is measured from the scan.

MEASURED (record ring; four published photographs resected on the ring corners, which agree to a few pixels): the ring is the
 roof outline; the stone walls stand 1.9 m inside it on the north, 1.6 m on the west and east ends, 2.45 m on the south;
 floor to roof eave 12.2 m at the north-east corner, 11.2 at the inner corner, 11.6 north-west, 9.4 south-east, 9.2
 south-west; concrete bands at 0-1.07, 3.76-4.5 and 8.1-8.58 m; windows 1.2 m wide, 1.1-3.75 and 5.3-8.1 m, their places
 on the north, south and east walls; louvre panels; both name signs; the glass pavilions north (7.6 m) and south (8.1 m);
 the glass bay on the east end; where the solar panels lie. Ground heights: scan/ground-hampshire-college.txt, taken
 while the site may still have been a building site; the photographs agree with them within a few decimetres at the
 corners they show, so they are used as they stand.
FOUND (architects', college, trade press and timber suppliers' pages, sources in out/research/ma-115070_897741.md): two
 storeys, mass timber, schist cladding, cedar above, standing-seam roof with photovoltaics, curtain-wall glazing,
 rainwater cisterns.
INFERRED: the roof as one plane a wing with a small step between them; slab thickness; the plan of the south pavilion
 from two views; heights and sizes of the cisterns and of the plant.
MADE UP: every opening on the west end wall, the stone coursing, mullion spacing, door hardware, the paving at the doors,
 bike hoops, the west-side plant.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from old_campus_common import face,q,bx,shade
from mesh import Mesh
from letters import sign
from shapely.geometry import Polygon,Point,box

NAME='cloud_hampshire_college_kern';IDS=['ma-115070_897741']

RING=[(19.95,17.17),(-4.0,3.86),(-26.07,5.66),(-25.23,-11.96),(1.42,-11.47),(28.83,3.78)]
A,B,C,D,E,F=RING
# wall corners (inside the eaves), in the same order
WA,WB,WC,WD,WE,WF=(19.58,14.87),(-3.6,1.99),(-24.09,3.66),(-23.46,-9.48),(0.76,-9.03),(26.09,5.06)
PW=(10.616,-0.00827,0.13752);PE=(10.291,-0.05471,0.17358)      # roof planes z = a + bx + cy
TH=.42
def zr(P,p):return P[0]+P[1]*p[0]+P[2]*p[1]

STONES=('#4e5055','#57595e','#45474d','#5f6063','#525152','#494c52')
CON='#aca79b';CON2='#a19d92';CEDAR=('#b39058','#b7945b','#ae8b54','#b59159');SOFFIT='#a5743f';LOUVRE='#8f6436'
FR='#26282a';GL=('#2b383e','#34444b','#253136','#3b4c52');ROOF='#54585d';SEAM='#64686d';PV=('#161d2e','#1a2234','#131a29')
FASCIA='#3a3d40';PIPE='#a9adae';TANK='#b4b1a8';PAVE='#aaa69c';SIGN='#2c2c2b'

def lerp(a,b,t):return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)

# ------------------------------------------------------------ stone walls with real openings
def holes(f,L,z0,z1,color,slot,ops):
    """Wall rectangle z0..z1 minus the openings."""
    cuts=sorted({0,L,*[min(max(v,0),L) for o in ops for v in (o[0],o[1])]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        z=z0
        for o in sorted((o for o in ops if o[0]<a+.001 and o[1]>b-.001 and o[3]>z0 and o[2]<z1),key=lambda o:o[2]):
            if o[2]>z+.002:q(f,a,b,z,min(o[2],z1),0,color,slot)
            z=max(z,o[3])
        if z1>z+.002:q(f,a,b,z,z1,0,color,slot)

def window(f,x0,x1,z0,z1,lod,k=0,door=False):
    g=GL[k%4]
    if lod:q(f,x0,x1,z0,z1,.02,g,'glass');return
    dp=.22
    for x,s in ((x0,1),(x1,-1)):                                      # reveals in dark metal
        P=[(x,0,z0),(x,dp,z0),(x,dp,z1),(x,0,z1)];f.poly(P if s>0 else P[::-1],'metal',FR)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'metal',FR)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'metal','#44474a')
    q(f,x0,x1,z0,z1,-dp,g,'glass')
    for a,b in ((x0,x0+.07),(x1-.07,x1)):bx(f,a,b,-dp,-dp+.05,z0,z1,FR,'metal','b')
    for z in (z0,z1-.07):bx(f,x0+.07,x1-.07,-dp,-dp+.05,z,z+.07,FR,'metal','b')
    if door:
        bx(f,x0+.07,x1-.07,-dp,-dp+.06,z0+2.25,z0+2.33,FR,'metal','b')
        bx(f,x0+.07,x1-.07,-dp,-dp+.055,z0+.07,z0+.27,FR,'metal','b')
        bx(f,x1-.27,x1-.22,-dp+.07,-dp+.12,z0+.9,z0+1.35,PIPE,'metal','b')
        bx(f,x0+.12,x0+.55,-dp+.05,-dp+.11,z0+2.14,z0+2.2,PIPE,'metal','b')
    else:
        t=z1-.65                                                      # transom over two casements, one narrow one wide
        bx(f,x0+.07,x1-.07,-dp,-dp+.05,t-.04,t+.04,FR,'metal','b')
        m=x0+(x1-x0)*.42
        bx(f,m-.045,m+.045,-dp,-dp+.055,z0+.07,t-.04,FR,'metal','b')
        bx(f,m+.11,m+.14,-dp+.05,-dp+.09,z0+1.05,z0+1.2,PIPE,'metal','b')
        bx(f,x0-.04,x1+.04,0,.085,z0-.05,z0,'#5a5d60','metal','b')      # sill nosing

def stonework(f,L,z0,z1,ops,rng,share):
    """Courses of schist: thin stones of other tones standing a little proud."""
    z=z0
    while z<z1-.08:
        h=min(rng.choice((.09,.12,.16,.2)),z1-z);x=rng.uniform(0,.5)
        while x<L-.15:
            w=min(rng.uniform(.3,1.1),L-x-.01)
            if rng.random()<share and not any(o[0]-.08<x+w and x<o[1]+.08 and o[2]-.06<z+h and z<o[3]+.02 for o in ops):
                q(f,x,x+w,z+.008,z+h-.008,rng.choice((.008,.015,.024)),rng.choice(STONES),'stone')
            x+=w+.02
        z+=h

def band(f,x0,x1,z0,z1,lod,d=.06):
    if x1-x0<.05:return
    if lod:q(f,x0,x1,z0,z1,.02,CON,'concrete');return
    bx(f,x0,x1,0,d,z0,z1,CON,'concrete','b')
    n=max(1,round((x1-x0)/2.4))
    for i in range(1,n):
        x=x0+(x1-x0)*i/n;q(f,x-.008,x+.008,z0+.02,z1-.02,d+.007,CON2,'concrete')

def wall_edge(m,p0,p1,plane,lod,seed,span,up=(),low=(),doors=(),louvres=(),zg=-1.45,gz=0.):
    """One stone wall p0->p1. span: (s0,s1) stretch with stone (the rest is inside a glass pavilion, wood only above top).
    up, low: window centres; doors: (centre, width, z0, z1); louvres: centres."""
    def fn(f,L):
        rng=random.Random(seed);s0,s1=span[0],min(span[1],L)
        ops=[(c-.61,c+.61,5.3,8.1,False) for c in up]+[(c-.61,c+.61,1.1,3.75,False) for c in low]+[(c-w/2,c+w/2,a,b,True) for c,w,a,b in doors]
        inner=[o for o in ops if o[0]>=s0-.01 and o[1]<=s1+.01]
        g=Mesh()
        holes(g,L,zg,8.1,STONES[0],'stone',inner+[(-1,s0,-9,99),(s1,L+1,-9,99)])
        f.add(g)
        for i,o in enumerate(inner):window(f,*o[:4],lod,seed+i,o[4])
        if not lod:
            sub=Mesh();stonework(sub,s1-s0,zg,3.76,[(a-s0,b-s0,c,d) for a,b,c,d,_ in inner],rng,.42)
            stonework(sub,s1-s0,4.5,8.1,[(a-s0,b-s0,c,d) for a,b,c,d,_ in inner],rng,.22);f.add(sub,at=(s0,0,0))
        # bands, broken where a door goes through them
        for z0,z1 in ((0,1.07),(3.76,4.5),(8.1,8.58)):
            cut=sorted((o[0],o[1]) for o in inner if o[2]<z1-.02 and o[3]>z0+.02);x=s0
            for a,b in cut:band(f,x,a,z0,z1,lod);x=b
            band(f,x,s1,z0,z1,lod)
        for c in up:                                                   # cedar panel under each upper window
            if s0<c-.61 and c+.61<s1:
                if lod:q(f,c-.61,c+.61,4.5,5.3,.02,CEDAR[0],'wood')
                else:bx(f,c-.61,c+.61,0,.03,4.5,5.25,CEDAR[(seed+int(c))%4],'wood','b')
        # cedar above, up to the sloping roof
        n=max(1,round(L/(L if lod else 2.6)))
        cuts=sorted({L*i/n for i in range(n+1)}|{v for v in (s0,s1) if .05<v<L-.05})
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            base=8.58 if a>=s0-.01 and b<=s1+.01 else 7.6
            za=zr(plane,lerp(p0,p1,a/L))-TH+.02;zb=zr(plane,lerp(p0,p1,b/L))-TH+.02
            if min(za,zb)<base+.02:base=min(za,zb)-.02
            if not inner and s1<=s0:base=8.1
            col=CEDAR[(seed+i)%4]
            f.poly([(a,0,base),(b,0,base),(b,0,zb),(a,0,za)],'wood',col)
            if not lod:                                                # shadow lines of the boards
                z=base+.22
                while z<min(za,zb)-.1:
                    q(f,a,b,z,z+.012,.006,shade(col,.8),'wood');z+=.22
        for c in louvres:
            zt=zr(plane,lerp(p0,p1,c/L))-TH-.12
            if lod or zt<9:continue
            q(f,c-.6,c+.6,8.58,zt,.012,'#4a331f','wood');z=8.66
            while z<zt-.1:
                bx(f,c-.6,c+.6,.013,.07,z,z+.08,LOUVRE,'wood','b');z+=.18
            for x in (c-.63,c+.6):bx(f,x,x+.03,0,.08,8.58,zt,LOUVRE,'wood','b')
    face(m,p0,p1,fn)

# ------------------------------------------------------------ curtain walls
def curtain(m,p0,p1,z0,z1,lod,n,transoms=(1.15,3.05,3.9,4.55,6.3,7.1),shades=(),door=None,base=-.6,seed=0,posts=True):
    """Glass wall p0->p1 from z0 to z1 on a concrete kerb. door: centre of a pair of glazed doors."""
    def fn(f,L):
        if z0-base>.05:q(f,0,L,base,z0,0,CON2,'concrete')
        for i in range(1 if lod else n):
            a,b=(0,L) if lod else (L*i/n,L*(i+1)/n)
            q(f,a,b,z0,z1,0,GL[(seed+i*3)%4] if not lod else GL[0],'glass')
        if lod:
            for z in (3.9,z1-.2):q(f,0,L,z,z+.2,.02,FR,'metal')
            return
        if posts:                                                      # the glulam frame seen through the glass
            k=max(1,round(L/2.45))
            for i in range(1,k):q(f,L*i/k-.07,L*i/k+.07,z0+.05,z1-.1,.006,'#7d6242','wood')
            q(f,0,L,4.18,4.46,.011,'#72593c','wood');q(f,0,L,z1-.62,z1-.34,.011,'#72593c','wood')
        for i in range(n+1):
            x=min(max(L*i/n,.035),L-.035);bx(f,x-.032,x+.032,0,.1,z0-.007-seed*.003,z1-.003+seed*.003,FR,'metal','b')
        for z in (z0,*transoms,z1-.3):
            if z0<=z<z1-.06:bx(f,0,L,0,.075,z,z+.065,FR,'metal','b')
        bx(f,0,L,0,.13,z1-.06,z1+.14,FR,'metal','b')
        for z in shades:                                               # external blinds' boxes and sunshades
            k=max(1,round(L/3.2))
            for i in range(k):
                a,b=L*i/k+.08,L*(i+1)/k-.08
                bx(f,a,b,.1,.42,z,z+.14,'#303335','metal','')
        if door is not None:
            x0,x1=door-.98,door+.98
            q(f,x0,x1,z0,z0+2.45,.012,'#1f2b30','glass')
            for x in (x0,door,x1):bx(f,x-.055,x+.055,.015,.14,z0-.012,z0+2.45,FR,'metal','b')
            bx(f,x0-.06,x1+.06,.015,.16,z0+2.45,z0+2.6,FR,'metal','b')
            for a,b in ((x0+.055,door-.055),(door+.055,x1-.055)):
                bx(f,a,b,.015,.07,z0+.008,z0+.18,FR,'metal','b');bx(f,a,b,.015,.06,z0+1.0,z0+1.07,FR,'metal','b')
            for s in (-.2,.2):
                f.tube((door+s,-.19,z0+.75),(door+s,-.19,z0+1.45),.022,n=6,slot='metal',color=PIPE)
    face(m,p0,p1,fn)

def cap(m,pts,z,lod):
    """Flat roof of a glass pavilion."""
    m.poly([(*p,z) for p in pts],'roof_membrane','#8d8a83')

# ------------------------------------------------------------ roof
def roof(m,lod):
    for P,pts in ((PE,[A,B,E,F]),(PW,[B,C,D,E])):
        m.poly([(*p,zr(P,p)) for p in pts],'roof_seam',ROOF)
        m.poly([(*p,zr(P,p)-TH) for p in pts[::-1]],'wood',SOFFIT)
    for P,a,b in ((PE,A,B),(PW,B,C),(PW,C,D),(PW,D,E),(PE,E,F),(PE,F,A)):
        m.poly([(*a,zr(P,a)-TH),(*b,zr(P,b)-TH),(*b,zr(P,b)),(*a,zr(P,a))],'metal',FASCIA)
        if not lod:                                                    # light drip edge
            def fn(f,L,P=P,a=a,b=b):
                za,zb=zr(P,a),zr(P,b)
                f.poly([(0,-.02,za-.1),(L,-.02,zb-.1),(L,-.02,zb+.04),(0,-.02,za+.04)],'metal','#55595d')
            face(m,a,b,fn)
    # the step where the western slab rides over the eastern one
    m.poly([(*E,zr(PE,E)-TH),(*B,zr(PE,B)-TH),(*B,zr(PW,B)+.01),(*E,zr(PW,E))],'metal',FASCIA)
    if lod:return
    for P,pts,ax in ((PE,[A,B,E,F],(.874,.486)),(PW,[B,C,D,E],(.997,-.076))):    # standing seams, down the slope
        poly=Polygon(pts).buffer(-.12);nx,ny=-ax[1],ax[0]
        us=[p[0]*ax[0]+p[1]*ax[1] for p in pts];u=min(us)+.4
        while u<max(us):
            line=Polygon([(u*ax[0]+t*nx-.018*ax[0],u*ax[1]+t*ny-.018*ax[1]) for t in (-60,60)]+[(u*ax[0]+t*nx+.018*ax[0],u*ax[1]+t*ny+.018*ax[1]) for t in (60,-60)])
            g=line.intersection(poly)
            for p in getattr(g,'geoms',[g]):
                if p.is_empty or p.area<.02:continue
                c=list(p.exterior.coords)[:-1]
                if not p.exterior.is_ccw:c=c[::-1]
                m.poly([(x,y,zr(P,(x,y))+.025) for x,y in c],'metal',SEAM)
            u+=.9

def solar(m,lod):
    ax=(.874,.486);w=lambda u,v:(u*ax[0]-v*ax[1],u*ax[1]+v*ax[0])
    south=[w(*p) for p in ((0,-8),(18.5,-8),(18.5,-5.2),(15.6,-5.2),(15.6,-3.3),(9,-3.3),(9,-1.4),(0,-1.4))]
    north=[w(*p) for p in ((1,.2),(13,.2),(13,-1.6),(16.4,-1.6),(16.4,-5.4),(25.2,-5.4),(25.2,4.6),(5,4.6),(5,3.8),(1,3.8))]
    for P,pts,ax,poly in (
        (PW,[B,C,D,E],(.997,-.076),[(-25.0,-9.2),(-23.6,3.4),(-13.4,2.8),(-10.2,-9.3)]),
        (PE,[A,B,E,F],(.874,.486),south),(PE,[A,B,E,F],(.874,.486),north)):
        area=Polygon(poly).intersection(Polygon(pts).buffer(-.8))
        def pt(u,v,dz):
            x,y=u*ax[0]-v*ax[1],u*ax[1]+v*ax[0];return (x,y,zr(P,(x,y))+dz)
        if lod:
            for p in getattr(area,'geoms',[area]):
                c=list(p.simplify(.6).exterior.coords)[:-1]
                if not p.exterior.is_ccw:c=c[::-1]
                m.poly([(x,y,zr(P,(x,y))+.12) for x,y in c],'glass',PV[0])
            continue
        us=[x*ax[0]+y*ax[1] for x,y in poly];vs=[-x*ax[1]+y*ax[0] for x,y in poly]
        u=min(us);i=0
        while u<max(us):
            v=min(vs);j=0
            while v<max(vs):
                c=[(u+.02,v+.02),(u+1.02,v+.02),(u+1.02,v+1.66),(u+.02,v+1.66)]
                if area.covers(Polygon([(a*ax[0]-b*ax[1],a*ax[1]+b*ax[0]) for a,b in c])):
                    m.poly([pt(a,b,.12) for a,b in c],'glass',PV[(i*3+j)%3])
                v+=1.7;j+=1
            u+=1.04;i+=1

# ------------------------------------------------------------ small things
def cistern(m,x,y,z0,z1,r,lod):
    m.lathe([(r,z0),(r,z1-.12),(r+.06,z1-.12),(r+.06,z1),(0,z1)],10 if lod else 20,(x,y),'concrete',TANK,False)
    if lod:return
    m.tube((x-.3,y,z1),(x-.3,y,z1+.95),.28,n=10,slot='metal',color='#45494b')
    for dx,h in ((.25,1.35),(.55,.8)):
        m.tube((x+dx,y,z1),(x+dx,y,z1+h),.06,n=6,slot='metal',color=PIPE)
    m.tube((x+.25,y,z1+1.35),(x-.3,y,z1+1.35),.06,n=6,slot='metal',color=PIPE)
    m.box(x-.1,x+.5,y+.35,y+.85,z1,z1+.07,'metal','#6a6d6e','d')

def sunit(m,x,y,z,w,d,h,col,lod):
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,'metal_panel',col,'d')
    if lod:return
    m.box(x-w/2-.1,x+w/2+.1,y-d/2-.1,y+d/2+.1,z-.12,z,'concrete',CON2,'d')
    for i in range(7):
        zz=z+.15+i*(h-.3)/7
        m.box(x-w/2+.08,x+w/2-.08,y-d/2-.015,y-d/2,zz,zz+.05,'metal','#4f5456','bdu')

def build(b,lod,m,pieces):
    # ---- stone walls (s is metres from the first corner of each wall)
    wall_edge(m,WA,WB,PE,lod,1,(0,22.0),up=(3.5,6.07,8.65,11.2,13.72),low=(3.67,6.2,8.74,11.27),
              doors=((13.85,1.15,-.3,2.1),),louvres=(8.8,13.5,19.6))
    wall_edge(m,WB,WC,PW,lod,2,(8.9,99),up=(12.8,15.1,17.4),low=(12.65,17.2),doors=((14.95,1.15,.38,3.7),),louvres=(12.2,17.1))
    wall_edge(m,WC,WD,PW,lod,3,(0,99),up=(4.0,9.2),low=(4.0,),doors=((9.2,1.15,.3,2.75),),zg=-.8)
    wall_edge(m,WD,WE,PW,lod,4,(0,13.6),up=(2.62,5.38,8.13,10.86),low=(2.62,5.38,8.13,10.86),zg=-.8)
    wall_edge(m,WE,WF,PE,lod,5,(9.15,99),up=(10.1,13.3,15.85,18.4,20.95,23.5),low=(10.1,13.3,15.85,18.4,20.95,23.5))
    wall_edge(m,WF,WA,PE,lod,6,(0,99),up=(6.83,9.31),low=(3.07,6.82,9.29))
    # name on the middle band, north and south
    for p0,p1,s in ((WB,WC,17.4),(WD,WE,4.0)):
        face(m,p0,p1,lambda f,L,s=s:sign(f,'R.W. KERN CENTER',s,-.075,3.94,.38,style='serif',depth=.015,slot='metal',color=SIGN,lod=lod))

    # ---- north pavilion at the inner corner
    N0,N1,N2,N3=(.3,2.12),(-2.42,4.27),(-12.52,5.94),(-12.52,2.72)
    curtain(m,N0,N1,.4,7.5,lod,3,seed=1)
    curtain(m,N1,N2,.4,7.5,lod,9,door=2.0)
    curtain(m,N2,N3,.4,7.5,lod,3,seed=2)
    cap(m,[N0,N1,N2,N3,(-3.6,1.99)],7.55,lod)
    # ---- south pavilion: along the west wing, a splayed door face, the long box, its return
    P0,P1,P2,P3,P4=(-9.86,-9.23),(.4,-10.25),(1.7,-14.0),(10.5,-7.8),(8.72,-4.55)
    P_=(-9.86,-9.9)
    curtain(m,P0,P_,.45,8.0,lod,1,base=-1.0)
    curtain(m,P_,P1,.45,8.0,lod,9,shades=(3.75,6.45),base=-1.0,seed=1)
    curtain(m,P1,P2,.45,8.0,lod,3,door=1.55,base=-1.0,seed=2)
    curtain(m,P2,P3,.45,8.0,lod,10,shades=(3.75,6.45),base=-1.2,seed=3)
    curtain(m,P3,P4,.45,8.0,lod,3,base=-1.2)
    cap(m,[P0,P_,P1,P2,P3,P4,WE],8.05,lod)

    # ---- glass bay round the south-east corner
    ax=(.874,.486);nx=(.835,.55)                      # along the south wall; out from the end wall
    def fr(t):return (WF[0]-.55*t,WF[1]+.835*t)       # t metres along the end wall from the corner
    a0,a1=fr(-.9),fr(4.3);b0=(a0[0]+nx[0]*1.15,a0[1]+nx[1]*1.15);b1=(a1[0]+nx[0]*1.15,a1[1]+nx[1]*1.15)
    c0=(a0[0]-ax[0]*2.6,a0[1]-ax[1]*2.6)
    for p0,p1,n in ((c0,b0,4),(b0,b1,5),(b1,a1,1)):
        curtain(m,p0,p1,4.1,7.7,lod,n,transoms=(4.75,6.75),base=4.1,seed=n,posts=False)
    quad=[c0,b0,b1,a1]
    if not Polygon(quad).exterior.is_ccw:quad=quad[::-1]
    m.poly([(*p,4.1) for p in quad[::-1]],'wood',SOFFIT);cap(m,quad,7.84,lod)

    roof(m,lod);solar(m,lod)

    # ---- cisterns and pipes
    e=fr(-.2);cx,cy=e[0]+nx[0]*3.3,e[1]+nx[1]*3.3
    cistern(m,cx,cy,-1.45,-.15,1.15,lod)
    wx,wy=-22.4,-13.2;cistern(m,wx,wy,-.5,1.2,1.2,lod)
    if not lod:
        # leaders from the eaves and the overhead pipes to the tanks
        def lead(f,L):
            top=zr(PW,lerp(WD,WE,1.3/L))-TH
            f.tube((1.3,-.16,top),(1.3,-.16,3.0),.07,n=6,slot='metal',color=PIPE,caps=False)
        face(m,WD,WE,lead)
        w0=(-22.15,-9.62,3.0);m.tube(w0,(wx+.25,wy,2.55),.07,n=6,slot='metal',color=PIPE)
        s=(WF[0]-ax[0]*.5+.486*.16,WF[1]-ax[1]*.5-.874*.16)
        m.tube((*s,zr(PE,WF)-TH),(*s,2.0),.07,n=6,slot='metal',color=PIPE,caps=False)
        m.tube((*s,2.0),(cx+.25,cy,1.2),.07,n=6,slot='metal',color=PIPE)
        # weather mast on the south pavilion
        m.tube((1.6,-12.9,8.05),(1.6,-12.9,10.7),.035,n=6,slot='metal',color=PIPE)
        m.tube((1.1,-12.9,10.4),(2.1,-12.9,10.4),.025,n=5,slot='metal',color=PIPE)
        for x in (1.1,2.1):m.tube((x,-12.9,10.4),(x,-12.9,10.65),.07,n=6,slot='metal',color=FASCIA)

    # ---- plant at the west end and the fenced condensers on the north
    sunit(m,-24.9,2.2,.25,1.0,1.7,1.45,'#c3c4c0',lod)
    sunit(m,-27.4,3.6,.15,1.6,1.5,1.3,'#3f4a44',lod)
    def fence(f,L):
        for x0,x1,d0,d1 in ((15.2,21.4,1.9,2.02),(15.2,15.32,0,1.9),(21.28,21.4,0,1.9)):
            bx(f,x0,x1,d0,d1,-.9,.35,CON2,'concrete','d');bx(f,x0,x1,d0,d1,.35,1.4,CEDAR[1],'wood','d')
        if not lod:
            for i in range(5):f.tube((16.0+i*1.1,-1.0,.6),(16.0+i*1.1,-1.0,1.55),.36,n=10,slot='metal',color='#8f9394')
    face(m,WA,WB,fence)

    # ---- paving at the two doors, and what stands on it
    for pts,z in (([(-1.6,3.6),(-2.6,7.4),(-9.0,8.4),(-9.5,5.4),(-2.42,4.27)],.4),([(.4,-10.25),(1.7,-14.0),(1.2,-16.2),(-9.9,-15.4),(-9.86,-9.9)],.43)):
        g=Polygon(pts)
        c=list(g.exterior.coords)[:-1]
        if not g.exterior.is_ccw:c=c[::-1]
        m.poly([(x,y,z) for x,y in c],'concrete',PAVE)
        if not lod:
            for a,bb in zip(c,c[1:]+c[:1]):m.poly([(*a,z-.9),(*bb,z-.9),(*bb,z),(*a,z)],'concrete',CON2)
    if not lod:
        m.box(-8.2,-2.6,-14.9,-14.45,.43,.86,'stone',STONES[3],'d');m.box(-8.25,-2.55,-14.95,-14.4,.86,.94,'stone','#77787a','d')
        for i in range(5):
            x=-6.9+i*.75
            for p,r in (((x,-13.5,.43),(x,-13.5,1.25)),((x,-13.5,1.25),(x,-12.9,1.25)),((x,-12.9,1.25),(x,-12.9,.43))):
                m.tube(p,r,.028,n=5,slot='metal',color=FR,caps=False)
        m.tube((2.6,-13.9,.3),(2.6,-13.9,1.35),.3,n=10,slot='metal',color='#2d4f86')
        m.box(-4.6,-3.0,4.55,5.35,.4,.415,'metal','#474a4b','d')
        # lamps beside the doors and by the east-wing service door
        def lamp(f,x,z):
            bx(f,x-.09,x+.09,0,.14,z,z+.26,FR,'metal','b');bx(f,x-.06,x+.06,.03,.11,z-.04,z,'#eadfb4','lit_glass','u')
        face(m,WA,WB,lambda f,L:lamp(f,14.75,1.75))
        face(m,WB,WC,lambda f,L:lamp(f,16.0,2.6))
