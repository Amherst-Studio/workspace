"""Chili's Grill & Bar on Russell Street (Route 9), Hadley, by the Amherst line: one storey, a dark shingle
mansard round the front half, a tall entrance tower with a low pyramid roof, a flat roof full of units and the
kitchen block, coolers and bin corral behind.

MEASURED  Outline from records/buildings.json (frame turned 34.35 degrees). Laser scan: mansard eaves about 2.95
          rising to 4.32 on the south-west, south-east and north-east, ending at the two notches of the outline;
          inner parapet 5.75, outer parapet of the back part 5.2, roof deck 4.3; raised middle roof 5.22; tower
          eaves 6.42 and top 7.55, 6.6 m square; roof units; low flat roofs behind (3.0, 3.15), corral 2.0.
FOUND     A Chili's stands at exactly this place (OpenStreetMap, feature named Chili's on Russell Street).
          The chain lists it as open: https://www.chilis.com/locations/us/massachusetts/hadley
          Roof colours and plan (dark flat roof, white coping, white middle square, grey-green pyramid, dark
          mansard, service things on the north-west): public aerial (Esri World Imagery), date not known.
INFERRED  The front is the south-east side under the tower, toward the parking row and Route 9.
MADE UP   Every wall: no picture of any side was seen. Stucco over a brick base, windows with red awnings,
          doors, canopy, lettering in plain letters and where it sits, lamps, downspouts, meters, the look of the
          coolers and the corral.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import turned
from common_east_parts import face,q,bx,rect,reveals
from letters import sign,width

NAME='cloud_university_drive_chilis';IDS=['ma-114373_902029']
STUC='#b99c76';STUC2='#b29571';BRICK='#86493a';CREAM='#e4dccb';COPE='#dcdcd6';SHIN='#474b4b';PYR='#6b7f78';DECK='#3b3e3e'
WHITE='#dfded8';RED='#9b2a22';RED2='#7d211c';GLASS='#2b353b';BRONZE='#3b332d';CONC='#a8a49b';ALU='#b3b7b8';UNIT='#c4c6c2'
IRON='#2e3032';WOOD='#6f5a45';DOORM='#77736a'
FOOT=-.6
EV,TOP,DK=2.95,4.32,4.3               # mansard eave and top, roof deck
P1,P2=5.75,5.2                        # inner and outer parapet

def up(P):
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    return P if a>0 else P[::-1]
def flat(m,pts,z,color,slot='roof_membrane'):m.poly([(x,y,z) for x,y in up(pts)],slot,color)

# ------------------------------------------------------------ roofs
def mansard(m,lod):
    a,b,c,d=(-13.2,-9.35,EV),(11.8,-9.35,EV),(7.75,-5.75,TOP),(-9.75,-5.75,TOP)
    m.poly([a,b,c,d],'roof_asphalt',SHIN)
    w0,w1=(-13.2,-.5,EV),(-9.75,-.5,TOP);m.poly([w0,a,d,w1],'roof_asphalt',SHIN)
    e0,e1=(11.8,4.63,EV),(7.75,4.63,TOP);m.poly([b,e0,e1,c],'roof_asphalt',SHIN)
    # closed ends
    m.poly([(-9.75,-.5,EV),w0,w1][::-1],'stucco',STUC2)
    m.poly([e0,(7.75,4.63,EV),e1][::-1],'stucco',STUC2)
    zz=lambda u,o:EV+(TOP-EV)*(o-abs(u))/(o-abs(w1[0] if u<0 else e1[0]))
    m.poly([(-12.65,-.5,zz(-12.65,13.2)),(-9.75,-.5,TOP),(-12.65,-.5,TOP)],'stucco',STUC)
    m.poly([(7.75,4.63,TOP),(10.85,4.63,zz(10.85,11.8)),(10.85,4.63,TOP)],'stucco',STUC)
    # soffit
    for P in ([(-13.2,-9.35),(11.8,-9.35),(11.3,-8.8),(-12.65,-8.8)],[(-13.2,-.5),(-13.2,-9.35),(-12.65,-8.8),(-12.65,-.5)],
              [(11.8,-9.35),(11.8,4.63),(11.3,4.63),(11.3,-8.8)]):
        m.poly([(x,y,EV) for x,y in up(P)][::-1],'paint',CREAM)
    if lod:return
    E=[(w0,a),(a,b),(b,e0)]
    for p0,p1 in E:                                                    # fascia and gutter
        face(m,p0[:2],p1[:2],lambda f,L:(bx(f,0,L,-.02,.05,EV-.17,EV+.02,CREAM,'paint'),bx(f,0,L,.05,.13,EV-.07,EV+.02,BRONZE,'metal')))
    for p0,p1 in ((a,d),(b,c)):                    # hip and top caps
        m.tube(p0,p1,.07,n=5,slot='metal',color='#565b5a')
    for p0,p1 in ((w0,w1),(e0,e1)):m.tube(p0,p1,.06,n=5,slot='metal',color=CREAM)

def parapet(m,pts,z0,z1,lod,tone=STUC):
    """Open run of thin parapet wall; outside on the right of each step."""
    for k,(p0,p1) in enumerate(zip(pts,pts[1:])):
        def fn(f,L):
            q(f,0,L,z0,z1,0,tone,'stucco')
            f.poly([(0,.25,z1),(0,.25,DK),(L,.25,DK),(L,.25,z1)][::-1],'stucco',STUC2)
            if lod:f.poly([(0,0,z1),(L,0,z1),(L,.25,z1),(0,.25,z1)],'metal',COPE);return
            if z1>5.5:bx(f,.02,L-.02,0,.04,z1-.42,z1-.28,CREAM,'paint')
            f.box(-.055-k*.004,L+.045+k*.004,-.07,.29,z1-.02-k*.006,z1+.07+k*.006,'metal',COPE,'')
        face(m,p0,p1,fn)

def roofs(m,lod):
    mansard(m,lod)
    flat(m,[(-9.75,-5.75),(7.75,-5.75),(7.75,4.63),(10.85,4.63),(10.85,11.25),(-12.65,11.25),(-12.65,-.5),(-9.75,-.5)],DK,DECK)
    parapet(m,[(-9.75,-.5),(-9.75,-5.75),(-3.75,-5.75)],TOP-.02,P1,lod)
    parapet(m,[(2.05,-5.75),(7.75,-5.75),(7.75,4.63)],TOP-.02,P1,lod)
    parapet(m,[(7.75,4.63),(10.85,4.63)],TOP,P2,lod)
    parapet(m,[(-12.65,-.5),(-9.75,-.5)],TOP,P2,lod)
    # raised middle roof
    m.box(-3.05,4.2,-6.1,1.5,DK,5.19,'stucco',STUC2,'du')
    flat(m,[(-3.05,-6.1),(4.2,-6.1),(4.2,1.5),(-3.05,1.5)],5.19,'#dedcd2')
    if not lod:
        flat(m,[(.1,-2.8),(.7,-3.0),(1.2,-2.7),(1.5,-2.2),(1.2,-1.8),(.9,-1.4),(.3,-1.5),(-.1,-1.9),(-.2,-2.4)],5.195,'#b4afa1')
        for a,b in (((-3.05,-5.75),(-3.05,1.5)),((-3.05,1.5),(4.2,1.5)),((4.2,1.5),(4.2,-5.75))):
            m.tube((*a,5.19),(*b,5.19),.06,n=4,slot='metal',color=COPE)

def units(m,lod):
    for x0,x1,y0,y1,z in ((3.4,6.0,5.6,9.0,5.84),(3.6,6.3,2.0,4.4,5.75),(-7.7,-5.8,.2,3.2,5.8),(5.0,6.8,-4.0,-1.5,5.75)):
        m.box(x0,x1,y0,y1,DK+.2,z,'metal_panel',UNIT,'d')
        if lod:continue
        m.box(x0+.1,x1-.1,y0+.1,y1-.1,DK,DK+.2,'metal',IRON,'du')
        r=min(x1-x0,y1-y0)*.22
        for y in (y0+(y1-y0)*.28,y0+(y1-y0)*.72):
            m.tube(((x0+x1)/2,y,z),((x0+x1)/2,y,z+.05),r,n=12,slot='metal',color='#4e5254')
        for i in range(5):
            a=DK+.42+i*.17;m.box(x0+.15,x0+(x1-x0)*.55,y0-.015,y0,a,a+.06,'metal','#7b8082','b')
        m.box(x1,x1+.03,y0+.2,y1-.2,DK+.4,z-.2,'metal','#989c9b','l')
    if lod:return
    for x,y,r,h in ((-5.2,6.4,.32,.55),(-4.1,6.9,.28,.45),(-3.0,6.2,.4,.5),(-2.9,8.0,.3,.6),(-1.4,7.3,.34,.4),(-6.3,5.0,.2,.7),
                    (-7.4,5.2,.15,.6),(-8.6,6.0,.15,.45),(8.8,9.6,.2,.4),(-5.0,8.6,.14,.8)):
        m.tube((x,y,DK),(x,y,DK+h),r*.6,n=8,slot='metal',color=ALU,caps=False)
        m.lathe([(r*.6,DK+h),(r,DK+h+.06),(r*.8,DK+h+.2),(0,DK+h+.26)],n=10,center=(x,y),slot='metal',color='#c9ccca')
    m.box(-.2,1.6,3.0,3.8,DK,DK+.45,'metal_panel','#9da1a0','d')
    m.box(.3,.8,3.8,6.6,DK+.05,DK+.4,'metal','#a9adac','d')
    m.box(.3,3.6,6.6,7.1,DK+.05,DK+.4,'metal','#a9adac','d')

# ------------------------------------------------------------ walls
def wall(f,L,z1,ops,lod,base=.9):
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        z=FOOT;segs=[]
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            segs.append((z,o['z0']));z=o['z1']
        segs.append((z,z1))
        for s0,s1 in segs:
            q(f,a,b,s0,min(s1,base),0,BRICK,'brick');q(f,a,b,max(s0,base),s1,0,STUC,'stucco')
    if lod:return
    gaps=sorted((o['x0']-.1,o['x1']+.1) for o in ops if o['z0']<base);prev=0
    for a,b in gaps+[(L,L)]:
        if a>prev+.4:bx(f,prev,a,0,.07,base-.03,base+.08,CREAM,'concrete')
        prev=max(prev,b)

def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod:q(f,x0,x1,z0,z1,.03,GLASS,'glass');return
    reveals(f,o,.14,BRONZE,'metal',GLASS)
    for a,b in ((x0-.08,x0+.05),(x1-.05,x1+.08)):bx(f,a,b,0,.04,z0,z1,BRONZE,'metal')
    bx(f,x0-.1,x1+.1,0,.06,z1,z1+.09,BRONZE,'metal')
    if not o.get('head'):bx(f,x0-.12,x1+.12,0,.11,z0-.1,z0+.02,CREAM,'concrete')
    n=o.get('n',3)
    for i in range(1,n):x=x0+(x1-x0)*i/n;bx(f,x-.035,x+.035,-.14,-.06,z0,z1,BRONZE,'metal')
    z=z1-.36;bx(f,x0,x1,-.14,-.07,z-.03,z+.03,BRONZE,'metal')

def awning(f,x0,x1,lod,z0=2.34,z1=2.84,d=.7):
    A=[(x0,-d,z0),(x1,-d,z0),(x1,-.02,z1),(x0,-.02,z1)]
    f.poly(A,'paint',RED)
    if lod:return
    f.poly(A[::-1],'paint',RED2)
    for x,s in ((x0,1),(x1,-1)):
        T=[(x,-d,z0),(x,-.02,z1),(x,-.02,z0)]
        f.poly(T if s>0 else T[::-1],'paint',RED2);f.poly(T[::-1] if s>0 else T,'paint',RED2)
    bx(f,x0,x1,d-.03,d,z0-.14,z0+.01,RED,'paint','')
    n=max(2,round((x1-x0)/.5))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n
        f.tube((x,-d-.005,z0+.005),(x,-.025,z1+.012),.012,n=4,slot='paint',color=RED2,caps=False)

def lamp(f,x,z):
    bx(f,x-.06,x+.06,0,.04,z,z+.34,IRON,'metal');bx(f,x-.11,x+.11,.04,.22,z+.25,z+.33,IRON,'metal')
    bx(f,x-.07,x+.07,.06,.19,z+.02,z+.24,'#e9d9a8','lit_glass')
def spout(f,x,z1,d=.08):
    f.tube((x,-d,-.15),(x,-d,z1),.05,n=6,slot='metal',color=BRONZE,caps=False)
    f.tube((x,-d,-.15),(x,-d-.25,-.24),.05,n=6,slot='metal',color=BRONZE,caps=False)

def dining(m,p0,p1,centres,lod,lamps=(),extra=None,w=1.9):
    def fn(f,L):
        ops=[rect(x,w,.98,2.3) for x in centres]
        wall(f,L,3.18,ops,lod)
        for o in ops:window(f,o,lod);awning(f,o['x0']-.2,o['x1']+.2,lod)
        if lod:return
        for x in lamps:lamp(f,x,1.65)
        for x in (.12,L-.12):spout(f,x,EV-.1)
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def steel_door(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod:q(f,x0,x1,z0,z1,.03,DOORM,'metal');return
    reveals(f,o,.1,BRONZE,'metal',DOORM,'metal')
    for a,b in ((x0-.09,x0+.03),(x1-.03,x1+.09)):bx(f,a,b,0,.04,z0,z1,BRONZE,'metal')
    bx(f,x0-.12,x1+.12,0,.06,z1,z1+.1,BRONZE,'metal')
    bx(f,x1-.2,x1-.14,-.1,-.04,z0+.95,z0+1.2,ALU,'metal');bx(f,x0+.15,x1-.15,-.1,-.085,z0+1.82,z0+1.9,IRON,'metal')
    bx(f,x0-.2,x1+.2,0,.9,FOOT,z0,CONC,'concrete')
    bx(f,x0-.25,x1+.25,0,.6,z1+.3,z1+.37,BRONZE,'metal','')

def back(m,p0,p1,z1,lod,doors=(),wins=()):
    def fn(f,L):
        D=[rect(x,1.0,0,2.1) for x in doors];Wn=[rect(x,1.5,1.0,2.3,n=2) for x in wins]
        wall(f,L,z1,D+Wn,lod)
        for o in D:steel_door(f,o,lod)
        for o in Wn:window(f,o,lod);awning(f,o['x0']-.2,o['x1']+.2,lod)
        if lod:f.poly([(0,0,z1),(L,0,z1),(L,.2,z1),(0,.2,z1)],'metal',COPE);return
        f.box(-.07,L+.07,-.08,.25,z1-.03,z1+.07,'metal',COPE,'')
        bx(f,0,L,0,.05,3.3,3.45,CREAM,'paint')
        for x in (.14,L-.14):spout(f,x,z1-.15)
        for x in doors:lamp(f,x+.95,1.9)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ entrance tower
def plate(f,x,z0,z1,w,lod,big):
    """Red name board with plain letters."""
    bx(f,x-w/2-.08,x+w/2+.08,0,.07,z0-.08,z1+.08,CREAM,'paint')
    bx(f,x-w/2,x+w/2,.07,.11,z0,z1,RED,'paint')
    h=z1-z0;t="Chili's";c=min(h*(.46 if big else .6),(w-.5)/width(t,1))
    sign(f,t,x,-.11,z0+h*(.4 if big else .24),c,0,.035,'paint','#f7f3e8',lod=lod)
    if big:
        s='GRILL & BAR';c=min(h*.17,(w-.7)/width(s,1))
        sign(f,s,x,-.11,z0+h*.13,c,0,.012,'paint','#f2e4b8',lod=lod)

def tower(m,lod):
    x0,x1,y0,y1=-3.75,2.05,-12.1,-6.1;Z=6.38;L0=x1-x0;mid=L0/2
    def front(f,L):
        ops=[rect(mid,1.9,0,2.1),rect(mid-1.55,.7,.25,2.1),rect(mid+1.55,.7,.25,2.1),rect(mid,1.9,2.32,2.66)]
        wall(f,L,Z,ops,lod)
        plate(f,mid,3.55,5.35,4.2,lod,True)
        if lod:
            for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            awning(f,mid-1.6,mid+1.6,lod,2.68,3.15,1.1);return
        for o in ops[1:]:
            window(f,dict(o,n=4 if o['x1']-o['x0']>1 else 1,head=o['z0']>1),lod)
        d=ops[0];reveals(f,d,.14,BRONZE,'metal',GLASS)
        for a,b in ((d['x0']-.1,d['x0']+.05),(d['x1']-.05,d['x1']+.1),(mid-.05,mid+.05)):bx(f,a,b,-.12,.04,.02,2.1,BRONZE,'metal')
        bx(f,d['x0']-.13,d['x1']+.13,-.125,.055,2.092,2.19,BRONZE,'metal')
        for a,b in ((d['x0']+.05,mid-.05),(mid+.05,d['x1']-.05)):
            bx(f,a,b,-.13,-.11,.04,.3,BRONZE,'metal');bx(f,a,b,-.13,-.11,1.0,1.06,BRONZE,'metal')
        for x in (mid-.17,mid+.17):
            f.tube((x,.06,.85),(x,.06,1.35),.022,n=6,slot='metal',color=ALU)
            for z in (.9,1.3):f.tube((x,.13,z),(x,.06,z),.012,n=4,slot='metal',color=ALU,caps=False)
        bx(f,d['x0'],d['x1'],-.14,.05,-.03,.02,ALU,'metal')
        awning(f,mid-1.6,mid+1.6,lod,2.68,3.15,1.1)
        for x in (.62,L0-.62):lamp(f,x,1.7)
    face(m,(x0,y0),(x1,y0),front)
    def side(name):
        def fn(f,L):
            ops=[rect(1.55,1.1,.98,2.3,n=2)]
            if name:ops[0]=rect(L-1.55,1.1,.98,2.3,n=2)
            wall(f,L,Z,ops,lod)
            window(f,ops[0],lod)
            if name:plate(f,L/2,4.55,5.65,3.4,lod,False)
            if not lod:spout(f,.14 if name else L-.14,6.2)
        return fn
    face(m,(x0,y1),(x0,y0),side(True));face(m,(x1,y0),(x1,y1),side(False))
    face(m,(x1,y1),(x0,y1),lambda f,L:q(f,0,L,DK,Z,0,STUC2,'stucco'))
    # brick piers on the corners, cornice
    for x in (x0,x1):
        for y in (y0,y1):
            if y==y1:continue
            m.box(x-.22,x+.22,y-.14,y+.22,FOOT,3.4,'brick',BRICK,'du' if lod else 'd')
            if not lod:m.box(x-.27,x+.27,y-.19,y+.27,3.4,3.52,'concrete',CREAM,'')
    m.box(x0-.1,x1+.1,y0-.1,y1+.1,5.85,6.05,'paint',CREAM,'du')
    # pyramid roof
    a,b,c,d=-4.15,2.45,-12.55,-5.95;e=6.42;apex=((a+b)/2,(c+d)/2,7.55)
    C=[(a,c,e),(b,c,e),(b,d,e),(a,d,e)]
    for p0,p1 in zip(C,C[1:]+C[:1]):m.poly([p0,p1,apex],'roof_seam',PYR)
    m.poly([(a,d,e-.02),(b,d,e-.02),(b,c,e-.02),(a,c,e-.02)],'paint',CREAM)
    if lod:return
    for p0,p1 in zip(C,C[1:]+C[:1]):
        face(m,p0[:2],p1[:2],lambda f,L:bx(f,0,L,-.06,.04,e-.14,e+.02,CREAM,'paint',''))
        m.tube(p0,apex,.055,n=5,slot='metal',color='#83968e',caps=False)
    m.tube((apex[0],apex[1],7.5),(apex[0],apex[1],7.6),.09,n=8,slot='metal',color='#83968e')
    # entrance walk, bench, ash urn
    m.box(-2.9,1.2,-13.6,y0,FOOT,.015,'concrete',CONC,'d')
    for k in range(3):m.box(-3.55,-2.45,-12.2,-12.14,.62+k*.14,.72+k*.14,'wood',WOOD,'')
    m.box(-3.55,-2.45,-12.65,-12.2,.42,.48,'wood',WOOD,'')
    for x in (-3.48,-2.52):m.box(x-.03,x+.03,-12.6,-12.16,-.1,.42,'metal',IRON,'d')
    m.lathe([(.16,-.1),(.18,.75),(.23,.82),(.05,.86)],n=10,center=(1.55,-12.45),slot='metal',color='#4a5250')

# ------------------------------------------------------------ behind: coolers, store room, bin corral
def yard(m,lod):
    for x0,x1,y0,y1,z,tone,slot in ((-7.0,6.8,11.25,13.6,2.95,'#d3d4cf','metal_panel'),(6.8,9.4,11.25,16.1,3.12,STUC2,'stucco')):
        m.box(x0,x1,y0,y1,FOOT,z,slot,tone,'du')
        flat(m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z,'#8f9291' if slot=='stucco' else '#c9cbc7')
        if not lod:
            for a,b in (((x0+.08,y1),(x1-.08,y1)),((x1,y0+.12),(x1,y1-.08)))[:1 if x0<0 else 2]:m.tube((*a,z),(*b,z),.05,n=4,slot='metal',color=COPE)
    if not lod:
        for k in range(1,12):
            x=-7+k*1.15;m.box(x-.02,x+.02,13.6,13.63,FOOT,2.9,'metal','#a5a9a8','')
        def fn(f,L):
            for x in (1.2,9.5):
                bx(f,x-.55,x+.55,0,.06,.05,2.15,'#aeb2b1','metal');bx(f,x+.3,x+.38,.06,.12,1.0,1.3,IRON,'metal')
            for x in (4.0,5.0,6.0):
                bx(f,x,x+.55,0,.18,1.0,1.7,'#8d9294','metal_panel')
                f.tube((x+.28,-.08,FOOT+.1),(x+.28,-.08,1.0),.035,n=5,slot='metal',color=ALU,caps=False)
        face(m,(6.8,13.6),(-7.0,13.6),fn)
    # corral
    for x0,x1,y0,y1 in ((-11.4,-11.2,11.9,15.4),(-7.9,-7.7,11.9,15.4),(-11.2,-7.9,11.9,12.1)):
        m.box(x0,x1,y0,y1,FOOT,1.98,'brick',BRICK,'d')
    for x0,x1 in ((-11.2,-9.57),(-9.53,-7.9)):
        m.box(x0,x1,15.3,15.38,0,1.9,'wood',WOOD,'')
        if not lod:
            for z in (.3,1.55):m.box(x0+.05,x1-.05,15.38,15.41,z,z+.1,'metal',IRON,'f')
    if not lod:
        for x in (-11.0,-9.4):
            m.box(x,x+1.4,12.4,13.9,-.1,1.25,'metal_panel','#35503f','d')
            m.box(x-.03,x+1.43,12.37,13.93,1.25,1.33,'metal','#26282a','d')

def walls(m,lod):
    tower(m,lod)
    # front, both sides of the tower (p0 -> p1, outside on the right)
    dining(m,(-12.65,-8.8),(-3.75,-8.8),[1.65,4.45,7.25],lod,lamps=(3.05,5.85))
    dining(m,(2.05,-8.8),(11.3,-8.8),[1.8,4.65,7.5],lod,lamps=(3.22,6.07))
    dining(m,(11.3,-8.8),(11.3,4.63),[2.0,5.1,8.2,11.3],lod,lamps=(3.55,6.65,9.75))
    dining(m,(-12.65,-.5),(-12.65,-8.8),[2.2,6.0],lod,lamps=(4.1,))
    # back part, full height
    back(m,(-12.65,11.25),(-12.65,-.5),P2,lod,doors=(1.6,),wins=(5.4,9.0))
    back(m,(10.85,4.63),(10.85,11.25),P2,lod,doors=(4.6,),wins=(1.9,))
    back(m,(10.85,11.25),(-12.65,11.25),P2,lod,doors=(19.8,))
    face(m,(11.3,4.63),(10.85,4.63),lambda f,L:wall(f,L,3.18,[],lod))
    if not lod:
        face(m,(-7.0,11.25),(-12.65,11.25),meters)
    yard(m,lod)

def meters(f,L):
    for z in (.35,.8):f.tube((.4,-.12,z),(2.6,-.12,z),.035,n=5,slot='metal',color='#c2a63a')
    for k in range(3):
        a=.6+k*.5;bx(f,a,a+.34,0,.16,1.0,1.5,'#8b9094','metal')
        f.tube((a+.17,-.08,-.1),(a+.17,-.08,1.0),.03,n=5,slot='metal',color=ALU,caps=False)

def draw(m,b,lod,pieces):
    roofs(m,lod);units(m,lod);walls(m,lod)
draw.angle=34.35
build=turned(draw)
