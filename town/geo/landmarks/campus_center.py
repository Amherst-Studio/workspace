"""Murray D. Lincoln Campus Center (toa-10785) and the Student Union (toa-10770), UMass Amherst.

KNOWN (record / read on the web, text only)
  Footprint rings, heights 46.0 m and 13.4 m, the little blocks on the Union's east face (record 'stairs').
  Campus Center: Marcel Breuer, Brutalist concrete, about 1970, hotel floors inside, antenna spire 62.5 m (Wikipedia).
  Union: Louis Warren Ross 1957, modernist; renovated 2020 by Shepley Bulfinch: two-storey portico closed with a new
  curtain wall, ballroom moved up to the top floor with a wide window system toward the lawn and pond; a curved
  brick vestibule entrance (search summary).
  Campus Center facade by level (architectuul.com): two lower floors differ, recessed windows mark the hotel
  floors, floors 8-9 have another pattern, the top two carry sun screens; visible stair towers north and at an end.
  Union (a weak secondary page, reg.skillnation.in): limestone-framed bays with hopper windows, west portico with
  granite piers, curved bays with limestone piers at the south-west corner, octagonal upper windows on the south,
  curtain walls east and west.
INFERRED (from memory and the ring's shape)
  Shape of the precast units, which bays hold the north stair shaft, the southern projection as the lift core,
  recessed base, storey heights, bay counts, the pattern of the sun screens, which ring edge is which feature.
INVENTED
  Exact window sizes, colours, doors, canopies, service side fittings, all roof plant.
The plaza platform, its steps and the bridge between the two are deck records and are not built here."""
import math
import numpy as np

NAME='campus_center'
IDS=['toa-10785','toa-10770']
BOT=-1.2


class Wall:
    """One footprint edge. s runs along it, d is depth INTO the building (negative projects), z up."""
    def __init__(s,m,a,b):
        s.m=m;s.a=np.array(a,float);v=np.array(b,float)-s.a;s.L=float(np.linalg.norm(v));s.t=v/s.L;s.n=np.array([s.t[1],-s.t[0]])
    def P(s,u,d,z):
        p=s.a+s.t*u-s.n*d;return (p[0],p[1],z)
    def q(s,u0,u1,z0,z1,slot,col,d=0.):
        if u1-u0<.005 or z1-z0<.005:return
        s.m.poly([s.P(u0,d,z0),s.P(u1,d,z0),s.P(u1,d,z1),s.P(u0,d,z1)],slot,col)
    def face(s,pts,slot,col):
        """pts: (u,d,z), counter-clockwise seen from outside."""
        s.m.poly([s.P(*p) for p in pts],slot,col)
    def flat(s,u0,u1,d0,d1,z,slot,col,up=True):
        p=[(u0,d0,z),(u1,d0,z),(u1,d1,z),(u0,d1,z)]
        s.face(p if up else p[::-1],slot,col)
    def ret(s,u,d0,d1,z0,z1,slot,col,facing):
        """Side face at u between depths d0<d1. facing +1 looks toward +s, -1 toward -s."""
        p=[(u,d1,z0),(u,d0,z0),(u,d0,z1),(u,d1,z1)]        # looks toward -s
        s.face(p if facing<0 else p[::-1],slot,col)
    def box(s,u0,u1,d0,d1,z0,z1,slot,col,skip='',back=False):
        """skip: f(front) l r u d. The back is left out unless the box stands free."""
        if back:s.face([(u1,d1,z0),(u0,d1,z0),(u0,d1,z1),(u1,d1,z1)],slot,col)
        if 'f' not in skip:s.q(u0,u1,z0,z1,slot,col,d0)
        if 'l' not in skip:s.ret(u0,d0,d1,z0,z1,slot,col,-1)
        if 'r' not in skip:s.ret(u1,d0,d1,z0,z1,slot,col,1)
        if 'u' not in skip:s.flat(u0,u1,d0,d1,z1,slot,col,True)
        if 'd' not in skip:s.flat(u0,u1,d0,d1,z0,slot,col,False)
    def opening(s,u0,u1,z0,z1,d,slot,col):
        """Four reveal faces of a rectangular hole from the wall plane back to depth d."""
        s.ret(u0,0,d,z0,z1,slot,col,1);s.ret(u1,0,d,z0,z1,slot,col,-1)
        s.flat(u0,u1,0,d,z0,slot,col,True);s.flat(u0,u1,0,d,z1,slot,col,False)
    def holed(s,u0,u1,z0,z1,holes,slot,col):
        """Wall panel with rectangular holes [(u0,u1,z0,z1)] left open."""
        us=sorted({u0,u1,*[h[0] for h in holes],*[h[1] for h in holes]})
        for a,b in zip(us,us[1:]):
            mid=(a+b)/2;z=z0
            for h in sorted([h for h in holes if h[0]<mid<h[1]],key=lambda h:h[2]):
                s.q(a,b,z,h[2],slot,col);z=h[3]
            s.q(a,b,z,z1,slot,col)


# ---------------------------------------------------------------- Campus Center
CONC='#b4ada0';CONC2='#aca598';ENDC='#a9a294';ENDC2='#a19a8d';SHADE='#918b7f';GLASS='#2b3942';GLASS2='#34434c';FRAME='#4a4c4d';DARK='#3a3d3f'
BASE=5.3;BAND=6.4;FH=3.4;NF=9;TOPF=BAND+NF*FH;TOPH=TOPF+3.5;PAR=42.3;CORE=45.4
LONG={6:22,12:7,0:10}      # ring edge -> window bays


def precast(w,u0,u1,z0,z1,col,lit):
    """One storey-high moulded unit: flat rim, eight splayed faces, window set 0.55 m back."""
    W=u1-u0;H=z1-z0
    def oct_(ix,ib,it,c):
        a,b,l,r=u0+ix,u1-ix,z0+ib,z1-it
        return [(a+c,l),(b-c,l),(b,l+c),(b,r-c),(b-c,r),(a+c,r),(a,r-c),(a,l+c)]
    O=oct_(.14,.16,.14,.34);I=oct_(.52,.80,.46,.14);d=.56
    R=[(u0,z0),(u1,z0),(u1,z1),(u0,z1)]
    for k in range(4):
        a,b=O[2*k],O[2*k+1];p,q=R[k],R[(k+1)%4]
        w.face([(p[0],0,p[1]),(q[0],0,q[1]),(b[0],0,b[1]),(a[0],0,a[1])],'concrete',col)
        c=O[(2*k+2)%8]
        w.face([(q[0],0,q[1]),(c[0],0,c[1]),(b[0],0,b[1])],'concrete',col)
    for k in range(8):
        a,b,c,e=O[k],O[(k+1)%8],I[(k+1)%8],I[k]
        sill=k in(7,0,1)
        w.face([(a[0],0,a[1]),(b[0],0,b[1]),(c[0],d,c[1]),(e[0],d,e[1])],'concrete',SHADE if sill and k==0 else col)
    w.face([(x,d,z) for x,z in I],'lit_glass' if lit else 'glass',GLASS2 if lit else GLASS)
    mu=(u0+u1)/2;w.q(mu-.025,mu+.025,z0+.80,z1-.46,'metal',FRAME,d-.02)


def board_wall(w,z0,z1,step=1.7):
    """Blank board-formed concrete: two tones by strip and pour, a darker streak under the coping."""
    n=max(1,round(w.L/step));zs=np.linspace(z0,z1,max(2,round((z1-z0)/FH)+1))
    for i in range(n):
        for j,(a,b) in enumerate(zip(zs,zs[1:])):
            w.q(w.L*i/n,w.L*(i+1)/n,a,b,'concrete',ENDC if (i+j//2)%2 else ENDC2)


# North face: a solid stair shaft breaks the long grid (record edge 6, bays SHAFT)
SHAFT=(6,7)
LEV=lambda f:BAND+f*FH


def slot_floor(w,u,bw,z,col,lit):
    """Floors 8 and 9: a flat precast panel with two tall narrow windows set 0.3 m back."""
    holes=[(u+bw*.14,u+bw*.40,z+.55,z+2.85),(u+bw*.60,u+bw*.86,z+.55,z+2.85)]
    w.holed(u,u+bw,z,z+FH,holes,'concrete',col)
    for h in holes:
        w.opening(*h,.3,'concrete',CONC2);w.q(*h,'lit_glass' if lit else 'glass',GLASS2 if lit else GLASS,.3)


def ribbon(w,u,bw,z):
    """Floor 2: glazing set back between slim concrete blades, reads differently from the hotel above."""
    w.flat(u,u+bw,0,.45,z+.5,'concrete',SHADE,True);w.flat(u,u+bw,0,.45,z+3.0,'concrete',SHADE,False)
    w.q(u,u+bw,z,z+.5,'concrete',CONC2);w.q(u,u+bw,z+3.0,z+FH,'concrete',CONC)
    w.q(u,u+bw,z+.5,z+3.0,'glass',GLASS2,.45)
    for x in(u,u+bw/2):w.box(x-.07 if x>u else x,x+.07 if x>u else x+.14,.02,.45,z+.5,z+3.0,'concrete',CONC,skip='ud')


def screens(w,m0,bw,k):
    """Floors 10 and 11: deep glass with a sun screen of blades and staggered hoods."""
    u=m0+k*bw;dt=1.0
    for l,(z0,z1) in enumerate(((LEV(8),TOPF),(TOPF,TOPH))):
        w.q(u,u+bw,z0,z1,'glass',GLASS if (k+l)%5 else GLASS2,dt)
        hz=z0+(2.15 if (k+l)%2 else 2.6)
        w.box(u+.12,u+bw-.12,.04,.55,hz,hz+.16,'concrete',CONC,skip='')
        if (k+l)%2==0:w.box(u+bw/2-.07,u+bw/2+.07,.08,.5,z0+.2,hz,'concrete',CONC2,skip='ud')
    w.box(u,u+bw,0,dt,TOPF-.14,TOPF+.14,'concrete',CONC,skip='lrb' if False else 'lr')


def end_wall(w,z1):
    """Blank end with the corridor windows: one recessed slot per floor in a sunk vertical channel."""
    mid=w.L/2
    holes=[(mid-.55,mid+.55,LEV(f)+.8,LEV(f)+2.75) for f in range(NF+1)]
    w.holed(0,w.L,BOT,z1,holes,'concrete',ENDC)
    for h in holes:
        w.opening(*h,.55,'concrete',SHADE);w.q(*h,'glass',GLASS,.55)
        w.box(h[0]-.14,h[1]+.14,-.1,0,h[2]-.16,h[2]-.004,'concrete',CONC)


def core_face(w,z1):
    mid=w.L/2
    holes=[(u,u+.45,LEV(f)+.8,LEV(f)+2.7) for f in range(NF+1) for u in(2.6,w.L-3.05)]
    w.holed(0,w.L,BOT,z1,holes,'concrete',ENDC)
    for h in holes:
        w.opening(*h,.4,'concrete',SHADE);w.q(*h,'glass',GLASS,.4)
        w.box(h[0]-.12,h[1]+.12,-.14,0,h[2]-.14,h[2]-.004,'concrete',CONC)
    for u in(mid-1.5,mid+1.1):w.box(u,u+.4,-.3,0,BASE,z1,'concrete',CONC,skip='')


def tower(b,lod,m):
    R=b['ring'];n=len(R);W=[Wall(m,R[i],R[(i+1)%n]) for i in range(n)]
    core=(13,14,15)
    for i,w in enumerate(W):
        if i in LONG:continue
        top=CORE if i in core else PAR
        if lod:
            w.q(0,w.L,BOT,top,'concrete',ENDC)
        else:
            if i in(1,11):end_wall(w,top)
            elif i==14:core_face(w,top)
            else:board_wall(w,BOT,top)
            for f in range(NF+2):
                if i not in(1,11,14):w.q(0,w.L,BASE+f*FH+.9,BASE+f*FH+.96,'concrete',SHADE,-.006)
    for i,nb in LONG.items():
        w=W[i];bw=min(2.85,(w.L-1.1)/nb);m0=(w.L-bw*nb)/2;m1=w.L-m0
        # solid end margins, full height
        for a,c,side in((0,m0,0),(m1,w.L,1)):
            w.q(a,c,BOT,PAR,'concrete',CONC)
        shaft=SHAFT if i==6 else ()
        if lod:
            w.q(m0,m1,BOT,BASE,'glass',DARK,.0)
            w.q(m0,m1,BASE,LEV(8),'concrete',CONC)
            w.q(m0,m1,LEV(8),TOPH,'glass',GLASS)
            w.q(m0,m1,TOPH,PAR,'concrete',CONC)
            w.q(m0,m1,LEV(0)+.5,LEV(0)+3.0,'glass',GLASS2,-.008)
            w.q(m0,m1,TOPF-.15,TOPF+.25,'concrete',CONC,-.008)
            for k in range(nb):
                u=m0+k*bw
                if k in shaft:continue
                w.q(u-.14,u+.14,LEV(8),TOPH,'concrete',CONC,-.012)
                for z in(LEV(8)+2.4,TOPF+2.4):w.q(u+.14,u+bw-.14,z,z+.18,'concrete',CONC,-.008)
                for f in range(1,6):w.q(u+.4,u+bw-.4,LEV(f)+.6,LEV(f)+FH-.4,'glass',GLASS,-.008)
                for f in(6,7):
                    for x in(.14,.60):w.q(u+bw*x,u+bw*(x+.26),LEV(f)+.55,LEV(f)+2.85,'glass',GLASS,-.008)
            if shaft:
                w.q(m0+shaft[0]*bw,m0+(shaft[-1]+1)*bw,BOT,CORE,'concrete',ENDC,-.03)
            continue
        # base: recessed glass wall under the slab
        dp=2.1
        w.ret(m0,0,dp,BOT,BASE,'concrete',CONC2,1);w.ret(m1,0,dp,BOT,BASE,'concrete',CONC2,-1)
        w.flat(m0,m1,0,dp,BASE,'concrete',SHADE,False);w.flat(m0,m1,0,dp,.04,'concrete','#8d887e',True)
        w.q(m0,m1,BOT,.45,'concrete',SHADE,dp)
        ng=round((m1-m0)/bw*1.5);gw=(m1-m0)/ng
        doors={ng//2-1,ng//2,ng//2+1} if i!=12 else {ng//2}
        for k in range(ng):
            u=m0+k*gw
            w.q(u,u+gw,.45,3.1,'glass',GLASS2,dp);w.q(u,u+gw,3.1,BASE,'glass',GLASS,dp)
            w.box(u-.05,u+.05,dp-.14,dp,.04,BASE,'metal',FRAME,skip='ud')
            if k in doors:
                for a,c in((u+.12,u+gw/2-.02),(u+gw/2+.02,u+gw-.12)):
                    w.box(a,a+.07,dp-.07,dp,.04,2.25,'metal','#8c8f90',skip='d')
                    w.box(c-.07,c,dp-.07,dp,.04,2.25,'metal','#8c8f90',skip='d')
                    w.q(a+.07,c-.07,2.17,2.25,'metal','#8c8f90',dp-.07);w.q(a+.07,c-.07,.05,.3,'metal','#8c8f90',dp-.07)
                    w.box(a+.12,c-.12,dp-.13,dp-.09,1.05,1.1,'metal','#c2c2bc')
        w.box(m0,m1,dp-.12,dp,3.06,3.16,'metal',FRAME,skip='lr')
        # tapered piers carrying the slab, every third bay
        for k in range(0,nb+1,3 if nb%3==0 else 2 if nb<9 else 3):
            u=m0+k*bw
            u=min(max(u,m0+.55),m1-.55)
            lo=[(u-.3,.55),(u+.3,.55),(u+.3,1.25),(u-.3,1.25)];hi=[(u-.55,0.03),(u+.55,.03),(u+.55,1.4),(u-.55,1.4)]
            for e in range(4):
                (a,ad),(c,cd)=lo[e],lo[(e+1)%4];(A,Ad),(C,Cd)=hi[e],hi[(e+1)%4]
                w.face([(a,ad,0),(c,cd,0),(C,Cd,BASE),(A,Ad,BASE)],'concrete',CONC2)
        # transfer beam with a shadow lip
        w.q(m0,m1,BASE,BAND-.22,'concrete',CONC2)
        w.box(m0,m1,-.22,0,BAND-.22,BAND,'concrete',CONC,skip='')
        dt=1.0
        for k in range(nb):
            u=m0+k*bw
            if k in shaft:continue
            ribbon(w,u,bw,LEV(0))
            for f in range(1,6):          # hotel floors 3 to 7: the moulded units
                h=(k*7+f*13+i)%17
                precast(w,u,u+bw,LEV(f),LEV(f+1),CONC if (k*3+f*5)%7>1 else CONC2,h in(0,5))
            for f in(6,7):slot_floor(w,u,bw,LEV(f),CONC if (k+f)%5 else CONC2,(k*5+f)%11==0)
            screens(w,m0,bw,k)
        # projecting ledges between the three kinds of floor, broken by the shaft
        runs=[(m0,m1)] if not shaft else [(m0,m0+shaft[0]*bw),(m0+(shaft[-1]+1)*bw,m1)]
        for a,c in runs:
            w.ret(a,0,.45,LEV(0)+.5,LEV(0)+3.0,'concrete',CONC2,1);w.ret(c,0,.45,LEV(0)+.5,LEV(0)+3.0,'concrete',CONC2,-1)
            for z in(LEV(1),LEV(6),LEV(8)):w.box(a,c,-.18,0,z-.14,z+.1,'concrete',CONC,skip='')
            # ends of the screen recess and its floor, soffit
            w.ret(a,0,dt,LEV(8),TOPH,'concrete',CONC2,1);w.ret(c,0,dt,LEV(8),TOPH,'concrete',CONC2,-1)
            w.flat(a,c,0,dt,LEV(8),'concrete',CONC,True);w.flat(a,c,0,dt,TOPH,'concrete',SHADE,False)
            n=round((c-a)/bw)
            for k in range(1,n):
                u=a+k*bw;w.box(u-.1,u+.1,.0,dt,LEV(8),TOPH,'concrete',CONC,skip='udb')
            w.q(a,c,TOPH,PAR,'concrete',CONC)
        if shaft:
            a,c=m0+shaft[0]*bw,m0+(shaft[-1]+1)*bw
            slits=[(a+1.1,a+1.55,LEV(f)+1.0,LEV(f)+2.9) for f in range(NF+1)]+[(c-1.55,c-1.1,LEV(f)+2.2,LEV(f)+3.0) for f in range(NF+1)]
            w.holed(a,c,BAND,CORE,slits,'concrete',ENDC)
            for h in slits:w.opening(*h,.35,'concrete',SHADE);w.q(*h,'glass',GLASS,.35)
            w.q(a,c,BOT,BAND,'concrete',ENDC2)
            for f in range(NF+2):w.q(a,c,BASE+f*FH+.9,BASE+f*FH+.96,'concrete',SHADE,-.006)
            # head house above the roof
            z=PAR-.7
            w.face([(c,4,z),(a,4,z),(a,4,CORE),(c,4,CORE)],'concrete',ENDC)
            w.ret(a,0,4,PAR,CORE,'concrete',ENDC2,-1);w.ret(c,0,4,PAR,CORE,'concrete',ENDC2,1)
            w.ret(a,.3,4,z,PAR,'concrete',ENDC2,-1);w.ret(c,.3,4,z,PAR,'concrete',ENDC2,1)
            w.flat(a,c,0,4,CORE,'roof_membrane','#77736b',True)
            w.q(a+1.2,a+2.2,.02,2.3,'metal',DARK,-.012);w.box(a+.9,a+2.5,-.8,0,2.55,2.7,'concrete',CONC)
    # roof, parapet backs and coping
    ring=[(p[0],p[1],PAR-.7) for p in R]
    m.poly(ring,'roof_membrane','#6d6a64')
    if lod==0:
        for i,w in enumerate(W):
            if i not in core:
                runs=[(0,w.L)]
                if i==6:
                    nb=LONG[6];bw=min(2.85,(w.L-1.1)/nb);m0=(w.L-bw*nb)/2
                    runs=[(0,m0+SHAFT[0]*bw),(m0+(SHAFT[-1]+1)*bw,w.L)]
                for a,c in runs:
                    w.face([(c,.3,PAR-.7),(a,.3,PAR-.7),(a,.3,PAR),(c,.3,PAR)],'concrete',CONC2)
                    w.flat(a,c,0,.3,PAR,'concrete',CONC,True)
    # core tower: back wall and lid; it stands above the roof
    a,bb,c,d=[np.array(R[i],float) for i in(13,14,15,0)]
    back=(a-bb)/np.linalg.norm(a-bb)
    a2=a+back*4;d2=d+(d-c)/np.linalg.norm(d-c)*4
    loop=[a,bb,c,d,d2,a2]
    for p,q in((d,d2),(d2,a2),(a2,a)):
        Wall(m,p,q).q(0,float(np.linalg.norm(q-p)),PAR-.7,CORE,'concrete',ENDC)
    m.poly([(p[0],p[1],CORE) for p in loop],'roof_membrane','#77736b')
    core_w=W[14]
    if lod==0:
        core_w.q(5.2,6.3,.02,2.3,'metal',DARK,-.01);core_w.box(4.9,6.6,-.9,0,2.55,2.7,'concrete',CONC)
        for k in range(8):core_w.box(7.6,10.4,-.07,0,1.0+k*.22,1.12+k*.22,'metal',DARK,skip='lr')
    else:
        for u in(2.6,core_w.L-3.0):core_w.q(u,u+.5,BAND,TOPF,'glass',DARK,-.008)
    # roof plant and mast, placed on the long axis
    north=W[6]
    def plant(u,d,sx,sy,z,h,col,slot='metal_panel'):
        north.box(u,u+sx,d,d+sy,z,z+h,slot,col,skip='d')
        north.face([(u+sx,d+sy,z),(u,d+sy,z),(u,d+sy,z+h),(u+sx,d+sy,z+h)],slot,col)
    plant(8,5,11,8,PAR-.7,3.5,'#8f8a80','concrete')
    plant(46,6,9,7,PAR-.7,2.8,'#9a958b','concrete')
    if lod==0:
        for u,d in((23,4),(27,4),(31,4),(23,10),(58,9),(40,4)):
            plant(u,d,2.4,3.0,PAR-.7,1.4,'#8b9092')
            north.box(u+.4,u+2.0,d+.6,d+2.4,PAR+.7,PAR+1.0,'metal',DARK,skip='d')
        for k in range(9):m.tube(north.P(11+k*4.6,15,PAR-.7),north.P(11+k*4.6,15,PAR+.2),.22,n=6,slot='metal',color='#777b7c')
        m.box(*[v for p in((north.P(33,11,0)),) for v in(p[0]-.6,p[0]+.6,p[1]-.6,p[1]+.6)],PAR-.7,PAR+.6,'metal_panel','#8b9092',skip='d')
    # antenna spire on the core
    cx,cy=(a+bb+c+d)/4
    m.tube((cx,cy,CORE),(cx,cy,54),.28,.18,n=5,slot='metal',color='#8d9193',caps=False)
    m.tube((cx,cy,54),(cx,cy,62.4),.14,.05,n=4,slot='metal',color='#a5483c',caps=False)
    if lod==0:
        for z in(49,52,55):
            m.box(cx-.9,cx+.9,cy-.05,cy+.05,z,z+.08,'metal','#8d9193')
            for s in(-.93,.85):m.box(cx+s,cx+s+.08,cy-.09,cy+.09,z-.4,z+.7,'paint','#b9bcbb')
    if lod==0:
        # entrance canopies on both long fronts
        for i in(6,0):
            w=W[i];mid=w.L/2
            w.box(mid-5,mid+5,-2.8,.05,3.55,3.95,'concrete',CONC)
            for u in(mid-4.6,mid+4.3):w.box(u,u+.3,-2.6,-2.3,0,3.55,'concrete',CONC2,skip='ud',back=True)
            for u in(mid-3,mid,mid+3):w.box(u-.2,u+.2,-1.4,-1.0,3.49,3.55,'lit_glass','#d8d2b8',skip='u')
            for u in(mid-10,mid+7.6):
                w.box(u,u+2.4,-1.9,-.7,BOT,.55,'concrete',CONC2,skip='d',back=True)
                w.box(u+.15,u+2.25,-1.75,-.85,.55,.95,'paint','#4f5a3a',skip='d',back=True)
                w.box(u+.2,u+2.2,-2.55,-2.1,.4,.48,'wood','#7d6245',skip='',back=True)
                for x in(u+.35,u+1.9):w.box(x,x+.15,-2.5,-2.15,BOT,.4,'concrete',SHADE,skip='ud',back=True)
            for k in range(7):
                u=mid-4.2+k*1.4;w.box(u,u+.18,-3.4,-3.22,BOT,.9,'metal',DARK,skip='d',back=True)


# ---------------------------------------------------------------- Student Union
BRICK='#8e4b3b';BRICK2='#854434';LIME='#c3bba9';LIME2='#b5ad9c';SASH='#9ea3a2';GRANITE='#8a7a74';UROOF='#64625e';PLINTH='#8e887c'
F1=4.3;F2=8.4;EAVE=12.6;TOP=13.4


def window(w,u0,u1,z0,z1,d=.28,cols=2,rows=2,lintel=True):
    """Steel hopper window: centre mullion, a low hopper light and a transom, grey frames."""
    w.opening(u0,u1,z0,z1,d,'stone',LIME2)
    w.q(u0,u1,z0,z1,'glass',GLASS,d)
    f=d-.03
    zs=[z0,z0+.06,z0+(z1-z0)*.27,z0+(z1-z0)*.27+.07,z1-.06,z1]
    if rows>3:zs=[z0,z0+.06]+[v for k in range(1,4) for v in(z0+(z1-z0)*k/4,z0+(z1-z0)*k/4+.07)]+[z1-.06,z1]
    for a,b in zip(zs[0::2],zs[1::2]):w.q(u0,u1,a,b,'metal',SASH,f)
    us=[u0,*[u0+(u1-u0)*k/cols-.03 for k in range(1,cols)],u1-.06]
    for x in us:
        for a,b in zip(zs[1::2],zs[2::2]):w.q(x,x+.06,a,b,'metal',SASH,f)
    if lintel:w.box(u0-.06,u1+.06,-.07,0,z0-.12,z0-.004,'stone',LIME)


def surround(w,u0,u1,z0,z1):
    """Limestone frame proud of the brick round a whole bay."""
    t=.22
    w.box(u0-t,u0,-.14,0,z0,z1,'stone',LIME,skip='d');w.box(u1,u1+t,-.14,0,z0,z1,'stone',LIME,skip='d')
    w.box(u0-t,u1+t,-.18,0,z1,z1+.24,'stone',LIME,skip='')
    w.box(u0-t,u1+t,-.18,0,z0-.22,z0,'stone',LIME,skip='')


def octagon(w,c,z,r=1.0):
    """Octagonal window in a square hole: brick corners, stone ring, deep reveal."""
    k=r*.42
    P=[(c-r+k,z-r),(c+r-k,z-r),(c+r,z-r+k),(c+r,z+r-k),(c+r-k,z+r),(c-r+k,z+r),(c-r,z+r-k),(c-r,z-r+k)]
    C=[(c+r,z-r),(c+r,z+r),(c-r,z+r),(c-r,z-r)]
    for q,(i,j) in zip(C,((1,2),(3,4),(5,6),(7,0))):
        w.face([(P[i][0],0,P[i][1]),(q[0],0,q[1]),(P[j][0],0,P[j][1])],'brick',BRICK)
    O=[(c+(x-c)*1.22,z+(y-z)*1.22) for x,y in P]
    for i in range(8):
        a,b=P[i],P[(i+1)%8];A,B=O[i],O[(i+1)%8]
        w.face([(A[0],-.07,A[1]),(B[0],-.07,B[1]),(b[0],-.07,b[1]),(a[0],-.07,a[1])],'stone',LIME)
        w.face([(A[0],0,A[1]),(B[0],0,B[1]),(B[0],-.07,B[1]),(A[0],-.07,A[1])],'stone',LIME)
        w.face([(a[0],-.07,a[1]),(b[0],-.07,b[1]),(b[0],.3,b[1]),(a[0],.3,a[1])],'stone',LIME2)
    w.face([(x,.3,y) for x,y in P],'glass',GLASS)
    w.q(c-.035,c+.035,z-r,z+r,'metal',SASH,.27)
    w.q(c-r,c-.035,z-.035,z+.035,'metal',SASH,.27);w.q(c+.035,c+r,z-.035,z+.035,'metal',SASH,.27)


def doors(w,u0,u1,d,z1=2.35,n=None):
    n=n or max(1,round((u1-u0)/1.0));dw=(u1-u0)/n
    for k in range(n):
        a=u0+k*dw
        w.q(a+.09,a+dw-.09,.3,z1-.1,'glass',GLASS2,d)
        for x0,x1 in((a,a+.09),(a+dw-.09,a+dw)):w.q(x0,x1,.02,z1,'metal',FRAME,d)
        w.q(a+.09,a+dw-.09,.02,.3,'metal',FRAME,d);w.q(a+.09,a+dw-.09,z1-.1,z1,'metal',FRAME,d)
        x=a+dw-.2 if k%2==0 else a+.14
        w.box(x,x+.05,d-.07,d-.02,.9,1.35,'metal','#c8c6bd')


def curtain(w,u0,u1,z0,z1,d,step=1.5,transoms=()):
    n=max(1,round((u1-u0)/step));bw=(u1-u0)/n
    zs=[z0,*transoms,z1]
    for k in range(n):
        for j,(a,b) in enumerate(zip(zs,zs[1:])):
            w.q(u0+k*bw,u0+(k+1)*bw,a,b,'glass',GLASS if (k+j)%4 else GLASS2,d)
    for k in range(n+1):
        u=min(max(u0+k*bw,u0+.04),u1-.04);w.box(u-.04,u+.04,d-.13,d,z0,z1,'metal','#9a9d9e',skip='ud')
    for z in transoms:
        for k in range(n):w.box(u0+k*bw+.04,u0+(k+1)*bw-.04,d-.07,d,z-.04,z+.04,'metal','#9a9d9e',skip='lr')


def mitre(w,u,d):
    """u on a wall end, moved so that neighbouring strips at depth d meet on the bisector."""
    if u<=1e-6:return d*w.k0
    if u>=w.L-1e-6:return w.L-d*w.k1
    return u


def strip(w,u0,u1,d0,d1,z0,z1,slot,col,under=True):
    """Horizontal band from depth d0 (front) back to d1, mitred where it reaches a corner."""
    a,b,c,e=mitre(w,u0,d0),mitre(w,u1,d0),mitre(w,u1,d1),mitre(w,u0,d1)
    w.face([(a,d0,z0),(b,d0,z0),(b,d0,z1),(a,d0,z1)],slot,col)
    w.face([(a,d0,z1),(b,d0,z1),(c,d1,z1),(e,d1,z1)],slot,col)
    if under:w.face([(a,d0,z0),(e,d1,z0),(c,d1,z0),(b,d0,z0)],slot,col)
    if u0>1e-6:w.ret(u0,d0,d1,z0,z1,slot,col,-1)
    if u1<w.L-1e-6:w.ret(u1,d0,d1,z0,z1,slot,col,1)


def trim(w,gaps=()):
    """Stone plinth (broken at doors), cornice and coping along a whole wall."""
    u=0.
    for a,b in [*sorted(gaps),(w.L,w.L)]:
        if a-u>.02:strip(w,u,a,-.1,0,BOT,.62,'stone',PLINTH,False)
        u=b
    strip(w,0,w.L,-.12,.3,TOP-.3,TOP,'stone',LIME)


def parapet(w,col):
    a,b=mitre(w,0,.3),mitre(w,w.L,.3)
    w.face([(b,.3,TOP-.75),(a,.3,TOP-.75),(a,.3,TOP-.3),(b,.3,TOP-.3)],'brick',col)


def bays(w,nb,margin=1.2,door=(),service=False,top='tall'):
    """Regular brick wall: nb bays, three floors of punched windows."""
    bw=(w.L-2*margin)/nb;holes=[];wins=[];
    for k in range(nb):
        c=margin+(k+.5)*bw;half=min(1.25,bw*.36)
        if k in door:
            holes.append((c-1.05,c+1.05,.02,2.95));
        elif not(service and k%4==1):
            wins.append((c-half,c+half,1.15,3.35,2,2))
        wins.append((c-half,c+half,F1+.95,F1+3.2,2,3))
        if top=='tall':wins.append((c-half*1.3,c+half*1.3,F2+.6,EAVE-.75,3,3))
        else:wins.append((c-half,c+half,F2+.9,F2+2.9,2,2))
    w.holed(0,w.L,BOT,TOP,holes+[v[:4] for v in wins],'brick',BRICK)
    for v in wins:window(w,*v[:4],cols=v[4],rows=v[5])
    for k in range(nb):
        c=margin+(k+.5)*bw;half=min(1.25,bw*.36)
        if k in door or service:continue
        surround(w,c-half,c+half,1.0,F1+3.3)
        w.box(c-half,c+half,-.05,0,3.36,F1+.82,'stone',GRANITE,skip='lrud')
    for u0,u1,z0,z1 in holes:
        w.opening(u0,u1,z0,z1,.4,'stone',LIME);doors(w,u0,u1,.4,2.35,2);w.q(u0,u1,2.35,2.95,'glass',GLASS,.4)
        w.box(u0-.6,u1+.6,-1.4,0,3.05,3.28,'stone',LIME)
        w.box(u0-.3,u1+.3,-.9,0,BOT,.02,'concrete','#9a968c',skip='d')
        for u in(u0-.42,u1+.2):w.box(u,u+.22,-.12,0,2.2,2.55,'lit_glass','#e4d9ae')
    trim(w,[(h[0],h[1]) for h in holes])
    return margin,bw


def union(b,lod,m):
    R=[tuple(p) for p in b['ring']];n=len(R);W=[Wall(m,R[i],R[(i+1)%n]) for i in range(n)]
    bow=range(0,6);corner=(8,9,10,11)
    for i,w in enumerate(W):
        turn=lambda a,c:math.tan(math.atan2(a.t[0]*c.t[1]-a.t[1]*c.t[0],float(a.t@c.t))/2)
        w.k0=turn(W[i-1],w);w.k1=turn(w,W[(i+1)%n])
    # roof deck and parapet backs
    m.poly([(p[0],p[1],TOP-.75) for p in R],'roof_membrane',UROOF)
    if lod:
        for i,w in enumerate(W):
            w.q(0,w.L,BOT,TOP,'brick',BRICK)
            if w.L<3:continue
            if i in bow and w.L>2.6:
                k=1 if w.L<4.6 else 2;bw=(w.L-.4)/k
                for j in range(k):
                    c=.2+(j+.5)*bw;half=min(1.0,bw*.36)
                    w.q(c-half-.2,c+half+.2,F1+.1,F2+3.1,'stone',LIME,-.008);w.q(c-half,c+half,F1+.3,F2+2.9,'glass',GLASS,-.016)
                w.q(.3,w.L-.3,.3,3.0,'glass',GLASS2,-.008)
            elif i==13:
                w.q(.8,w.L-.8,.5,EAVE-.3,'glass',GLASS2,-.008)
            elif i==7:
                w.q(1,w.L-1,.4,F2-.6,'glass',GLASS2,-.008);w.q(.6,w.L-.6,F2-.6,F2+.15,'stone',LIME,-.008)
                for j in range(6):
                    u=1+j*(w.L-2)/5;w.q(u-.3,u+.3,.4,F2-.6,'stone',GRANITE,-.016)
                for j in range(5):
                    u=1+(j+.5)*(w.L-2)/5;w.q(u-1.2,u+1.2,F2+.55,EAVE-.7,'glass',GLASS,-.008)
            else:
                k=max(1,int((w.L-1)/3.6));bw=(w.L-1)/k
                for j in range(k):
                    u=.5+j*bw
                    for z0,z1 in((1.15,3.35),(F1+.95,F1+3.2),(F2+1.1,EAVE-.75)):w.q(u+bw*.2,u+bw*.8,z0,z1,'glass',GLASS,-.008)
                    w.q(u+bw*.12,u+bw*.88,3.4,F1+.9,'stone',GRANITE,-.008)
            w.q(0,w.L,TOP-.35,TOP,'stone',LIME,-.012)
        W[18].box(10,26,6,16,TOP-.75,TOP+1.6,'metal_panel','#8d9193',skip='d',back=True)
        return
    for i,w in enumerate(W):
        if i not in bow:parapet(w,BRICK2)
    # north (service) side
    w=W[18];marg,bw=bays(w,12,1.2,door=(9,),service=True,top='small')
    for k in(1,5):
        c=marg+(k+.5)*bw
        w.q(c-1.1,c+1.1,.9,2.9,'metal',DARK,-.012)
        for j in range(8):w.box(c-1.05,c+1.05,-.09,-.012,.98+j*.24,1.08+j*.24,'metal','#777b7c',skip='lr')
    c=marg+3.0*bw
    w.box(c-.7,c+.7,-.06,0,.62,2.85,'metal','#5f6466');w.box(c+.45,c+.55,-.1,-.06,1.6,1.75,'metal','#c8c6bd')
    w.box(c-1.6,c+1.6,-1.5,0,BOT,.6,'concrete','#98948a',skip='d')
    for j in range(3):w.box(c+1.6+j*.3,c+1.9+j*.3,-1.5,0,BOT,.45-j*.15,'concrete','#98948a',skip='dl')
    for u in(c-1.55,c+1.5):w.box(u,u+.05,-1.48,-1.43,.6,1.65,'metal',DARK,skip='d',back=True)
    w.box(c-1.6,c+1.6,-1.495,-1.415,1.646,1.7,'metal',DARK,back=True)
    for k in(0,4,8,12):
        u=marg+k*bw
        u=min(max(u,.5),w.L-.5);w.box(u-.07,u+.07,-.15,0,.62,EAVE-.25,'metal','#4b4742',skip='ud')
        w.box(u-.18,u+.18,-.24,0,EAVE-.55,EAVE-.25,'metal','#4b4742',skip='u')
    for u in(3.0,3.6,4.2):w.box(u,u+.4,-.18,0,1.0,1.5,'metal','#9a9d9e')
    # north-west front wall
    bays(W[19],4,1.0,door=(1,))
    # south side: two floors of punched windows, ballroom glazing above
    w=W[12];nb=11;marg=1.4;bw=(w.L-2*marg)/nb
    wins=[]
    for k in range(nb):
        c=marg+(k+.5)*bw
        wins+=[(c-.95,c+.95,1.15,3.35),(c-.95,c+.95,F1+.95,F1+3.2)]
    octs=[(marg+(k+.5)*bw,F2+2.05) for k in range(nb)]
    w.holed(0,w.L,BOT,TOP,wins+[(c-1.0,c+1.0,z-1.0,z+1.0) for c,z in octs],'brick',BRICK)
    for v in wins:window(w,*v)
    for c,z in octs:octagon(w,c,z)
    for k in range(nb):
        c=marg+(k+.5)*bw;surround(w,c-.95,c+.95,1.0,F1+3.3)
        w.box(c-.95,c+.95,-.05,0,3.36,F1+.82,'stone',GRANITE,skip='lrud')
    trim(w)
    # south-west: two-storey portico closed with a curtain wall, ballroom windows over it
    w=W[7];u0,u1=1.0,w.L-1.0;zt=F2-.6
    top=[]
    nb=5;bw=(u1-u0)/nb
    for k in range(nb):
        c=u0+(k+.5)*bw;top.append((c-1.3,c+1.3,F2+.55,EAVE-.7))
    w.holed(0,w.L,BOT,TOP,[(u0,u1,.02,zt)]+top,'brick',BRICK)
    for v in top:window(w,*v,d=.3,cols=3,rows=3)
    w.opening(u0,u1,.02,zt,1.0,'stone',LIME2)
    curtain(w,u0,u0+bw*2,.02,zt,1.0,1.3,(2.45,F1));curtain(w,u1-bw*2,u1,.02,zt,1.0,1.3,(2.45,F1))
    a,c=u0+bw*2,u1-bw*2
    doors(w,a,c,.98,2.4,4);curtain(w,a,c,2.45,zt,1.0,1.3,(F1,))
    for k in range(nb+1):
        u=min(max(u0+k*bw,u0+.27),u1-.27)
        w.box(u-.3,u+.3,.02,.62,.02,zt,'stone',GRANITE,skip='ud')
        w.box(u-.32,u+.32,0,.66,.02,.35,'stone',PLINTH,skip='d')
    w.box(u0-.4,u1+.4,-.35,0,zt+.004,zt+.75,'stone',LIME)
    trim(w,[(u0,u1)])
    w.box(u0-.3,u1+.3,-.9,0,BOT,.012,'concrete','#9a968c',skip='d')
    # the bow: curved brick vestibule, entrance in the middle, tall stair glazing and a curved canopy
    run=0
    for i in bow:
        w=W[i]
        if i in(2,3,4):
            ent=(.3,w.L-.3,.02,3.0)
        else:ent=None
        hs=[ent] if ent else []
        wins=[]
        if w.L>2.6:
            k=1 if w.L<4.6 else 2;bw=(w.L-.4)/k
            for j in range(k):
                c=.2+(j+.5)*bw;half=min(1.0,bw*.36)
                wins+=[(c-half,c+half,F1+.3,F2+2.9)]
                if not ent:wins+=[(c-half,c+half,1.15,3.35)]
        w.holed(0,w.L,BOT,TOP,hs+wins,'brick',BRICK)
        for v in wins:
            if v[2]>F1:
                window(w,*v,cols=2,rows=6);surround(w,*v)
            else:window(w,*v)
        if ent:
            w.opening(*ent,.45,'stone',LIME);doors(w,ent[0],ent[1],.45,2.4);w.q(ent[0],ent[1],2.4,3.0,'glass',GLASS,.45)
            w.box(0,w.L,-1.7,0,3.2,3.5,'stone',LIME,skip='lr' if i==3 else ('r' if i==2 else 'l'))
        trim(w,[ent[:2]] if ent else [])
        parapet(w,BRICK2)
    # rounded south corner and the small jogs
    for i in(8,9,10):
        w=W[i];half=min(1.15,w.L/2-.34);c=w.L/2
        wins=[(c-half,c+half,1.15,3.35),(c-half,c+half,F1+.5,F1+3.2),(c-half,c+half,F2+.5,EAVE-.7)]
        w.holed(0,w.L,BOT,TOP,wins,'brick',BRICK)
        for v in wins:window(w,*v,cols=2 if half>.6 else 1)
        for x0,x1 in((0,.24),(w.L-.24,w.L)):w.box(x0,x1,-.16,0,.62,TOP-.3,'stone',LIME,skip='d')
        trim(w)
    for i in(6,11,14,16):
        w=W[i]
        if w.L>3.5:
            bays(w,1,.5)
        else:
            w.q(0,w.L,BOT,TOP,'brick',BRICK);trim(w)
    # north-east returns and wall
    bays(W[17],4,.8,door=(2,));bays(W[15],7,1.1,door=(3,),top='small')
    # east: the 2020 curtain wall, stone fins where the record shows blocks against the wall
    w=W[13];u0,u1=.9,w.L-.9
    mid=(u0+u1)/2;a,c=mid-2,mid+2
    w.holed(0,w.L,BOT,TOP,[(u0,a,.45,EAVE-.3),(a,c,.02,EAVE-.3),(c,u1,.45,EAVE-.3)],'brick',BRICK)
    for x,f in((u0,1),(u1,-1)):w.ret(x,0,.55,.45,EAVE-.3,'metal','#8c8f90',f)
    for x,f in((a,1),(c,-1)):w.ret(x,0,.55,.02,.45,'metal','#8c8f90',f)
    for x,y in((u0,a),(c,u1)):w.flat(x,y,0,.55,.45,'stone',LIME,True)
    w.flat(a,c,0,.55,.02,'concrete','#98948a',True);w.flat(u0,u1,0,.55,EAVE-.3,'metal','#8c8f90',False)
    curtain(w,u0,mid-2,.45,EAVE-.3,.55,1.55,(2.6,F1,F1+.9,F2,F2+.9))
    curtain(w,mid+2,u1,.45,EAVE-.3,.55,1.55,(2.6,F1,F1+.9,F2,F2+.9))
    curtain(w,mid-2,mid+2,2.6,EAVE-.3,.55,1.33,(F1,F1+.9,F2,F2+.9))
    doors(w,mid-2,mid+2,.53,2.55,4)
    w.box(mid-3,mid+3,-1.6,.02,2.75,3.0,'metal_panel','#b9b8b0')
    for x,y in((33.2,-26.3),(33.35,-23.2),(30.9,-15.4),(28.6,-7.7)):
        u=float((np.array([x,y])-w.a)@w.t)
        if .4<u<w.L-.4 and not mid-2.6<u<mid+2.6:
            w.box(u-.35,u+.35,-1.0,.05,BOT,3.4,'stone',LIME2,skip='d')
    for u in(u0,mid-5,mid+5,u1):w.box(u-.12,u+.12,-.3,.55,.45,EAVE-.3,'stone',LIME,skip='ud')
    trim(w,[(mid-2,mid+2)])
    # roof: penthouse, plant, ducts, hatches
    w=W[18]
    def unit(u,d,sx,sy,h,col,slot='metal_panel'):
        z=TOP-.75
        w.box(u,u+sx,d,d+sy,z,z+h,slot,col,skip='d')
        w.face([(u+sx,d+sy,z),(u,d+sy,z),(u,d+sy,z+h),(u+sx,d+sy,z+h)],slot,col)
    for k in range(7):
        x=14+k*2.6
        z=TOP-.75
        w.box(x,x+2.5,27,33,z,z+.4,'metal','#8c8f90',skip='d')
        w.face([(x+.1,27.1,z+.41),(x+2.4,27.1,z+.41),(x+2.4,30,z+1.5),(x+.1,30,z+1.5)],'glass',GLASS2)
        w.face([(x+.1,30,z+1.5),(x+2.4,30,z+1.5),(x+2.4,32.9,z+.41),(x+.1,32.9,z+.41)],'glass',GLASS)
        w.face([(x+.1,27.1,z+.41),(x+.1,30,z+1.5),(x+.1,32.9,z+.41)],'metal','#8c8f90')
        w.face([(x+2.4,32.9,z+.41),(x+2.4,30,z+1.5),(x+2.4,27.1,z+.41)],'metal','#8c8f90')
    unit(12,12,9,7,2.6,'#8d8a83');unit(27,9,6,5,1.9,'#999c9d')
    for k,(u,d) in enumerate(((6,7),(9.5,7),(36,8),(40,14),(22,24),(30,28),(12,30),(38,30))):
        unit(u,d,2.2,2.6,1.1+.2*(k%3),'#94989a')
        w.box(u+.4,u+1.8,d+.6,d+2.0,TOP+.35+.2*(k%3),TOP+.55+.2*(k%3),'metal',DARK,skip='d')
    unit(21,15,6,.7,.55,'#a3a6a6','metal');unit(33,11,.7,9,.55,'#a3a6a6','metal')
    for u,d in((5,22),(16,36),(34,37),(44,24),(43,6)):unit(u,d,1.3,1.3,.45,'#b8bbb8','metal')


def build(b,lod,m,pieces):
    (tower if b['id']=='toa-10785' else union)(b,lod,m)
