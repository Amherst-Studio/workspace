"""Inn on Boltwood, formerly the Lord Jeffery Inn (toa-9313).
KNOWN: Putnam and Cox of Boston, opened 1926, Colonial Revival country inn, whitewashed brick, sash windows with
dark shutters (Historic Hotels photo caption), wood cornice with block modillions (from the job notes), renovated 2012.
30Boltwood is its restaurant.
MEASURED: footprint ring; the 2015 USGS lidar in .cache/roof-scan (out/tmp/common_east/scan.py): pitched roofs with
ridges about 13.5 m on the north block and the south wing, about 11 m on the east wing, one and two storey pieces at
7 m south, south-east and west, a 3.5 m strip on the middle south face, chimney-like peaks.
INVENTED: every window and bay, dormers, entrance porch and its side (west, on the Common), terrace, door positions,
chimney sizes, slate colour, balustrade, lettering positions, basement windows, service doors. No photograph was seen.
SLOPE: the west court is about 4 m above the east wing (game terrain). SEAT puts the floor at the west porch; the middle,
link and east wing step down and the downhill walls show a basement. The scan predates the 2012 work."""
import math,os,sys
from mesh import Mesh
from letters import sign
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common_east_parts import *

NAME='common_east_inn';IDS=['toa-9313']
SEAT={'toa-9313':3.0};FOOT=-4.6          # walls run below the lowest ground (-4.0 once seated)
MID,EAST=-2.6,-3.2
_dz=[0]
BRICK=['#e3e0d6','#dedbd1','#e7e4da','#dad7cd'];WHITE='#efece3';WHITE2='#d9d6cc';SHUT='#24302b';SHUT2='#34423b'
GLASS=['#2c3941','#34424b','#27333a'];SLATE='#4b5056';SLATE2='#53585d';MEMB='#66645f';STONE='#aaa596';IRON='#232526'
COPPER='#5d766c';DOOR='#1f2b27';CHIM='#d8d5cb'
T=tones(BRICK,5)

def opening(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];cx=(x0+x1)/2;w=x1-x0;kind=o.get('kind','win')
    dp=o.get('dp',.3 if kind=='door' else .17);y=dp-.025
    door=kind=='door'
    reveals(f,o,dp,WHITE2,'brick',DOOR if door else GLASS[int(abs(x0*7+z0*3))%3],'wood' if door else 'glass')
    if door:
        zt=z0+2.25
        q(f,x0,x1,zt,zt+.12,-y,WHITE,'wood')
        if z1>zt+.3:                                                        # transom light
            q(f,x0+.06,x1-.06,zt+.12,z1-.06,-y+.008,GLASS[1],'glass')
            for i in range(1,5):
                x=x0+w*i/5;q(f,x-.015,x+.015,zt+.12,z1,-y+.016,WHITE,'wood')
        for a,b in ((x0,x0+.09),(x1-.09,x1),(cx-.02,cx+.02)):q(f,a,b,z0,zt,-y,WHITE,'wood')
        for a,b in ((x0+.2,cx-.13),(cx+.13,x1-.2)):
            q(f,a,b,z0+1.0,zt-.2,-y+.01,GLASS[0],'glass')
            q(f,a,b,z0+.22,z0+.8,-y+.01,'#2e3b35','wood')
        for x in (cx-.11,cx+.07):bx(f,x,x+.04,-dp,-dp+.07,z0+1.0,z0+1.16,'#b39b58','metal')
        bx(f,x0-.12,x1+.12,0,.08,z1,z1+.2,WHITE,'wood')
        return
    if .2<z0<6 and w<1.4:q(f,x0-.07,x1+.07,z0-.55,z0-.1,.006,'#d3d0c4','brick')     # weather streak under the sill
    t=.07
    for a,b in ((x0,x0+t),(x1-t,x1)):q(f,a,b,z0,z1,-y,WHITE,'wood')
    q(f,x0+t,x1-t,z0,z0+t,-y,WHITE,'wood');q(f,x0+t,x1-t,z1-t,z1,-y,WHITE,'wood')
    n=max(2,round(w/.36))
    for i in range(1,n):
        x=x0+w*i/n;q(f,x-.014,x+.014,z0+t,z1-t,-y+.006,WHITE,'wood')
    mid=(z0+z1)/2
    for z,h in (((z0+mid)/2,.026),(mid,.07),((mid+z1)/2,.026)):q(f,x0+t,x1-t,z-h/2,z+h/2,-y+.012,WHITE,'wood')
    bx(f,x0-.09,x1+.09,0,.09,z0-.1,z0,WHITE2,'stone')
    if o.get('head',True):                                                   # flat brick arch with a key
        f.poly([(x0-.02,-.012,z1),(x1+.02,-.012,z1),(x1+.14,-.012,z1+.27),(x0-.14,-.012,z1+.27)],'brick','#d2cfc4')
        f.poly([(cx-.07,-.03,z1),(cx+.07,-.03,z1),(cx+.11,-.03,z1+.31),(cx-.11,-.03,z1+.31)],'stone',WHITE)
    if o.get('shut',True):
        sw=min(.46,w*.46)
        for a,b in ((x0-sw-.05,x0-.05),(x1+.05,x1+sw+.05)):
            bx(f,a,b,0,.045,z0,z1,SHUT,'wood')
            for za,zb in (((z0+.1,mid-.05),(mid+.05,z1-.1)) if z0<6 else ()):
                z=za
                while z+.07<=zb:
                    q(f,a+.06,b-.06,z,z+.07,.055,SHUT2,'wood');z+=.42

def win(cx,z0,z1,w=1.1,**k):return rect(cx,w,z0,z1,**k)
def floors(L,n,m0=.4,levels=((.85,2.75),(4.1,5.95),(7.25,8.9)),skip=(),**k):
    a=m0;step=(L-2*m0)/n;o=[]
    for li,(z0,z1) in enumerate(levels):
        for i in range(n):
            if (li,i) not in skip:o.append(win(a+step*(i+.5),z0,z1,**k))
    return o

def cornice(f,a,b,z,mod=True):
    """Frieze, modillion blocks and crown; top at z."""
    bx(f,a,b,0,.05,z-.5,z-.26,WHITE,'wood','bu')
    if mod:
        n=max(1,round((b-a)/.8))
        for i in range(n):
            x=a+(b-a)*(i+.5)/n;bx(f,x-.08,x+.08,0,.24,z-.26,z-.1,WHITE,'wood','bu')
    bx(f,a-.02,b+.02,0,.33,z-.1,z+.06,WHITE,'wood')

def W(m,p0,p1,z1,ops=(),lod=0,z0=-1.2,eave=True,plinth=True,mod=True,ext=0,extra=None,base=()):
    """A wall up to z1 with cornice under it."""
    if z0==-1.2:z0=FOOT-_dz[0]
    def fn(f,L):
        o=list(ops(L)) if callable(ops) else list(ops)
        low=[rect(s,w,a,b,shut=False,head=False) for s,w,a,b in (base(L) if callable(base) else base)]
        wall(f,L,z0,z1,T,o+low,lod,'brick',opening)
        if lod:
            if eave:q(f,0,L,z1-.4,z1,.05,WHITE,'wood')
            for w in o:
                if w.get('shut',True) and w.get('kind','win')=='win' and w['x1']-w['x0']>.8:
                    for a,b in ((w['x0']-.5,w['x0']-.05),(w['x1']+.05,w['x1']+.5)):q(f,a,b,w['z0'],w['z1'],.04,SHUT,'wood')
            return
        if eave:cornice(f,-ext,L+ext,z1,mod)
        if plinth and z0<0:
            a=0
            for g0,g1 in sorted((w['x0']-.15,w['x1']+.15) for w in o if w['z0']<.7)+[(L,L)]:
                if g0-a>.05:bx(f,a,g0,0,.05,-.05,.45,STONE,'stone','b')
                a=max(a,g1)
            a=0                                                               # rough stone base below the floor
            for g0,g1 in sorted((w['x0']-.1,w['x1']+.1) for w in low+[w for w in o if w['z0']<-.5])+[(L,L)]:
                if g0-a>.05:bx(f,a,g0,0,.07,z0,-.12,'#8f8a7d','stone','bd')
                a=max(a,g1)
            for w in low+[w for w in o if w['z0']<-.5]:bx(f,w['x0']-.1,w['x1']+.1,0,.07,z0,w['z0']-.12,'#8f8a7d','stone','bd')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def gtri(m,p0,p1,eave,ridge,lod=0,window=True):
    """Gable-end triangle of white brick, with a half-round attic light."""
    def fn(f,L):
        f.poly([(0,0,eave),(L,0,eave),(L/2,0,ridge-.14)],'brick',BRICK[1])
        if window:
            c=L/2;z=eave+.45;r=.72
            A=[(c+r*math.cos(math.pi*i/8),z+r*math.sin(math.pi*i/8)) for i in range(9)]
            f.poly([(x,-.02,zz) for x,zz in A],'glass',GLASS[0])
            if not lod:
                B=[(c+(r+.14)*math.cos(math.pi*i/8),z+(r+.14)*math.sin(math.pi*i/8)) for i in range(9)]
                strip(f,A[::-1],B[::-1],.06,WHITE,'wood')
                for i in (2,4,6):bar(f,(c,z),A[i],.04,-.035,WHITE,'wood')
                bx(f,c-r-.16,c+r+.16,0,.1,z-.1,z,WHITE,'wood')
    face(m,p0,p1,fn)

def dormer(m,x,y,z,yaw,lod=0):
    """Gabled dormer: its face on (x,y) looks along yaw (0 = south), sill line at z."""
    f=Mesh()
    w,h=1.25,1.15
    f.box(-w/2,w/2,0,2.5,z-.35,z+h,'roof_slate',SLATE2,'fbdu' if lod else 'fbd')
    q(f,-w/2,w/2,z-.35,z+h,0,WHITE,'wood')
    q(f,-.4,.4,z+.12,z+1.02,.012,GLASS[1],'glass')
    if not lod:
        for a in (-.02,):q(f,a,a+.04,z+.12,z+1.02,.02,WHITE,'wood')
        q(f,-.4,.4,z+.54,z+.61,.028,WHITE,'wood')
        bx(f,-.52,.52,0,.08,z+.02,z+.12,WHITE,'wood')
    r=z+h+.5;a=w/2+.14
    f.poly([(-w/2,0,z+h),(w/2,0,z+h),(0,0,r-.08)],'wood',WHITE)
    f.poly([(0,-.14,r),(-a,-.14,z+h-.05),(-a,2.5,z+h-.05),(0,2.5,r)],'roof_slate',SLATE2)
    f.poly([(a,-.14,z+h-.05),(0,-.14,r),(0,2.5,r),(a,2.5,z+h-.05)],'roof_slate',SLATE2)
    if not lod:
        for s in (-1,1):
            p=[(s*a,-.14,z+h-.17),(0,-.14,r-.12),(0,-.14,r),(s*a,-.14,z+h-.05)]
            f.poly(p if s<0 else p[::-1],'wood',WHITE)
    m.add(f,at=(x,y,0),yaw=yaw)

def chimney(m,x,y,z0,z1,w=1.5,d=.8,lod=0):
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,'brick',CHIM,'d')
    if lod:return
    m.box(x-w/2-.09,x+w/2+.09,y-d/2-.09,y+d/2+.09,z1-.42,z1-.24,'brick',WHITE2,'')
    m.box(x-w/2-.05,x+w/2+.05,y-d/2-.05,y+d/2+.05,z1,z1+.1,'stone','#55534e','d')
    for s in (-.25,.25):m.tube((x+s*w,y,z1+.1),(x+s*w,y,z1+.5),.14,.11,7,'brick','#8d5b49')

def flat(m,pts,z,lod=0):
    m.poly([(x,y,z) for x,y in pts],'roof_membrane',MEMB)

def balustrade(m,a,b,z,lod=0):
    """White post and baluster rail along a roof edge."""
    def fn(f,L):
        if lod:q(f,0,L,z+.05,z+.85,0,WHITE2,'wood');f.poly([(L,.02,z+.05),(0,.02,z+.05),(0,.02,z+.85),(L,.02,z+.85)],'wood',WHITE2);return
        bx(f,.15,L-.15,-.14,-.02,z+.8,z+.92,WHITE,'wood','')
        bx(f,.15,L-.15,-.12,-.04,z+.06,z+.14,WHITE,'wood','')
        n=max(1,round(L/2.6))
        for i in range(n):
            x=max(.09,L*i/n);bx(f,x-.11,x+.11,-.19,.03,z,z+1.04,WHITE,'wood','d')
        k=int(L/.72)
        for i in range(1,k):
            x=L*i/k;bx(f,x-.028,x+.028,-.11,-.055,z+.14,z+.8,WHITE,'wood','dub')
    face(m,a,b,fn)

def lamp(f,x,d,z):
    bx(f,x-.03,x+.03,0,d,z+.34,z+.36,IRON,'metal','b')
    bx(f,x-.13,x+.13,d-.13,d+.13,z-.1,z+.28,'#ecdfa8','lit_glass','')
    bx(f,x-.16,x+.16,d-.16,d+.16,z+.28,z+.38,IRON,'metal','')

def column(m,x,y,z0,z1,r=.17):
    m.box(x-r*1.4,x+r*1.4,y-r*1.4,y+r*1.4,z0,z0+.14,'wood',WHITE,'d')
    m.tube((x,y,z0+.14),(x,y,z1-.14),r,r*.84,10,'wood',WHITE,False)
    m.box(x-r*1.25,x+r*1.25,y-r*1.25,y+r*1.25,z1-.14,z1,'wood',WHITE,'u')

def porch(m,lod):
    """Entrance porch on the south wing's west face, looking over the court to the Common."""
    X0,X1,yc=-19.45,-16.7,-10.3;y0,y1=yc-2.7,yc+2.7
    if lod:
        m.box(X0,X1,y0,y1,3.1,3.75,'wood',WHITE,'r')
        for y in (y0+.25,y1-.25):m.box(X0+.05,X0+.45,y-.2,y+.2,0,3.1,'wood',WHITE,'du')
        return
    m.box(X0-.35,X1,y0-.3,y1+.3,-.6,.17,'stone',STONE,'rd')
    m.box(X0-.75,X0-.35,y0+.9,y1-.9,-.6,.085,'stone','#989386','rd')
    for y in (y0+.25,yc-1.25,yc+1.25,y1-.25):column(m,X0+.25,y,.17,3.1)
    for y in (y0+.25,y1-.25):column(m,X1-.2,y,.17,3.1)
    m.box(X0,X1,y0,y1,3.1,3.55,'wood',WHITE,'r')
    m.box(X0-.16,X1,y0-.16,y1+.16,3.55,3.73,'wood',WHITE,'r')
    flat(m,[(X0,y0),(X1-.01,y0),(X1-.01,y1),(X0,y1)],3.76)
    balustrade(m,(X0+.05,y1-.05),(X0+.05,y0+.05),3.73);balustrade(m,(X0+.05,y0+.05),(X1,y0+.05),3.73)
    balustrade(m,(X1,y1-.05),(X0+.05,y1-.05),3.73)
    face(m,(X0,y1),(X0,y0),lambda f,L:sign(f,'Inn on Boltwood',L/2,0,3.19,.27,0,.02,'paint','#20261f','serif'))

def build(b,lod,m,pieces):
    two=((.85,2.75),(4.1,5.95))
    # ---------- north block: gable east-west, three storeys and dormers
    def north(L):
        o=floors(L,9,.6,skip={(0,7)})
        x=.6+(L-1.2)/9*7.5;o.append(rect(x,1.5,-.8,2.0,kind='door',far=DOOR));return o
    def canopy(f,L):
        x=.6+(L-1.2)/9*7.5
        bx(f,x-1.1,x+1.1,0,1.0,2.3,2.44,WHITE,'wood')
        for s in (-.95,.95):bar(f,(x+s,2.44),(x+s,2.9),.05,-.04,IRON,'metal');lamp(f,x+s*1.25,.2,1.0)
        steps(f,x,2.0,-.8,-.95,STONE)
    W(m,(-2.3,12.9),(-27.3,13.4),10.3,north,lod,extra=canopy,base=[(s,1.1,-2.0,-1.1) for s in (2.0,4.7,7.4,10.0)])
    W(m,(-27.3,13.4),(-27.45,3.45),10.3,lambda L:floors(L,3,.5),lod,extra=None)
    W(m,(-27.45,3.45),(-27.45,-1.55),10.3,lambda L:floors(L,1,.5,levels=((7.25,8.9),)),lod,z0=6.5,eave=True)
    W(m,(-27.45,-1.55),(-17.3,-1.7),10.3,lambda L:floors(L,3,.6),lod,ext=.0)
    W(m,(-17.3,-1.7),(-16.65,-3.9),10.28,(),lod,mod=False)
    gtri(m,(-27.3,13.4),(-27.45,-1.55),10.3,13.75,lod)
    W(m,(-2.3,12.05),(-2.3,12.9),10.3,(),lod,eave=False,plinth=False)
    gable(m,-27.33,-2.3,-1.62,13.3,10.33,13.72,'x',SLATE,lod,over=.35,board=WHITE)
    face(m,(-2.3,-1.62),(-2.3,13.3),lambda f,L:f.poly([(0,0,10.3),(L,0,10.3),(L/2,0,13.55)],'brick',BRICK[2]))
    W(m,(-2.3,-1.62),(-2.3,12.05),10.3,(),lod,z0=6.9,eave=False,plinth=False)
    def middle(m):
        _dz[0]=MID
        # ---------- middle: a little lower, one-storey strip on the south
        W(m,(9.2,12.1),(-2.3,12.05),9.9,lambda L:floors(L,4,.3),lod)
        gable(m,-2.6,9.2,-2.0,12.1,9.95,13.35,'x',SLATE2,lod,over=.33,ov_end=(0,.2),board=WHITE)
        face(m,(9.2,-2.0),(9.2,12.1),lambda f,L:f.poly([(0,0,9.9),(L,0,9.9),(L/2,0,13.2)],'brick',BRICK[0]))
        W(m,(-.2,-2.0),(9.2,-2.0),9.9,lambda L:floors(L,4,.2,levels=((4.45,5.95),(7.25,8.9))),lod,z0=3.6)
        W(m,(-.05,-4.05),(9.2,-4.2),3.75,lambda L:floors(L,4,.2,levels=((.7,2.65),),shut=False,w=1.5),lod,mod=False)
        flat(m,[(-.05,-4.05),(9.2,-4.2),(9.2,-2.0),(-.05,-2.0)],3.72)
        _dz[0]=0
    group(m,MID,middle)
    W(m,(9.2,-2.0),(9.2,12.1),9.9+MID,(),lod,z0=2.9,eave=False,plinth=False)
    def link(m):
        _dz[0]=EAST
        # low link, x 9..15
        W(m,(9.2,-4.2),(14.85,-4.35),9.9,lambda L:floors(L,2,.3),lod)
        W(m,(14.85,-4.35),(14.95,-.95),9.9,lambda L:floors(L,1,.3),lod)
        W(m,(14.95,-.95),(14.93,11.7),9.9,lambda L:floors(L,4,.4,levels=((7.55,9.0),),shut=False),lod,z0=6.6,eave=False)
        W(m,(14.9,11.7),(9.2,12.1),9.9,lambda L:floors(L,2,.3),lod)
        flat(m,[(9.2,-4.2),(14.85,-4.35),(14.95,-.95),(14.9,11.7),(9.2,12.1)],9.55)
        W(m,(9.2,-2.0),(9.2,-4.2),9.9,(),lod,plinth=False)
        _dz[0]=0
    group(m,EAST,link)
    def east(m):
        _dz[0]=EAST
        # ---------- east wing: gable east-west, two and a half storeys, lean-to on the south
        W(m,(38.45,12.25),(14.9,12.75),8.7,lambda L:floors(L,8,.6,levels=((.85,2.75),(3.85,5.7),(6.5,7.85))),lod)
        W(m,(14.9,12.75),(14.9,11.7),8.7,(),lod,eave=False,plinth=False)
        def dock(L):
            o=floors(L,3,.4,levels=((.85,2.75),(3.85,5.7),(6.5,7.85)),skip={(0,1)});o.append(rect(L/2,1.7,-.7,2.1,kind='door',far='#4a4f4c'));return o
        def service(f,L):
            bx(f,L/2-1.3,L/2+1.3,0,.8,2.3,2.42,'#6d706c','metal','b')
            for x,z in ((L/2-1.6,.3),(L/2-2.1,.3)):bx(f,x-.18,x+.18,0,.16,z,z+.55,'#8f9290','metal')
            bx(f,L/2+1.35,L/2+2.25,0,.06,.2,.9,'#5d615f','metal')
            for k in range(5):bx(f,L/2+1.4,L/2+2.2,.06,.09,.26+k*.12,.32+k*.12,'#7d817e','metal')
        W(m,(38.3,3.5),(38.45,12.25),8.7,dock,lod,extra=service)
        W(m,(14.9,3.5),(38.3,3.5),8.7,lambda L:floors(L,8,.6,levels=((7.45,8.05),),shut=False,head=False),lod,z0=6.6)
        gable(m,14.97,38.35,3.45,12.4,8.73,11.3,'x',SLATE2,lod,over=.32,ov_end=(0,None),board=WHITE)
        gtri(m,(38.34,3.5),(38.47,12.25),8.7,11.3,lod)
        W(m,(14.95,-.95),(38.2,-1.42),7.0,lambda L:floors(L,8,.5,levels=two,shut=False),lod,mod=False)
        W(m,(38.2,-1.42),(38.3,3.5),7.0,lambda L:floors(L,1,.4,levels=two),lod,mod=False)
        flat(m,[(14.95,-.95),(38.2,-1.42),(38.3,3.5),(14.95,3.5)],6.72)
        _dz[0]=0
    group(m,EAST,east)
    gtri(m,(14.97,12.4),(14.97,3.45),8.7+EAST,11.3+EAST,lod,window=False)
    # ---------- south wing: gable north-south; its west face is the front
    def front(L):
        n=5;step=(L-.8)/n;o=floors(L,n,.4,skip={(0,2)})
        o.append(rect(.4+step*2.5,1.7,.17,3.0,kind='door',far=DOOR));return o
    W(m,(-16.65,-3.9),(-16.9,-16.7),10.15,front,lod)
    W(m,(-16.9,-16.7),(-16.9,-17.7),10.15,(),lod,plinth=False)
    W(m,(-16.9,-17.7),(-3.6,-17.95),10.15,lambda L:floors(L,4,.7,levels=((7.45,9.05),)),lod,z0=6.5)
    W(m,(-3.6,-17.95),(-3.6,-4.0),10.15,lambda L:floors(L,5,.4,levels=((4.2,5.85),(7.3,8.95)),shut=False),lod,z0=3.0)
    gtri(m,(-16.9,-17.7),(-3.6,-17.95),10.15,13.6,lod)
    gable(m,-16.82,-3.62,-17.85,6.0,10.18,13.62,'y',SLATE,lod,over=.36,ov_end=(.3,0),board=WHITE)
    porch(m,lod)
    def swing(m):
        _dz[0]=MID
        # one-storey wing east of it
        W(m,(-.1,-17.8),(.3,-4.05),5.9,lambda L:floors(L,4,.4,levels=((.85,2.75),(3.6,4.95)),shut=False),lod,mod=False)
        flat(m,[(-3.6,-17.8),(-.1,-17.8),(.3,-4.05),(-.05,-2.0),(-3.6,-2.0)],5.65)
        W(m,(.3,-4.05),(-.05,-2.0),5.9,(),lod,eave=False,plinth=False)
        _dz[0]=0
    group(m,MID,swing)
    W(m,(-2.3,-2.0),(-.2,-2.0),9.9+MID,(),lod,eave=False,plinth=False)          # middle's south-west corner
    W(m,(-2.3,-2.0),(-2.3,-1.62),10.15,(),lod,eave=False,plinth=False)
    W(m,(-3.6,-4.0),(-3.6,-1.62),10.15,(),lod,eave=False,plinth=False)
    W(m,(-3.6,-1.62),(-2.3,-1.62),10.15,(),lod,eave=False,plinth=False)
    W(m,(-.1,-17.8),(-3.6,-17.8),7.0,(),lod,z0=2.5,plinth=False,mod=False)
    # ---------- south base: two storeys with a balustraded flat roof, the restaurant
    def rest(L):
        o=[];n=8;step=(L-.8)/n
        for i in range(n):
            x=.4+step*(i+.5)
            if i in (2,3,4):o+= [rect(x,1.55,.17,2.95,shut=False,head=False,kind='door'),win(x,4.2,5.95)]
            else:o+= [rect(x,1.55,.45,2.95,shut=False),win(x,4.2,5.95)]
        return o
    def under(L):
        step=(L-.8)/8;return [(.4+step*(i+.5),1.2,-1.75,-.75) for i in (4,5,6,7)]
    W(m,(-26.6,-21.72),(-4.1,-22.2),7.0,rest,lod,base=under)
    W(m,(-4.1,-22.2),(-4.09,-21.92),7.0,(),lod,plinth=False,mod=False)
    W(m,(-4.09,-21.92),(-.08,-21.98),7.0,lambda L:[rect(L/2,1.6,-2.95,-.45,kind='door',far=DOOR),win(L/2,.85,2.75),win(L/2,4.2,5.95)],lod,
      extra=lambda f,L:(bx(f,L/2-1.2,L/2+1.2,0,.9,-.3,-.18,SHUT,'metal','b'),steps(f,L/2,2.0,-2.95,-3.12,STONE)))
    W(m,(-.08,-21.98),(-.1,-17.8),7.0,lambda L:floors(L,1,.3,levels=two),lod)
    def west(L):
        o=floors(L,2,.2,levels=two,skip={(0,0)});o.append(rect(.2+(L-.4)/4,1.4,.17,2.85,kind='door',far=DOOR));return o
    def thirty(f,L):
        x=.2+(L-.4)/4
        bx(f,x-.95,x+.95,0,.9,3.0,3.1,SHUT,'metal','b')
        sign(f,'30Boltwood',x,0,3.3,.26,0,.03,'paint','#20261f','serif')
        lamp(f,x+1.15,.22,1.95)
    W(m,(-26.45,-16.55),(-26.6,-21.72),7.0,west,lod,extra=thirty)
    W(m,(-16.9,-16.7),(-26.45,-16.55),7.0,lambda L:floors(L,3,.4,levels=two,shut=False),lod)
    flat(m,[(-26.6,-21.72),(-4.1,-22.2),(-4.09,-21.92),(-.08,-21.98),(-.1,-17.8),(-16.9,-17.7),(-16.9,-16.7),(-26.45,-16.55)],6.62)
    for a,c in (((-26.45,-16.55),(-26.6,-21.72)),((-26.6,-21.72),(-4.1,-22.2)),((-4.1,-22.18),(-.08,-21.98)),((-16.9,-16.7),(-26.45,-16.55))):
        balustrade(m,a,c,7.06,lod)
    # ---------- west wing: low, flat roof
    W(m,(-27.45,3.45),(-32.68,3.53),6.9,lambda L:floors(L,2,.2,levels=two,shut=False),lod)
    W(m,(-32.68,3.53),(-32.79,-1.39),6.9,lambda L:floors(L,2,.2,levels=two,shut=False),lod)
    W(m,(-32.79,-1.39),(-27.45,-1.55),6.9,lambda L:floors(L,2,.2,levels=two,shut=False),lod)
    flat(m,[(-32.79,-1.39),(-27.45,-1.55),(-27.45,3.45),(-32.68,3.53)],6.6)
    balustrade(m,(-32.68,3.53),(-32.79,-1.39),6.96,lod)
    # ---------- roofscape
    for x in (-23,-18.2,-13.4,-8.6,-5): dormer(m,x,12.15,10.85,math.pi,lod)
    for x in (-23.5,-20): dormer(m,x,-.45,10.85,0,lod)
    for y in (-15,-11,-7): dormer(m,-15.45,y,10.7,-math.pi/2,lod)
    for y in (-13,-8): dormer(m,-4.95,y,10.7,math.pi/2,lod)
    for x in (.4,5): dormer(m,x,10.9,10.45+MID,math.pi,lod)
    for x in (19,24,29,34): dormer(m,x,11.55,8.95+EAST,math.pi,lod)
    for x in (21.5,31.5): dormer(m,x,4.35,8.95+EAST,0,lod)
    for x,y,z0,z1,w,d in ((-25.2,5.85,12.4,15.0,.9,1.8),(-3.5,6.0,12.2,15.3,1.6,.9),(-10.1,-15.6,12.4,15.1,1.6,.8),
                          (7.0,5.0,12.2+MID,14.9+MID,1.5,.8),(27.0,8.0,10.4+EAST,12.7+EAST,1.4,.8),(37.3,8.0,10.2+EAST,12.6+EAST,.8,1.4)):
        chimney(m,x,y,z0,z1,w,d,lod)
    if not lod:
        for x,y,z in ((20,1,6.72+EAST),(28,1.2,6.72+EAST),(-30,.8,6.6),(12,4,9.55+EAST)):
            m.box(x-.7,x+.7,y-.55,y+.55,z,z+.75,'metal_panel','#8f9290','d')
            m.tube((x,y,z+.75),(x,y,z+.95),.35,n=9,slot='metal',color='#6f7375')
        # downpipes
        for x,y,z in ((-27.5,13.5,9.8),(-2.6,13.0,9.8),(38.55,12.35,8.2+EAST),(-16.82,-4.3,9.6),(.45,-4.3,5.4+MID),(14.75,-4.45,9.4+EAST)):
            m.tube((x,y,-.2 if x<-10 else FOOT+.6),(x,y,z),.055,n=6,slot='metal',color=COPPER,caps=False)
        # terrace in the court: paving, low white wall, planters, tables
        m.box(-26.3,-19.8,-16.4,-3.0,-.5,.09,'stone','#97928a','d')
        for y0,y1 in ((-16.4,-11.5),(-9.1,-3.0)):
            m.box(-26.6,-26.3,y0,y1,-.5,.55,'brick',BRICK[0],'d');m.box(-26.66,-26.24,y0-.05,y1+.05,.55,.66,'stone',STONE,'')
        for x,y in ((-23.8,-13.8),(-21.6,-6.0),(-24.2,-5.4)):
            m.tube((x,y,.06),(x,y,.76),.04,n=6,slot='metal',color=IRON,caps=False);m.lathe([(0,.76),(.45,.77),(0,.8)],10,(x,y),'metal','#3a3d3e',False)
            for dx in (-.75,.75):
                m.box(x+dx-.23,x+dx+.23,y-.23,y+.23,.46,.52,'wood','#3d4a42','');m.box(x+dx-.2,x+dx+.2,y-.2,y+.2,.06,.46,'metal',IRON,'du')
                e=x+dx+(.19 if dx>0 else -.23);m.box(e,e+.04,y-.23,y+.23,.52,.98,'wood','#3d4a42','d')
