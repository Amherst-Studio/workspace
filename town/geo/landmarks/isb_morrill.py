"""Integrated Sciences Building (toa-10815) and Morrill Science Center (toa-10761), UMass Amherst.

KNOWN (record / laser scan / read on the web, text only)
  Both footprints. ISB top 26.5 m. Morrill roof parts at 10.5 m and about 14 m, greenhouses 3.7 m, top 18 m.
  Morrill porches in the record give three entrances; ISB record stairs give three step positions.
  ISB (Payette, 2009; payette.com, UMass planning book, a brick-award write-up): brick with horizontal banding,
  steel, glass, aluminium and terracotta; laboratory wing on the west with uniform precise windows; classroom wing on
  the north with irregular windows; four-storey glazed atrium whose south wall carries grey terracotta 'baguette'
  shading rods; entrances east and west with bicycle racks; planted roof over a loading dock.
  Morrill (Morris W. Maloney and others, 1959-66): four linked buildings, four floors, different architects for the
  western entrance, the southern wing and the wings at the east-west passage; a small semicircular greenhouse at the
  south end (UMass greenhouse history page). No photograph of either building has been seen.
  ISB massing from the scan: low roof 17.2 m round the whole footprint, a 7 m block on the north, atrium and
  corridor roof 21.1 m, roof screens 22.7 m, two long penthouses 25.1 m with a row of stacks.
INFERRED
  Which ring edges are the atrium wall, the entrances and the two ISB wings (from the ring's shape against the text);
  the four comb-like south arms are glasshouses (ring shape, 3.7 m scan height); floor heights. The one-storey block on
  Morrill's south-east side (outside the scanned roof parts) is given a 5 m flat roof.
INVENTED
  All Morrill facade patterns (no source describes them): brick piers with recessed window strips on the south block,
  paired windows with concrete sill bands on the middle wings, concrete fins on the north wing. All colours, window
  sizes, doors, canopies, downpipes, lamps, vents, bike racks, planters, paving, brick banding on the ISB ground storey,
  where the wooden meeting boxes show through the atrium glass, the ISB penthouse, every piece of roof plant and stack, the loading dock position."""
import math
import numpy as np
from shapely.geometry import Polygon,Point
from shapely.geometry.polygon import orient

NAME='isb_morrill'
IDS=['toa-10815','toa-10761']
BOT=-1.2

BRICK='#8e5242';BRICK2='#86493b';BRICK3='#965a48';BRICKD='#7b4437'
ISBR='#985440';ISBR2='#8f4e3c'
CONC='#b7b1a4';CONC2='#a9a397';STONE='#bdb5a3'
ALU='#a7adb0';ALU2='#959c9f';DARK='#3d4245';FRAME='#555b5e';FRAMEL='#b9bdbc'
GLASS='#2d414d';GLASS2='#3b5360';GLASS3='#263540';TERRA='#8a8a85';ROOF='#75736d';ROOF2='#66655f'
STEEL='#8c9092';GH='#71898a';GH2='#5f7678';ALUG='#b4b7b2'
GHT=('#71898a','#67807f','#8a9a96','#637a7c','#79908e')   # whitewashed, clean and fogged panes
PRE='#c3bcab';SPAN='#8d877b';SPAN2='#979083';STAIN='#7c4739'
CONVEX=set()


class Wall:
    """s along the edge, d depth INTO the building (negative projects), z up."""
    def __init__(s,m,a,b):
        s.m=m;s.a=np.array(a,float);v=np.array(b,float)-s.a;s.L=float(np.linalg.norm(v));s.t=v/s.L;s.n=np.array([s.t[1],-s.t[0]])
    def P(s,u,d,z):
        p=s.a+s.t*u-s.n*d;return (p[0],p[1],z)
    def q(s,u0,u1,z0,z1,slot,col,d=0.):
        if u1-u0<.005 or z1-z0<.005:return
        s.m.poly([s.P(u0,d,z0),s.P(u1,d,z0),s.P(u1,d,z1),s.P(u0,d,z1)],slot,col)
    def face(s,pts,slot,col):s.m.poly([s.P(*p) for p in pts],slot,col)
    def flat(s,u0,u1,d0,d1,z,slot,col,up=True):
        p=[(u0,d0,z),(u1,d0,z),(u1,d1,z),(u0,d1,z)];s.face(p if up else p[::-1],slot,col)
    def ret(s,u,d0,d1,z0,z1,slot,col,facing):
        p=[(u,d1,z0),(u,d0,z0),(u,d0,z1),(u,d1,z1)];s.face(p if facing<0 else p[::-1],slot,col)
    def box(s,u0,u1,d0,d1,z0,z1,slot,col,skip=''):
        """skip: f l r u d. The back is never drawn."""
        if 'f' not in skip:s.q(u0,u1,z0,z1,slot,col,d0)
        if 'l' not in skip:s.ret(u0,d0,d1,z0,z1,slot,col,-1)
        if 'r' not in skip:s.ret(u1,d0,d1,z0,z1,slot,col,1)
        if 'u' not in skip:s.flat(u0,u1,d0,d1,z1,slot,col,True)
        if 'd' not in skip:s.flat(u0,u1,d0,d1,z0,slot,col,False)
    def reveals(s,u0,u1,z0,z1,d,slot,col,sill=None):
        s.ret(u0,0,d,z0,z1,slot,col,1);s.ret(u1,0,d,z0,z1,slot,col,-1)
        s.flat(u0,u1,0,d,z0,slot,sill or col,True);s.flat(u0,u1,0,d,z1,slot,col,False)
    def holed(s,u0,u1,z0,z1,holes,slot,col):
        """col: colour, or f(u,z)."""
        f=col if callable(col) else (lambda u,z:col)
        us=sorted({u0,u1,*[h[0] for h in holes],*[h[1] for h in holes]})
        for a,b in zip(us,us[1:]):
            if b-a<.005:continue
            mid=(a+b)/2;z=z0
            for h in sorted([h for h in holes if h[0]<mid<h[1]],key=lambda h:h[2]):
                if h[2]>z:s.q(a,b,z,h[2],slot,f(mid,z))
                z=h[3]
            if z1>z:s.q(a,b,z,z1,slot,f(mid,z))


def window(w,u0,u1,z0,z1,d=.28,mull=(.5,),trans=None,glass=GLASS,frame=FRAME,slot='brick',rcol=BRICKD,sill=STONE,lit=False):
    """Glass set d back in a real hole (the caller leaves the hole)."""
    w.reveals(u0,u1,z0,z1,d,slot,rcol,sill)
    w.q(u0,u1,z0,z1,'lit_glass' if lit else 'glass',glass,d)
    for f in mull:
        u=u0+(u1-u0)*f;w.q(u-.035,u+.035,z0,z1,'metal',frame,d-.025)
    if trans is not None:
        z=z0+(z1-z0)*trans;w.q(u0,u1,z-.03,z+.03,'metal',frame,d-.032)


def door(w,uc,width,d=0.,h=2.25,z=0.,leaves=2,glass=True,col='#8f9598'):
    """Door set standing just proud of depth d."""
    a=uc-width/2;b=uc+width/2
    w.box(a-.1,a,d-.1,d,z,z+h+.1,'metal',col,skip='d');w.box(b,b+.1,d-.1,d,z,z+h+.1,'metal',col,skip='d')
    w.box(a,b,d-.1,d,z+h,z+h+.1,'metal',col,skip='lr')
    lw=(b-a)/leaves
    for i in range(leaves):
        x=a+i*lw
        if glass:
            w.q(x+.09,x+lw-.09,z+.3,z+h-.1,'glass',GLASS2,d-.02)
            w.q(x,x+.09,z,z+h,'metal',col,d-.045);w.q(x+lw-.09,x+lw,z,z+h,'metal',col,d-.045)
            w.q(x+.09,x+lw-.09,z,z+.3,'metal',col,d-.045);w.q(x+.09,x+lw-.09,z+h-.1,z+h,'metal',col,d-.045)
        else:w.q(x+.02,x+lw-.02,z,z+h,'metal',col,d-.045)
        hx=x+lw-.16 if i%2==0 else x+.12
        w.box(hx,hx+.04,d-.11,d-.07,z+.9,z+1.35,'metal','#cfd0cc')


def canopy(w,u0,u1,z,out=1.6,col=ALU,posts=False):
    w.box(u0,u1,-out,0,z,z+.22,'metal_panel',col)
    for u in (u0+.3,u1-.45):
        if posts:w.box(u,u+.15,-out+.15,-out+.3,0,z,'metal',FRAME,skip='ud')
        else:w.box(u+.03,u+.09,-out+.2,0,z+.22,z+.3,'metal',FRAME)
    for u in np.linspace(u0+.6,u1-.6,3):w.flat(u-.15,u+.15,-out*.6,-out*.6+.3,z-.006,'lit_glass','#d8d2b8',False)


def bikerack(w,u,d,n=5):
    for i in range(n):
        x=u+i*.6
        for a,b in (((x,d,0),(x,d,.8)),((x,d,.8),(x,d-.7,.8)),((x,d-.7,.8),(x,d-.7,0))):
            w.m.tube(w.P(*a),w.P(*b),.028,n=4,slot='metal',color=STEEL,caps=False)


def parts_walls(m,parts,ring,draw):
    """parts: [(key, ring ccw, top)]. Calls draw(wall, z0, z1, key, footprint edge or -1) for every exposed stretch."""
    polys=[Polygon(p[1]) for p in parts]
    R=[np.array(p,float) for p in ring];N=len(R)
    verts=[np.array(v,float) for p in parts for v in p[1]]+R
    for i,(key,pr,top) in enumerate(parts):
        for k in range(len(pr)):
            a=np.array(pr[k],float);b=np.array(pr[(k+1)%len(pr)],float);v=b-a;L=np.linalg.norm(v);t=v/L;nn=np.array([t[1],-t[0]])
            cuts={0.,L}
            for q in verts:
                s=float((q-a)@t)
                if .05<s<L-.05 and abs((q-a)@nn)<.3:cuts.add(s)
            cuts=sorted(cuts);seg=[]
            for s0,s1 in zip(cuts,cuts[1:]):
                if s1-s0<.02:continue
                p=Point(*(a+t*(s0+s1)/2+nn*.35));z0=BOT
                for j,(k2,_,h2) in enumerate(parts):
                    if j!=i and polys[j].contains(p):              # a step wall starts under the lower roof
                        z0=max(z0,h2-.8 if top>h2+.05 else top)
                mid=a+t*(s0+s1)/2;fe=-1
                for e in range(N):
                    c,d=R[e],R[(e+1)%N];ev=d-c;el=np.linalg.norm(ev);s=(mid-c)@ev/el
                    if -.05<s<el+.05 and abs((mid-c)@np.array([ev[1],-ev[0]])/el)<.2 and ev@t>0:fe=e;break
                if seg and seg[-1][2]==z0 and seg[-1][3]==fe:seg[-1][1]=s1
                else:seg.append([s0,s1,z0,fe])
            for s0,s1,z0,fe in seg:
                if z0<top-.05:draw(Wall(m,a+t*s0,a+t*s1),z0,top,key,fe)


def coping(w,z1,col,lod,inner=True,slot='concrete'):
    if lod or w.L<2.6:return
    w.box(0,w.L,-.1,.35,z1-.16,z1+.06,slot,col,skip='lr')
    w.face([(w.L,.35,z1-.7),(0,.35,z1-.7),(0,.35,z1-.16),(w.L,.35,z1-.16)],'concrete',CONC2)
    end=w.a+w.t*w.L
    if (round(float(end[0]),1),round(float(end[1]),1)) in CONVEX:      # close the notch at outside corners
        w.box(w.L,w.L+.1,-.1,0,z1-.16,z1+.06,slot,col,skip='l')


def band(w,z0,z1,out,col=STONE,u0=0,u1=None,slot='concrete',skip='lr'):
    w.box(u0,w.L if u1 is None else u1,-out,0,z0,z1,slot,col,skip=skip)
    end=w.a+w.t*w.L
    if u1 is None and skip=='lr' and (round(float(end[0]),1),round(float(end[1]),1)) in CONVEX:
        w.box(w.L,w.L+out,-out,0,z0,z1,slot,col,skip='l')                # mitre the outside corner


def panels(w,z0,z1,cols,pw=1.5,ph=1.55,u0=0,u1=None):
    """Flat cladding in close tones, panel by panel (no overlapping faces)."""
    u1=w.L if u1 is None else u1
    n=max(1,round((u1-u0)/pw));m_=max(1,round((z1-z0)/ph))
    for i in range(n):
        for j in range(m_):
            w.q(u0+(u1-u0)*i/n,u0+(u1-u0)*(i+1)/n,z0+(z1-z0)*j/m_,z0+(z1-z0)*(j+1)/m_,'metal_panel',cols[(i*7+j*3+i*j)%len(cols)])


def louvre(w,a,b,z0,z1,d=0.,col=STEEL,step=.18):
    w.q(a,b,z0,z1,'metal',DARK,d-.008)
    for z in np.arange(z0+.04,z1-.08,step):w.box(a,b,d-.06,d-.008,z,z+.07,'metal',col,skip='lrd')
    w.box(a-.06,a,d-.08,d,z0-.06,z1+.06,'metal',FRAMEL,skip='d');w.box(b,b+.06,d-.08,d,z0-.06,z1+.06,'metal',FRAMEL,skip='d')
    w.box(a,b,d-.08,d,z1,z1+.06,'metal',FRAMEL,skip='lr');w.box(a,b,d-.08,d,z0-.06,z0,'metal',FRAMEL,skip='lr')


louvre_=louvre


def pipe(w,u,z1,d=-.14,hopper=True):
    w.m.tube(w.P(u,d,0),w.P(u,d,z1),.065,n=6,slot='metal',color='#6f7475',caps=False)
    if hopper:w.box(u-.17,u+.17,d-.12,0,z1,z1+.3,'metal','#666b6c')
    for z in np.arange(1.2,z1,3.6):w.box(u-.1,u+.1,d-.075,0,z,z+.07,'metal',DARK,skip='d')


def lamp(w,u,z=2.6,d=0.):
    w.box(u-.14,u+.14,d-.18,d,z,z+.16,'metal',DARK);w.q(u-.1,u+.1,z-.12,z,'lit_glass','#e4d8ae',d-.14)


def ladder(w,u,z0,z1,d=-.18):
    for x in (u-.25,u+.21):w.box(x,x+.04,d,d+.04,z0,z1,'metal',DARK,skip='ud')
    for z in np.arange(z0+.3,z1,.45):w.box(u-.21,u+.21,d,d+.03,z,z+.03,'metal',DARK,skip='lr')


def bays(L,mod,margin=.6):
    n=max(0,int((L-2*margin)/mod+.25))
    if n==0:return 0,0,0
    bw=min((L-2*margin)/n,mod*1.3);return n,bw,(L-n*bw)/2


def flatroof(m,poly,z,slot='roof_membrane',col=ROOF):
    """Own ear clipping, fattest ear first: mesh.py's order leaves a back-facing sliver on these outlines."""
    P=[np.array(p,float) for p in list(orient(Polygon(poly),1.0).exterior.coords)[:-1]]
    cr=lambda a,b,c:float((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
    while len(P)>=3:
        best=None
        for j in range(len(P)):
            a,b,c=P[j-1],P[j],P[(j+1)%len(P)];A=cr(a,b,c)
            if abs(A)<.12:P.pop(j);best='cut';break            # collinear corner
            if A<0:continue
            if any(cr(a,b,q)>-1e-9 and cr(b,c,q)>-1e-9 and cr(c,a,q)>-1e-9 for q in P if not any(np.allclose(q,v) for v in (a,b,c))):continue
            fat=A/max(np.sum((a-b)**2),np.sum((b-c)**2),np.sum((c-a)**2))
            if best is None or fat>best[0]:best=(fat,j,a,b,c)
        if best=='cut':continue
        if best is None:break
        _,j,a,b,c=best;m.poly([(v[0],v[1],z) for v in (a,b,c)],slot,col);P.pop(j)


def block(m,cx,cy,ux,uy,lx,ly,z0,z1,slot,col,roof=ROOF2,louvre=0,lod=0,pent=False):
    """Roof house: centre, axis (ux,uy), length lx along it, width ly."""
    u=np.array([ux,uy],float);u/=np.linalg.norm(u);v=np.array([-u[1],u[0]]);c=np.array([cx,cy],float)
    P=[c-u*lx/2-v*ly/2,c+u*lx/2-v*ly/2,c+u*lx/2+v*ly/2,c-u*lx/2+v*ly/2]
    for i in range(4):
        w=Wall(m,P[i],P[(i+1)%4])
        if pent and lod==0:                     # ribbed panel penthouse: joints, plinth, louvre band, door
            panels(w,z0,z1,(col,'#9ba2a5',col,'#b0b5b6'),2.4,(z1-z0)/2)
            for k in range(1,max(2,round(w.L/4.8))):
                u=w.L*k/max(2,round(w.L/4.8));w.box(u-.05,u+.05,-.09,0,z0,z1-.2,'metal',ALU2,skip='d')
            w.box(0,w.L,-.1,0,z0,z0+.45,'metal',FRAME,skip='lr')
            span=w.L/max(2,round(w.L/4.8))
            for k in range(max(2,round(w.L/4.8))):
                a=k*span+.45;b_=(k+1)*span-.45
                if (k+i)%3==2 and i%2:
                    w.q(a+.3,a+1.3,z0+.45,z0+2.6,'metal','#6a7276',-.02);w.box(a+.2,a+1.4,-.14,0,z0+2.6,z0+2.72,'metal',FRAMEL)
                else:louvre_(w,a,b_,z0+1.1,z0+2.5) if (k+i)%2 else None
                louvre_(w,a,b_,z1-2.1,z1-.6)
            if i==1:ladder(w,w.L*.5+.9,z0,z1+1.0)
            w.box(0,w.L,-.12,0,z1-.2,z1+.04,'metal',FRAMEL,skip='lr')
            continue
        w.q(0,w.L,z0,z1,slot,col)
        if lod==0:
            w.box(0,w.L,-.08,0,z1-.2,z1+.04,'metal',FRAMEL if slot=='metal_panel' else CONC2,skip='lr')
            if louvre and i%2==0:
                n=max(1,int(w.L/6))
                for k in range(n):
                    a=(k+.5)*w.L/n-1.6
                    w.q(a,a+3.2,z0+.8,z0+.8+louvre*.3,'metal',DARK,-.012)
                    for j in range(louvre):w.box(a,a+3.2,-.09,-.012,z0+.88+j*.3,z0+.98+j*.3,'metal',STEEL,skip='lr')
            if slot=='brick' and i%2:
                w.q(w.L*.5-.5,w.L*.5+.5,z0+.3,z0+2.4,'metal','#5f686b',-.012);w.box(w.L*.5-.62,w.L*.5+.62,-.2,0,z0+2.4,z0+2.5,'metal',FRAMEL)
        elif pent:
            for k in range(4):w.q(w.L*(k+.12)/4,w.L*(k+.88)/4,z1-2.1,z1-.6,'metal','#697175',-.012)
        elif louvre:w.q(w.L*.15,w.L*.85,z0+.8,z0+.8+louvre*.3,'metal',DARK,-.012)
    flatroof(m,P,z1,col=roof)


def stack(m,x,y,z0,z1,r,lod):
    n=8 if lod==0 else 4
    m.tube((x,y,z0),(x,y,z1),r,n=n,slot='metal',color=STEEL,caps=False)
    if lod==0:
        m.tube((x,y,z1-.45),(x,y,z1),r*1.35,n=n,slot='metal',color=ALU2)
        m.tube((x,y,z0),(x,y,z0+.35),r*1.8,n=n,slot='metal',color=DARK,caps=False)
    else:m.poly([(x-r,y-r,z1),(x+r,y-r,z1),(x+r,y+r,z1),(x-r,y+r,z1)],'metal',ALU2)


def unit(m,x,y,z,sx,sy,sz,lod,col=ALU2):
    m.box(x-sx/2,x+sx/2,y-sy/2,y+sy/2,z-.05,z+sz,'metal_panel',col,skip='d')
    if lod==0:
        for dx in (-sx/4,sx/4):
            m.tube((x+dx,y,z+sz),(x+dx,y,z+sz+.18),min(sx,sy)*.2,n=8,slot='metal',color=DARK)


# ================================================================ Integrated Sciences Building
ISB_F=[0,4.8,9.2,13.6,18.0]


def isb_lab(w,z0,z1,fe,lod,dock=None):
    """Uniform laboratory windows with aluminium side panels, stone bands at every floor."""
    end=fe in(1,26,0)
    n,bw,m0=bays(w.L,3.25,1.0)
    floors=[(f,a,b) for f,(a,b) in enumerate(zip(ISB_F,ISB_F[1:])) if a>=z0-.5]
    holes=[];slotu=None
    if end and w.L>12:                      # glazed stair slot in the end walls, in an aluminium frame
        slotu=(w.L*.62,w.L*.62+3.6);holes.append((slotu[0],slotu[1],.0 if z0<0 else z0,z1-1.2))
    wins=[]
    for k in range(n):
        a=m0+k*bw
        if slotu and a+bw>slotu[0]-.4 and a<slotu[1]+.4:continue
        for f,za,zb in floors:
            if dock and f==0 and a<dock[1] and a+bw>dock[0]:continue
            u0=a+(bw-2.3)/2;sill=.75 if f else .9
            wins.append((u0,u0+2.3,za+sill,min(zb-.55,z1-1.0),k,f))
    holes+=[h[:4] for h in wins]
    def col(u,z):return ISBR2 if (int((u-m0)/bw) if bw else 0)%4==3 else ISBR
    if lod:
        w.q(0,w.L,z0,z1,'brick',ISBR)
        for u0,u1,a,b,k,f in wins:w.q(u0,u1,a,b,'glass',GLASS2,-.06)
        if slotu:w.q(slotu[0],slotu[1],.3,z1-1.2,'glass',GLASS,-.06)
        for za in ISB_F[1:-1]:
            if za>z0+.3 and za<z1-1:w.q(0,w.L,za-.2,za+.12,'concrete',STONE,-.09)
        return
    w.holed(0,w.L,z0,z1,holes,'brick',col)
    for u0,u1,a,b,k,f in wins:
        lit=(k*5+f*3)%13==0
        w.reveals(u0,u1,a,b,.3,'metal_panel',ALU,STONE)
        w.q(u0,u0+.55,a,b,'metal_panel',ALU if (k+f)%3 else ALU2,.22)
        w.ret(u0+.55,.22,.3,a,b,'metal_panel',ALU2,1)
        w.q(u0+.55,u1,a,b,'lit_glass' if lit else 'glass',GLASS2 if lit else GLASS,.3)
        w.q(u0+1.6,u0+1.67,a,b,'metal',FRAME,.275)
        w.q(u0+.55,u1,b-.75,b-.69,'metal',FRAME,.268)
        w.box(u0-.05,u1+.05,-.09,0,a-.1,a,'concrete',STONE,skip='lr')
    if z0<0:                                   # banded brick ground storey, broken at the openings
        cut=sorted([(h[0]-.08,h[1]+.08) for h in holes if h[2]<3.6]+([(dock[0],dock[1])] if dock else []))
        u=0.;gaps=[]
        for a,b in cut+[(w.L,w.L)]:
            if a-u>.15:gaps.append((u,a))
            u=max(u,b)
        for a,b in gaps:
            for z in (1.25,2.05,2.85,3.65):w.box(a,b,-.045,0,z,z+.16,'brick','#844536',skip='lrd')
    for u0,u1,a,b,k,f in wins:
        if (k*3+f)%4==0:w.q(u0+.3,u1-.3,a-.48,a-.1,'brick','#86483a',-.006) if f else None
    for za in ISB_F[1:-1]:
        if za>z0+.3 and za<z1-1:
            if slotu:
                band(w,za-.2,za+.12,.07,u1=slotu[0]-.2);band(w,za-.2,za+.12,.07,u0=slotu[1]+.2)
            else:band(w,za-.2,za+.12,.07)
    if z0<0:band(w,BOT,.55,.05,CONC2,u1=slotu[0] if slotu else None);slotu and band(w,BOT,.55,.05,CONC2,u0=slotu[1])
    if slotu:
        a,b=slotu;zt=z1-1.2
        w.reveals(a,b,0,zt,.45,'metal_panel',ALU,CONC)
        w.q(a,b,0,zt,'glass',GLASS,.45)
        for u in (a+1.2,a+2.4):w.box(u-.04,u+.04,.33,.45,0,zt,'metal',FRAMEL,skip='ud')
        for z in (2.5,4.8,7.0,9.2,11.4,13.6,15.8):
            if z<zt:w.box(a,b,.38,.45,z-.05,z+.05,'metal',FRAMEL,skip='lr')
        w.box(a-.25,a,-.16,0,0,zt+.25,'metal_panel',ALU);w.box(b,b+.25,-.16,0,0,zt+.25,'metal_panel',ALU)
        w.box(a,b,-.16,0,zt,zt+.25,'metal_panel',ALU,skip='lr')


def isb_class(w,z0,z1,fe,lod):
    """Irregular classroom windows."""
    PAT=[[(.6,2.4),(3.6,.9),(5.2,1.8),(8.0,.9),(9.4,3.2)],[(1.4,.9),(2.9,3.0),(6.8,1.2),(8.6,2.0),(11.4,.7)],
         [(.5,1.5),(2.6,1.5),(5.0,3.6),(9.6,1.0),(11.0,1.0)],[(1.0,3.4),(5.4,.8),(6.8,.8),(8.4,3.0)]]
    floors=[(f,a,b) for f,(a,b) in enumerate(zip(ISB_F,ISB_F[1:])) if a>=z0-.5 and a<z1-2.2]
    wins=[]
    for f,za,zb in floors:
        off=0.
        while off<w.L:
            for i,(u,wd) in enumerate(PAT[(f+fe)%4]):
                a=off+u
                if a+wd<w.L-.7:
                    tall=(i+f)%3==0
                    wins.append((a,a+wd,za+(.3 if tall and f else .95),min(zb-.6,z1-1.0),i,f))
            off+=13.0
    if fe in(15,17,14) or w.L<3:wins=[x for x in wins if x[5]>0]
    if lod:
        w.q(0,w.L,z0,z1,'brick',ISBR)
        for u0,u1,a,b,i,f in wins[::1]:
            if u1-u0>1.4:w.q(u0,u1,a,b,'glass',GLASS2,-.06)
        for za in ISB_F[1:-1]:
            if za>z0+.3 and za<z1-1:w.q(0,w.L,za-.2,za+.08,'concrete',STONE,-.09)
        return
    w.holed(0,w.L,z0,z1,[x[:4] for x in wins],'brick',ISBR)
    for u0,u1,a,b,i,f in wins:
        wd=u1-u0
        window(w,u0,u1,a,b,.28,mull=() if wd<1.3 else (.5,) if wd<2.6 else (.33,.66),trans=.72 if wd>1.3 else None,
               glass=GLASS2 if (i+f)%4==0 else GLASS,rcol=ISBR2)
        w.box(u0-.06,u1+.06,-.12,0,b,b+.1,'metal_panel',ALU,skip='lr')
    for za in ISB_F[1:-1]:
        if za>z0+.3 and za<z1-1:band(w,za-.2,za+.08,.07)
    if z0<0:band(w,BOT,.55,.05,CONC2)


def isb_atrium(w,z0,z1,fe,lod):
    """Curtain wall set back in an aluminium frame, grey terracotta rods across it."""
    zt=z1-.8
    if z0>0:w.q(0,w.L,z0,z1,'metal_panel',ALU);return
    if w.L<2.5:
        w.q(0,w.L,z0,z1,'metal_panel',ALU)
        return
    d=.75 if fe in(5,6,7) else .35
    a=.3;b=w.L-.3
    if lod:
        w.q(0,w.L,z0,z1,'metal_panel',ALU);w.q(a,b,.2,zt,'glass',GLASS2,-.06)
        if fe in(5,6,7):
            for i in range(6):w.q(a,b,5.2+i*2.0,5.55+i*2.0,'stone',TERRA,-.12)
        return
    w.q(0,a,z0,z1,'metal_panel',ALU);w.q(b,w.L,z0,z1,'metal_panel',ALU);w.q(a,b,zt,z1,'metal_panel',ALU)
    w.q(a,b,z0,0,'concrete',CONC2)
    w.reveals(a,b,0,zt,d,'metal_panel',ALU2,CONC)
    n=max(1,round((b-a)/1.6));bw=(b-a)/n
    zs=[0,3.2,4.8,9.2,13.6,zt]
    for j,(p,q) in enumerate(zip(zs,zs[1:])):
        for k in range(n):
            tree=fe==6 and (j,k) in ((2,3),(2,4),(3,9),(3,10),(2,15),(2,16))      # bamboo meeting boxes seen inside
            w.q(a+k*bw,a+(k+1)*bw,p,q,'lit_glass' if tree or (k*3+j)%9==0 else 'glass','#8d7455' if tree else (GLASS2,GLASS,GLASS2,GLASS3)[(k+2*j)%4] if j!=1 else GLASS3,d)
    for k in range(1,n):w.box(a+k*bw-.03,a+k*bw+.03,d-.14,d,0,zt,'metal',FRAMEL,skip='ud')
    for z in zs[1:-1]:w.box(a,b,d-.09,d,z-.06,z+.06,'metal',FRAMEL,skip='lr')
    if fe in(5,6,7):
        for z in np.arange(4.7,zt-.1,.55):
            w.box(a,b,.04,.14,z,z+.13,'stone',TERRA)
        ns=max(1,round((b-a)/3.2))
        for k in range(ns+1):
            u=a+(b-a)*k/ns;u=min(max(u,a+.04),b-.04)
            w.box(u-.035,u+.035,.14,.22,4.6,zt,'metal',FRAME,skip='ud')
        w.box(a,b,-.55,0,3.95,4.15,'metal_panel',ALU)           # entrance sunshade
        for u in np.linspace(a+2,b-2,3 if w.L>20 else 0):
            door(w,float(u),2.3,d,2.5)
    w.box(0,w.L,-.12,0,zt,zt+.18,'metal',FRAMEL,skip='lr')


def convex(ring):
    CONVEX.clear();n=len(ring)
    for i in range(n):
        a,b,c=(np.array(ring[(i+k)%n],float) for k in (-1,0,1))
        u,v=b-a,c-b
        if u[0]*v[1]-u[1]*v[0]>.9*np.linalg.norm(u)*np.linalg.norm(v):CONVEX.add((round(float(b[0]),1),round(float(b[1]),1)))


# ---- roof massing read from the 2015 laser scan, in the building's own axes (u east-ish, v north-ish)
ISB_TH=math.radians(12.15)
def XY(u,v):return (u*math.cos(ISB_TH)-v*math.sin(ISB_TH),u*math.sin(ISB_TH)+v*math.cos(ISB_TH))


def screen(m,pts,z0,z1,cols,lod,ribs=True,roof=ROOF2):
    """Roof storey or plant screen on any outline (counter-clockwise, building axes): ribbed panels, coping, louvres."""
    P=[XY(*p) for p in pts]
    for i in range(len(P)):
        w=Wall(m,P[i],P[(i+1)%len(P)])
        if lod:w.q(0,w.L,z0,z1,'metal_panel',cols[0]);continue
        panels(w,z0,z1-.16,cols,2.4,max(1.3,(z1-z0)/2))
        w.q(0,w.L,z1-.16,z1,'metal',FRAMEL)
        if ribs and w.L>5:
            n=max(1,round(w.L/4.8));span=w.L/n
            for k in range(n):
                if (k+i)%2==0 and z1-z0>2.6:louvre(w,k*span+.6,(k+1)*span-.6,z1-2.2,z1-.6,0,STEEL,.3)
    flatroof(m,P,z1,col=roof)


def isb(b,lod,m):
    convex(b['ring']);R=b['ring'];V=lambda *i:[R[k] for k in i]
    parts=[('lab',V(26,0,1,2,3,24,25),17.9),('atr',V(24,3,4,5,6,7,8,9,10,11,21,22,23),17.9),
           ('cls',V(21,11,12,13,14,15,18,19,20),17.9),('ann',V(15,16,17,18),7.7)]
    def draw(w,z0,z1,key,fe):
        if key=='lab':
            if fe in(3,4) or w.L<2.2:
                if lod:w.q(0,w.L,z0,z1,'metal_panel',ALU)
                else:
                    panels(w,z0,z1,(ALU,'#9da4a7',ALU,'#afb4b5'))
                    if w.L>6 and z0<1:
                        for k in range(1,5):louvre(w,w.L*.62,w.L*.62+2.2,ISB_F[k]-2.6,ISB_F[k]-1.0)
            else:isb_lab(w,z0,z1,fe,lod,(w.L-18,w.L-3) if fe==25 else None)
        elif key=='cls':
            if fe in(19,):                       # west end of the classroom wing: aluminium panel wall
                isb_class(w,z0,z1,1,lod)
            elif w.L<2.2 or (fe<0 and z0<1):w.q(0,w.L,z0,z1,'brick',ISBR2)
            else:isb_class(w,z0,z1,fe if fe>=0 else 1,lod)
        elif key=='ann':
            if w.L<2.2 or fe<0:w.q(0,w.L,z0,z1,'brick',ISBR2)
            else:isb_class(w,z0,z1,1,lod)
        else:
            if fe in(20,21,22,23,8,9,10,11):
                if fe in(21,8) and w.L>3:isb_atrium(w,z0,z1,fe,lod)
                else:
                    if lod:w.q(0,w.L,z0,z1,'metal_panel',ALU)
                    else:
                        panels(w,z0,z1,(ALU,'#9da4a7',ALU,'#afb4b5'))
                        for z in ISB_F[1:]:
                            if z0<z<z1:w.box(0,w.L,-.05,0,z-.04,z+.04,'metal',FRAME,skip='lr')
            elif fe in(5,6,7):isb_atrium(w,z0,z1,fe,lod)
            else:w.q(0,w.L,z0,z1,'metal_panel',ALU2)
        coping(w,z1,STONE if key!='atr' else ALU,lod,slot='concrete' if key!='atr' else 'metal_panel')
    parts_walls(m,parts,R,draw)
    for key,poly,top in parts:flatroof(m,poly,top-.7)
    # ---- entrances
    W=lambda e:Wall(m,R[e],R[(e+1)%len(R)])
    if lod==0:
        w=W(21);door(w,w.L/2,2.4,.35,2.5);canopy(w,.3,w.L-.3,3.0,1.5)          # west
        bikerack(w,.6,-2.2,6)
        w=W(8);door(w,w.L/2,2.0,.35,2.4);canopy(w,.1,w.L-.1,2.95,1.3)           # east
        bikerack(W(12),2.0,-2.6,5)
        for e in (5,6,7):                                                # paved forecourt along the glass
            w=W(e)
            if w.L>2:
                n=max(1,round(w.L/2.6))
                for k in range(n):w.flat(w.L*k/n,w.L*(k+1)/n,-3.0,0,.02+.001*(e-5),'concrete',('#a8a398','#9e998f','#aca79c')[(k*2+e)%3])
        w=W(6)
        for u in (3.0,24.0,w.L-5):                                      # planters with low shrubs
            w.box(u,u+2.6,-2.6,-1.7,0,.55,'concrete',CONC2,skip='d')
            for k in range(4):w.box(u+.12+k*.62,u+.62+k*.62,-2.48,-1.82,.55,.86+.09*(k%2),'paint',('#566342','#4d5b3d')[k%2],skip='d')
        bikerack(w,8.0,-2.4,6)
        for u in (13,20):
            w=W(6);w.box(u*1.0,u+1.8,-1.6,-.9,0,.45,'concrete',CONC)            # benches before the atrium
            w.box(u-.05,u+1.85,-1.65,-.85,.45,.53,'wood','#8a6a48')
        # south-east door of the lab wing, on the recorded steps
        w=W(2);uc=float((np.array([9.6,-40.6])-w.a)@w.t)
        for i in range(3):w.box(uc-1.6,uc+1.6,-1.5+i*.35,0,i*.15,(i+1)*.15,'concrete',CONC,skip='d')
        door(w,uc,1.9,0,2.3,.45);canopy(w,uc-1.6,uc+1.6,3.15,1.2)
        for du in (-1.55,1.5):
            w.box(uc+du,uc+du+.05,-1.45,-.1,1.3,1.36,'metal',STEEL)
            for dd in (-1.4,-.2):w.box(uc+du,uc+du+.05,dd,dd+.05,.3,1.3,'metal',STEEL,skip='ud')
        # north door and the long steps at the east end of the classroom wing
        w=W(14);door(w,w.L-2.2,1.9,0,2.3);canopy(w,w.L-3.6,w.L-.8,2.7,1.1)
        w=W(12)
        for i in range(4):w.box(1.0,9.5,-1.6+i*.4,0,i*.14-.05,(i+1)*.14,'concrete',CONC,skip='d')
        door(w,5.0,2.0,0,2.3,.56);canopy(w,3.4,6.6,3.3,1.3)
        # loading dock with its planted roof, west face of the laboratory wing
        w=W(25);u=w.L-17
        for x in (6.0,14.0,22.0):
            if x<u-4:lamp(w,1.0+round((x-1)/((w.L-2)/15))*(w.L-2)/15,2.7,-.05)
        for k in range(2):
            a=u+k*4.6
            w.q(a,a+3.6,.9,4.0,'metal',DARK,-.012)
            for j in range(9):w.box(a,a+3.6,-.05,-.012,1.05+j*.32,1.13+j*.32,'metal',FRAME,skip='lr')
            for x in (a+.2,a+3.05):w.box(x,x+.35,-.4,-.012,.55,1.0,'metal','#2a2a2a')
        w.box(u-.6,u+8.8,-1.8,0,-.1,.86,'concrete',CONC2,skip='d')
        w.box(u-.8,u+9.0,-2.2,0,4.3,4.62,'concrete',CONC)
        w.flat(u-.55,u+8.75,-1.95,-.1,4.66,'paint','#5d6b3a')
        door(w,u+9.8,1.0,0,2.2,0,1,False,'#5a6266')
        for i in range(5):w.box(u+11.3+i*.55,u+11.7+i*.55,-.55,0,.1,1.5,'metal',STEEL)     # meters
        for k in (2,9):                                                 # downpipes on the piers
            x=1.0+k*(w.L-2)/15
            w.m.tube(w.P(x,-.14,0),w.P(x,-.14,17.6),.07,n=6,slot='metal',color=STEEL,caps=False)
    else:
        w=W(21);w.q(w.L/2-1.2,w.L/2+1.2,0,2.5,'glass',GLASS3,-.02)
        w=W(25);w.q(w.L-17,w.L-8.8,.9,4.0,'metal',DARK,-.016)
    # ---- roof, from the laser scan: low roof 17.2 m, atrium/corridor 21.1, screens 22.7, penthouses 25.1
    PC=(ALU,'#9da4a7',ALU,'#afb4b5');Z=17.15
    # laboratory wing: screen ring then the penthouse
    screen(m,[(-24.3,-44.5),(-13.,-44.5),(-13.,-48.8),(-1.6,-48.8),(.1,2.4),(-12.6,2.4),(-12.6,1.),(-22.,1.),(-22.,-12.),(-23.2,-12.),(-23.2,-28.),(-24.3,-28.)],Z,22.8,PC,lod,False)
    screen(m,[(-19.8,-42.8),(-11.,-42.8),(-11.,-40.6),(-1.9,-40.6),(-.6,1.5),(-9.8,1.5),(-9.8,-1.6),(-18.,-1.6),(-18.,-10.),(-19.,-10.),(-19.,-33.),(-19.8,-33.)],22.8,25.1,(ALU2,'#8d9497',ALU2,'#a3a9ab'),lod)
    # atrium and corridor roof between the two wings
    screen(m,[(-11.6,2.3),(-1.7,2.3),(-1.7,11.2),(9.,11.2),(42.6,19.),(42.6,21.4),(-11.6,16.2)],Z,21.1,PC,lod,False,ROOF)
    screen(m,[(-3.,10.2),(9.2,10.2),(43.,17.8),(43.,19.6),(9.,12.),(-1.5,12.),(-1.5,14.),(-3.,14.)],Z-.02,22.6,PC,lod,False)
    # classroom wing: screen ring and penthouse, rising line of the wing
    screen(m,[(-11.4,15.9),(-8.4,15.6),(10.,15.6),(43.,21.7),(48.,21.6),(48.,32.4),(38.,32.9),(33.,31.6),(8.,26.6),(-11.4,26.9)],Z+.01,22.75,PC,lod,False)
    screen(m,[(-8.4,15.8),(10.,15.8),(46.,22.5),(46.,30.4),(35.,30.4),(10.,24.6),(-8.4,24.6)],22.75,25.1,(ALU2,'#8d9497',ALU2,'#a3a9ab'),lod)
    for v in (-7.,-12.5,-18.,-24.,-29.5,-34.5):                          # fume exhaust stacks in a row
        x,y=XY(-5.4,v);stack(m,x,y,25.1,26.6,.55,lod)
    for u,v in ((-14.8,-19.),(-14.8,-25.),(-5.4,19.),(44.,26.)):
        x,y=XY(u,v);unit(m,x,y,25.15,1.8,1.6,.9,lod)


# ================================================================ Morrill Science Center
MF=[0,3.6,7.0,10.4,13.8]


def mo_floors(z0,z1):
    return [(f,a,b) for f,(a,b) in enumerate(zip(MF,MF[1:])) if a>=z0-.5 and a<z1-2]


def blind(w,z0,z1,lod,col=BRICK,joints=True):
    w.q(0,w.L,z0,z1,'brick',col)
    if lod==0 and z0<0:band(w,BOT,.45,.05,CONC2)


def mo_strips(w,z0,z1,fe,lod):
    """South block: projecting brick piers, tall recessed window strips with concrete spandrels."""
    fl=mo_floors(z0,z1)
    n,bw,m0=bays(w.L,3.4,1.1)
    if not n or not fl:return blind(w,z0,z1,lod)
    za=fl[0][1]+.95;zb=min(fl[-1][2]-.55,z1-.75)
    if lod:
        w.q(0,w.L,z0,z1,'brick',BRICK)
        for k in range(n):w.q(m0+k*bw+.6,m0+(k+1)*bw-.6,za,zb,'glass',GLASS2,-.06)
        return
    holes=[(m0+k*bw+.55,m0+(k+1)*bw-.55,za,zb) for k in range(n)]
    w.holed(0,w.L,z0,z1,holes,'brick',BRICK)
    for k,(u0,u1,_,_) in enumerate(holes):
        w.reveals(u0,u1,za,zb,.4,'brick',BRICKD,CONC)
        z=za
        for f,a,b in fl:
            top=min(b-.85,zb);lit=(k*3+f*7+fe)%11==0
            w.q(u0,u1,z,top,'lit_glass' if lit else 'glass',GLASS2 if lit else GLASS,.4)
            w.q((u0+u1)/2-.035,(u0+u1)/2+.035,z,top,'metal',FRAMEL,.375)
            w.q(u0,u1,top-.62,top-.55,'metal',FRAMEL,.368)
            nz=min(top+1.45,zb) if f<fl[-1][0] else zb
            if nz>top+.05:
                w.q(u0,u1,top,nz,'concrete',CONC if (k+f)%3 else CONC2,.3)
                w.flat(u0,u1,.3,.4,top,'concrete',CONC2,False);w.flat(u0,u1,.3,.4,nz,'concrete',CONC,True)
            z=nz
        w.box(u0-.06,u1+.06,-.1,0,za-.14,za,'concrete',CONC,skip='lr')
    for k in range(n+1):                                   # piers
        u=m0+k*bw
        w.box(u-.3,u+.3,-.2,0,.45 if z0<0 else z0,z1-.5,'brick',BRICK3,skip='d')
    if z0<0:band(w,BOT,.45,.26,CONC2,skip='')
    band(w,z1-.5,z1-.14,.26,CONC,skip='lr')


def mo_pairs(w,z0,z1,fe,lod,skipdoor=None):
    """Middle wings: paired windows over continuous concrete sill bands."""
    fl=mo_floors(z0,z1)
    n,bw,m0=bays(w.L,3.6,.8)
    if not n or not fl:return blind(w,z0,z1,lod)
    wins=[]
    for k in range(n):
        u0=m0+k*bw+(bw-2.6)/2
        for f,a,b in fl:
            if skipdoor and f==0 and u0<skipdoor[1] and u0+2.6>skipdoor[0]:continue
            wins.append((u0,u0+2.6,a+1.0,min(a+2.9,z1-.8),k,f))
    if lod:
        w.q(0,w.L,z0,z1,'brick',BRICK)
        for u0,u1,a,b,k,f in wins:w.q(u0,u1,a,b,'glass',GLASS2,-.06)
        for f,a,b in fl:w.q(0,w.L,a+.78,a+.98,'concrete',CONC,-.06)
        return
    w.holed(0,w.L,z0,z1,[x[:4] for x in wins],'brick',lambda u,z:BRICK2 if int((u-m0+50*bw)/bw)%5==2 else BRICK)
    for u0,u1,a,b,k,f in wins:
        lit=(k*7+f*5+fe)%12==0
        w.reveals(u0,u1,a,b,.26,'brick',BRICKD,CONC)
        w.q(u0,u1,a,b,'lit_glass' if lit else 'glass',GLASS2 if lit else GLASS,.26)
        w.box(u0+1.21,u0+1.39,.04,.26,a,b,'concrete',CONC,skip='ud')
        w.q(u0,u1,a+.55,a+.61,'metal',FRAMEL,.235)
    for u0,u1,a,b,k,f in wins:
        if (k*5+f*2+fe)%3==0:w.q(u0+.2+(k%2)*.5,u1-.6+(k%2)*.3,a-.55,a-.22,'brick',STAIN,-.006) if f else None
    if z0<0 and w.L>9:
        free=lambda u:not skipdoor or u<skipdoor[0]-.8 or u>skipdoor[1]+.8
        for k in range(0,n+1,4):
            u=min(max(m0+k*bw,.45),w.L-.45)
            if free(u):pipe(w,u,z1-.95)
        for k in range(1,n,3):
            u=m0+(k+.5)*bw
            if free(u):louvre(w,u-.6,u+.6,.52,.84,0.,STEEL,.1)
    for f,a,b in fl:
        if skipdoor and f==0:
            band(w,a+.78,a+1.0,.11,CONC,u1=skipdoor[0]);band(w,a+.78,a+1.0,.11,CONC,u0=skipdoor[1])
        else:band(w,a+.78,a+1.0,.11,CONC)
        band(w,min(a+2.9,z1-.8),min(a+3.1,z1-.6),.06,CONC)
    if z0<0:
        if skipdoor:band(w,BOT,.45,.05,CONC2,u1=skipdoor[0]);band(w,BOT,.45,.05,CONC2,u0=skipdoor[1])
        else:band(w,BOT,.45,.05,CONC2)


def mo_fins(w,z0,z1,fe,lod,skipdoor=None):
    """North wing (1966): concrete slab edges, ribbon windows and thin vertical fins between brick ends."""
    fl=mo_floors(z0,z1)
    if w.L<9 or not fl:return blind(w,z0,z1,lod)
    a0=1.8;b0=w.L-1.8
    zz=[(a+.95,min(a+2.85,z1-.8)) for f,a,b in fl]
    if lod:
        w.q(0,w.L,z0,z1,'brick',BRICK)
        w.q(a0,b0,fl[0][1]+.45,z1-.6,'concrete',CONC,-.06)
        for a,b in zz:w.q(a0+.1,b0-.1,a,b,'glass',GLASS2,-.12)
        return
    w.holed(0,w.L,z0,z1,[(a0,b0,a,b) for a,b in zz],'brick',BRICK)
    nb=max(2,round((b0-a0)/1.8));us=[a0+(b0-a0)*k/nb for k in range(nb+1)]
    # precast spandrels, panel by panel, a little proud of the brick ends
    z=fl[0][1]+.45
    for a,b in zz+[(z1-.5,z1-.5)]:
        if a>z+.01:
            for k in range(nb):w.q(us[k],us[k+1],z,a,'concrete',SPAN if (k*5+int(z))%7 else SPAN2,-.08)
            w.ret(a0,-.08,0,z,a,'concrete',SPAN,-1);w.ret(b0,-.08,0,z,a,'concrete',SPAN,1)
            if z<1:w.flat(a0,b0,-.08,0,z,'concrete',SPAN,False)          # higher up the head shelf closes it
        z=b
    for i,(a,b) in enumerate(zz):
        w.reveals(a0,b0,a,b,.38,'concrete',CONC2,CONC)
        for k in range(nb):
            lit=(k*5+i*3)%17==0
            w.q(us[k],us[k+1],a,b,'lit_glass' if lit else 'glass',GLASS2 if lit or (k+2*i)%5==0 else GLASS,.38)
            x=(us[k]+us[k+1])/2;w.q(x-.025,x+.025,a,b,'metal',FRAMEL,.355)
            if (k*3+i)%6==0:w.q(us[k]+.1,x-.03,b-.55,b,'metal','#a9a89c',.362)      # blinds half drawn
        w.box(a0,b0,-.3,-.08,a-.12,a,'concrete',PRE,skip='lr')                  # sill shelf
        w.box(a0,b0,-.3,0,b,b+.14,'concrete',PRE,skip='lr')                     # head shelf
    for u in us:
        if skipdoor and skipdoor[0]-.1<u<skipdoor[1]+.1:
            w.box(u-.09,u+.09,-.56,-.3,3.5,z1-.3,'concrete',PRE);continue
        w.box(u-.09,u+.09,-.56,-.3,fl[0][1]+.2,z1-.3,'concrete',PRE)
    w.box(a0-.3,b0+.3,-.6,0,z1-.62,z1-.44,'concrete',PRE)
    if z0<0:
        band(w,BOT,.45,.05,CONC2)
        for u in (.9,w.L-.9):pipe(w,u,z1-.9)


def entrance(m,w,uc,width,lod,out=2.0,deep=False):
    if lod:
        w.q(uc-width/2,uc+width/2,0,2.6,'glass',GLASS3,-.12);return
    a=uc-width/2;b=uc+width/2
    w.box(a-.45,a,-.3,0,0,3.3,'concrete',CONC,skip='d');w.box(b,b+.45,-.3,0,0,3.3,'concrete',CONC,skip='d')
    w.q(a,b,0,3.05,'metal_panel',ALU2,-.135)
    w.box(a-1.0,b+1.0,-out-1.6,-1.2,-.1,.04,'concrete','#a39e93',skip='d')          # walk
    lamp(w,a-1.0,2.3);lamp(w,b+1.0,2.3)
    bikerack(w,b+1.7,-.5,4)
    w.box(a-2.2,a-1.5,-.9,-.35,0,.95,'metal','#4f5a50',skip='d')                     # litter bin
    door(w,uc,min(width-.5,2.4),-.14,2.3)
    w.q(a+.1,b-.1,2.5,2.95,'glass',GLASS2,-.16)
    w.box(a-.8,b+.8,-out,0,3.3,3.55,'concrete',CONC)
    for u in (a-.6,b+.45):w.box(u,u+.15,-out+.12,-out+.27,0,3.3,'metal',FRAME,skip='ud')
    w.box(a-.6,b+.6,-1.2,-.3,-.1,.06,'concrete',CONC2,skip='d')
    for u in (a-.3,b+.2):w.box(u,u+.1,-.42,-.3,1.9,2.2,'lit_glass','#e6dcb4')


def greenhouse(m,tipa,tipb,rootb,roota,lod):
    """tipa->tipb is the outer end edge (ccw), roota/rootb at the headhouse."""
    A=np.array(tipa,float);B=np.array(tipb,float);C=np.array(rootb,float);D=np.array(roota,float)
    e=2.3;ridge=3.74;Mt=(A+B)/2;Mr=(C+D)/2;mt=(Mt[0],Mt[1],ridge);mr=(Mr[0],Mr[1],ridge)
    for p,q in ((D,A),(A,B),(B,C)):
        w=Wall(m,p,q)
        w.q(0,w.L,BOT,.75,'brick',BRICK2)
        nn_=max(2,round(w.L/1.15)) if lod==0 else 1
        for k in range(nn_):w.q(w.L*k/nn_,w.L*(k+1)/nn_,.75,e,'glass',GHT[(k*3+int(w.L))%5] if lod==0 else GH2)
        if lod==0:
            w.box(0,w.L,-.06,0,.75,.85,'concrete',CONC,skip='lr');w.box(0,w.L,-.07,0,e-.08,e+.04,'metal',ALUG,skip='lr')
            n=max(2,round(w.L/1.15))
            for k in range(n+1):
                u=min(max(w.L*k/n,.04),w.L-.04);w.box(u-.035,u+.035,-.04,0,.85,e-.08,'metal',ALUG,skip='ud')
    P=lambda p:(p[0],p[1],e)
    for side,quad in enumerate(([P(D),P(A),mt,mr],[P(B),P(C),mr,mt])):
        if lod:m.poly(quad,'glass',GH)
        else:
            a_,b_,c_,d_=[np.array(x) for x in quad]
            for k in range(17):
                t,t2=k/17,(k+1)/17
                m.poly([tuple(x) for x in (a_+(b_-a_)*t,a_+(b_-a_)*t2,d_+(c_-d_)*t2,d_+(c_-d_)*t)],'glass',GHT[(k*3+side*2)%5])
        if lod==0:
            a_,b_,c_,d_=[np.array(x) for x in quad]
            up=np.cross(b_-a_,d_-a_);up/=np.linalg.norm(up)
            hi_a,hi_b=(d_,c_)                                    # propped ridge vent sashes
            for k in (3,8,13):
                t,t2=k/17,(k+2)/17
                q0=hi_a+(hi_b-hi_a)*t;q1=hi_a+(hi_b-hi_a)*t2
                low0=a_+(b_-a_)*t;low1=a_+(b_-a_)*t2
                p0=q0+(low0-q0)*.34+up*.3;p1=q1+(low1-q1)*.34+up*.3
                m.poly([tuple(p0),tuple(p1),tuple(q1+up*.05),tuple(q0+up*.05)],'glass','#8fa09c')
            a,b,c,d=[np.array(x) for x in quad]
            nn=np.cross(b-a,d-a);nn/=np.linalg.norm(nn)
            for k in range(17):
                t=(k+.02)/17.04;t2=t+.004
                m.poly([tuple(x+nn*.025) for x in (a+(b-a)*t,a+(b-a)*t2,d+(c-d)*t2,d+(c-d)*t)],'metal',ALUG)
    m.poly([P(A),P(B),mt],'glass',GH2)
    if lod==0:
        m.tube((mt[0],mt[1],ridge+.03),(mr[0],mr[1],ridge+.03),.09,n=5,slot='metal',color=ALUG)
        w=Wall(m,A,B);door(w,w.L/2,1.0,-.05,2.15,0,1,True,ALUG)
        w.box(0,w.L,-.05,0,e-.02,e+.06,'metal',ALUG,skip='lr')
        for u,z in ((w.L*.2,e+.35),(w.L*.33,2.95),(w.L*.67,2.95),(w.L*.8,e+.35)):w.box(u-.03,u+.03,-.04,0,e+.06,z,'metal',ALUG,skip='ud')
        louvre(w,w.L/2-.4,w.L/2+.4,2.45,3.0,-.02,STEEL,.12)


def morrill(b,lod,m):
    convex(b['ring']);R=b['ring'];n=len(R);V=lambda *i:[R[k] if isinstance(k,int) else list(k) for k in i]
    J=(-4.73,19.36);K=(4.26,-10.05);N=(-11.48,82.61);Pn=(19.5,-59.94)
    parts=[('south',V(20,21,47,Pn,54,55,56,57,K,J,15,16,17,18,19),13.86),
           ('mid',V(57,58,59,60,61,62,J,K),14.0),
           ('link',V(J,62,63,N,2,3,4,5,6,7,8,9,10,11,12,13,14,15),10.5),
           ('north',V(63,0,1,N),14.0),
           ('annex',V(47,48,49,50,51,52,53,54,Pn),5.0)]
    W=lambda e:Wall(m,R[e],R[(e+1)%n])
    def span(w,x,y,half):
        u=float((np.array([x,y])-w.a)@w.t);return (u-half,u+half)
    def draw(w,z0,z1,key,fe):
        if fe>=0:
            f=W(fe);whole=abs(f.L-w.L)<.3
        if key=='annex':
            w.q(0,w.L,z0,z1,'brick',BRICK2)
            if w.L>4:
                if lod==0:
                    w.q(.6,w.L-.6,1.2,3.4,'glass',GLASS,-.012)
                    for u in np.arange(.6,w.L-.55,1.5):w.box(u-.04,u+.04,-.08,0,1.2,3.4,'metal',FRAMEL,skip='ud')
                    for z in (1.12,3.4):w.box(.5,w.L-.5,-.12,0,z,z+.12,'concrete',CONC,skip='lr')
                else:w.q(.6,w.L-.6,1.2,3.4,'glass',GLASS2,-.012)
        elif key=='south' and fe<0 and z0<0 and w.L>8:                  # south wall above the glasshouse
            blind(w,z0,3.6,lod);mo_strips(w,3.6,z1,fe,lod)
        elif w.L<3.3 or (fe<0 and z0<0):blind(w,z0,z1,lod)
        elif key=='south':
            if fe in(15,17,19) or (fe<0):mo_pairs(w,z0,z1,fe,lod)          # short returns and roof steps
            elif fe==20:                                                    # western entrance (record porch)
                sd=span(w,-12,-57.8,3.0)
                mo_pairs(w,z0,z1,fe,lod,skipdoor=sd);entrance(m,w,(sd[0]+sd[1])/2,3.4,lod,1.8)
            else:mo_strips(w,z0,z1,fe,lod)
        elif key=='mid':
            if fe==60:
                sd=span(w,18.6,11.8,3.3)
                mo_pairs(w,z0,z1,fe,lod,skipdoor=sd);entrance(m,w,(sd[0]+sd[1])/2,3.8,lod,2.4)
            else:mo_pairs(w,z0,z1,fe,lod)
        elif key=='link':
            if fe in(10,62) and w.L>20:                                    # the east-west passage
                sd=span(w,*((-13.0,30.5) if fe==10 else (4.5,30.5)),3.3)
                mo_pairs(w,z0,z1,fe,lod,skipdoor=sd);entrance(m,w,(sd[0]+sd[1])/2,3.6,lod,1.6)
            else:mo_pairs(w,z0,z1,fe,lod)
        else:
            if fe in(0,):
                blind(w,z0,z1,lod)
                u=w.L*.5
                if lod==0:
                    w.q(u-.7,u+.7,2.9,12.6,'glass',GLASS,-.012)
                    for z in np.arange(2.9,12.7,1.21):w.box(u-.85,u+.85,-.12,0,z-.05,z+.05,'concrete',CONC)
                    door(w,u,1.9,0,2.3,0,2,False,'#5d686c');canopy(w,u-1.5,u+1.5,2.55,1.1,CONC2)
                    w.box(1.5,4.5,-.5,0,0,1.6,'metal_panel',ALU2,skip='d')
                    for z in MF[1:4]:
                        band(w,z-.1,z+.1,.06,CONC,u1=u-.9);band(w,z-.1,z+.1,.06,CONC,u0=u+.9)
                    for x in (.3,w.L*.27,w.L*.73,w.L-.75):w.box(x,x+.45,-.14,0,.45,z1-.6,'brick',BRICK3,skip='d') if not(1.2<x<4.8) else None
                    for k in (1,2,3):louvre(w,w.L*.78,w.L*.78+1.6,MF[k]+1.4,MF[k]+2.5)
                    pipe(w,w.L*.22,z1-.9);lamp(w,u+1.7)
                else:w.q(u-.7,u+.7,2.9,12.6,'glass',GLASS2,-.012)
            elif fe==63:
                sd=span(w,13.0,70.2,2.8)
                mo_fins(w,z0,z1,fe,lod,skipdoor=sd);entrance(m,w,(sd[0]+sd[1])/2,3.0,lod,1.4)
            else:mo_fins(w,z0,z1,fe,lod)
        coping(w,z1,CONC,lod)
    parts_walls(m,[p for p in parts],R,draw)
    for key,poly,top in parts:flatroof(m,poly,top-.55,col=ROOF if key!='mid' else ROOF2)
    # ---- glasshouses
    X=(20.39,-105.13)
    for f in ((27,28,29,26),(31,32,33,30),(35,36,37,34),(39,40,X,38)):
        greenhouse(m,*[R[k] if isinstance(k,int) else k for k in f],lod)
    head=V(26,29,30,33,34,37,38,X,41,42,43)
    for i,p in enumerate(head):
        q=head[(i+1)%len(head)];w=Wall(m,p,q)
        if w.L<.3:continue
        w.q(0,w.L,BOT,3.55,'brick',BRICK)
        if lod==0:
            w.box(0,w.L,-.08,0,3.4,3.62,'concrete',CONC,skip='lr')
            if w.L>15:                                                        # east face: windows and service doors
                for u in np.arange(2.0,w.L-5,3.4):
                    w.q(u,u+1.8,1.0,2.6,'glass',GLASS,-.012);w.box(u-.1,u+1.9,-.1,0,.9,1.0,'concrete',CONC)
                    w.box(u+.87,u+.93,-.04,-.012,1.0,2.6,'metal',FRAMEL,skip='ud')
                door(w,w.L-2.6,1.8,0,2.2,0,2,False,'#59666a');lamp(w,w.L-4.2)
                for u in np.arange(3.7,w.L-5,10.2):pipe(w,float(u),3.1,-.12,False)
            elif w.L>6:
                louvre(w,w.L*.5-.8,w.L*.5+.8,1.3,2.4);pipe(w,w.L-.5,3.1,-.12,False)
    flatroof(m,head,3.55)
    hc=np.mean(np.array(head,float),axis=0)
    stack(m,float(R[41][0])-2.4,float(R[41][1])+2.4,3.5,8.2,.34,lod)                    # boiler flue
    if lod==0:
        for k in range(4):
            c=np.array(R[41],float)*(k+1)/5.5+np.array(R[42],float)*(1-(k+1)/5.5)-np.array([2.0,.3])
            unit(m,float(c[0]),float(c[1]),3.55,1.6,1.1,.7,lod)
    # glazed neck and the faceted south glasshouse against the main block
    for p,q in ((25,26),(43,44)):
        w=Wall(m,R[p],R[q]);w.q(0,w.L,BOT,.6,'brick',BRICK2);w.q(0,w.L,.6,2.8,'glass',GH2)
        if lod==0:
            for u in np.linspace(.05,w.L-.05,6):w.box(u-.035,u+.035,-.04,0,.6,2.8,'metal',ALUG,skip='ud')
    flatroof(m,V(25,26,43,44),2.8,'metal_panel',ALUG)
    a=np.array(R[21],float);t=np.array(R[47],float)-a;t/=np.linalg.norm(t)
    ap=[22,23,24,25,44,45,46,47]
    for i in range(len(ap)-1):
        p=np.array(R[ap[i]],float);q=np.array(R[ap[i+1]],float);w=Wall(m,p,q)
        if ap[i]!=25:
            w.q(0,w.L,BOT,.7,'brick',BRICK2);w.q(0,w.L,.7,2.6,'glass',GH2)
            if lod==0:
                w.box(0,w.L,-.05,0,2.52,2.64,'metal',ALUG,skip='lr')
                for u in np.linspace(.04,w.L-.04,max(2,round(w.L/1.1)+1)):w.box(u-.03,u+.03,-.04,0,.7,2.52,'metal',ALUG,skip='ud')
        pa=a+t*((p-a)@t)+np.array([t[1],-t[0]])*.03;qa=a+t*((q-a)@t)+np.array([t[1],-t[0]])*.03
        P3=(p[0],p[1],2.6);Q3=(q[0],q[1],2.6);QA=(qa[0],qa[1],3.4);PA=(pa[0],pa[1],3.4)
        for tri in ((P3,Q3,QA),(P3,QA,PA)):
            v0,v1,v2=[np.array(x) for x in tri];nz=np.cross(v1-v0,v2-v0)
            if np.linalg.norm(nz)>.05 and nz[2]>0:m.poly(list(tri),'glass',GH)
    # ---- roofs: plant houses and the forest of fume stacks
    ax=(-.2926,.9562);A=np.array(ax)
    block(m,-5.0,-29,*ax,22,9,13.25,16.4,'brick',BRICK2,louvre=5,lod=lod)
    block(m,6,9,*ax,13,7,13.4,16.2,'metal_panel',ALU2,louvre=4,lod=lod)
    block(m,11,80,.9562,.2926,16,8,13.4,16.2,'brick',BRICK2,louvre=4,lod=lod)
    block(m,-20,-1,.956,.293,8,9,13.25,15.4,'concrete',CONC2,lod=lod)
    for c,k,step,z,h in (((-2.0,-56),9,3.6,13.25,17.6),((-13,-8),5,3.0,13.3,17.2),((8.5,1),4,3.4,13.4,18.0),
                         ((-12,37),6,4.2,9.9,13.0)):
        p=np.array(c,float)
        for i in range(k):
            q=p+A*i*step
            stack(m,float(q[0]),float(q[1]),z,h-(i%3)*.35,.28 if i%2 else .36,lod)
        if lod==0:                                                      # duct run beside the stacks
            v=np.array([A[1],-A[0]])*1.3
            m.tube((*(p+v),z+.75),(*(p+A*(k-1)*step+v),z+.75),.38,n=6,slot='metal',color=ALU2)
            for i in range(k):
                q=p+A*i*step
                m.tube((*q,z+.75),(*(q+v),z+.75),.2,n=5,slot='metal',color=ALU2,caps=False)
                m.tube((*(q+v),z+.2),(*(q+v),z+.6),.08,n=4,slot='metal',color=DARK,caps=False)
    for x,y,z in ((-16,3,13.3),(-6,-47,13.3),(8,-42,13.3),(5,18,13.4),(-18,70,9.9),(2,73,13.4),(20,86,13.4),(-6,55,9.9),(-4,-18,13.3)):
        unit(m,x,y,z,2.4,1.6,1.2,lod)


def build(b,lod,m,pieces):
    (isb if b['id']=='toa-10815' else morrill)(b,lod,m)
