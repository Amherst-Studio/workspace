"""Connected farm buildings under green standing-seam roofs off North East Street, East Amherst (toa-10232, two-family):
a long low barn wing running north, a tall 45-degree barn range along the farm drive, and a house block with two gabled
wall dormers at the east end.

MEASURED  Outline from records/buildings.json (frame u along the drive side, turned -8.35 degrees; u east, v north).
          Laser scan plane fits: north wing ridge 7.42 m at u -5.57, pitch 0.62, eaves 3.5 (west) and 3.2 (east); south
          range ridge 10.65 m at v -8.5, pitch 1.0, eaves about 5.9; house ridge 11.2 m along u at v -5, pitch 0.95,
          eaves 4.5-5.0; dormers u 12.3-15.9, ridge 8.85; the ridge hood over the north gable; a stack by the north
          dormer to 7.2. Ground from scan/ground-east-amherst.txt (-1.35 to +1.0, default seat).
FOUND     Roof colour (green), the roof plan, the two dormers, the farm drive on the south side and the street to the west:
          ESRI World Imagery (https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer).
          No picture of any wall was found.
INFERRED  Uses of the parts (house, main barn, low stable wing) from shape and height; the house door faces the drive,
          the street front of the record is the west side.
MADE UP   (LOOKS UNPROVEN) Everything on the walls on all four sides: cream clapboards on the house, red vertical boards on the barns,
          every window, door, sliding door, hay door, step, lamp, meter, gutter and vent. No number, sign or mailbox.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import q,bx,face,turned,shade

NAME='cloud_east_amherst_greenroof_farm';IDS=['toa-10232'];FOOT=-1.5
CREAM='#d6d1c0';RED='#834539';TRIM='#e4e1d6';ROOF='#73936f';GLASS='#2d3940';DOOR='#5a3a33';BARNDOOR='#743b32'
STONE='#8b877d';CONC='#97938a';DARK='#303233';METAL='#83888a';BRICK='#8a4b3b'

# ------------------------------------------------------------ openings (wall frame: x along, -y out)
def casing(f,x0,x1,z0,z1,t=.11,c=TRIM):
    bx(f,x0-t,x0,0,.05,z0,z1,c,'paint');bx(f,x1,x1+t,0,.05,z0,z1,c,'paint')
    bx(f,x0-t-.03,x1+t+.03,0,.085,z1,z1+t+.03,c,'paint');bx(f,x0-t-.04,x1+t+.04,0,.11,z0-.09,z0,c,'paint')

def lights(f,x0,x1,z0,z1,nx,nz,d,t=.028):
    for i in range(1,nx):
        x=x0+(x1-x0)*i/nx;q(f,x-t/2,x+t/2,z0,z1,d,TRIM,'paint')
    for i in range(1,nz):
        z=z0+(z1-z0)*i/nz;q(f,x0,x1,z-t/2,z+t/2,d+.004,TRIM,'paint')

def window(f,o,depth):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];nx,nz=o.get('bars',(3,2))
    if depth:
        f.poly([(x0,depth,z1),(x1,depth,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,depth,z0),(x0,depth,z0)],'paint',TRIM)
        f.poly([(x0,depth,z0),(x0,depth,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,depth,z1),(x1,depth,z0)],'paint',TRIM)
        d=-depth
    else:d=.008
    q(f,x0,x1,z0,z1,d,GLASS,'glass')
    for a,b,c,e in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.06),(x0+.05,x1-.05,z1-.05,z1)):q(f,a,b,c,e,d+.02,TRIM,'paint')
    sash=o.get('sash',z1-z0>1.1)
    if sash:q(f,x0+.05,x1-.05,(z0+z1)/2-.03,(z0+z1)/2+.03,d+.028,TRIM,'paint')
    lights(f,x0+.05,x1-.05,z0+.06,z1-.05,nx,nz*2 if sash else nz,d+.012)
    casing(f,x0,x1,z0,z1)

def door(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.14;c=o.get('leaf',DOOR);m=(x0+x1)/2
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],'paint',TRIM)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'stone',STONE)
    q(f,x0,x1,z0,z1,-dp,c,'paint')
    q(f,x0+.18,x1-.18,z0+1.15,z1-.2,-dp+.012,GLASS,'glass');lights(f,x0+.18,x1-.18,z0+1.15,z1-.2,3,3,-dp+.02,.025)
    for a,b in ((x0+.13,m-.05),(m+.05,x1-.13)):bx(f,a,b,-dp,-dp+.02,z0+.2,z0+.9,shade(c,.82),'paint')
    bx(f,x1-.15,x1-.09,-dp,-dp+.07,z0+1.0,z0+1.08,DARK,'metal')
    bx(f,x0-.13,x0,0,.05,z0,z1,TRIM,'paint');bx(f,x1,x1+.13,0,.05,z0,z1,TRIM,'paint');bx(f,x0-.18,x1+.18,0,.1,z1,z1+.18,TRIM,'paint')

def slider(f,o):
    """Barn door hung on a track outside the wall: boards, battens, Z braces and a row of small lights."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];m=(x0+x1)/2
    q(f,x0,x1,z0,z1,.03,BARNDOOR,'wood')
    for a,b in ((x0,m),(m,x1)):
        for s,t in ((a,a+.13),(b-.13,b)):bx(f,s,t,.03,.06,z0,z1,TRIM,'paint')
        for z in (z0,z0+(z1-z0)*.48,z1-.13):bx(f,a+.13,b-.13,.03,.058,z,z+.13,TRIM,'paint')
        za,zb=z0+.13,z0+(z1-z0)*.48
        f.poly([(a+.13,-.048,za),(a+.28,-.048,za),(b-.13,-.048,zb),(b-.28,-.048,zb)],'paint',TRIM)
        w=(b-a)*.5;c=(a+b)/2;gz=z0+(z1-z0)*.66
        q(f,c-w/2,c+w/2,gz,gz+.42,.062,GLASS,'glass');lights(f,c-w/2,c+w/2,gz,gz+.42,3,1,.066)
        bx(f,c-.04,c+.04,.06,.12,z0+1.0,z0+1.35,DARK,'metal')
    bx(f,x0-.9,x1+.9,.02,.13,z1+.08,z1+.2,DARK,'metal')
    for x in (x0+.3,m-.3,m+.3,x1-.3):bx(f,x-.05,x+.05,.06,.11,z1-.04,z1+.08,DARK,'metal')
    bx(f,x0-.14,x1+.14,0,.04,z1+.2,z1+.36,TRIM,'paint')

def hayloft(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];m=(x0+x1)/2
    q(f,x0,x1,z0,z1,.02,BARNDOOR,'wood')
    for s,t in ((x0,x0+.1),(x1-.1,x1),(m-.06,m+.06)):bx(f,s,t,.02,.05,z0,z1,TRIM,'paint')
    for a,b in ((x0+.1,m-.06),(m+.06,x1-.1)):
        f.poly([(a,-.04,z0),(a+.12,-.04,z0),(b,-.04,z1),(b-.12,-.04,z1)],'paint',TRIM)
    casing(f,x0,x1,z0,z1)

def win(x,z0,w=.9,h=1.4,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,**k)
def dr(x,z0,w=1.0,h=2.1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,kind='door',**k)
def big(x,z0,w,h,kind):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,kind=kind)

def wall(m,p0,p1,top,ops,lod,color,slot,corners=(True,True),extra=None,base=None):
    """Wall p0->p1 (outside on the right). top: [(x,z)...]. Windows and doors under the lowest top point are cut in.
    base: z of the top of the stone footing."""
    def fn(f,L):
        T=[(min(x,L),z) for x,z in top];zt=min(z for _,z in T)
        flat=[o for o in ops if o.get('kind') in ('slider','hay')]
        cut=[o for o in ops if o not in flat and o['z1']<zt-.06];high=[o for o in ops if o not in cut and o not in flat]
        def upper():
            if max(z for _,z in T)>zt+.02:
                f.poly([(0,0,zt),(L,0,zt)]+[(x,0,z) for x,z in reversed(T) if z>zt+.001],slot,color)
        if lod:
            q(f,0,L,FOOT,zt,0,color,slot);upper()
            for o in ops:
                if (o['x1']-o['x0'])*(o['z1']-o['z0'])>.9:
                    g=o.get('kind');q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,BARNDOOR if g else GLASS,'paint' if g else 'glass')
            return
        xs=sorted({0,L,*[o['x0'] for o in cut],*[o['x1'] for o in cut]})
        for a,b in zip(xs,xs[1:]):
            if b-a<.002:continue
            z=FOOT
            for o in sorted((o for o in cut if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                q(f,a,b,z,o['z0'],0,color,slot);z=max(z,o['z1'])
            q(f,a,b,z,zt,0,color,slot)
        upper()
        for o in cut:
            if o.get('kind')=='door':door(f,o)
            else:window(f,o,.1)
        for o in high:window(f,o,0)
        for o in flat:(slider if o['kind']=='slider' else hayloft)(f,o)
        if base is not None:
            t=0.
            for a,b in sorted((o['x0']-.14,o['x1']+.14) for o in ops if o['z0']<base+.05)+[(L,L)]:
                if a-t>.03:bx(f,t,a,0,.035,FOOT,base,STONE,'stone','bd')
                t=max(t,b)
        if corners[0]:bx(f,-.012,.15,0,.04,max(base or FOOT,FOOT),T[0][1]-.03,TRIM,'paint','bd')
        if corners[1]:bx(f,L-.15,L+.012,0,.04,max(base or FOOT,FOOT),T[-1][1]-.03,TRIM,'paint','bd')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ roofs
def slab(m,pts,lod,edges=(),th=.19):
    """Roof plane (counter-clockwise from above); edges: indices i of sides i->i+1 that get the one fascia board."""
    m.poly(pts,'roof_seam',ROOF)
    if lod:return
    m.poly([(x,y,z-th) for x,y,z in pts][::-1],'paint',shade(TRIM,.9))
    for i in edges:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'paint',TRIM)

def ridge(m,a,b,lod):
    """Ridge cap: two narrow strips folded over the ridge line a->b."""
    if lod:return
    c=shade(ROOF,.86);dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=-dy/L*.14,dx/L*.14
    for s in (1,-1):
        P=[(a[0],a[1],a[2]+.07),(b[0],b[1],b[2]+.07),(b[0]+s*nx,b[1]+s*ny,b[2]-.04),(a[0]+s*nx,a[1]+s*ny,a[2]-.04)]
        m.poly(P[::-1] if s>0 else P,'metal',c)

def pipe(f,x,top,foot):
    f.tube((x,-.1,foot+.18),(x,-.1,top),.045,n=6,slot='metal',color=TRIM,caps=False);f.tube((x,-.1,foot+.2),(x,-.36,foot+.08),.045,n=6,slot='metal',color=TRIM)

def lantern(f,x,z):
    bx(f,x-.04,x+.04,0,.12,z+.235,z+.27,DARK,'metal');bx(f,x-.08,x+.08,.05,.21,z-.06,z+.22,'#e3d29c','lit_glass','');bx(f,x-.11,x+.11,.02,.24,z+.22,z+.29,DARK,'metal','')

def meters(f,x,z):
    for i in range(2):
        a=x+i*.34;bx(f,a,a+.24,0,.12,z,z+.36,'#8b8e8c','metal');q(f,a+.05,a+.19,z+.16,z+.3,.123,'#c3ccd0','glass')
    bx(f,x-.06,x+.64,0,.07,z-.16,z-.04,'#6f7270','metal');f.tube((x+.05,-.05,z-.16),(x+.05,-.05,z-1.0),.035,n=6,slot='metal',color=METAL,caps=False)

def steps(m,u0,u1,v,z,ground,out):
    """Stoop and steps from floor z down to the ground, going out in direction out (+1 north, -1 south) from the wall at v."""
    n=max(1,round((z-ground)/.19));r=(z-ground)/(n+1)
    m.box(u0,u1,v,v+out*1.0,FOOT,z-.02,'stone',shade(STONE,1.1),'d')
    for k in range(1,n+1):m.box(u0,u1,v+out*(1.0+.3*(k-1)),v+out*(1.0+.3*k),FOOT,z-.02-r*k,'stone',shade(STONE,1.1 if k%2 else 1.0),'d')

def handrail(m,u,v,z,ground,out):
    a=(u,v+out*.95,z+.92);b=(u,v+out*2.0,ground+.95)
    for p in (a,b):m.tube((p[0],p[1],p[2]-.95),p,.03,n=6,slot='metal',color=DARK)
    m.tube((u,v+out*.05,z+.92),a,.03,n=6,slot='metal',color=DARK);m.tube(a,b,.03,n=6,slot='metal',color=DARK)

# ------------------------------------------------------------ measured planes
NU,NZ,NS=-5.57,7.42,.62                      # north wing: ridge along v
SV,SZ=-8.5,10.65                             # south range: ridge along u, 45 degrees
HV,HZ,HS=-5.,11.2,.95                        # house: ridge along u
def zN(u):return NZ-NS*abs(u-NU)
def zS(v):return SZ-abs(v-SV)
def zH(v):return HZ-HS*abs(v-HV)
WU,EU,NV=-11.82,1.26,18.88                   # north wing walls
SS,SN,SE=-12.92,-3.8,10.62                   # south range walls
H0,H1,HSV,HNV=9.86,18.84,-11.54,2.0          # house walls

def north_wing(m,lod):
    wt,et=zN(WU)-.04,zN(EU)-.04
    # west, to the street: a row of small stable windows (ground up to 1 m)
    L=NV-SN;ops=[win(x,1.65,.9,.75) for x in (2.0,4.9,7.8,10.7,13.6,16.5,19.4,21.6)]
    wall(m,(WU,NV),(WU,SN),[(0,wt),(L,wt)],ops,lod,RED,'board_batten',(True,False),base=.95,
         extra=lambda f,L:(pipe(f,.35,wt-.1,.85),pipe(f,L-.3,wt-.1,.85)))
    # east, to the yard: windows, a stable door and a sliding door
    ops=[win(x,1.15,.9,.8) for x in (2.2,5.2,8.2,15.6,18.6,21.2)]+[big(12.0,.02,2.7,2.55,'slider')]
    wall(m,(EU,SN),(EU,NV),[(0,et),(L,et)],ops,lod,RED,'board_batten',(False,True),base=.25,
         extra=lambda f,L:(pipe(f,L-.3,et-.1,0),lantern(f,9.9,2.15)))
    # north gable: sliding doors, hay door under the hood
    w=EU-WU;xr=EU-NU
    ops=[big(xr,.55,3.3,2.7,'slider'),big(xr,4.1,1.5,1.7,'hay'),win(1.3,1.5,.8,.8),win(w-1.3,1.5,.8,.8)]
    wall(m,(EU,NV),(WU,NV),[(0,et),(xr,NZ-.08),(w,wt)],ops,lod,RED,'board_batten',base=.6)
    # roof: two planes running into the south range's north slope (valleys up to where the ridges meet)
    u0,u1,vn=WU-.36,EU+.2,NV+.28
    hit=lambda z:2.15-z                                     # v where the south range's north slope is at height z
    ev=SN+.02;d=(NZ-zS(ev))/NS
    slab(m,[(u0,ev,zN(u0)),(NU-d,ev,zN(NU-d)),(NU,hit(NZ),NZ),(NU,vn,NZ),(NU-1.35,vn,zN(NU-1.35)),(u0,vn,zN(u0))],lod,(4,5))
    slab(m,[(NU,vn,NZ),(NU,hit(NZ),NZ),(NU+d,ev,zN(NU+d)),(u1,ev,zN(u1)),(u1,vn,zN(u1)),(NU+1.35,vn,zN(NU+1.35))],lod,(3,4))
    # hood over the hay door
    tip=(NU,20.32,NZ);a=(NU-1.35,vn,zN(NU-1.35));b=(NU+1.35,vn,zN(NU+1.35));r=(NU,vn,NZ)
    slab(m,[a,tip,r],lod,(0,),.14);slab(m,[r,tip,b],lod,(1,),.14)
    ridge(m,(NU,hit(NZ),NZ),tip,lod)
    if not lod:
        m.box(NU-.07,NU+.07,NV,20.0,6.78,6.92,'wood','#5c4a3a','f')
        for x,h in ((u0-.06,zN(u0)-.14),(u1+.06,zN(u1)-.14)):m.tube((x,ev,h),(x,vn,h),.07,n=6,slot='metal',color=TRIM)

def south_range(m,lod):
    st,nt=zS(SS)-.04,zS(SN)-.04
    # south, to the drive: barn doors in the west half, rooms with two rows of windows in the east half
    L=SE-WU;X=lambda u:u-WU
    ops=[big(X(-4.6),-.25,3.6,3.45,'slider'),win(X(-9.9),1.25,.85,.85),win(X(-9.9),3.85,.85,.85),win(X(-7.9),3.95,.85,.85),win(X(-1.4),3.95,.85,.85)]
    ops+=[win(X(u),.75,.95,1.45) for u in (.9,3.0,5.1)]+[win(X(u),3.45,.95,1.4) for u in (.9,3.0,5.1,7.2,9.2)]
    ops+=[dr(X(8.2),-.45,1.0,2.1)]
    def south(f,L):
        lantern(f,X(-2.2),2.3);lantern(f,X(7.25),1.45);meters(f,X(6.15),.55)
        pipe(f,.32,st-.1,.35);pipe(f,L-.3,st-.1,-.75)
    wall(m,(WU,SS),(SE,SS),[(0,st),(L,st)],ops,lod,RED,'board_batten',extra=south,base=.05)
    if not lod:steps(m,7.45,8.95,SS,-.45,-.75,-1)
    # west gable, the street end of the barn
    L=SN-SS;X=lambda v:SN-v
    ops=[win(X(v),1.45,.9,1.2) for v in (-5.7,-11.0)]+[win(X(v),3.55,.9,1.3) for v in (-5.7,-8.36,-11.0)]
    ops+=[big(X(SV),6.05,1.6,1.8,'hay'),win(X(SV),8.55,.7,.7,bars=(2,2))]
    wall(m,(WU,SN),(WU,SS),[(0,nt),(X(SV),SZ-.08),(L,st)],ops,lod,RED,'board_batten',base=.65)
    # north: the yard wall east of the low wing, and the strip of wall above its roof
    L=H0-EU
    ops=[win(H0-u,.9,.9,1.35) for u in (3.3,6.0)]+[win(H0-u,3.45,.9,1.35) for u in (2.9,5.6,8.3)]+[dr(H0-8.3,-.02,1.0,2.1)]
    wall(m,(H0,SN),(EU,SN),[(0,nt),(L,nt)],ops,lod,RED,'board_batten',(False,False),base=.12,extra=lambda f,L:lantern(f,.55,1.95))
    d=(NZ-nt)/NS
    m.poly([(NU-d,SN,nt),(WU,SN,zN(WU)-.05),(WU,SN,nt)],'board_batten',RED)
    m.poly([(EU,SN,zN(EU)-.05),(NU+d,SN,nt),(EU,SN,nt)],'board_batten',RED)
    # east end: the short return beside the house and the gable tip above the house roof
    wall(m,(SE,SS),(SE,HSV),[(0,st),(HSV-SS,zS(HSV)-.04)],[],lod,RED,'board_batten',(True,False),base=-.7)
    m.poly([(SE,HSV,zH(HSV)-.1),(SE,-7.1,zS(-7.1)-.04),(SE,SV,SZ-.08),(SE,HSV,zS(HSV)-.04)],'board_batten',RED)
    # roof
    u0,u1=WU-.3,SE+.28;vs,vn=SS-.3,SN+.32
    slab(m,[(u0,vs,zS(vs)),(u1,vs,zS(vs)),(u1,SV,SZ),(u0,SV,SZ),(u0,SV-.7,SZ-.7)],lod,(0,1,4))
    slab(m,[(u1,vn,zS(vn)),(u0,vn,zS(vn)),(u0,SV+.7,SZ-.7),(u0,SV,SZ),(u1,SV,SZ)],lod,(0,1,4))
    slab(m,[(u0,SV-.7,SZ-.7),(u0-.42,SV,SZ),(u0,SV,SZ)],lod,(0,),.14);slab(m,[(u0,SV,SZ),(u0-.42,SV,SZ),(u0,SV+.7,SZ-.7)],lod,(1,),.14)
    ridge(m,(u0-.42,SV,SZ),(u1,SV,SZ),lod)
    if not lod:
        for y,h,a,b in ((vs-.06,zS(vs)-.14,u0,u1),(vn+.06,zS(vn)-.14,u0,EU+8.0)):m.tube((a,y,h),(b,y,h),.07,n=6,slot='metal',color=TRIM)

def house(m,lod):
    st,nt=zH(HSV)-.04,zH(HNV)-.04
    # south: the main door under the dormer, towards the drive
    L=H1-SE;X=lambda u:u-SE
    ops=[dr(X(14.1),-.4,1.05,2.1),win(X(11.8),.6,.9,1.45),win(X(16.55),.6,.9,1.45),win(X(17.9),.6,.7,1.45,bars=(2,2))]
    ops+=[win(X(u),3.0,.9,1.4) for u in (11.8,14.1,16.4)]
    def south(f,L):
        lantern(f,X(14.95),1.35);pipe(f,L-.3,st-.1,-1.3)
    wall(m,(SE,HSV),(H1,HSV),[(0,st),(L,st)],ops,lod,CREAM,'clapboard',(False,True),extra=south,base=-.45)
    steps(m,13.2,15.0,HSV,-.4,-1.2,-1)
    if not lod:
        handrail(m,13.25,HSV,-.4,-1.2,-1);handrail(m,14.95,HSV,-.4,-1.2,-1)
    # the little hood over the door
    y0,y1=HSV-.85,HSV
    slab(m,[(13.15,y0,1.97),(15.05,y0,1.97),(15.05,y1,2.38),(13.15,y1,2.38)],lod,(0,1,3),.12)
    if not lod:
        for u in (13.3,14.9):m.tube((u,HSV,1.45),(u,HSV-.6,1.92),.04,n=6,slot='paint',color=TRIM)
    # east gable end
    L=HNV-HSV;X=lambda v:v-HSV
    ops=[win(X(v),.55,.9,1.45) for v in (-9.3,-6.4,-3.4,-.4)]+[win(X(v),3.05,.9,1.4) for v in (-9.3,-6.4,-3.4,-.4)]
    ops+=[win(X(v),6.0,.85,1.3) for v in (-6.1,-3.9)]+[win(X(HV),8.6,.6,.7,bars=(2,2))]
    wall(m,(H1,HSV),(H1,HNV),[(0,st),(X(HV),HZ-.08),(L,nt)],ops,lod,CREAM,'clapboard',base=-.7,
         extra=lambda f,L:meters(f,1.0,-.1))
    # north: back door and stoop
    L=H1-H0;X=lambda u:H1-u
    ops=[dr(X(12.2),-.15,1.0,2.1),win(X(14.6),.65,.9,1.4),win(X(17.0),.65,.9,1.4)]+[win(X(u),2.85,.9,1.3) for u in (11.3,14.1,16.9)]
    wall(m,(H1,HNV),(H0,HNV),[(0,nt),(L,nt)],ops,lod,CREAM,'clapboard',base=-.3,
         extra=lambda f,L:(lantern(f,X(11.35),1.5),pipe(f,L-.35,nt-.1,-.55)))
    steps(m,11.45,12.95,HNV,-.15,-.75,1)
    # west side: the wall in the yard and the gable above the barn roof
    L=HNV-SN
    wall(m,(H0,HNV),(H0,SN),[(0,nt),(HNV-HV,HZ-.08),(L,zH(SN)-.04)] if HV>SN else [(0,nt),(L,zH(SN)-.04)],
         [win(2.0,.8,.9,1.4),win(4.2,.8,.9,1.4),win(2.0,3.0,.9,1.3),win(4.2,3.0,.9,1.3)],lod,CREAM,'clapboard',(True,False),base=-.2)
    m.poly([(H0,SN,zS(SN)-.1),(H0,SN,zH(SN)-.04),(H0,HV,HZ-.08),(H0,-7.1,zH(-7.1)-.04)],'clapboard',CREAM)
    if not lod:
        for z in (6.9,8.3):
            y=-4.9 if z<7 else -5.4
            m.box(H0-.03,H0,y-.45,y+.45,z-.09,z+.99,'paint',TRIM,'r');m.box(H0-.045,H0-.03,y-.36,y+.36,z,z+.9,'glass',GLASS,'r')
            m.box(H0-.055,H0-.045,y-.02,y+.02,z,z+.9,'paint',TRIM,'r');m.box(H0-.055,H0-.045,y-.36,y+.36,z+.43,z+.47,'paint',TRIM,'r')
    # main roof
    u0,u1=9.3,H1+.22;vs,vn=HSV-.28,HNV+.26
    slab(m,[(u0,vs,zH(vs)),(u1,vs,zH(vs)),(u1,HV,HZ),(u0,HV,HZ)],lod,(0,1,3))
    slab(m,[(u1,vn,zH(vn)),(u0,vn,zH(vn)),(u0,HV,HZ),(u1,HV,HZ)],lod,(0,1,3))
    ridge(m,(u0,HV,HZ),(u1,HV,HZ),lod)
    if not lod:
        for y,h in ((vs-.06,zH(vs)-.14),(vn+.06,zH(vn)-.14)):m.tube((SE+.2 if y<0 else H0,y,h),(u1,y,h),.07,n=6,slot='metal',color=TRIM)
    # the two gabled wall dormers
    uc,hw,top,side=14.1,1.8,8.85,.85
    ze=top-side*hw
    for s,vf in ((-1,-11.25),(1,1.2)):                         # s: which way the dormer looks
        zb=zH(vf);p0,p1=((uc-hw,vf),(uc+hw,vf)) if s<0 else ((uc+hw,vf),(uc-hw,vf))
        def fn(f,L):
            f.poly([(0,0,zb),(L,0,zb),(L,0,ze-.05),(L/2,0,top-.08),(0,0,ze-.05)],'clapboard',CREAM)
            if lod:q(f,L/2-.75,L/2+.75,5.75,7.15,.03,GLASS,'glass');return
            for x in (L/2-.5,L/2+.5):window(f,win(x,5.75,.78,1.35,bars=(2,2)),0)
            bx(f,-.01,.13,0,.035,zb,ze-.1,TRIM,'paint');bx(f,L-.13,L+.01,0,.035,zb,ze-.1,TRIM,'paint')
        face(m,p0,p1,fn)
        va=HV+s*(HZ-ze)/HS                                       # cheek meets the main roof
        for u,w in ((uc-hw,-1),(uc+hw,1)):
            P=[(u,vf,zb),(u,vf,ze-.05),(u,va,ze-.05)]
            m.poly(P if w*s<0 else P[::-1],'clapboard',CREAM)
        o=hw+.24;zo=top-side*o;fr=vf+s*.26
        back=lambda z:HV+s*(HZ-z)/HS
        for w in (-1,1):
            P=[(uc+w*o,fr,zo),(uc,fr,top),(uc,back(top),top),(uc+w*o,back(zo),zo)]
            if w*s<0:slab(m,P,lod,(0,3),.15)
            else:slab(m,[P[0],P[3],P[2],P[1]],lod,(3,2),.15)
        ridge(m,(uc,min(fr,back(top)),top),(uc,max(fr,back(top)),top),lod)
    # stack beside the north dormer, and a vent pipe
    m.box(15.95,16.45,.55,1.05,zH(1.05)-.15,7.14,'brick',BRICK,'d')
    if not lod:
        m.box(15.89,16.51,.49,1.11,7.1,7.2,'brick',shade(BRICK,.82),'');m.tube((16.2,.8,7.2),(16.2,.8,7.45),.1,n=8,slot='metal',color=DARK)
        m.tube((17.4,-7.4,zH(-7.4)-.05),(17.4,-7.4,zH(-7.4)+.4),.07,n=8,slot='metal',color=DARK)

def draw(m,b,lod,pieces):
    north_wing(m,lod);south_range(m,lod);house(m,lod)

draw.angle=-8.35;build=turned(draw)
