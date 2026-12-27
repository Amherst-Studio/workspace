"""Old packing plant in the woods of North Hadley (ma-112927_908190): a derelict one-storey works of 1963 in the woods. LOOKS UNPROVEN.

READ: the record (style "Packing Plant", manufacturing, 1963, one storey). What was packed here was not found.
MEASURED (public laser scans of 2015 and 2024, frame turned -6.8 degrees): the roofs, which agree in both: a high flat block on the north (7.11 m), a flat
 middle part (5.29 m) and east part (4.67 m), one long roof plane falling to the south which also covers the south-west wing (rising to 6.5 m there),
 a second steeper block in the middle (to 7.45 m), a lean-to on the east, lower sloping roofs on the north and north-west. The south roof reaches about
 2.6 m beyond the record's outline west of its bay; modelled as an open shelter on posts.
SEEN (MassGIS aerials 2021, 2025): pale sloping roofs, dark stained flat roofs, no cleared drive, woods all round.
INFERRED: the west recess, facing the road side and above the falling ground, as the loading side.
MADE UP (all walls; no picture of any side was found): painted concrete block, the few high windows and their boards, the doors, the dock with its
 canopy and steps, shelter posts, vents, pipes, the dead roof units, lamps, meters, peeling paint and stains. No sign.
SEAT: 0.
"""
import os,sys,math,random,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_packing_plant';IDS=['ma-112927_908190'];A=-6.8;SEAT={'ma-112927_908190':0.}
WALL='#c0b9a5';HIGH='#b0afa3';BASE='#8d887b';PEEL='#8b877c';PEEL2='#d2cbb6';PLY='#8a7356';PLY2='#77654f';PLY3='#98825f'
FR='#76736a';RUST='#86583a';RUST2='#6e4a35';TRIM='#77706a';METAL='#8d918d';CONC='#98958c';DARK='#262b2c'
R_PALE='#b9b7aa';R_PALE2='#b0afa4';R_FLAT='#5c5a53';R_TOW='#55524a';R_CON='#8a887f'

def ground_(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()]*(2 if len(r.split())<2 else 1) for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},0.)

ZS=lambda u,v:4.77+.227*(v+9)                     # the long south roof

def patches(f,ops,seed,col,z0=1.0,n=3):
    """Areas painted over or faded at different times: broad, faint, with uneven edges, clear of the openings."""
    r=random.Random(seed);L=f.top[-1][1][0]
    for i in range(n):
        x=r.uniform(.2,max(.21,L-2.0));w=r.uniform(.7,2.6);z=r.uniform(z0,z0+1.4);h=r.uniform(.5,1.3);x1=min(x+w,L-.2)
        top=min(at(f.top,x),at(f.top,x1,False))-.2;z1=min(z+h,top)
        if x1-x<.4 or z1-z<.3 or z<max(at(f.low,x),at(f.low,x1,False))+.1:continue
        if any(o['x0']<x1+.15 and o['x1']>x-.15 and o['z0']<z1+.15 and o['z1']>z-.15 for o in ops):continue
        j=lambda:r.uniform(-.06,.06);X=[x+(x1-x)*k/4 for k in range(5)]
        P=[(q_,z+(j() if 0<k<4 else 0)) for k,q_ in enumerate(X)]+[(q_,z1+(j() if 0<k<4 else 0)) for k,q_ in reversed(list(enumerate(X)))]
        f.poly([(q_,-.003-.0015*i,h_) for q_,h_ in P],'block',shade(col,r.choice((.94,.96,1.05))))

def boarded(f,x,w,z0,h,seed=0):
    """A window closed with plywood in an old steel frame."""
    r=random.Random(seed);a,b,z1=x-w/2,x+w/2,z0+h
    bx(f,a-.07,b+.07,0,.05,z0-.09,z0,CONC,'concrete','b');bx(f,a-.05,b+.05,0,.04,z1,z1+.07,FR,'metal','b')
    for p,q_ in ((a-.05,a),(b,b+.05)):bx(f,p,q_,0,.04,z0,z1,FR,'metal','b')
    n=max(1,round(w/.6));s=w/n
    for i in range(n):
        bx(f,a+i*s+.008,a+(i+1)*s-.008,0,.022+.006*(i%2),z0+.01,z1-.01-r.random()*.04,r.choice((PLY,PLY2,PLY3)),'paint','b')
    bx(f,a+.04,b-.04,.03,.045,z0+h*.3,z0+h*.3+.09,PLY2,'paint','b')

def steel(f,x,z0,w=1.0,h=2.1,color=RUST,boarded_=False):
    """A shut steel door applied to the wall with its frame, rust at its foot."""
    a,b=x-w/2,x+w/2
    bx(f,a-.08,a,0,.07,z0,z0+h+.08,FR,'metal','b');bx(f,b,b+.08,0,.07,z0,z0+h+.08,FR,'metal','b');bx(f,a,b,0,.07,z0+h,z0+h+.08,FR,'metal','b')
    bx(f,a+.005,b-.005,0,.03,z0+.01,z0+h-.005,color,'metal_panel','b')
    q(f,a+.03,b-.03,z0+.03,z0+.34,.038,RUST2,'metal')
    bx(f,b-.2,b-.08,.03,.09,z0+1.0,z0+1.05,METAL,'metal','b')
    for z in (z0+.3,z0+1.05,z0+1.8):bx(f,a+.01,a+.07,.03,.05,z,z+.14,RUST2,'metal','b')
    if boarded_:
        for i,z in enumerate((z0+.75,z0+1.55)):f.poly([(a-.12,-.085-.012*i,z+.1*i),(b+.12,-.085-.012*i,z+.2-.2*i),(b+.12,-.085-.012*i,z+.36-.2*i),(a-.12,-.085-.012*i,z+.16+.1*i)],'paint',PLY2)

def louvres(f,x,z,w=.9,h=.7):
    bx(f,x-w/2,x+w/2,0,.04,z,z+h,'#3f4140','metal','b')
    for i in range(5):bx(f,x-w/2+.05,x+w/2-.05,.04,.085,z+.07+i*h/5.5,z+.13+i*h/5.5,RUST if i in(1,4) else METAL,'metal','b')
    for p,q_,r0,r1 in ((x-w/2-.06,x-w/2,z-.06,z+h+.06),(x+w/2,x+w/2+.06,z-.06,z+h+.06),(x-w/2,x+w/2,z+h,z+h+.06),(x-w/2,x+w/2,z-.06,z)):bx(f,p,q_,0,.09,r0,r1,FR,'metal','b')

def pipe(f,x,z1=None,z0=None,color=RUST):
    """Downpipe, rusty; z0 high above the ground where its foot has broken off."""
    spout(f,x,z1,color,z0)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground_(R)
    H=lambda c,s:dict(slot=s,color=c,trim=TRIM,thick=.17)
    south=Body([(-16.14,-13.87),(9.2,-13.87),(9.2,-6.9),(-8.9,-6.9),(-8.9,-1.22),(-16.14,-1.22)],[(0,.227,4.77+.227*9)],**H(R_PALE,'roof_seam'))
    mid=Body([(-9.4,-6.9),(3.6,-6.9),(3.6,3.8),(-7.15,3.8),(-7.15,5.74),(-9.4,5.74)],[(0,0,5.29)],**H(R_FLAT,'roof_membrane'))
    east=Body((3.6,9.2,-6.9,8.8),[(0,0,4.67)],**H(R_FLAT,'roof_membrane'))
    e2=Body((9.2,13.14,-13.87,5.22),[(-.37,0,4.66+.37*8.9),(0,.227,4.32+.227*9)],**H(R_CON,'roof_membrane'))
    tow=Body((-7.15,3.7,3.8,10.65),[(0,0,7.11)],**H(R_TOW,'roof_membrane'))
    midt=Body((-3.4,3.75,-6.9,-1.3),[(0,.35,7.42+.35*1.35)],**H(R_PALE2,'roof_seam'))
    north=Body([(-7.66,10.65),(3.7,10.65),(3.7,8.8),(8.74,8.8),(8.74,16.13),(-7.66,16.13)],[(0,-.3,4.35+.3*10.7),(-.3,0,4.4+.3*3.7)],**H(R_CON,'roof_membrane'))
    nw=Body([(-10.71,5.74),(-7.15,5.74),(-7.15,10.91),(-10.71,10.91)],[(.42,0,4.19+.42*7.9)],**H(R_CON,'roof_membrane'))
    ring=[(-16.14,-13.87),(13.14,-13.87),(13.14,5.22),(8.74,5.22),(8.74,16.13),(-7.66,16.13),(-7.66,10.91),(-10.71,10.91),(-10.71,5.74),(-9.4,5.74),(-9.4,-1.22),(-16.14,-1.22)]
    Z=tile(ring,[('shelter',(-16.14,-2.18,-13.87,-11.24),0,dict(open=True,bodies=[south])),
        ('tower',(-7.15,3.7,3.8,10.65),0,dict(bodies=[tow])),
        ('midt',(-3.4,3.75,-6.9,-1.3),0,dict(bodies=[midt])),
        ('south',list(south.poly.exterior.coords),0,dict(bodies=[south])),
        ('mid',list(mid.poly.exterior.coords),0,dict(bodies=[mid])),
        ('east',(3.6,9.2,-6.9,8.8),0,dict(bodies=[east])),
        ('e2',(9.2,13.14,-13.87,5.22),0,dict(bodies=[e2])),
        ('nw',list(nw.poly.exterior.coords),0,dict(bodies=[nw])),
        ('north',list(north.poly.exterior.coords),0,dict(bodies=[north]))],('rest',0,dict(open=True,bodies=[mid])))

    # every roof stands 3 cm past its walls, so that no fascia lies in a wall's plane
    for q_ in (south,mid,east,e2,tow,midt,north,nw):q_.poly=q_.poly.buffer(.03,join_style=2)

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda t,w:lo+w/2+.15<t<hi-w/2-.15
        out=nb is None or bool(nb['o'].get('open'))     # the shelter and open ground are both outside
        def dark(t,w,z0,h,v=2,hh=1,glass=DARK):
            if inside(t,w):o.append(shop(X(t),w,z0,z0+h,v,hh,FR,glass=glass,depth=.17))
        high=n in('tower','midt')
        # dark windows are real holes; the rest is applied in dress()
        if out and s=='W' and n=='south' and lo<-8:dark(-4.6,1.5,2.5,.9,2,1);dark(-9.0,1.5,1.9,.9,2,0,'#343c3c')
        if out and s=='E' and n=='e2':dark(-7.6,1.6,1.7,.85,3,0);dark(1.2,1.6,1.7,.85,3,0,'#333a39')
        if out and s=='N' and n=='north':dark(-1.6,1.2,1.25,.8,1,0)
        if out and s=='S' and n=='south':dark(-7.2,1.6,1.7,.9,2,0)
        def dress(f,L,o):
            if lod or L<.5:return
            seed=int(abs(p0[0]*13+p0[1]*7))%997
            if out:splash(f,[*o,*taken],BASE,'block',.42)
            if L>1.6:patches(f,[*o,*taken],seed,HIGH if high else WALL,.7 if out else max(at(f.low,0),at(f.low,L,False))+.2,max(1,int(L/3)))
            for w in o:
                if not w.get('door'):bx(f,w['x0']-.07,w['x1']+.07,0,.06,w['z0']-.1,w['z0']-.002,CONC,'concrete','b')
            for fn in todo:fn(f,L)
        todo=[];taken=[]
        def add(t,w,z0,z1,fn):
            """Something fixed to the wall at building coordinate t: only where it fits, and remembered so patches keep off."""
            if not inside(t,w) or any(a['x0']<X(t)+w/2 and a['x1']>X(t)-w/2 and a['z0']<z1 and a['z1']>z0 for a in o+taken):return
            taken.append(dict(x0=X(t)-w/2,x1=X(t)+w/2,z0=z0,z1=z1));todo.append(lambda f,L,x=X(t):fn(f,x))
        def bw(t,w,z0,h):add(t,w+.2,z0-.1,z0+h+.1,lambda f,x:boarded(f,x,w,z0,h,int(abs(t*11))+1))
        def dr(t,w=1.0,color=RUST,brd=False,z0=None):
            zz=max(g(*((t,p0[1]) if s in 'NS' else (p0[0],t))),-1.2)+.12 if z0 is None else z0
            add(t,w+.3,zz,zz+2.2,lambda f,x:(steel(f,x,zz,w,2.1,color,brd),bx(f,x-w/2-.15,x+w/2+.15,0,.7,min(f.g(x,.3),f.g(x,.7))-.35,zz-.004,CONC,'concrete','bd')))
        def lv(t,z0,w=.9,h=.7):add(t,w+.14,z0-.08,z0+h+.08,lambda f,x:louvres(f,x,z0,w,h))
        def dp(t,z0=None):add(t,.2,-1.3,9,lambda f,x:pipe(f,x,None,z0))
        def lp(t,z):add(t,.4,z-.05,z+.3,lambda f,x:pack(f,x,z,'#55504a'))
        if out:
            if s=='W' and n=='south':
                bw(-11.6,1.4,2.0,.85);bw(-6.8,1.4,2.2,.85);dp(-1.55);dp(-13.6,.9)
                bw(-2.4,1.0,2.6,.8)
                add(-8.05,.5,.4,4.2,lambda f,x:(meter(f,x,f.g(x)+1.35,1,RUST),f.tube((x,-.06,f.g(x)+1.6),(x,-.06,4.2),.028,n=5,slot='metal',color=RUST2,caps=False)))
                lp(-4.4,3.4)
            elif s=='W' and n=='mid':
                # the loading side
                add(2.2,3.3,-.05,3.25,lambda f,x:dockdoor(f,x));dr(4.85,.95,'#6f6a5e',z0=.03);lp(3.95,2.55)
                bw(.0,.8,2.1,.8)
            elif s=='W' and n=='nw':dr(8.0,1.0,RUST,True);bw(9.85,.8,1.5,.75);dp(6.0)
            elif s=='N' and n=='south':
                bw(-14.4,1.3,2.6,.95);bw(-11.9,1.3,2.6,.95);dr(-10.35,.95,'#6f6a5e');dp(-15.9)
            elif s=='N' and n=='north':
                bw(-5.6,1.2,1.25,.8);bw(1.9,1.2,1.25,.8);dr(5.4,1.0);lv(7.6,1.4,.7,.5);dp(-7.4);dp(8.45,.6)
                add(3.7,.7,-.5,1.9,lambda f,x:meter(f,x,n=2,color=RUST))
            elif s=='N' and n=='nw':bw(-9.0,1.0,1.7,.75)
            elif s=='N' and n=='e2':bw(10.9,1.1,1.5,.8)
            elif s=='E' and n=='e2':
                bw(-11.3,1.6,1.7,.85);bw(-4.6,1.6,1.7,.85);bw(-1.7,1.6,1.7,.85);dr(3.7,1.0,'#6f6a5e',True);dp(-13.5);dp(-.1,1.1);dp(5.0)
            elif s=='E' and n in('north','east'):bw(9.6,1.0,1.4,.75);dr(12.2,.95);bw(14.4,1.0,1.4,.75)
            elif s=='S' and n=='south':
                if lo<-9.4:dr(-13.8,1.1,'#6f6a5e');bw(-11.5,1.6,1.7,.9);dr(-4.6,1.8,RUST,True)
                else:dr(-4.6,1.8,RUST,True);bw(-2.95,.9,1.7,.9);bw(1.0,1.5,1.9,.85);bw(4.4,1.5,1.9,.85);dr(7.6,1.0);dp(-1.9);dp(8.9,.8)
            elif s=='S' and n=='e2':bw(11.2,1.4,1.7,.8);dp(12.85)
        else:
            top=min(at(f_top,0),at(f_top,L)) if (f_top:=profile(z['b'],p0,p1,-.02)) else 0
            base=max(profile(nb['b'],p0,p1,0)[0][0][1],profile(nb['b'],p0,p1,0)[-1][1][1])
            if high and top-base>1.3 and L>3:
                zz=base+(top-base-.7)/2
                if n=='tower':
                    if s=='N':lv(-4.6,zz);lv(1.2,zz)
                    elif s=='S':add(-5.0,1.2,base,base+1.5,lambda f,x:steel(f,x,base+.06,.9,1.35,RUST));lv(.4,zz)
                    else:lv((lo+hi)/2,zz,1.2,.75)
                elif s=='N':bw((lo+hi)/2-1.6,1.1,base+.55,.75);lv((lo+hi)/2+1.5,base+.55)
        col=HIGH if high else WALL
        return dict(color=col,slot='block',ops=o,extra=dress)

    def dockdoor(f,x):
        w,z1=2.9,3.0
        for a,c in ((x-w/2-.14,x-w/2),(x+w/2,x+w/2+.14)):bx(f,a,c,0,.09,0,z1,RUST2,'metal','b')
        bx(f,x-w/2-.14,x+w/2+.14,0,.16,z1,z1+.24,'#7b746b','metal','b')
        bx(f,x-w/2,x+w/2,0,.02,.02,z1,'#8f948f','metal_panel','b')
        for i in range(10):
            z=.02+i*.298;bx(f,x-w/2+.01,x+w/2-.01,.02,.034,z+.02,z+.28,('#8a8f8a','#959993','#80827c')[(i*7)%3],'metal_panel','b')
        for a,c,h in ((-.9,-.35,.5),(.5,.85,.32),(-.1,.15,.2)):q(f,x+a,x+c,.04,.04+h,.042,RUST,'metal')
        bx(f,x-.15,x+.15,.034,.07,.5,.56,DARK,'metal','b')

    stand(m,Z,lod,-1.45,look,cope=TRIM,g=g)

    # ---- the open shelter along the south: rusty posts, a beam and braces
    zb=ZS(0,-13.6)-.2
    m.box(-16.0,-2.18,-13.72,-13.56,zb-.24,zb-.03,'metal',RUST2,'')
    for u in (-15.9,-12.4,-8.9,-5.6,-2.75):
        z=g(u,-11.24);m.box(u-.07,u+.07,-13.71,-13.57,z-.4,zb-.24,'metal',RUST,'du')
        if not lod:m.box(u-.14,u+.14,-13.78,-13.5,z-.45,z+.06,'concrete',CONC,'d')
    # ---- the loading dock in the west recess, its steps, bumpers and canopy
    low=min(g(-11.3,v) for v in (-.2,2.0,4.4,5.4))-.35
    m.box(-11.2,-9.4,.2,5.45,low,-.02,'concrete',CONC,'d')
    if not lod:
        m.box(-11.22,-11.14,.212,4.33,-.1,.0,'metal',RUST2,'d')
        for v in (.75,1.7,2.7,3.65):m.box(-11.34,-11.2,v-.15,v+.15,-.5,-.14,'metal','#2b2a28','')
        gz=g(-11.9,4.9)                                  # steps down to the west from the north end of the dock
        k=max(2,math.ceil((-.02-gz)/.18));h=(-.02-gz)/k
        for i in range(k):m.box(-11.2-(i+1)*.27,-11.2-i*.27,4.35,5.45,gz-.35,-.02-(i+1)*h+.005,'concrete',CONC if i%2 else '#8e8b82','d')
    # canopy over the dock door: rusty sheet on two tie rods
    P=[(-10.8,.3,3.32),(-10.8,4.1,3.32),(-9.4,4.1,3.62),(-9.4,.3,3.62)]
    m.poly(P,'metal_panel',RUST)                                  # counter-clockwise from above: faces up
    m.poly([(u,v,z-.07) for u,v,z in P[::-1]],'metal_panel',RUST2)
    for a,c in ((0,1),(1,2),(3,0)):
        p,r=P[a],P[c];m.poly([(p[0],p[1],p[2]-.07),(r[0],r[1],r[2]-.07),r,p],'metal',RUST2)
    if lod:return
    for v in (.45,3.95):m.tube((-9.42,v,4.55),(-10.7,v,3.33),.018,n=4,slot='metal',color=RUST2,caps=False)

    # ---- on the roofs: stacks, dead cooling units, a hatch, pipes
    def roofz(u,v):return max(q_.z(u,v) for q_ in (south,mid,east,e2,tow,midt,north,nw) if q_.poly.buffer(.01).contains(Point(u,v)))
    for u,v,h,r in ((-5.6,8.9,.75,.17),(1.9,5.4,.5,.12),(-6.2,1.2,.6,.12),(1.4,.6,.45,.2),(6.0,3.4,.55,.14),(7.2,-4.0,.4,.1),(-12.6,-4.6,.6,.16),(-1.0,13.2,.4,.1)):
        z=roofz(u,v);m.tube((u,v,z-.1),(u,v,z+h),r,n=8,slot='metal',color=RUST if h>.45 else METAL);m.tube((u,v,z+h),(u,v,z+h+.1),r*1.5,r*.8,8,'metal',RUST2)
    for u,v,w,d,h in ((-5.4,-2.4,1.7,1.2,.65),(5.7,-1.2,1.3,1.0,.5)):
        z=roofz(u,v)
        for a in (-w/2+.15,w/2-.15):m.box(u+a-.07,u+a+.07,v-d/2,v+d/2,z-.02,z+.14,'metal',RUST2,'d')
        m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.14,z+h,'metal_panel','#8c8e86','')
        for k,a in enumerate((-w/4,w/4)):m.tube((u+a,v,z+h),(u+a,v,z+h+.05),min(d,w/2)*.36,n=9,slot='metal',color=RUST2 if k else '#4b4d4b')
    z=5.29;m.box(.6,1.8,-4.6,-3.4,z-.02,z+.22,'metal','#6f706a','d')
    m.tube((-4.4,-2.4,5.45),(-4.4,3.7,5.45),.05,n=6,slot='metal',color=RUST2)
    for v in (-1.0,1.5,3.2):m.box(-4.5,-4.3,v-.06,v+.06,5.27,5.42,'wood','#6a5b49','d')
    # fallen sheet of ribbed metal and a length of gutter still hanging on the north eave
    for u0,u1 in ((-7.4,-3.1),(-1.9,3.4)):
        z=4.35-.3*(16.13-10.7);m.box(u0,u1,16.14,16.26,z-.29,z-.18,'metal',RUST,'')

draw.angle=A
build=turned(draw)
