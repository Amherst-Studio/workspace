"""Old factory beside the railway, now apartments and offices, off North Whitney Street in East Amherst (toa-9955).
South: a two-storey painted brick block under a green metal gable. Middle: a lower gabled wing with the office entrance.
North: a one-storey flat block with a lean-to along the track, a garage annex on the west and a small annex at the south-west.

MEASURED  Outline from records/buildings.json (frame u across, v along the ridge, turned 24.2 degrees).
          Laser scan, plane fits within a few cm: south gable eaves 7.1-7.2 m, ridge 10.96 at u -0.75; middle gable
          eaves 4.9, ridge 8.63; north flat roof 3.86, its east strip falling to 3.3; lean-to 2.74 to 2.39; west annex 4.9;
          south-west annex 5.0-5.5 with a roof box to 6.35; chimney near the north end of the south ridge.
          Window bays, pilasters, window and band heights, garage door and sign scaled from a photo of the west side.
          Ground from scan/ground-east-amherst.txt. SEAT -0.7 puts the floor level with the west parking lot, as in the
          photo; the north-west corner of the north block is then banked into the higher ground towards the street.
FOUND     Converted factory with brick walls, apartments and business tenants, old mill building of 1900:
          https://www.greenbaumrentals.com/ (rental listings, seen as search results only)
          https://www.cityfeet.com/ (commercial listing, seen as a search result only)
          West side, photo in a commercial lease listing:
          https://www.verani.com/ (listing for the lease of a suite in this building)
          Roof plan and roof colours: MassGIS 2021 and 2025 aerial imagery.
INFERRED  The sign is the business shown in that photo. The gabled blocks are the old factory, the flat parts later.
MADE UP   All of the south, east and north walls and every window on them, the annex west wall, the south-west annex,
          lean-to walls, the middle gable ends, roof vents and units, meters, gutters. Basement and interior not modelled.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import slope
import common_east_parts as P
from common_east_parts import rect,bx,q,face,bar
from mesh import Mesh
from letters import sign

NAME='cloud_east_amherst_old_factory';IDS=['toa-9955'];SEAT={'toa-9955':-.7};A=24.2
BRICK='#ac845e';BRICK2='#a67f5b';PIL='#a57e59';CORB='#987350';ARCH='#9d7552';BLOCK='#b6ab95';BLOCK2='#aa9f8a'
TRIM='#e9e8e2';SILL='#4a5056';EAVE='#24453a';ROOF='#3f6a5c';RIB='#56806f';SHIN='#66736c';MEMB='#45474a';MEMB2='#8b8d8c'
GLASS='#333d46';DOOR='#1f2224';GDOOR='#4f3f37';IRON='#2c2e30';METAL='#8d9194';CONC='#9a978f';GOLD='#c9ae62';SIGN='#1f3a2c'

# ground beside the walls (scan file values + 2.5, because of SEAT), by ring edge
RING=[(-7.73,27.82),(-7.75,13.22),(-15.65,13.24),(-15.67,.66),(-8.5,.64),(-8.53,-24.39),(-14.13,-24.38),(-14.14,-31.31),
      (6.79,-31.34),(6.82,-9.8),(11.55,-9.81),(11.58,1.59),(13.29,1.59),(13.32,27.79)]
_FILE={0:[.06,.10,-.58],1:[-.58,.81],2:[.81,-.89,-2.57],3:[-2.57,-2.51],4:[-2.51,-2.50,-2.53,-2.60,-2.51,-2.72],
 5:[-2.72,-2.85],6:[-2.85,-3.01],7:[-3.01,-3.01,-2.79,-2.91,-3.15],8:[-3.15,-3.08,-2.96,-2.92,-2.85],9:[-2.85,-2.95],
 10:[-2.95,-2.59,-2.29],11:[-2.29,-2.38],12:[-2.38,-2.26,-2.28,-2.17,-2.31,-2.43],13:[-2.43,-2.19,-1.92,-1.23,.06]}
GROUND=slope(RING,{k:[x+2.5 for x in v] for k,v in _FILE.items()})

# roofs of the two gables, from the fits
def zS(u):return min(11.329+.498*u,10.582-.499*u)
def zM(u):return min(9.054+.491*u,8.207-.491*u)

# ------------------------------------------------------------ openings (wall frame: x along, -y out)
def frame(f,x0,x1,z0,z1,d0,d1,t,color,slot='wood'):
    bx(f,x0,x1,d0,d1,z0,z0+t,color,slot);bx(f,x0,x1,d0,d1,z1-t,z1,color,slot)
    bx(f,x0,x0+t,d0,d1,z0+t,z1-t,color,slot,'bud');bx(f,x1-t,x1,d0,d1,z0+t,z1-t,color,slot,'bud')

def arc(x0,x1,z1,rise,n=8):
    """Points of a segmental arch from left to right, crown at z1."""
    w=(x1-x0)/2;R=(w*w+rise*rise)/(2*rise);cx=(x0+x1)/2;a=math.asin(w/R)
    return [(cx+R*math.sin(-a+2*a*i/n),z1-R+R*math.cos(-a+2*a*i/n)) for i in range(n+1)]

def window(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.14;rise=o.get('rise',0);wall=o.get('wall',BRICK)
    P.reveals(f,o,dp,TRIM,'wood',GLASS)
    n=o.get('lights',1)
    frame(f,x0+.002,x1-.002,z0+.002,z1-.002,-dp+.01,-dp+.07,.07,TRIM)
    w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w
        if i:bx(f,a-.07,a+.07,-dp+.01,.012,z0,z1,TRIM,'wood')              # post between the two sashes
        zm=(z0+z1-rise)/2
        q(f,a+.07,b-.07,zm-.035,zm+.035,-dp+.045,TRIM,'wood')
        for k in (1,2):
            x=a+w*k/3;q(f,x-.012,x+.012,z0+.07,z1-.07,-dp+.035,TRIM,'wood')
        for z in ((z0+zm)/2,(zm+z1-rise)/2):q(f,a+.07,b-.07,z-.012,z+.012,-dp+.04,TRIM,'wood')
    if rise:                                                     # spandrels close the square head to a segment
        pts=arc(x0,x1,z1,rise)
        for (ax,az),(bx_,bz) in zip(pts,pts[1:]):
            f.poly([(ax,-.004,az),(bx_,-.004,bz),(bx_,-.004,z1+.002),(ax,-.004,z1+.002)],'brick',wall)
            f.poly([(ax,dp-.08,az),(ax,-.004,az),(bx_,-.004,bz),(bx_,dp-.08,bz)],'wood',TRIM)
        out=arc(x0-.1,x1+.1,z1+.24,rise*1.08);inn=arc(x0-.02,x1+.02,z1+.005,rise)
        P.strip(f,inn,out,.035,o.get('arch',ARCH),'brick')
    else:
        bx(f,x0-.08,x1+.08,0,.045,z1,z1+.16,o.get('arch',ARCH),'brick')
    if o.get('sill',True):bx(f,x0-.09,x1+.09,0,.1,z0-.12,z0,SILL,'stone')

def doorway(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.18
    leaf=o.get('leaf',DOOR);P.reveals(f,o,dp,TRIM,'wood',leaf,'wood')
    frame(f,x0,x1,z0,z1+.001,-dp+.01,-dp+.06,.07,o.get('case',TRIM))
    zt=z0+2.1
    if z1>zt+.15:                                                # glazed transom over the leaf
        bx(f,x0+.07,x1-.07,-dp+.01,-dp+.07,zt,zt+.08,TRIM,'wood');q(f,x0+.07,x1-.07,zt+.08,z1-.07,-dp+.015,GLASS,'glass')
    if o.get('glazed'):
        q(f,x0+.17,x1-.17,z0+.95,zt-.15,-dp+.015,GLASS,'glass')
    else:
        for a,b in ((z0+.2,z0+.9),(z0+1.15,zt-.18)):frame(f,x0+.19,x1-.19,a,b,-dp,-dp+.025,.035,'#33383b')
    bx(f,x1-.22,x1-.15,-dp,-dp+.09,z0+.98,z0+1.1,METAL,'metal')
    g=o.get('g',z0-.1)                                          # concrete step, two where the ground falls away
    bx(f,x0-.15,x1+.15,0,.34,min(g,z0-.16)-.2,z0-.02,CONC,'concrete','bd')
    if z0-g>.3:bx(f,x0-.25,x1+.25,.34,.66,g-.2,z0-(z0-g)/2,CONC,'concrete','bd')

def garage(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.2
    P.reveals(f,o,dp,'#403a35','metal',GDOOR,'metal_panel')
    z=z0+.02
    while z<z1-.1:
        bx(f,x0+.05,x1-.05,-dp,-dp+.035,z+.02,min(z+.27,z1-.03),GDOOR,'metal_panel');z+=.29
    w=(x1-x0-.3)/2
    for i in range(2):
        a=x0+.1+i*(w+.1)
        for c in (z0+1.75,z0+2.45):
            frame(f,a+.2,a+w-.2,c,c+.42,-dp+.035,-dp+.07,.05,'#2a2421','metal');q(f,a+.25,a+w-.25,c+.05,c+.37,-dp+.045,GLASS,'glass')
    frame(f,x0-.1,x1+.1,z0,z1+.1,0,.05,.1,'#5a524a','metal')

def opening(f,o):
    {'door':doorway,'garage':garage}.get(o.get('kind'),window)(f,o)

def win(cx,w,z0,z1,**k):return rect(cx,w,z0,z1,**k)
def door(cx,w,z1,z0=.03,**k):return rect(cx,w,z0,z1,kind='door',**k)

def lamp(f,x,z):
    """Goose neck wall lamp."""
    bx(f,x-.06,x+.06,0,.03,z-.08,z+.08,IRON,'metal')
    f.tube((x,0,z),(x,-.18,z+.22),.02,n=5,slot='metal',color=IRON,caps=False);f.tube((x,-.18,z+.22),(x,-.4,z+.14),.02,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.4,z+.16),(x,-.42,z),.045,.16,n=8,slot='metal',color=IRON)

def wall(m,p0,p1,top,ops,lod,color=BRICK,slot='brick',low=None,extra=None,step=2.0):
    """Wall from the ground (or low, over a lower roof) to top. On sloping ground it is cut into pieces between the openings."""
    def fn(f,L):
        g=lambda x:GROUND(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        for o in ops:o['g']=g((o['x0']+o['x1'])/2)
        ops_=[o for o in ops if low is not None or all(o['z0']>=g(x)+(-.2 if o.get('kind') else .15) for x in (o['x0'],o['x1']))]
        if low is not None:P.wall(f,L,low,top,lambda x,z:color,ops_,lod,slot,opening)
        else:
            gs=[g(L*i/20) for i in range(21)];cuts=[0,L]
            if max(gs)-min(gs)>.7:
                n=max(1,round(L/step))
                for i in range(1,n):
                    x=L*i/n
                    for o in ops:
                        if o['x0']-.15<x<o['x1']+.15:x=o['x0']-.15 if x-o['x0']<o['x1']-x else o['x1']+.15
                    if .2<x<L-.2:cuts.append(x)
            cuts=sorted(set(cuts))
            for a,b in zip(cuts,cuts[1:]):
                lo=min(min(g(a+(b-a)*i/4) for i in range(5))-.55,top-.3)
                sub=Mesh()
                here=[dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in ops_ if o['x0']>=a and o['x1']<=b and o['z0']>=lo]
                P.wall(sub,b-a,lo,top,lambda x,z:color,here,lod,slot,opening)
                f.add(sub,at=(a,0,0))
        if extra and not lod:extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ roofs
def plane(m,pts,color,slot,lod,edge=(),th=.2,trim=EAVE):
    m.poly(pts,slot,color)
    if lod:return
    m.poly([(x,y,z-th) for x,y,z in pts][::-1],'wood',trim)
    for i in edge:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'wood',trim)

def gable_roof(m,uw,ue,v0,v1,ur,zf,color,slot,lod,ribs=0):
    r=zf(ur)
    plane(m,[(uw,v0,zf(uw)),(ur,v0,r),(ur,v1,r),(uw,v1,zf(uw))][::-1],color,slot,lod,edge=(0,2,3))
    plane(m,[(ur,v0,r),(ue,v0,zf(ue)),(ue,v1,zf(ue)),(ur,v1,r)],color,slot,lod,edge=(0,1,2))
    if lod:return
    m.box(ur-.1,ur+.1,v0,v1,r-.04,r+.09,'metal',EAVE if ribs else '#404a44','d')
    if ribs:
        n=int((v1-v0)/ribs)
        for i in range(1,n+1):
            v=v0+(v1-v0)*i/(n+1)
            for a,b in ((uw,ur),(ur,ue)):
                m.poly([(a,v-.025,zf(a)+.03),(b,v-.025,zf(b)+.03),(b,v+.025,zf(b)+.03),(a,v+.025,zf(a)+.03)],'roof_seam',RIB)

def gutter(m,u,v0,v1,z,side,color=EAVE):
    a,b=(u+.004,u+.13) if side>0 else (u-.13,u-.004)
    m.box(a,b,v0,v1,z-.15,z-.01,'metal',color,'')

def pipe(m,u,v,z0,z1,color=TRIM):m.tube((u,v,z0),(u,v,z1),.05,n=6,slot='metal',color=color,caps=False)

def chimney(m,u,v,z0,z1,lod):
    m.box(u-.4,u+.4,v-.33,v+.33,z0,z1,'brick','#874b39','d')
    if not lod:
        m.box(u-.47,u+.47,v-.4,v+.4,z1-.3,z1-.16,'brick','#7a4233','');m.box(u-.47,u+.47,v-.4,v+.4,z1,z1+.1,'concrete',CONC,'')
        m.box(u-.18,u+.18,v-.14,v+.14,z1+.1,z1+.3,'metal',IRON,'d')

# ------------------------------------------------------------ south block
U0,U1=-8.5,6.8;VS,VN=-31.34,-9.8;BAY=7.3

def factory_bay(b,mirror,upper=True,lower=True):
    """Openings of one bay starting at x=b: a single and a double arched window below, two sashes above."""
    o=[]
    if lower:
        s,d=(.28,.72) if not mirror else (.73,.29)
        o+=[win(b+BAY*s,1.12,1.0,3.2,rise=.17),win(b+BAY*d,2.2,1.0,3.2,rise=.2,lights=2)]
    if upper:o+=[win(b+BAY*s_,1.15,4.7,6.55) for s_ in (.3,.69)]
    return o

def bands(f,L,piers,z_top,low=0):
    """Pilasters, the corbelled courses between the storeys and the dark sill course of the upper floor."""
    for x in piers:
        a,b=max(x-.28,.0),min(x+.28,L)
        bx(f,a,b,0,.13,low,z_top-.24,PIL,'brick','bd')
    spans=[];xs=[0]+[v for x in piers for v in (x-.28,x+.28)]+[L]
    for a,b in zip(xs[::2],xs[1::2]):
        if b-a>.5:spans.append((max(a,0),min(b,L)))
    for a,b in spans:
        for k,z in enumerate((3.62,3.82,4.02)):bx(f,a,b,0,.035+.028*k,z,z+.1,CORB,'brick')
        x=a+.1
        while x<b-.12:bx(f,x,x+.1,0,.05,3.5,3.62,CORB,'brick','bu');x+=.27
        bx(f,a,b,0,.07,4.56,4.68,SILL,'stone')
        bx(f,a,b,0,.05,z_top-.42,z_top-.26,CORB,'brick')
    bx(f,0,L,0,.1,z_top-.26,z_top-.1,EAVE,'wood')                  # frieze board under the green eaves

def south(m,lod):
    L=VN-VS
    # west: the parking lot front; the last bay length is behind the small annex
    ops=factory_bay(0,False)+factory_bay(BAY,True)
    wall(m,(U0,VN),(U0,VS),zS(U0),ops,lod,extra=lambda f,L:bands(f,L,[.28,BAY,2*BAY],zS(U0),0))
    # east, towards the railway: three bays (invented)
    b=(L-3*BAY)/2;ops=[]
    for i in range(3):
        ops+=[o for o in factory_bay(i*BAY+b,i%2==1) if .3<o['x0'] and o['x1']<L-.3]
    ops=[o for o in ops]
    wall(m,(U1,VS),(U1,VN),zS(U1),ops,lod,extra=lambda f,L:bands(f,L,[.28,b+BAY,b+2*BAY,L-.28],zS(U1)))
    # south gable end (invented): three bays, a door, attic windows
    W=U1-U0
    ops=[win(x,1.15,1.0,3.2,rise=.17) for x in (2.2,5.0,7.6,10.3)]+[door(13.1,1.1,2.45,glazed=True)]+[win(x,1.15,4.7,6.55) for x in (2.2,5.0,7.7,10.4,13.1)]
    def ex(f,L):
        for z in (3.7,3.9):bx(f,0,L,0,.05,z,z+.1,CORB,'brick')
        bx(f,0,L,0,.07,4.56,4.68,SILL,'stone')
        for x in (0,L):bx(f,max(x-.5,-.025),min(x+.5,L+.025),0,.11,0,6.8,PIL,'brick','bd')
        f.box(12.2,14.0,-.95,0,2.72,2.86,'metal',EAVE,'b')
        for x in (12.3,13.9):f.tube((x,-.85,2.76),(x,0,3.35),.02,n=5,slot='metal',color=IRON,caps=False)
        lamp(f,12.0,2.3)
    wall(m,(U0,VS),(U1,VS),zS(U0),ops,lod,extra=ex)
    attic=[(U0,VS,zS(U0)),(U1,VS,zS(U0)),(U1,VS,zS(U1)),(-.75,VS,zS(-.75)-.1),]
    m.poly(attic,'brick',BRICK)
    def att(f,L):
        if lod:return
        for x in (6.9,8.6):
            frame(f,x-.45,x+.45,7.6,8.9,0,.07,.08,TRIM);q(f,x-.37,x+.37,7.68,8.82,.02,GLASS,'glass');bx(f,x-.015,x+.015,.02,.05,7.68,8.82,TRIM,'wood')
            bx(f,x-.55,x+.55,0,.1,7.48,7.6,SILL,'stone')
    face(m,(U0,VS),(U1,VS),att)
    # north gable end over the lower wing
    m.poly([(U1,VN,zM(U1)-.05),(-.86,VN,zM(-.86)-.05),(U0,VN,zM(U0)-.05),(U0,VN,zS(U0)),(-.75,VN,zS(-.75)-.1),(U1,VN,zS(U1))],'brick',BRICK)
    if not lod:
        def lv(f,L):
            x=U1-(-.8)
            frame(f,x-.5,x+.5,9.0,10.0,0,.07,.08,TRIM)
            q(f,x-.42,x+.42,9.08,9.92,.012,'#1c1e20','wood')
            for i in range(5):bx(f,x-.42,x+.42,.012,.05,9.12+i*.17,9.19+i*.17,'#6a6e70','wood')
        face(m,(U1,VN),(U0,VN),lv)
    gable_roof(m,U0-.65,U1+.4,VS-.3,VN+.45,-.75,zS,ROOF,'roof_seam',lod,ribs=.55)
    chimney(m,-1.45,-10.4,10.2,12.0,lod)
    if not lod:
        gutter(m,U0-.65,VS-.3,VN+.45,zS(U0-.65),-1);gutter(m,U1+.4,VS-.3,VN+.45,zS(U1+.4),1)
        pipe(m,U0-.09,VN-.12,0,zS(U0)-.35)
        m.tube((U0-.72,VN-.12,zS(U0-.65)-.14),(U0-.09,VN-.12,zS(U0)-.35),.05,n=6,slot='metal',color=TRIM,caps=False)
        pipe(m,U1+.19,VS+.15,GROUND(U1,VS),zS(U1)-.2)
        m.box(U1+.03,U1+.34,-18.4,-17.6,.9,1.7,'metal',METAL,'l')

# ------------------------------------------------------------ middle wing
def middle(m,lod):
    VW=.65;L=VW-VN                                   # west wall, x from the north
    ops=[door(1.3,.95,2.35),door(3.25,1.5,2.75,glazed=True,leaf='#3a3f42',case=TRIM),win(7.75,1.05,.8,2.75,rise=.16),
         win(1.55,.6,3.05,4.3),win(5.85,1.65,3.05,4.3,lights=2),win(8.75,.9,3.05,4.3)]
    def ex(f,L):
        x=.35
        for x in (.2,2.6,4.4,7.3,10.25):                  # brick brackets under the eaves
            for k in range(6):bx(f,x-.27+.035*k,x+.27-.035*k,0,.2-.028*k,4.62-.15*(k+1),4.62-.15*k,CORB,'brick','b')
        bx(f,0,L,0,.06,4.62,4.78,CORB,'brick')
        bx(f,2.55,4.35,0,.07,2.92,3.55,SIGN,'wood')
        frame(f,2.55,4.35,2.92,3.55,.07,.095,.04,GOLD,'metal')
        sign(f,'ALMADAN',3.45,-.072,3.24,.21,0,.012,'metal',GOLD,style='serif')
        sign(f,'INC',3.45,-.072,3.02,.13,0,.012,'metal',GOLD,style='serif')
        lamp(f,.55,2.3)
        bx(f,4.5,4.85,0,.14,1.1,1.55,METAL,'metal')
    wall(m,(U0,VW),(U0,VN),zM(U0),ops,lod,extra=ex)
    # east wall above the lean-to, and its short return
    wall(m,(U1,VN),(U1,1.6),zM(U1),[win(x,.95,3.3,4.45,wall=BRICK2) for x in (2.2,5.6,9.0)],lod,BRICK2,low=2.5)
    # north gable over the flat roof
    m.poly([(U1,1.6,3.8),(U0,1.6,3.8),(U0,1.6,zM(U0)),(-.86,1.6,zM(-.86)-.1),(U1,1.6,zM(U1))],'brick',BRICK2)
    def nw(f,L):
        if lod:return
        for x in (5.2,7.65,10.1):
            frame(f,x-.55,x+.55,4.6,6.1,0,.07,.08,TRIM);q(f,x-.47,x+.47,4.68,6.02,.012,GLASS,'glass')
            bx(f,x-.47,x+.47,.012,.04,5.32,5.39,TRIM,'wood');bx(f,x-.015,x+.015,.012,.035,4.68,6.02,TRIM,'wood')
            bx(f,x-.65,x+.65,0,.1,4.48,4.6,SILL,'stone')
    face(m,(U1,1.6),(U0,1.6),nw)
    gable_roof(m,U0-.45,U1+.35,VN+.02,1.85,-.86,zM,SHIN,'roof_asphalt',lod)
    if not lod:
        gutter(m,U0-.45,VN+.02,1.85,zM(U0-.45),-1,'#c9cbc6');gutter(m,U1+.35,VN+.02,1.85,zM(U1+.35),1,'#c9cbc6')
        m.tube((-3.5,-3,7.2),(-3.5,-3,7.9),.09,n=7,slot='metal',color=METAL)

# ------------------------------------------------------------ north block and its lean-to
def flat_roof(m,u0,u1,v0,v1,zf,color,lod,edge):
    pts=[(u0,v0,zf(u0)),(u1,v0,zf(u1)),(u1,v1,zf(u1)),(u0,v1,zf(u0))]
    m.poly(pts,'roof_membrane',color)
    if lod:return
    for i in edge:                                   # metal edge trim round the roof
        a,b=pts[i],pts[(i+1)%4]
        def fn(f,L):
            za,zb=a[2],b[2];s0,s1=-.09,L-.12
            f.poly([(s0,-.09,za-.2),(s1,-.09,zb-.2),(s1,-.09,zb+.08),(s0,-.09,za+.08)],'metal','#33363a')
            f.poly([(s0,-.09,za+.08),(s1,-.09,zb+.08),(s1,.12,zb+.08),(s0,.12,za+.08)],'metal','#4a4e52')
            f.poly([(s0,.12,za+.08),(s1,.12,zb+.08),(s1,.12,zb),(s0,.12,za)],'metal','#33363a')
            f.poly([(s0,0,za-.2),(s1,0,zb-.2),(s1,-.09,zb-.2),(s0,-.09,za-.2)],'metal','#33363a')
        face(m,a[:2],b[:2],fn)

def block_win(cx,w=1.3,z0=1.2,z1=2.75,**k):return win(cx,w,z0,z1,wall=BLOCK,arch=BLOCK2,**k)

def north(m,lod):
    E=13.3;VE=27.8
    def zn(u):return 3.86 if u<=6 else 4.05-.056*u
    # east side along the track (invented)
    ops=[block_win(x,1.3) for x in (2.6,6.4,10.2,17.8,21.6,24.4)]+[door(14.0,1.0,2.4,glazed=True)]
    wall(m,(E,1.6),(E,VE),zn(E),ops,lod,BLOCK,'block',extra=lambda f,L:(lamp(f,15.1,2.35),[bx(f,x-.2,x+.2,0,.11,-.6,3.1,BLOCK2,'block','bd') for x in (.2,8.3,19.7,L-.2)]))
    # north side (invented), two pieces because the roof bends
    wall(m,(E,VE),(6,VE),zn(E),[block_win(x,1.3) for x in (2.0,5.2)],lod,BLOCK,'block')
    m.poly([(E,VE,zn(E)-.01),(6,VE,zn(E)-.01),(6,VE,zn(6))],'block',BLOCK)
    wall(m,(6,VE),(-7.73,VE),3.86,[block_win(x,1.3) for x in (2.4,5.6,8.8)]+[block_win(11.8,1.2,1.9,2.9)],lod,BLOCK,'block')
    # north-west side, banked into the slope
    wall(m,(-7.73,VE),(-7.75,13.24),3.86,[block_win(x,1.2,2.0,3.0) for x in (2.6,6.4,10.2)],lod,BLOCK,'block',step=1.6)
    # south return beside the lean-to
    wall(m,(U1,1.6),(E,1.6),zn(E),[],lod,BLOCK,'block')
    m.poly([(U1,1.6,zn(E)-.01),(E,1.6,zn(E)-.01),(U1,1.6,zn(U1))],'block',BLOCK)
    flat_roof(m,-7.75,6,1.6,VE,zn,MEMB,lod,(2,3))
    flat_roof(m,6,E,1.6,VE,zn,'#505356',lod,(0,1,2))
    if not lod:
        for u,v,w,d,h in ((2.0,9.0,1.3,1.0,.45),(9.0,18.5,.7,.7,.3),(-3.0,22.0,.9,.9,.35)):
            m.box(u,u+w,v,v+d,zn(u)-.02,zn(u)+h,'metal',METAL,'d');m.box(u+.1,u+w-.1,v+.1,v+d-.1,zn(u)+h,zn(u)+h+.08,'metal','#6d7175','d')
        for u,v in ((-1.0,12.0),(4.0,23.0),(10.5,8.0)):m.tube((u,v,zn(u)-.02),(u,v,zn(u)+.4),.08,n=7,slot='metal',color=METAL)
        pipe(m,E+.1,27.5,GROUND(E,27.5),3.1,METAL);pipe(m,E+.1,2.0,GROUND(E,2),3.1,METAL)

def leanto(m,lod):
    def zl(u):return 3.243-.0735*u
    E=11.55
    ops=[block_win(x,1.1,1.0,2.0) for x in (2.0,5.0)]+[door(8.8,.95,2.15,glazed=False)]
    wall(m,(E,-9.8),(E,1.6),zl(E),ops,lod,BLOCK,'block')
    wall(m,(U1,-9.8),(E,-9.8),zl(E),[],lod,BLOCK,'block')
    m.poly([(U1,-9.8,zl(E)-.01),(E,-9.8,zl(E)-.01),(U1,-9.8,zl(U1))],'block',BLOCK)
    plane(m,[(U1,-10.05,zl(U1)+.02),(E+.3,-10.05,zl(E+.3)+.02),(E+.3,1.6,zl(E+.3)+.02),(U1,1.6,zl(U1)+.02)],MEMB2,'roof_membrane',lod,edge=(0,1),th=.16,trim='#55595c')

# ------------------------------------------------------------ west annex with the garage door
def annex(m,lod):
    W,E,S,N=-15.65,-7.75,.65,13.24;H=4.88
    def ex(f,L):
        lamp(f,.35,3.0);lamp(f,5.35,3.0)
        bx(f,6.85,7.08,0,.2,1.0,1.75,METAL,'metal')
        f.tube((6.97,-.1,1.75),(6.97,-.1,4.6),.03,n=5,slot='metal',color=METAL,caps=False)
        f.box(5.55,6.95,-.5,0,2.4,2.48,'metal',IRON,'b')
        for x,w in ((.18,.11),(5.05,.11)):
            f.tube((x,-.3,-.05),(x,-.3,.75),w,n=8,slot='paint',color='#c9c7bd')
        sign(f,'APARTMENTS',6.25,.14,1.72,.075,0,.006,'paint',TRIM)
    ops=[rect(2.75,3.9,.02,3.45,kind='garage'),door(6.25,.95,2.2,case='#4a4640')]
    wall(m,(W,S),(U0,S),H,ops,lod,BLOCK,'block',extra=ex)
    wall(m,(W,N),(W,S),H,[block_win(x,1.1,1.7,2.8) for x in (8.6,10.9)],lod,BLOCK,'block',step=1.5)
    wall(m,(E,N),(W,N),H,[],lod,BLOCK,'block',step=1.3)
    wall(m,(E,1.6),(E,N),H,[],lod,BLOCK,'block',low=3.7)
    m.poly([(W,S,4.72),(U0,S,4.72),(U0,1.6,4.72),(E,1.6,4.72),(E,N,4.72),(W,N,4.72)],'roof_membrane',MEMB)
    if not lod:
        for a,b in (((W,S),(U0,S)),((W,N),(W,S)),((E,N),(W,N)),((E,1.6),(E,N))):
            def fn(f,L):
                bx(f,-.06,L-.25,-.25,.06,H-.04,H+.09,METAL,'metal','')
                f.poly([(L-.25,.25,4.72),(.25,.25,4.72),(.25,.25,H-.04),(L-.25,.25,H-.04)],'block',BLOCK2)
            face(m,a,b,fn)
        m.box(-12.6,-11.4,6.0,7.0,4.72,5.05,'metal',METAL,'d')

# ------------------------------------------------------------ small south-west annex
def shed(m,lod):
    W,E,S,N=-14.13,U0,-31.31,-24.38;H=4.95;T=5.5
    def ex(f,L):lamp(f,4.55,2.4);f.box(2.85,4.35,-.6,0,2.55,2.66,'metal',EAVE,'b')
    wall(m,(W,N),(W,S),H,[door(3.6,1.0,2.4,glazed=True),win(1.3,.9,1.0,2.5,wall=BRICK2),win(5.6,.9,1.0,2.5,wall=BRICK2)]
         +[win(x,.9,3.2,4.45,wall=BRICK2) for x in (1.3,3.6,5.6)],lod,BRICK2,extra=ex)
    wall(m,(W,S),(E,S),H,[win(x,1.0,1.0,2.5,wall=BRICK2) for x in (1.6,4.0)]+[win(x,1.0,3.2,4.45,wall=BRICK2) for x in (1.6,4.0)],lod,BRICK2)
    wall(m,(E,N),(W,N),H,[win(2.8,1.0,1.0,2.5,wall=BRICK2),win(2.8,1.0,3.2,4.45,wall=BRICK2)],lod,BRICK2)
    a=(W-.3,S-.3,H-.05);b=(E,S-.3,H-.05);c=(E,N+.3,H-.05);d=(W-.3,N+.3,H-.05)
    e=(W+1.0,S+1.2,T);f_=(E,S+1.2,T);g=(E,N-1.2,T);h=(W+1.0,N-1.2,T)
    for pts in ([a,b,f_,e],[c,d,h,g],[d,a,e,h]):plane(m,pts,SHIN,'roof_asphalt',lod,edge=(0,),th=.16)
    m.poly([e,f_,g,h],'roof_membrane','#59655d')
    m.box(-12.9,-11.1,-28.8,-26.5,T-.02,6.3,'metal_panel','#6f7772','d')
    if not lod:m.box(-13.0,-11.0,-28.9,-26.4,6.3,6.4,'metal','#3d423f','')

def build(b,lod,m,pieces):
    f=Mesh()
    for part in (south,middle,north,leanto,annex,shed):part(f,lod)
    m.add(f,yaw=-math.radians(A))
