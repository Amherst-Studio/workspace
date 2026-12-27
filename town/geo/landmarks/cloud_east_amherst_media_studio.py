"""The old electric substation house on College Street in East Amherst, the former Amherst Media studio (toa-9134).
A brick building under Boston ivy: a two-storey strip along the street, a taller flat-roofed hall behind it with two
round ventilators, and low flat additions towards the substation yard in the north. The front faces south.

MEASURED  Outline from records/buildings.json (turned 1.7 degrees; the jog in the south side is the entrance canopy).
          Laser scan: front strip roof 8.57, parapet 9.35; hall roof 11.50 falling to 11.14, parapet 11.75; north dark
          roof 3.89, its parapet 4.58; north-west wing 4.42 to 4.33; vents to 13.07, chimney pipe to 13.6, stack 9.7,
          duct 5.45; hedge about 2 m. Front openings, canopy and hedge scaled from a 2013 photo of the south side.
          Roof colours and plan from MassGIS aerial imagery of 2021 and 2025. Wall and ivy colours set by eye from the
          photo: its sky and whites are burnt out, so measuring against the coping gives a brick far too pale.
FOUND     Former Western Massachusetts Electric building, studio of the public access station Amherst Media from 1991,
          now on the Eversource substation property; possible removal later, none seen by 2025:
          https://www.amherstindy.org/2022/06/24/amherst-media-finds-a-temporary-home/
          https://www.gazettenet.com/Amherst-Planning-Board-approves-Eversource-substation-project-51714236
          (the second page carries the photo of the front: ivy, five windows, arched ground floor, canopy, hedge).
INFERRED  The ground floor windows are arched all along; the ivy and hedge of 2013 are still there.
MADE UP   All windows and doors of the west, east and north sides and of the north additions, the equipment door,
          wall lamps, downpipes, meters, wall bushings, small roof items, lower halves of windows hidden by the hedge.
          The station's sign by the door is left out, since the station has moved away. Interior not modelled.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common_east_parts as P
from common_east_parts import rect,bx,q,face,bar
from mesh import Mesh

NAME='cloud_east_amherst_media_studio';IDS=['toa-9134'];A=1.68

BRICK=['#ac7d6a','#a67765','#b18370'];ARCH='#945f50';COPE='#cfcdc6';COPE2='#aeaca6';STONE='#b9b4a8';CONC='#9a968d'
FRAME='#6d3b34';GLASS='#56606a';DARK='#232628';METAL='#8d9194';IRON='#34373a';WHITE='#d6d6d0';ROOF='#d9d9d3';ROOFD='#3b3d40'
RUST='#9c655c';RUST2='#855049';PIPE='#6f6a63'
LEAF=['#353d12','#3f4716','#49521b','#2c320f','#525b21'];UNDER='#222809';RED='#77382c'
HEDGE=['#3b4517','#454f1a','#4e591f','#343d14']

# ------------------------------------------------------------ openings (wall frame: x along, -y out)
def frame(f,x0,x1,z0,z1,d0,d1,t,color,slot='wood'):
    bx(f,x0,x1,d0,d1,z0,z0+t,color,slot);bx(f,x0,x1,d0,d1,z1-t,z1,color,slot)
    bx(f,x0,x0+t,d0,d1,z0+t,z1-t,color,slot,'bud');bx(f,x1-t,x1,d0,d1,z0+t,z1-t,color,slot,'bud')

def arc(x0,x1,z1,rise,n=8):
    w=(x1-x0)/2;R=(w*w+rise*rise)/(2*rise);cx=(x0+x1)/2;a=math.asin(w/R)
    return [(cx+R*math.sin(-a+2*a*i/n),z1-R+R*math.cos(-a+2*a*i/n)) for i in range(n+1)]

def window(f,o):
    """Old steel sash: four lights across, a heavy rail under the top row; segmental head when rise is set."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.18;rise=o.get('rise',0)
    P.reveals(f,o,dp,ARCH,'brick',GLASS)
    frame(f,x0+.002,x1-.002,z0+.002,z1-.002,-dp+.01,-dp+.08,.07,FRAME,'metal')
    top=z1-rise;rail=z0+(top-z0)*.73
    q(f,x0+.07,x1-.07,rail-.035,rail+.035,-dp+.05,FRAME,'metal')
    for i in range(1,4):
        x=x0+(x1-x0)*i/4;q(f,x-.016,x+.016,z0+.07,z1-.07,-dp+.04,FRAME,'metal')
    for k in (1,2):
        z=z0+(rail-z0)*k/3;q(f,x0+.07,x1-.07,z-.014,z+.014,-dp+.045,FRAME,'metal')
    if rise:                                                     # spandrels close the square head to the arch
        pts=arc(x0,x1,z1,rise)
        for (ax,az),(cx,cz) in zip(pts,pts[1:]):
            f.poly([(ax,-.004,az),(cx,-.004,cz),(cx,-.004,z1+.002),(ax,-.004,z1+.002)],'brick',BRICK[0])
            f.poly([(ax,dp-.09,az),(ax,-.004,az),(cx,-.004,cz),(cx,dp-.09,cz)],'brick',ARCH)
        P.strip(f,arc(x0-.02,x1+.02,z1+.005,rise),arc(x0-.14,x1+.14,z1+.28,rise*1.1),.04,ARCH,'brick')
    else:
        bx(f,x0-.1,x1+.1,0,.04,z1,z1+.22,ARCH,'brick')
    bx(f,x0-.1,x1+.1,0,.11,z0-.13,z0,STONE,'stone')

def door(f,o):
    """Dark metal door with a glass light; the wide one has a side light."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.2
    P.reveals(f,o,dp,ARCH,'brick',DARK,'metal')
    frame(f,x0+.002,x1-.002,z0+.002,z1-.002,-dp+.01,-dp+.09,.08,DARK,'metal')
    zt=z0+2.1
    if z1>zt+.12:
        bx(f,x0+.08,x1-.08,-dp+.01,-dp+.09,zt,zt+.09,DARK,'metal');q(f,x0+.08,x1-.08,zt+.09,z1-.08,-dp+.02,GLASS,'glass')
    a=x0+.08;b=x1-.08
    if o.get('side'):
        a=x0+.68;bx(f,a-.09,a,-dp+.01,-dp+.09,z0+.082,zt,DARK,'metal')
        q(f,x0+.16,a-.17,z0+.3,zt-.12,-dp+.02,GLASS,'glass')
    bx(f,a,b,-dp,-dp+.04,z0+.02,zt-.02,'#2e3235','metal')
    if o.get('glazed',True):
        q(f,a+.13,b-.13,z0+.75,zt-.2,-dp+.05,GLASS,'glass')
        if o.get('note'):q(f,(a+b)/2-.24,(a+b)/2+.24,z0+1.35,z0+1.68,-dp+.06,'#d8d8d2','paint')
    else:
        frame(f,a+.14,b-.14,z0+.2,z0+.9,-dp+.04,-dp+.06,.035,'#44494c','metal')
    bx(f,b-.17,b-.11,-dp+.04,-dp+.12,z0+.98,z0+1.12,METAL,'metal')
    bx(f,x0-.12,x1+.12,0,.38,z0-.6,z0-.01,CONC,'concrete','bd')

def big_door(f,o):
    """Tall double equipment door of ribbed steel."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.2;xm=(x0+x1)/2
    P.reveals(f,o,dp,ARCH,'brick','#5b5f5c','metal_panel')
    frame(f,x0+.002,x1-.002,z0+.002,z1-.002,-dp+.01,-dp+.09,.09,DARK,'metal')
    for a,b in ((x0+.09,xm-.015),(xm+.015,x1-.09)):
        x=a+.14
        while x<b-.1:bx(f,x,x+.05,-dp,-dp+.03,z0+.1,z1-.14,'#666a66','metal_panel');x+=.24
        for z in (z0+.4,z0+1.7,z1-.55):bx(f,a,b,-dp,-dp+.045,z,z+.08,IRON,'metal')
    bx(f,xm-.18,xm-.1,-dp+.02,-dp+.1,z0+1.05,z0+1.25,IRON,'metal');bx(f,xm+.1,xm+.18,-dp+.02,-dp+.1,z0+1.05,z0+1.25,IRON,'metal')
    q(f,xm+.45,xm+.95,z0+1.45,z0+1.8,-dp+.05,'#c9a53a','paint')              # warning plate, no lettering
    bx(f,x0-.14,x1+.14,0,.12,z1,z1+.24,STONE,'stone')
    bx(f,x0-.2,x1+.2,0,.7,z0-.6,z0-.02,CONC,'concrete','bd')

def louvre(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.14
    P.reveals(f,o,dp,ARCH,'brick',DARK,'metal')
    frame(f,x0,x1,z0,z1,-dp+.02,-dp+.12,.07,METAL,'metal')
    z=z0+.12
    while z<z1-.14:bx(f,x0+.07,x1-.07,-dp+.02,-dp+.09,z,z+.07,'#70757a','metal');z+=.16

def opening(f,o):
    {'door':door,'big':big_door,'louvre':louvre}.get(o.get('kind'),window)(f,o)

def win(cx,w=1.45,z0=5.15,z1=7.1,**k):return rect(cx,w,z0,z1,**k)
def low(cx,w=1.45,z0=1.35,z1=3.55,**k):return rect(cx,w,z0,z1,rise=.36,**k)

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.04,z-.09,z+.09,IRON,'metal')
    f.tube((x,0,z),(x,-.22,z+.16),.022,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.24,z+.2),(x,-.27,z+.02),.05,.15,n=8,slot='metal',color=IRON)

def downpipe(f,x,top):
    bx(f,x-.14,x+.14,0,.18,top-.32,top-.08,IRON,'metal')
    f.tube((x,-.08,top-.3),(x,-.08,.15),.055,n=6,slot='metal',color=IRON,caps=False)
    f.tube((x,-.08,.17),(x,-.3,.02),.055,n=6,slot='metal',color=IRON)

def wall(m,p0,p1,z0,top,ops,lod,extra=None,seed=1,base=True):
    def fn(f,L):
        P.wall(f,L,z0,top,P.tones(BRICK,seed),ops,lod,'brick',opening,block=2.6)
        if lod:return
        if base:                                                    # plinth, broken at the doors
            x=0
            for o in sorted([o for o in ops if o['z0']<.4],key=lambda o:o['x0'])+[dict(x0=L,x1=L)]:
                if o['x0']-x>.05:bx(f,x,o['x0'],0,.05,z0,.35,'#8e6254','brick','bd')
                x=o['x1']
        if extra:extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ ivy and hedge
def ivy(f,L,top,holes,lod,x0=0,x1=None,seed=7):
    """Boston ivy: a dark mat just off the brick with leaf clumps on it; holes are (x0,x1,z0,z1) left bare."""
    x1=L if x1 is None else x1;r=random.Random(seed);c=.55 if lod else .31
    nx=max(1,round((x1-x0)/c));nz=max(1,round((top+.1)/c));dx=(x1-x0)/nx;dz=(top+.1)/nz
    wob=[r.uniform(-.16,.16) for _ in holes]
    def bare(x,z):
        for (a,b,c0,c1),w in zip(holes,wob):
            e=.1*math.sin(z*5.1+a)+.07*math.sin(x*6.7+c0)
            if a-.02+e<x<b+.02+e and c0-.03+e<z<c1+.05+e:return True
        return False
    for i in range(nx):
        xa=x0+i*dx;run=None
        for k in range(nz+1):
            za=-.1+k*dz;on=k<nz and not bare(xa+dx/2,za+dz/2)
            if on and run is None:run=za
            elif not on and run is not None:
                q(f,xa,xa+dx,run,za,.05 if lod else .025,LEAF[0] if lod else UNDER,'paint');run=None
    if lod:return
    cl=.255;mx=max(1,round((x1-x0)/cl));mz=max(1,round((top+.1)/cl))
    for i in range(mx):
        for k in range(mz):
            x=x0+(i+.5)*(x1-x0)/mx+r.uniform(-.12,.12);z=-.1+(k+.5)*(top+.1)/mz+r.uniform(-.12,.12)
            if bare(x,z):continue
            x=min(max(x,x0+.15),x1-.15);z=min(z,top-.11)
            fold=math.sin(x*1.9+math.sin(z*.8))
            d=.07+.09*max(0,fold)+r.uniform(0,.05)                       # upright folds of growth
            tone=fold+r.uniform(-1.1,1.1)+.5*math.sin(x*.7+z*1.3)
            col=LEAF[3] if tone<-.9 else LEAF[0] if tone<-.2 else LEAF[1] if tone<.5 else LEAF[2] if tone<1.3 else LEAF[4]
            if abs(x-17.9)<.9 and 1.6<z<4.6 and r.random()<.3:col=RED
            leaf(f,r,x,-d,z,r.uniform(.14,.2),col)

def leaf(f,r,x,y,z,s,col):
    """One pointed, lobed leaf hanging tip down, a little turned and tilted."""
    t=r.uniform(-.9,.9);c,n=math.cos(t),math.sin(t);tip=r.uniform(.02,.07)
    pts=((0,-1.25,tip),(1.0,-.15,0),(.55,.85,-.025),(-.55,.85,-.025),(-1.0,-.15,0))
    f.poly([(x+s*(a*c-b*n),y-d*(1 if b<0 else .6),z+s*(a*n+b*c)) for a,b,d in pts],'paint',col)

def hedge(m,u0,u1,v,lod,seed=11):
    """Clipped hedge along u, centred on v."""
    r=random.Random(seed);n=1 if lod else max(1,round((u1-u0)/.45))
    prev=None
    for i in range(n+1):
        u=u0+(u1-u0)*i/n;h=1.85+r.uniform(-.12,.12);w=.55+r.uniform(-.07,.07);end=.25 if i in (0,n) else 0
        s=[(u,v-w+end*.6,-.5),(u,v-w-.05+end,h*.55),(u,v-w*.62+end,h-.04-end),(u,v+r.uniform(-.1,.1),h+.08-end),
           (u,v+w*.62-end,h-.04-end),(u,v+w+.05-end,h*.55),(u,v+w-end*.6,-.5)]
        if prev:
            for k in range(6):m.poly([prev[k],s[k],s[k+1],prev[k+1]],'paint',r.choice(HEDGE))
        else:m.poly(s,'paint',LEAF[0])
        prev=s
    m.poly(prev[::-1],'paint',LEAF[0])
    if not lod:                                                      # leaves over the street face and the top
        for _ in range(int((u1-u0)*75)):
            u=r.uniform(u0+.2,u1-.2);t=r.random()
            y,z=(v-.62,r.uniform(.05,1.65)) if t<.65 else (v+r.uniform(-.45,.35),r.uniform(1.84,1.97))
            leaf(m,r,u,y,z,r.uniform(.07,.11),r.choice(HEDGE))
        for u,side in ((u0,-1),(u1,1)):                              # the two cut ends
            for k in range(28):
                y=v+r.uniform(-.3,.3);z=r.uniform(.05,1.35);x=u+side*(.012+.0023*k);w=r.uniform(.07,.11)
                p=[(x,y,z-w*1.2),(x,y+w,z),(x,y,z+w*.9),(x,y-w,z)]
                m.poly(p if side>0 else p[::-1],'paint',r.choice(HEDGE))

# ------------------------------------------------------------ front
U0,U1=-11.26,12.29;VS,VM,VN,VE,VW=-12.5,-8.5,6.5,10.55,15.32;UJ=-1.97
ZS,ZM,ZN=9.35,11.75,4.58
FRONT_UP=(2.6,7.05,11.7,16.35,21.0);FRONT_LOW=(2.4,6.95,11.65);DOOR=16.38

def canopy(f,x,lod):
    R=1.2;zs=2.76;D=1.36
    bx(f,x-1.19,x+1.19,0,D,2.5,zs,'#3a3d3d','metal','b')
    if lod:return
    bx(f,x-1.22,x+1.22,D-.02,D+.02,zs-.06,zs+.02,WHITE,'metal','')
    pts=[(x-R*math.cos(math.pi*i/10),zs+R*math.sin(math.pi*i/10)) for i in range(11)]
    for d in (.06,D):
        for (a,za),(b,zb) in zip(pts,pts[1:]):f.tube((a,-d,za),(b,-d,zb),.032,n=5,slot='metal',color=WHITE,caps=False)
        f.tube((x,-d,zs),(x,-d,zs+R),.025,n=5,slot='metal',color=WHITE,caps=False)
    for i in (2,3,5,7,8):
        a,za=pts[i];f.tube((a,-.06,za),(a,-D,za),.02,n=5,slot='metal',color=WHITE,caps=False)

def front(m,lod):
    ops=[win(x) for x in FRONT_UP]+[low(x) for x in FRONT_LOW]
    ops+=[rect(DOOR,2.0,.03,2.48,kind='door',side=True,note=True),rect(DOOR,1.7,2.8,3.62,rise=.6)]
    def ex(f,L):
        holes=[(o['x0']-.02,o['x1']+.02,o['z0']-.06,o['z1']+.04) for o in ops[:8]]
        holes+=[(DOOR-1.22,DOOR+2.25,-.2,2.9),(DOOR-1.22,DOOR+1.25,2.6,3.75),(DOOR+1.0,DOOR+1.6,2.7,3.3)]
        ivy(f,L,ZS-.02,holes,lod)
        lamp(f,DOOR+1.6,2.15)
        bx(f,DOOR+1.95,DOOR+2.12,0,.06,1.25,1.55,METAL,'metal')
    wall(m,(U0,VS),(U1,VS),-.6,ZS,ops,lod,extra=ex)
    face(m,(U0,VS),(U1,VS),lambda f,L:(ivy(f,L,ZS-.02,[(o['x0'],o['x1'],o['z0'],o['z1']) for o in ops[:8]]+[(DOOR-1.2,DOOR+1.9,-.2,3.6)],1) if lod else None,canopy(f,DOOR,lod)))
    du=U0+DOOR
    m.box(du-1.15,du+1.15,-14.3,VS-.37,-.5,-.06,'concrete',CONC,'d')                 # walk from the door
    hedge(m,U0+.1,du-1.25,-13.45,lod);hedge(m,du+1.35,U1-.15,-13.45,lod,seed=13)

# ------------------------------------------------------------ other sides (all openings invented)
def upper_band(f,L):
    """Corbelled brick course under the hall's coping."""
    for k,z in enumerate((ZM-.55,ZM-.42)):bx(f,0,L,0,.04+.03*k,z,z+.1,ARCH,'brick','')

def west(m,lod):
    # pieces from north to south; x runs southwards
    wall(m,(U0,VW),(U0,9.9),-.6,4.42,[low(2.6,1.2,1.2,3.0)],lod,seed=2)
    wall(m,(U0,9.9),(U0,VN),-.6,4.68,[rect(1.7,1.05,.03,2.45,kind='door',glazed=False)],lod,extra=lambda f,L:lamp(f,2.65,2.5),seed=3)
    L=VN-VM
    ops=[win(x) for x in (1.9,5.6,9.3,13.0)]+[low(x) for x in (1.9,5.6,13.0)]+[rect(9.3,3.0,.03,3.7,kind='big')]
    def ex(f,L):
        upper_band(f,L);downpipe(f,.35,ZM-.6);downpipe(f,L-.35,ZM-.6);lamp(f,7.3,3.5)
        bx(f,11.0,11.45,0,.2,1.0,1.7,METAL,'metal');f.tube((11.22,-.1,1.7),(11.22,-.1,4.3),.035,n=5,slot='metal',color=METAL,caps=False)
    wall(m,(U0,VN),(U0,VM),-.6,ZM,ops,lod,extra=ex,seed=4)
    def ex2(f,L):ivy(f,L,ZS-.02,[],lod,x0=L-1.5,x1=L,seed=21)
    wall(m,(U0,VM),(U0,VS),-.6,ZS,[win(2.0),low(2.0)],lod,extra=ex2,seed=5)

def east(m,lod):
    def ex2(f,L):ivy(f,L,ZS-.02,[],lod,x0=0,x1=1.5,seed=23)
    wall(m,(U1,VS),(U1,VM),-.6,ZS,[win(2.4),low(2.4)],lod,extra=ex2,seed=6)
    ops=[win(x) for x in (1.9,5.6,9.3,13.0)]+[low(x) for x in (1.9,5.6,9.3)]+[rect(13.0,1.1,.03,2.55,kind='door')]
    def ex(f,L):
        upper_band(f,L);downpipe(f,.35,ZM-.6);downpipe(f,L-.35,ZM-.6);lamp(f,14.0,2.45)
        for x in (10.7,11.3):
            bx(f,x,x+.4,0,.18,1.05,1.65,METAL,'metal');f.tube((x+.2,-.07,1.65),(x+.2,-.07,3.9),.03,n=5,slot='metal',color=METAL,caps=False)
    wall(m,(U1,VM),(U1,VN),-.6,ZM,ops,lod,extra=ex,seed=7)
    wall(m,(U1,VN),(U1,VE),-.6,ZN,[low(2.1,1.2,1.2,3.0)],lod,seed=8)

def north(m,lod):
    L=U1-UJ
    ops=[low(2.0,1.2,1.3,3.0),rect(5.0,1.05,.03,2.45,kind='door',glazed=False),rect(8.2,1.5,1.5,2.7,kind='louvre'),low(11.8,1.2,1.3,3.0)]
    wall(m,(U1,VE),(UJ,VE),-.6,ZN,ops,lod,extra=lambda f,L:(lamp(f,6.05,2.5),downpipe(f,.3,ZN-.1)),seed=9)
    wall(m,(UJ,VE),(UJ,VW),-.6,4.42,[low(2.4,1.2,1.3,3.0)],lod,seed=10)
    wall(m,(UJ,VW),(U0,VW),-.6,4.42,[low(2.4,1.2,1.3,3.0),low(6.6,1.2,1.3,3.0)],lod,extra=lambda f,L:downpipe(f,L-.3,4.35),seed=12)
    # the hall's two walls above the lower roofs
    ops=[win(x,1.3,5.3,7.1) for x in (3.0,7.4,16.0,20.6)]+[rect(11.7,1.4,5.6,7.0,kind='louvre')]
    def ex(f,L):
        upper_band(f,L)
        for x in (5.2,9.5,13.9,18.4):                                  # porcelain wall bushings for the lines
            bx(f,x-.2,x+.2,0,.05,8.6,9.0,METAL,'metal')
            f.tube((x,0,8.8),(x,-.55,8.95),.045,n=6,slot='paint',color='#5a3b30',caps=False)
            for i in range(4):f.tube((x,-.1-.11*i,8.83+.03*i),(x,-.14-.11*i,8.84+.03*i),.11,n=8,slot='paint',color='#5a3b30')
    wall(m,(U1,VN),(U0,VN),3.88,ZM,ops,lod,extra=ex,seed=14,base=False)
    wall(m,(U0,VM),(U1,VM),8.57,ZM,[],lod,extra=upper_band,seed=15,base=False)

# ------------------------------------------------------------ roofs
def parapet(m,a,b,zr,top,th,lod,full=False):
    """Along the wall a->b (outside on the right): inner face down to the roof and a stone coping on top."""
    def fn(f,L):
        za=zr
        if lod:return
        f.poly([(L,th,za),(0,th,za),(0,th,top),(L,th,top)],'brick','#946b5e')
        bx(f,-.09,L if full else L-th-.04,-th-.04,.09,top,top+.09,COPE,'stone','')           # the next side covers the corner
    face(m,a,b,fn)

def vent(m,u,v,zr,lod):
    n=8 if lod else 14
    m.lathe([(.3,zr-.05),(.3,12.45),(.55,12.5),(.57,12.75),(.42,13.0),(0,13.1)],n=n,center=(u,v),slot='metal',color=RUST,smooth=False)
    if not lod:m.lathe([(.57,12.55),(.62,12.6),(.57,12.66)],n=n,center=(u,v),slot='metal',color=RUST2)

def zm(v):return 11.14 if v>4.5 else 11.50+(11.14-11.50)*(v+7.6)/12.1

def roofs(m,lod):
    # front strip
    m.poly([(U0,VS,8.57),(U1,VS,8.57),(U1,VM,8.57),(U0,VM,8.57)],'roof_membrane',ROOF)
    parapet(m,(U0,VS),(U1,VS),8.57,ZS-.09,.42,lod)
    parapet(m,(U1,VS),(U1,VM),8.57,ZS-.09,.42,lod,True)
    parapet(m,(U0,VM),(U0,VS),8.57,ZS-.09,.42,lod)
    # hall
    for a,b in ((VM,4.5),(4.5,VN)):
        m.poly([(U0,a,zm(a)),(U1,a,zm(a)),(U1,b,zm(b)),(U0,b,zm(b))],'roof_membrane',ROOF)
    for a,b in (((U0,VM),(U1,VM)),((U1,VM),(U1,VN)),((U1,VN),(U0,VN)),((U0,VN),(U0,VM))):
        parapet(m,a,b,11.1,ZM-.09,.55,lod)
    # north strip with its dark roof, and the north-west wing
    m.poly([(U0,VN,3.89),(U1,VN,3.89),(U1,9.9,3.89),(U0,9.9,3.89)],'roof_membrane',ROOFD)
    m.poly([(UJ,9.9,3.89),(U1,9.9,3.89),(U1,VE,3.89),(UJ,VE,3.89)],'roof_membrane',ROOFD)
    parapet(m,(U1,VE),(UJ,VE),3.89,ZN-.09,.62,lod,True)
    parapet(m,(U1,VN),(U1,VE),3.89,ZN-.09,.4,lod)
    parapet(m,(U0,9.9),(U0,VN),3.89,4.59,.4,lod,True)
    m.poly([(U0,9.9,4.46),(UJ,9.9,4.46),(UJ,VW,4.33),(U0,VW,4.33)],'roof_membrane',ROOF)
    m.poly([(UJ,9.9,3.89),(U0,9.9,3.89),(U0,9.9,4.46),(UJ,9.9,4.46)],'brick',BRICK[1])
    m.poly([(UJ,9.9,3.89),(UJ,9.9,4.46),(UJ,VE,4.42),(UJ,VE,3.89)],'brick',BRICK[1])
    if not lod:
        for a,b in (((U0,VW),(U0,9.9)),((UJ,VE),(UJ,VW)),((UJ,VW),(U0,VW))):
            face(m,a,b,lambda f,L:bx(f,-.09,L-.22,-.22,.09,4.36,4.5,COPE2,'metal',''))
    # things on the roofs
    vent(m,-7.43,-5.82,zm(-5.82),lod);vent(m,8.43,-6.14,zm(-6.14),lod)
    m.tube((-3.71,-4.48,11.35),(-3.71,-4.48,13.55),.17,n=8,slot='metal',color=PIPE)
    m.box(7.05,7.68,8.15,8.5,3.85,9.65,'brick','#986e60','d')
    m.box(2.8,3.45,9.35,10.25,3.85,5.45,'metal',METAL,'d')
    if not lod:
        m.tube((-3.71,-4.48,13.55),(-3.71,-4.48,13.65),.24,n=8,slot='metal',color=IRON)
        m.box(6.98,7.75,8.08,8.57,9.65,9.74,'concrete',CONC,'')
        m.tube((4.5,11.2-1.0,3.9),(4.5,10.2,5.5),.07,n=7,slot='metal',color=METAL)
        for u,v,z,h in ((8.6,-10.6,8.57,.3),(9.5,-10.6,8.57,.3),(-4.0,8.0,3.89,.45),(-8.5,13.0,4.39,.35),(9.6,7.8,3.89,.5)):
            m.box(u-.28,u+.28,v-.28,v+.28,z-.03,z+h,'metal',METAL,'d');m.box(u-.34,u+.34,v-.34,v+.34,z+h,z+h+.06,'metal',IRON,'')
        for u in (-8.0,-3.0,2.0,7.0):m.tube((u,4.9,11.1),(u,4.9,11.45),.06,n=6,slot='metal',color=METAL)

def build(b,lod,m,pieces):
    f=Mesh()
    for part in (front,west,east,north,roofs):part(f,lod)
    m.add(f,yaw=-math.radians(A))
