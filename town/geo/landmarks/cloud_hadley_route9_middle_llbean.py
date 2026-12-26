"""L.L.Bean at Mountain Farms, Route 9, Hadley (ma-113321_901203). Opened October 2019: NEWER THAN THE 2015 LASER SCAN,
which shows a smaller building on the spot, so no height here is from the scan.

MEASURED  Record ring (it matches the 2025 MassGIS aerial picture); places of the five roof units in that picture.
FOUND     The company's store page and local newspapers (sources in out/research/ma-113321_901203.md): dark green panel front
          with the white name in serif letters and five lamps over it, recessed glazed entrance under a flat dark canopy,
          glass above the canopy, a stone-faced pier and wood-look siding at the west corner, a canted corner wall with
          storefront glass, its own canopy and a high strip of glass, dark tiled base, dark roof edge.
INFERRED  Heights, from the proportions of one front photograph (door and letter heights): raised green front 7.6 m, other
          parapets 6.0 m (the record's height is 8.4 m; the photograph does not reach that); how far the green front runs; the windows east of it
          and on the south-west side.
MADE UP   The north-east, south-east and service sides: doors, windows, pipes; roof unit sizes; the coloured window display.
"""
import math,os,random,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from old_campus_common import face,q,bx,shade,plant
from cloud_hadley_route9_middle_safety import gwall,downpipe_
from letters import sign

NAME='cloud_hadley_route9_middle_llbean';IDS=['ma-113321_901203']
R=[(-20.18,7.76),(-21.49,-3.49),(-4.75,-30.77),(8.44,-22.68),(2.19,-12.49),(18.3,-2.61),(16.63,.11),(24.75,5.09),(11.27,27.06)]
GREEN='#44706a';JOINT='#2c4b47';WOOD='#8f6a55';STONE=('#b3a391','#a69886','#beb0a0','#988b7c','#ada08f');BASE='#4b4644'
COPE='#383a3d';FR='#2d2f31';GL=('#2a383e','#33444b','#25333a');SVC='#958d7f';ROOF='#c9c8c3';CANOPY='#3a3b3d'
FOOT=-1.3;HI=7.6;LO=6.0

def coping(f,x0,x1,z,d=.12):bx(f,x0,x1,-.28,d,z-.22,z+.02,COPE,'metal','')

def stone(f,x0,x1,z0,z1,d,lod,seed):
    q(f,x0,x1,z0,z1,d,STONE[0],'stone')
    if lod:return
    rng=random.Random(seed);z=z0
    while z<z1-.02:
        h=min(rng.choice((.08,.11,.14)),z1-z);x=x0
        while x<x1-.02:
            w=min(rng.uniform(.25,.7),x1-x)
            q(f,x+.006,x+w-.006,z+.006,z+h-.006,d+rng.choice((.012,.022,.032)),rng.choice(STONE),'stone');x+=w
        z+=h

def glazing(f,x0,x1,z0,z1,lod,d,mull=1.25,transom=None,seed=0):
    """Dark framed glass set d metres back (the hole must be in the wall)."""
    if lod:q(f,x0,x1,z0,z1,-.0 if d==0 else -d,GL[0],'glass');return
    n=max(1,round((x1-x0)/mull))
    for i in range(n):q(f,x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n,z0,z1,-d,GL[(i+seed)%3],'glass')
    for i in range(n+1):
        x=min(max(x0+(x1-x0)*i/n,x0+.035),x1-.035);bx(f,x-.035,x+.035,-d,-d+.07,z0+.07,z1-.07,FR,'metal','bdu')
    for z in (z0,z1-.07):bx(f,x0,x1,-d,-d+.075,z,z+.07,FR,'metal','b')
    if transom:bx(f,x0+.07,x1-.07,-d,-d+.06,transom,transom+.07,FR,'metal','b')
    if d>.02:
        f.poly([(x0,d,z1),(x1,d,z1),(x1,0,z1),(x0,0,z1)],'metal',FR)
        f.poly([(x0,0,z0),(x0,d,z0),(x0,d,z1),(x0,0,z1)],'metal',FR)
        f.poly([(x1,d,z0),(x1,0,z0),(x1,0,z1),(x1,d,z1)],'metal',FR)
        f.poly([(x0,0,z0),(x1,0,z0),(x1,d,z0),(x0,d,z0)],'concrete','#8f8d87')

def canopy(f,x0,x1,z0,z1,out,lod):
    bx(f,x0,x1,0,out,z0,z1,CANOPY,'metal','b')
    if lod:return
    bx(f,x0+.1,x1-.1,0,out-.1,z0-.03,z0,'#6e5138','wood','u')                 # boarded soffit
    n=max(2,round((x1-x0)/2.2))
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;bx(f,x-.09,x+.09,out*.45,out*.45+.18,z0-.05,z0-.03,'#efe2b6','lit_glass','u')

def gooseneck(f,x,z,d=0):
    f.tube((x,-d-.02,z+.22),(x,-d-.34,z+.3),.022,n=5,slot='metal',color=FR,caps=False)
    f.tube((x,-d-.34,z+.34),(x,-d-.34,z+.12),.05,.19,9,'metal','#45474a')
    if True:q(f,x-.07,x+.07,z+.14,z+.17,d+.34,'#f0e2b0','lit_glass')

def lines(f,x0,x1,z0,z1,d,holes,dz,dx,color):
    """Panel joints, broken at openings."""
    def free(a,b,c,e):return not any(a<h[1] and b>h[0] and c<h[3] and e>h[2] for h in holes)
    z=z0+dz
    while z<z1-.2:
        cuts=[x0,x1]+[v for h in holes if h[2]-.01<z<h[3]+.01 for v in h[:2] if x0<v<x1];cuts.sort()
        for a,b in zip(cuts,cuts[1:]):
            if b-a>.02 and free(a+.001,b-.001,z,z+.018):q(f,a,b,z,z+.018,d,color,'metal')
        z+=dz
    if dx:
        x=x0+dx
        while x<x1-.3:
            z=z0
            for h in sorted((h for h in holes if h[0]<x<h[1]),key=lambda h:h[2]):
                if h[2]>z+.02:q(f,x,x+.018,z,h[2],d+.002,color,'metal')
                z=max(z,h[3])
            if z1-.22>z+.02:q(f,x,x+.018,z,z1-.22,d+.002,color,'metal')
            x+=dx

def base_tiles(f,x0,x1,d,lod,gaps=()):
    t=x0
    for a,b in sorted(gaps)+[(x1,x1)]:
        if a-t>.05:
            bx(f,t,a,0,d,FOOT,.34,BASE,'stone','b')
            if not lod:
                x=t+.6
                while x<a-.1:q(f,x,x+.012,0,.34,d+.004,'#77716c','stone');x+=.6
        t=max(t,b)

def front(m,lod):
    """North-west, toward Route 9. t runs from the west corner, x (wall frame) from the east end."""
    p0,p1=R[8],R[0];L=math.dist(p0,p1)
    def fn(f,L):
        X=lambda t:L-t
        door=(X(11.3),X(7.2),0,3.2);high=(X(11.3),X(7.2),3.75,4.7);art=(X(15.6),X(13.6),.45,3.5)
        east=[(X(a+3.6),X(a),.45,3.0) for a in (19.2,25.2,31.2) if a+3.6<L-1]
        # green raised front t 2.2..18
        a,b=X(18.0),X(2.2);H=[door,high,art]
        g=type(f)();gwall(g,[(a,FOOT),(b,FOOT),(b,HI),(a,HI)],GREEN,H,'metal_panel');f.add(g,at=(0,-.16,0))
        for x,s in ((a,-1),(b,1)):                                       # its returns
            P=[(x,0,LO-.25),(x,-.16,FOOT),(x,-.16,HI),(x,.9,HI),(x,.9,LO-.25),(x,0,LO-.25)]
            quad=[(x,-.16,FOOT),(x,0,FOOT),(x,0,HI),(x,-.16,HI)]
            f.poly(quad if s>0 else quad[::-1],'metal_panel',GREEN)
            quad=[(x,0,LO-.25),(x,.9,LO-.25),(x,.9,HI),(x,0,HI)]
            f.poly(quad if s>0 else quad[::-1],'metal_panel',GREEN)
        f.poly([(b,.9,LO-.25),(a,.9,LO-.25),(a,.9,HI),(b,.9,HI)],'metal_panel',SVC)
        bx(f,a-.03,b+.03,-.93,.24,HI-.02,HI+.22,COPE,'metal','')
        if not lod:lines(f,a,b,.34,HI,.172,H,.95,2.4,JOINT)
        # west pier: stone below, siding above
        gwall(f,[(b,FOOT),(L,FOOT),(L,LO),(b,LO)],WOOD,[],'clapboard');stone(f,b+.005,L-.005,.34,4.0,.02,lod,3);coping(f,b,L,LO)
        # east stretch: siding with shop windows
        gwall(f,[(0,FOOT),(a,FOOT),(a,LO),(0,LO)],WOOD,east,'clapboard');coping(f,0,a,LO)
        stone(f,.005,1.9,.34,4.0,.02,lod,4)
        for i,(x0,x1,z0,z1) in enumerate(east):
            glazing(f,x0,x1,z0,z1,lod,.12,transom=2.45,seed=i);canopy(f,x0-.25,x1+.25,3.2,3.55,.8,lod)
        base_tiles(f,0,a,.05,lod);base_tiles(f,b,L,.05,lod)
        t=type(f)();base_tiles(t,a,b,.05,lod,[door[:2]]);f.add(t,at=(0,-.16,0))
        # entrance, set back
        e=type(f)()
        glazing(e,door[0],door[1],0,3.2,lod,.62,1.0,2.35,1)
        glazing(e,high[0],high[1],high[2],high[3],lod,.1,1.05,None,2)
        glazing(e,art[0],art[1],art[2],art[3],lod,.14,1.0,2.4,0)
        if not lod:
            c=(door[0]+door[1])/2
            for s in (-1,1):                                             # the two door leaves
                for x in (c+s*.04,c+s*.98):bx(e,x-.045,x+.045,-.62,-.53,.02,2.35,FR,'metal','bd')
                bx(e,c+s*.04-.02 if s<0 else c+.14,c-.14 if s<0 else c+.06,-.52,-.47,.9,1.4,'#8e9092','metal','')
                bx(e,min(c,c+s*.98),max(c,c+s*.98),-.62,-.55,.02,.22,FR,'metal','b')
            for i,(u,w,z0,z1,col) in enumerate(((.15,.4,.8,2.6,'#a8503c'),(.62,.34,1.2,3.0,'#c59a48'),(1.02,.4,.6,2.1,'#4c7a8c'),(1.5,.3,1.0,2.7,'#6d8a55'))):
                q(e,art[0]+u,art[0]+u+w,z0,z1,-.14+.012+i*.001,col,'paint')
        f.add(e,at=(0,-.16,0))
        c=type(f)();canopy(c,X(11.9),X(6.95),3.24,3.7,1.35,lod);f.add(c,at=(0,-.16,0))
        # the name and its lamps
        s=type(f)();sign(s,'L.L.Bean',X(4.6),0,3.65,.78,0,.07,'paint','#e4e2da',style='serif',lod=lod)
        if not lod:
            for i in range(5):gooseneck(s,X(2.9+i*.85),4.72)
            gooseneck(s,X(1.0),4.35,-.14)
            downpipe_(s,X(6.75),3.3,0)
        f.add(s,at=(0,-.16,0))
        if not lod:
            for t in (12.3,):bx(f,X(t)-.08,X(t)+.08,.17,.2,1.1,1.3,'#c9c6bd','metal','b')
    face(m,p0,p1,fn)

def canted(m,lod):
    p0,p1=R[0],R[1]
    def fn(f,L):
        a,b=.9,L-1.0
        holes=[(a,b,.45,2.8),(a,b,3.3,3.95)]
        gwall(f,[(0,FOOT),(L,FOOT),(L,LO),(0,LO)],WOOD,holes,'clapboard');coping(f,0,L,LO)
        glazing(f,a,b,.45,2.8,lod,.12,1.15,None,1);glazing(f,a,b,3.3,3.95,lod,.08,1.15,None,0)
        canopy(f,a-.4,b+.4,2.86,3.22,.9,lod);base_tiles(f,0,L,.05,lod)
        if not lod:
            for x in (.35,L-.35):downpipe_(f,x,2.9,.2)
    face(m,p0,p1,fn)

def side(m,i,lod,wins=(),doors=(),piers=(),color=WOOD,slot='clapboard',canopies=True,pipes=()):
    p0,p1=R[i],R[(i+1)%len(R)]
    def fn(f,L):
        holes=[(x,x+w,.45,3.0) for x,w in wins]+[(x,x+w,0,z) for x,w,z in doors]
        gwall(f,[(0,FOOT),(L,FOOT),(L,LO),(0,LO)],color,holes,slot);coping(f,0,L,LO)
        for k,(x,w) in enumerate(wins):
            glazing(f,x,x+w,.45,3.0,lod,.12,1.2,2.45,k)
            if canopies:canopy(f,x-.25,x+w+.25,3.2,3.55,.8,lod)
        for x,w,z in doors:
            if lod:q(f,x,x+w,0,z,-.06,'#6b6d6c','metal');continue
            d=.14
            f.poly([(x,d,z),(x+w,d,z),(x+w,0,z),(x,0,z)],'metal',FR)
            f.poly([(x,0,0),(x,d,0),(x,d,z),(x,0,z)],'metal',FR);f.poly([(x+w,d,0),(x+w,0,0),(x+w,0,z),(x+w,d,z)],'metal',FR)
            q(f,x,x+w,0,z,-d,'#6b6d6c','metal')
            if w>2:
                h=.4
                while h<z-.1:q(f,x+.05,x+w-.05,h,h+.025,-d+.01,'#505252','metal');h+=.4
            else:bx(f,x+w-.2,x+w-.14,-d,-d+.07,1.0,1.2,'#9a9c9c','metal','b')
        for x,w in piers:stone(f,x,x+w,.34,4.0,.02,lod,int(x*7)+i)
        base_tiles(f,0,L,.05,lod,[(x,x+w) for x,w,z in doors])
        if not lod:
            if slot=='metal_panel':lines(f,0,L,.34,LO,.004,holes,1.0,2.6,'#6f695e')
            for x in pipes:downpipe_(f,x,LO-.3,.2)
    face(m,p0,p1,fn)

def build(b,lod,m,pieces):
    front(m,lod);canted(m,lod)
    side(m,1,lod,wins=((1.2,4.8),(9.0,3.6),(18.6,3.6),(25.8,4.8)),piers=((6.6,1.9),(15.0,2.1),(29.9,2.0)),pipes=(.3,23.4))
    side(m,2,lod,doors=((3.0,1.0,2.3),),pipes=(.4,))
    for i,doors in ((3,()),(4,((10.5,2.8,3.2),(14.2,1.0,2.3))),(5,()),(6,((3.4,1.0,2.3),))):
        side(m,i,lod,doors=doors,color=SVC,slot='metal_panel',pipes=(.4,) if i==4 else ())
    side(m,7,lod,wins=((2.4,3.6),(16.5,3.6)),doors=((11.0,1.0,2.3),),piers=((.01,1.8),(23.9,1.85)),canopies=False,pipes=(9.0,))
    # flat roof, a little below the parapets
    m.poly([(x,y,5.35) for x,y in R],'roof_membrane',ROOF)
    for i in range(len(R)):                                              # inner face of the parapet
        p,r=R[i],R[(i+1)%len(R)];ux,uy=r[0]-p[0],r[1]-p[1];l=math.hypot(ux,uy);nx,ny=-uy/l*.26,ux/l*.26
        m.poly([(r[0]+nx,r[1]+ny,5.34),(p[0]+nx,p[1]+ny,5.34),(p[0]+nx,p[1]+ny,5.8),(r[0]+nx,r[1]+ny,5.8)],'metal',SVC)
    for k,(x,y) in enumerate(((-13.2,-1.1),(6.7,12.2),(4.8,-5.1),(-2.9,-16.5),(-8.5,-8.0))):
        if k<4:plant(m,x,y,5.35,3.0,2.2,1.15,lod)
    if not lod:
        for x,y in ((10.0,4.0),(-6.0,3.0),(0,-20.0)):m.tube((x,y,5.35),(x,y,5.8),.25,n=10,slot='metal',color='#8f9294')
