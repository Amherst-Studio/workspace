"""UMass Central Heating Plant, two halves of one roof: toa-10752 (the plant hall) and toa-10764 (the open yard to its north).

The records have no name. The position is the Central Heating Plant on Mullins Way, and the shape fits what is written about it.
READ (text only): Cambridge Seven, about 2009: "an entire complex under one roof with a unifying structural framework",
 "a large curtainwall facade", oil deliveries out of sight on the far side; a curved roof reaching 56 feet (17 m) "over the
 tanks and equipment"; the air permit asked for two 125 foot (38 m) stacks.
MEASURED (2015 public laser scan): the arched roof section of both halves (17.4 m beside a middle slot, 8.05 m at the outer
 eaves), the 7.6 m wide middle slot, the long open slits near both eaves, the bowed end edges; in the plant hall the 11.1 m deck in the slot, its
 ducts, walkway and units, and the open last bay at the south end; in the yard the paired cross beams and the leaning struts
 in the slot; a stack group between the halves with tops at 38.5 m and platforms at 26.4 and 35.6 m; walls standing about
 30.5 m from the middle, inside the slits; yard walls about 3 m high; equipment 4.7 m high by the south-west corner.
INFERRED: the south and east walls are the glass front (the campus is east), the north and west walls are the working side;
 the yard holds the oil tanks; columns under the outer eaves; how many flues the stack group has (three are drawn).
INVENTED: all colours, the mullion grid, doors, louvres, tank sizes, pipes, rails and lamps. No photograph was seen.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_plant';IDS=['toa-10752','toa-10764']
ROOF='#a3a8aa';ROOF2='#989da0';SOFF='#b9bab4';STEEL='#d2d4d1';PAN='#8f979a';PAN2='#848c90';BASE='#a7a397';MUL='#c6cacb';RAIL='#5d6365'
C0=-.35                                                       # the roof is centred 0.35 m west of the record's middle
T=[(3.85,17.45),(5.5,17.4),(8,17.13),(10,16.87),(12,16.57),(14,16.22),(16,15.82),(18,15.37),(20,14.86),(22,14.3),(24,13.7),(26,13.02),(28,12.29),(30,11.5),(32,10.86),(33.8,9.82),(36,8.78),(37.75,8.05)]
END=[(0,41.1),(6,40.8),(14,40),(22,39.2),(30,38.7),(38,38.1)]  # how far the bowed end reaches, by distance from the middle

def canopy(m,lod,lift,south,north,slit,shut=()):
    """Arched roof: strips on both sides of the middle slot. slit: [(v0,v1)] open lengths, by side; shut: side with a closed middle."""
    z=lambda w:lerp(T,w)+lift;th=.42
    U=[3.85,5.5,8,10,12,14,16,18,20,22,24,26,28,30,32.2,33.85,36,37.75]
    if lod:U=[3.85,8,12,16,20,24,28,32.2,33.85,37.75]
    for s in (-1,1):
        P=lambda w,v,h=0:(C0+s*w,v,z(w)+h)
        def quad(a,b,va0,va1,vb0,vb1,h,down,c,slot):
            p=[P(a,va0,h),P(b,vb0,h),P(b,vb1,h),P(a,va1,h)]
            if (s<0)!=down:p.reverse()
            m.poly(p,slot,c)
        for k,(a,b) in enumerate(zip(U,U[1:])):
            sa,sb,na,nb=south(a),south(b),north(a),north(b)
            hole=abs(a-32.2)<.01;I=[(sa,na,sb,nb)]
            if hole:
                I=[];x=(sa,sb)
                for v0,v1 in sorted(slit[s]):I.append((x[0],v0,x[1],v0));x=(v1,v1)
                I.append((x[0],na,x[1],nb))
            for a0,a1,b0,b1 in I:
                quad(a,b,a0,a1,b0,b1,0,False,ROOF if k%2 else ROOF2,'roof_seam');quad(a,b,a0,a1,b0,b1,-th,True,SOFF,'metal_panel')
            for v0,v1,t in ((sa,sb,-1),(na,nb,1)):              # end fascia
                p=[P(a,v0,-th),P(b,v1,-th),P(b,v1),P(a,v0)]
                m.poly(p if (s>0)==(t<0) else p[::-1],'metal',STEEL)
        def edge(w,v0,v1,out):                                  # vertical strip along v; out=+1 faces away from the middle
            p=[P(w,v0,-th),P(w,v1,-th),P(w,v1),P(w,v0)];m.poly(p if (s*out)>0 else p[::-1],'metal',STEEL)
        edge(U[-1],south(U[-1]),north(U[-1]),1);edge(U[0],south(U[0]),north(U[0]),-1)
        for v0,v1 in slit[s]:
            edge(32.2,v0,v1,1);edge(33.85,v0,v1,-1)
            for v,t in ((v0,1),(v1,-1)):
                p=[P(32.2,v,-th),P(33.85,v,-th),P(33.85,v),P(32.2,v)];m.poly(p if (s>0)==(t<0) else p[::-1],'metal',STEEL)
            if lod:continue
            n=round((v1-v0)/2.9)
            for i in range(1,n):
                v=v0+(v1-v0)*i/n;beam(m,P(32.2,v,-.1),P(33.85,v,-.1),.12,.25,'metal',STEEL,'se')
    if not lod:                                                # low kerbs and a snow rail
        for s in (-1,1):
            x=C0+s*4.05;m.box(x-.12,x+.12,south(4)+.3,north(4)-.3,17.4+lift,17.62+lift,'metal',STEEL,'d')
    return z

def rib(m,z,v,s,w0,w1,w=.3,h=.7,color=STEEL,step=4):
    """Curved roof beam under the soffit across one half at v."""
    W=[w0+(w1-w0)*i/max(1,round((w1-w0)/step)) for i in range(max(1,round((w1-w0)/step))+1)]
    for a,b in zip(W,W[1:]):beam(m,(C0+s*a,v,z(a)-.43),(C0+s*b,v,z(b)-.43),w,h,'metal',color,'use')

def pole(m,x,y,z0,z1,r=.2,lod=0,color=STEEL):
    m.tube((x,y,z0),(x,y,z1),r,n=4 if lod else 10,slot='metal',color=color,caps=False)
    if not lod:m.box(x-r*1.9,x+r*1.9,y-r*1.9,y+r*1.9,z0-.3,.18,'concrete',BASE,'d')

def rails(m,pts,z,close=True):
    P=pts+[pts[0]] if close else pts
    for a,b in zip(P,P[1:]):
        for h in (.55,1.05):m.tube((*a,z+h),(*b,z+h),.03,n=4,slot='metal',color=RAIL,caps=False)
        k=max(1,round(math.dist(a,b)/1.6))
        for i in range(k):x,y=(a[j]+(b[j]-a[j])*i/k for j in (0,1));m.tube((x,y,z),(x,y,z+1.05),.03,n=4,slot='metal',color=RAIL,caps=False)

def stacks(m,lod):
    """Stack group in the gap between the halves: flues inside an eight-sided steel frame with two platforms."""
    cx,cy=-.3,42.7;O=[(-3.4,-3.6),(3.4,-3.6),(5.6,-1.9),(5.6,1.9),(3.4,3.6),(-3.4,3.6),(-5.6,1.9),(-5.6,-1.9)];O=[(cx+a,cy+b) for a,b in O]
    F=[(cx-1.75,cy+.55,1.15),(cx+1.1,cy-1.35,1.15),(cx+.6,cy+1.75,.8)]
    for x,y,r in F:
        m.tube((x,y,-.3),(x,y,38.5),r,n=6 if lod else 18,slot='metal',color='#b4b8b8',caps=False)
        m.tube((x,y,38.5),(x,y,38.3),r*.99,r*.8,6 if lod else 18,'metal','#6e7374',False);m.poly([(x+r*.8*math.cos(t*math.pi/4),y+r*.8*math.sin(t*math.pi/4),38.3) for t in range(8)],'metal','#33373a')
        if not lod:
            for zz in (6,12,18,24,30,36.8):m.tube((x,y,zz),(x,y,zz+.18),r+.05,n=18,slot='metal',color='#92989a')
    for x,y in O:m.tube((x,y,-.3),(x,y,36.4),.2,n=4 if lod else 8,slot='metal',color=STEEL,caps=False)
    for zz in (8.8,17.6,26.4,35.6):
        plat=zz>20
        if plat:m.poly([(x,y,zz) for x,y in O],'metal','#7f8587');m.poly([(x,y,zz-.12) for x,y in O[::-1]],'metal','#6b7173')
        for a,b in zip(O,O[1:]+O[:1]):beam(m,(*a,zz-.0 if not plat else zz-.12),(*b,zz-.0 if not plat else zz-.12),.2,.3,'metal',STEEL,'se' if not lod else 'seud')
        if plat and not lod:rails(m,O,zz)
    if lod:return
    Z=(0,8.8,17.6,26.4,35.6)
    for i in (0,2,4,6):                                        # cross bracing on four faces
        a,b=O[i],O[(i+1)%8]
        for z0,z1 in zip(Z,Z[1:]):
            m.tube((*a,z0+.2),(*b,z1-.4),.07,n=5,slot='metal',color=STEEL,caps=False);m.tube((*b,z0+.2),(*a,z1-.4),.07,n=5,slot='metal',color=STEEL,caps=False)
    m.box(cx-5.9,cx+5.9,cy-3.9,cy+3.9,-1.0,.25,'concrete',BASE,'d')
    x=cx-5.72;y=cy-1.0                                         # caged ladder
    for dy in (0,.45):m.tube((x,y+dy,.3),(x,y+dy,36.6),.03,n=4,slot='metal',color=RAIL,caps=False)
    for i in range(60):m.tube((x,y,.7+i*.6),(x,y+.45,.7+i*.6),.016,n=3,slot='metal',color=RAIL,caps=False)

def hall(m,lod):
    south=lambda w:-lerp(END,w);north=lambda w:38.15
    z=canopy(m,lod,0,south,north,{-1:[(-31.8,-7.8),(7.9,36.4)],1:[(-31.8,35.2)]})
    W=30.5;VS,VN=-36.6,37.0;top=lambda w:z(w)-.44;inner=3.85;NB=-29.6;GL=.12
    cols=[VS+i*(VN-VS)/8 for i in range(9)]
    # --- end walls, by half. x along the wall, w = distance from the middle
    def south_wall(s):
        a,b=((C0-W,VS),(C0-inner-.2,VS)) if s<0 else ((C0+inner+.2,VS),(C0+W,VS));L=math.dist(a,b)
        wd=lambda x:(W-x) if s<0 else (inner+.2+x)
        def fn(f,L):
            curtain(f,L,.35,lambda x:top(wd(x)),lod,1.65,mull=MUL)
            bx(f,0,L,0,.14,-1.2,.35,BASE,'concrete','bd')
        face(m,a,b,fn)
    def north_wall(s):
        a,b=((C0-inner,VN),(C0-W,VN)) if s<0 else ((C0+W,VN),(C0+inner,VN));L=math.dist(a,b)
        wd=lambda x:(inner+x) if s<0 else (W-x)
        def fn(f,L):
            n=2 if lod else 11;X=[L*i/n for i in range(n+1)]
            for i,(x0,x1) in enumerate(zip(X,X[1:])):
                f.poly([(x0,0,1.1),(x1,0,1.1),(x1,0,8.4),(x0,0,8.4)],'metal_panel',PAN if i%2 else PAN2);f.poly([(x0,0,8.4),(x1,0,8.4),(x1,0,top(wd(x1))),(x0,0,top(wd(x0)))],'metal_panel',PAN2 if i%2 else PAN)
            bx(f,0,L,0,.1,-1.2,1.1,BASE,'concrete','bd')
            if lod:return
            q(f,0,L,8.34,8.46,.03,MUL,'metal')
            for x in ((5,14.5,21.5) if s<0 else (5,12,21)):
                louvre(f,x,3.6,9.2,min(12.4,top(wd(x-1.8))-.4,top(wd(x+1.8))-.4))
            rollup(f,9.5,4.2,.02,4.6);bx(f,7.1,11.9,0,1.5,4.95,5.12,DARK,'metal','b');rollup(f,18.5,3.4,.02,3.8)
            wall_door(f,14.2);wall_door(f,3.2)
            for x in (6.6,12.3,15.6):lamp(f,x,3.2)
        face(m,a,b,fn)
    def wall_door(f,x,z0=.02):
        q(f,x-.5,x+.5,z0,z0+2.15,.115,'#5b6467','metal');bx(f,x+.3,x+.42,.1,.17,z0+1,z0+1.05,'#b9bcbd','metal','')
        for a,b,c,d in ((x-.58,x-.5,z0,z0+2.25),(x+.5,x+.58,z0,z0+2.25),(x-.5,x+.5,z0+2.15,z0+2.25)):bx(f,a,b,.1,.16,c,d,DARK,'metal')
    def long_wall(s):
        a,b=((C0-W,VN),(C0-W,VS)) if s<0 else ((C0+W,VS),(C0+W,VN))
        def fn(f,L):
            h=top(W)
            if s>0:
                curtain(f,L,1.1,h,lod,1.85,rows=(3.9,6.7,9.0),mull=MUL,solid=None if lod else (lambda x,z:PAN if x>52 and z<6 else None))
                bx(f,0,L,0,.14,-1.2,1.1,BASE,'concrete','bd')
                return
            n=4 if lod else 28
            for i in range(n):
                for z0,z1 in ((1.1,5.2),(5.2,8.6)):q(f,L*i/n,L*(i+1)/n,z0,z1,0,(PAN,PAN2)[(i+(z0>5))%2],'metal_panel')
            q(f,0,L,8.6,h,0,'#3b5660','glass');bx(f,0,L,0,.1,-1.2,1.1,BASE,'concrete','bd')
            if lod:return
            for i in range(41):x=min(L-.03,max(.03,L*i/40));bx(f,x-.03,x+.03,0,.07,8.6,h,MUL,'metal','bdu')
            q(f,0,L,8.55,8.65,.04,MUL,'metal');q(f,0,L,5.17,5.23,.02,MUL,'metal')
            for x in (12,33,50):rollup(f,x,4.4,-.02,4.6);lamp(f,x+2.8,3.4)
            for x in (6,20,41.5,60):louvre(f,x,3.4,5.7,8.2)
            for x in (16.5,38,64):wall_door(f,x,-.02);lamp(f,x-1,2.6)
        face(m,a,b,fn)
    for s in (-1,1):south_wall(s);north_wall(s);long_wall(s)
    # --- entrance court at the south end of the slot
    for s in (-1,1):
        x=C0+s*(inner+.2);a,b=((x,VS),(x,NB)) if s<0 else ((x,NB),(x,VS))
        face(m,a,b,lambda f,L:(curtain(f,L,.35,top(4.05),lod,1.4,mull=MUL),bx(f,0,L,0,.12,-1.2,.35,BASE,'concrete','bd')))
    a,b=(C0-inner-.2,NB),(C0+inner+.2,NB)
    def entry(f,L):
        curtain(f,L,.12,16.6,lod,L/6,rows=(3.9,6.7,9.5,12.3,15.1),mull=MUL,door=None if lod else (L/6,L*5/6,2.55,4))
        if lod:return
        bx(f,.4,L-.4,.13,2.4,3.0,3.2,STEEL,'metal','b');bx(f,.0,L,0,7.4,-1.0,.1,'#b5b1a6','concrete','bd')
        for x in (1.0,L-1.0):lamp(f,x,1.9);bench(f,x+(.2 if x<4 else -.2),5.2,.1)
    face(m,a,b,entry);m.poly([(C0+inner+.2,NB+.05,11.1),(C0-inner-.2,NB+.05,11.1),(C0-inner-.2,NB+.05,16.6),(C0+inner+.2,NB+.05,16.6)],'metal_panel',PAN);m.box(a[0]-.0,b[0],NB-.9,NB,16.6,16.95,'metal',STEEL,'')
    for zz in (9.1,):                                          # tie beams across the court, seen in the scan
        for v in (VS+.3,-33.2):m.box(C0-4.0,C0+4.0,v-.15,v+.15,zz-.4,zz,'metal',STEEL,'lr')
    # --- the slot: deck, clerestory walls, ducts, walkway, units
    m.poly([(C0-inner,NB,11.1),(C0+inner,NB,11.1),(C0+inner,VN,11.1),(C0-inner,VN,11.1)],'roof_membrane',MEMB)
    for s in (-1,1):
        x=C0+s*inner;a,b=((x,NB+.06),(x,VN)) if s<0 else ((x,VN),(x,NB+.06))
        face(m,a,b,lambda f,L:curtain(f,L,11.1,17.05,lod,2.8,rows=(12.4,14.8),mull=MUL))
    m.poly([(C0+inner,VN,-1.2),(C0-inner,VN,-1.2),(C0-inner,VN,11.4),(C0+inner,VN,11.4)],'metal_panel',PAN)
    G,G2='#9ba0a0','#8b9193'
    for u0,u1,v0,v1,z0,z1,c in ((-2.3,-.75,-17,36.8,14.7,16.3,G),(.75,2.5,-10.7,36.8,14.7,16.25,G),(-.55,.55,-8.5,36.8,15.75,15.9,'#6f7577'),(-2.2,1.25,-27.3,-20.4,11.1,15.75,G),
            (-4.1,-2.45,24.2,36.8,14.6,16.05,G2),(-4.1,-2.4,10.3,19,11.1,13.6,G),(-4.1,-2.4,4.9,10.0,11.1,14.1,G2),(-4.6,-2.4,-2.6,4.5,11.1,19.2,G2),(-4.1,-2.4,-7.4,-3.3,11.1,14.4,G),(-4.1,-2.4,-12.4,-8.0,11.1,17.05,G2),
            (-4.1,-2.4,-16,-12.9,11.1,13.9,G),(-4.1,-2.6,-29,-26,11.1,14.7,G),(2.6,3.4,5,16.5,11.1,14.4,G2),(2.6,3.4,-7,2.8,11.1,14.4,G),(.75,3.4,-16.3,-11,11.1,14.4,G2)):
        m.box(u0,u1,v0,v1,z0,z1,'metal_panel' if c!='#6f7577' else 'metal',c,'d' if z0<12 else '')
        if not lod and v1-v0>12 and z1>15.95:
            for i in range(1,int((v1-v0)/3)):m.box(u0-.05,u1+.05,v0+i*3-.05,v0+i*3+.05,z0-.05,z1+.05,'metal',STEEL,'')
    if not lod:
        for s in (-.5,.5):
            for h in (.55,1.05):m.tube((s,-8.4,15.9+h),(s,36.7,15.9+h),.03,n=4,slot='metal',color=RAIL,caps=False)
            for i in range(19):m.tube((s,-8.4+i*2.5,15.9),(s,-8.4+i*2.5,16.95),.03,n=4,slot='metal',color=RAIL,caps=False)
        for v in range(-6,37,6):m.box(C0-3.85,C0+3.85,v-.1,v+.1,14.4,14.65,'metal',STEEL,'lr')
        for v in (-1.2,1,3.2):m.tube((-3.5,v,19.2),(-3.5,v,19.55),.75,n=12,slot='metal',color=METAL)
    # --- outer columns and ribs under the overhang
    for v in cols[::2] if lod else cols:
        for s in (-1,1):
            pole(m,C0+s*36.9,v,-.5,z(36.9)-1.0,.18,lod)
            if lod:continue
            rib(m,z,v,s,W+.02,37.5,.28,.55)
            m.tube((C0+s*36.9,v,5.2),(C0+s*33.0,v,z(33)-1.05),.09,n=6,slot='metal',color=STEEL,caps=False)
    if not lod:
        for s in (-1,1):
            for w in (8,14,20,26,30.3):
                beam(m,(C0+s*w,south(w)+.25,z(w)-.43),(C0+s*w,VS,z(w)-.43),.22,.5,'metal',STEEL,'u')
        for x in (-33.4,-31.6):                                # equipment at the south-west, 4.7 m in the scan
            m.box(x-.0,x+1.5,-32.6,-26.6,.25,4.7,'metal_panel',G,'d')
            for v in (-31,-28.2):m.tube((x+.75,v,4.7),(x+.75,v,4.95),.55,n=10,slot='metal',color=METAL)
        m.box(-36.6,-29.9,-33.2,-26,-1,.25,'concrete',BASE,'d')
        for v in (-20,-8,16,28):bin_(MeshAt(m),35.3,-v)
    else:m.box(-33.4,-30.9,-32.6,-26.6,0,4.7,'metal_panel',G,'d')
    stacks(m,lod)

class MeshAt:
    """Lets the wall-frame helpers draw free standing: x = u, d = -v."""
    def __init__(s,m):s.m=m
    def tube(s,*a,**k):s.m.tube(*a,**k)

def yard(m,lod):
    south=lambda w:-18.5;north=lambda w:lerp([(0,21.8),(6,21.4),(14,20.9),(22,20.2),(30,19.5),(38,18.5)],w)
    z=canopy(m,lod,.06,south,north,{-1:[(-16.2,11.2)],1:[(-16.2,11.2)]})
    ends=(18.45,-18.0);pairs=(9.7,0.05,-9.5);mids=(14.1,4.85,-4.75,-13.75)
    for v in ends:m.box(C0-3.86,C0+3.86,v-.35,v+.35,16.45,17.05,'metal',STEEL,'lr')
    for c in pairs:
        for v in (c-1.0,c+1.0):m.box(C0-3.86,C0+3.86,v-.32,v+.32,16.45,17.02,'metal',STEEL,'lr')
        if not lod:
            for u in (-2.6,0,2.6):m.box(C0+u-.12,C0+u+.12,c-.68,c+.68,16.6,16.9,'metal',STEEL,'fb')
    for v in mids:                                             # leaning struts, measured in the slot
        near=sorted([18.3,-17.9]+[c+t for c in pairs for t in (-1.0,1.0)],key=lambda x:abs(x-v))[:2]
        for s in (-1,1):
            x=C0+s*4.6;pole(m,x,v,-.5,z(4.6)-.42,.26,lod)
            if lod:continue
            for t in near:m.tube((x,v,3.2),(C0+s*.35,t,16.5),.13,n=7,slot='metal',color=STEEL,caps=False)
    V=(16.4,4.85,-4.75,-16.4)
    for s in (-1,1):
        for v in (V[0],V[3]) if lod else V:
            pole(m,C0+s*36.9,v,-.9,z(36.9)-1.0,.18,lod);pole(m,C0+s*30.7,v,-.9,z(30.7)-1.0,.2,lod)
            if lod:continue
            rib(m,z,v,s,4.2,37.5,.3,.75,step=4.2)
            m.tube((C0+s*17,v,z(17)-1.1),(C0+s*17,v,.0),.2,n=9,slot='metal',color=STEEL,caps=False)
            for a,b in ((17,11),(17,23.5),(30.7,25)):m.tube((C0+s*a,v,7.0),(C0+s*b,v,z(b)-1.15),.1,n=6,slot='metal',color=STEEL,caps=False)
        # yard walls about 3 m high, with the tanks inside
        a,b,c,d=sorted((C0+s*9.6,C0+s*30.0))+[-15.6,14.6]
        R=[(a,c),(b,c),(b,d),(a,d)];gate=1 if s>0 else 3
        for i in range(4):
            def fn(f,L,i=i):
                n=1 if lod else max(1,round(L/3.4))
                for k in range(n):q(f,L*k/n,L*(k+1)/n,-1.2,3.2,0,BASE if k%2 else shade(BASE,.95),'concrete')
                if lod:return
                for k in range(1,n):bx(f,L*k/n-.2,L*k/n+.2,0,.12,-1.2,3.2,shade(BASE,.9),'concrete','bdu')
                if i==2:rollup(f,L*.5,4.2,-.45,2.9,'#7c8486')
                if i==gate:q(f,L*.3-.5,L*.3+.5,-.1,2.1,.05,'#5b6467','metal');lamp(f,L*.3+1,2.2)
            face(m,R[i],R[(i+1)%4],fn);
            p,r=R[i],R[(i+1)%4];face(m,r,p,lambda f,L:q(f,.25,L-.25,-.2,3.2,.25,shade(BASE,.88),'concrete'))
            beam(m,(*p,3.35),(*r,3.35),.5,.16,'concrete',shade(BASE,1.05),'')
        m.poly([(a,c,.12),(b,c,.12),(b,d,.12),(a,d,.12)],'concrete',shade(BASE,.85))
        for v in (-8.6,2.2) if lod else (-8.6,2.2):
            x=C0+s*21.6;r,h=4.4,8.6;n=8 if lod else 28;m.tube((x,v,.12),(x,v,h),r,n=n,slot='metal',color='#c9cbc6',caps=False)
            m.tube((x,v,h),(x,v,h+.9),r,.3,n,'metal','#bcbfba')
            if lod:continue
            for zz in (2.6,5.4,8.35):m.tube((x,v,zz),(x,v,zz+.1),r+.05,n=n,slot='metal',color='#a5a9a6')
            y0=v-r*.72
            for k in range(26):                                # stair round the tank
                t=k*.075-1.2;u0,w0=x-s*(r+.45)*math.cos(t),v+(r+.45)*math.sin(t);m.box(u0-.32,u0+.32,w0-.32,w0+.32,.35+k*.31,.4+k*.31,'metal',RAIL,'')
            m.tube((x-s*r*.98,v,1.0),(x-s*9.6,v,1.0),.14,n=8,slot='metal',color='#8c6a45',caps=False)
        if not lod:
            x=C0+s*13.2;m.box(x-1.3,x+1.3,-12,4,.12,2.3,'metal_panel','#8f9698','d')
            for v in (-9.5,-5.5,-1.5,2.0):m.tube((x,v,2.3),(x,v,2.6),.7,n=10,slot='metal',color=METAL)
            m.tube((x,8,1.0),(x,-14,1.0),.16,n=8,slot='metal',color='#8c6a45',caps=False)
    if lod:return
    for s in (-1,1):                                           # pipe rack towards the plant
        x=C0+s*24;m.box(x-1.2,x+1.2,-18.3,-15.5,5.4,5.6,'metal',STEEL,'')
        for d in (-.8,-.2,.45):m.tube((x+d,-18.4,5.85),(x+d,-10,5.85),.18,n=8,slot='metal',color=('#b9bcbb','#8c6a45','#a9adad')[int(d*2)%3],caps=False)
        for v in (-18,-15.9):
            for d in (-1.1,1.1):m.tube((x+d,v,-.3),(x+d,v,5.4),.09,n=6,slot='metal',color=STEEL,caps=False)
        for v in (-14,-4.7,5,14):
            for d in (6.3,):
                x2=C0+s*d;m.tube((x2,v,-.3),(x2,v,1.0),.11,n=8,slot='metal',color='#d1b23f')

def draw(m,b,lod,pieces):
    (hall if b['id']=='toa-10752' else yard)(m,lod)
draw.angle=17.35
build=turned(draw)
