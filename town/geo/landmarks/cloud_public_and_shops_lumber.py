"""Timber frame and millwork shop with its reclaimed lumber yard, off Mount Warner Road, Hadley (ma-111108_903373).

FOUND (web, text and pictures): Architectural Timber & Millwork, a heavy timber frame, steeple, cupola and flooring shop with a large yard of
 antique and salvaged wood. See out/research/ma-111108_903373.md.
SEEN: public aerials of 2021 and 2025 (roof tones: black main roof, dark tall block and south block, patched pale roof on the 11 m block, white
 and dark lean-to sheets). One company photo looks under a flat canopy with a red-brown edge and a plain OFFICE sign, cream walls, a drinks
 machine and an orange drum; that this canopy is the passage between the west block and the main shop is INFERRED.
MEASURED (public laser scans, 2015 and spring 2024, which agree): the tall flat block at the north (19.35 m, 15 by 10 m), the block of 11 m
 south of it, the main shop (6.4 m), the low rooms north of the tall block, the west strip and lean-to, the link, the west block with its
 chimney, the south block with its slightly sloping roof. The plan follows the 2024 points, not the record's outline, which is out of date.
INVENTED: every door, window, louvre, lamp, meter and downpipe; all wall colours but the cream one; posts of the canopy; wall ribs.
SEAT: 0; the ground file gives about 0 along most walls, .5 m lower at the south end.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *
from shapely.geometry import box as sbox
from shapely.ops import unary_union

NAME='cloud_public_and_shops_lumber';IDS=['ma-111108_903373'];A=.9;SEAT={'ma-111108_903373':0.}
CRM='#d6d0bd';TOW='#adb0a9';MID='#c2c0b4';BLK='#ccc5b2';SOU='#9a9384'
TR='#dedbcf';RUST='#7c473b';DRK='#4d4a44';DOORC='#6e655a';BIGD='#8a8c85'
R_MAIN='#343639';R_TOW='#505255';R_SOUTH='#3c3e42';R_WEST='#585a5c';R_LINK='#76787a';R_WHITE='#b4b7b6';R_DARK='#46484b';R_PALE='#9fa19a'
GL=('#29353b','#34444a','#222b2f','#3b4648','#5e635c')

RECT=dict(tower=(-4.55,10.35,22.95,32.7),tailw=(-3.9,2.5,32.7,35.2),taile=(2.5,10.2,32.7,35.2),mid=(-2.5,8.45,16.6,22.95),
          strip=(-5.0,-2.5,13.6,22.95),main=(-2.9,8.45,-17.8,16.6),lean_n=(-7.0,-2.9,9.0,13.6),lean=(-7.0,-2.9,-7.0,9.0),
          link=(-10.0,-2.9,-13.0,-7.0),porch=(-10.0,-2.9,-17.8,-13.0),west=(-19.35,-15.9,-16.0,-1.1),west2=(-15.9,-10.0,-16.0,-1.1),
          south=(-6.7,5.65,-31.1,-17.8))

def ground_(ring):
    """Ground beside the walls from scan/ground-public-and-shops.txt (ring: the record's outline in the building frame)."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt')
    s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0];E=[]
    for l in s.splitlines():
        if l.startswith('edge '):
            k=int(l.split()[1]);h=[float(x) for x in l.split(': ')[1].split()];E.append((ring[k],ring[(k+1)%len(ring)],h if len(h)>1 else h*2))
    def g(u,v):
        best=(1e9,0)
        for a,b,h in E:
            L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L));d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
            if d<best[0]:x=t*(len(h)-1);k=min(int(x),len(h)-2);best=(d,h[k]+(h[k+1]-h[k])*(x-k))
        return best[1]
    return g

def draw(m,b,lod,pieces):
    g=ground_(uv(b['ring'],A))
    R=list(unary_union([sbox(u0,v0,u1,v1) for u0,u1,v0,v1 in RECT.values()]).simplify(.01).exterior.coords)[:-1]
    H=lambda c,**k:dict(dict(slot='roof_membrane',color=c,trim=DRK,thick=.22),**k)
    def eaves(r,o=.11):u0,u1,v0,v1=r;return (u0-o,u1+o,v0-o,v1+o)                  # fascias stand a little out of the walls
    one=lambda n,z,c,**k:[level(eaves(RECT[n]),z,**H(c,**k))]
    B_={'tailw':one('tailw',6.8,R_TOW),'taile':one('taile',6.05,R_WEST),'mid':one('mid',10.97,R_PALE),
        'main':one('main',6.42,R_MAIN),'link':[level(eaves((-10.0,-2.9,-17.8,-7.0)),3.18,**H(R_LINK,trim=RUST,thick=.34))],
        'west':one('west',5.22,R_WEST),'west2':one('west2',4.9,R_WEST),
        'strip':[Body(eaves(RECT['strip']),[(-.188,0,5.68)],**H(R_PALE,slot='metal_panel'))],
        'lean_n':[Body((-7.11,-2.79,9.0,13.71),[(.073,0,3.66)],**H(R_DARK))],
        'lean':[Body((-7.11,-2.79,-7.11,9.0),[(.073,0,3.66)],**H(R_WHITE,slot='metal_panel',thick=.14))],
        'south':[Body(eaves(RECT['south']),[(0,.038,6.72)],**H(R_SOUTH,slot='roof_asphalt',trim=DRK))]}
    B_['porch']=B_['link']
    Z=[(n,RECT[n],19.3,dict(par=.06,top=.06,decks=('roof_membrane',R_TOW),copeslot='metal')) if n=='tower' else
       (n,RECT[n],0,dict(bodies=B_[n],open=n=='porch')) for n in RECT]
    ZZ=tile(R,Z,('yard',0,dict(open=True,bodies=[])))

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);gr=nb is None or nb['o'].get('open')
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def win(t,w,z0,z1,v=1,h=1,**kw):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,v,h,TR,glass=GL[int(abs(t*3+z0*7))%5],depth=.13,**kw))
        def dr(t,w=1.0,leaf=DOORC,glass=False,hh=2.12,**kw):
            x=X(t)
            if x-w/2>.14 and x+w/2<L-.14:
                z0=g(*((p0[0],t) if s in 'EW' else (t,p0[1])))+.05;o.append(door(x,z0,w,hh,leaf,TR,glass,**kw))
        def big(t,w,h,leaf=BIGD,light=None):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:
                z0=g(*((p0[0],t) if s in 'EW' else (t,p0[1])))+.04;o.append(roll(x,w,z0,z0+h,leaf,light=light,case=TR))
        if n=='tower':
            if s=='W':
                big(27.0,4.4,5.6,'#7d8079');dr(31.0)
                for t in (25.4,30.2):win(t,.9,8.4,9.5,1,0)
                win(27.8,.9,14.2,15.3,1,0)
            elif s=='E':
                for t in (25.4,30.2):win(t,.9,3.9,5.0,1,0)
                win(27.8,.9,9.0,10.1,1,0);win(27.8,.9,14.4,15.5,1,0)
                dr(24.0)
            elif s=='N':
                for t in (.0,6.0):win(t,.9,9.2,10.3,1,0);win(t,.9,14.6,15.7,1,0)
            elif s=='S':
                for t in (1.0,5.0):win(t,.9,13.8,14.9,1,0)
        elif n=='mid':
            if s=='E':
                for t in (18.3,21.0):win(t,1.0,1.2,2.7,1,1);win(t,.9,4.0,5.1,1,0)
                win(19.7,.9,8.0,9.1,1,0)
            elif s=='W':
                for t in (18.2,21.2):win(t,1.0,8.0,9.3)
        elif n=='strip':
            if s=='W':dr(15.0,glass=True);[win(t,.9,1.2,2.5) for t in (17.5,19.8)];[win(t,.9,3.8,5.0) for t in (15.6,19.0,21.5)]
            elif s=='S':win(-3.9,.9,4.4,5.4)
        elif n=='main':
            if s=='E':
                for t in (-15.0,-11.6,-8.2,-1.4,2.0,5.4,12.2):win(t,1.25,1.15,2.55,2,1)
                for t in (-13.3,-6.5,.3,7.1,13.9):win(t,1.25,3.85,4.95,2,0)
                dr(-4.8);dr(9.0,glass=True);big(14.6,2.6,2.9)
            elif s=='W':
                for t in (-4.0,-.5,3.0,6.5,10.0):win(t,1.5,4.15,5.25,2,0)
                for t in (-15.2,):win(t,.9,1.2,2.2)
            elif s=='S':win(6.9,1.0,1.2,2.6);win(6.9,1.0,3.8,5.0)
            elif s=='N':pass
        elif n in('lean','lean_n'):
            if s=='W':
                if n=='lean':big(2.0,3.4,2.75,'#77746a');dr(6.4);[win(t,1.1,1.1,2.3) for t in (-5.2,-2.4,7.9)]
                else:big(11.3,2.6,2.6,'#77746a')
            elif s=='N':dr(-5.0)
        elif n=='link':
            if s=='S':
                dr(-8.6,.95,'#8a5a3c',glass=False);win(-6.0,1.7,1.05,2.3,2,0);win(-4.1,.9,1.05,2.3)
            elif s=='W':pass
            elif s=='N':win(-8.5,1.1,1.1,2.2)
        elif n in('west','west2'):
            if s=='W':
                big(-10.6,3.6,3.7,'#7b7468',light=1);dr(-6.6)
                for t in (-14.2,-3.4):win(t,1.0,1.2,2.5)
                for t in (-13.0,-7.5,-3.0):win(t,.9,3.9,4.6,1,0)
            elif s=='S':
                for t in (-17.8,-14.4,-12.4):win(t,1.1,1.15,2.45);win(t,.9,3.5,4.3,1,0)
            elif s=='N':
                for t in (-18.0,-14.3,-12.0):win(t,1.0,1.2,2.5)
                dr(-16.4)
            elif s=='E' and gr:
                if lo<-13:dr(-14.6,.95,'#8a5a3c')
                else:win(-4.0,1.1,1.2,2.4)
        elif n=='south':
            if s=='S':
                big(-1.4,4.4,4.1,'#6f685d');dr(3.4)
                win(-5.0,1.0,1.2,2.4);win(3.6,.9,3.6,4.5,1,0)
            elif s=='E':
                for t in (-28.4,-25.2,-22.0):win(t,1.1,1.2,2.5);win(t,1.1,3.6,4.6,2,0)
                dr(-19.4)
            elif s=='W':
                big(-27.4,3.0,3.2,'#6f685d');dr(-23.6)
                for t in (-20.6,):win(t,1.0,1.2,2.4)
                for t in (-28.0,-24.0,-20.5):win(t,.9,3.9,4.7,1,0)
        elif n in('tailw','taile'):
            if s=='N':
                for t in ((-1.6,1.0) if n=='tailw' else (4.6,7.8)):win(t,1.0,1.2,2.4)
                dr(-2.9 if n=='tailw' else 9.2)
            elif s=='E' and L>2:win(34.0,.9,1.2,2.4)
            elif s=='W' and L>2:win(34.0,.9,3.6,4.6)
        col=TOW if n=='tower' else MID if n=='mid' else SOU if n=='south' else BLK if n in('west','west2') else CRM
        slot='stucco' if n in('west','west2','link') else 'metal_panel'
        base=(g((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)+.35,'concrete','#8b877e')
        def dress(f,L,o):
            if lod or L<.45:return
            for w in o:
                if not w.get('roll') and not w.get('door'):casing(f,w,TR,.08,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False));low=base[0] if gr else at(f.low,L/2)
            if gr:splash(f,o,base[2],base[1],.12,.014)
            x_=lambda t,r=.4:r<X(t)<L-r
            if slot=='metal_panel' and top-low>.8:joints(f,o,.92,low+.03,top-.3,shade(col,.87),.03)
            if top-low>1:corner_boards(f,low,top-.05,TR if n!='tower' else shade(TOW,.85),.14,.04,'metal')
            if top>low+.6 and L>1:band(f,o,top-.26,top-.06,DRK,.05,'metal',x0=None if f.seam[0] else .15,x1=None if f.seam[1] else L-.15)
            if n=='tower' and L>6:
                for zz in (6.5,11.6):
                    if at(f.low,L/2)<zz-.1:band(f,o,zz,zz+.14,shade(TOW,.82),.045,'metal',x0=.16,x1=L-.16)
            for i,w in enumerate(o):
                if not w.get('door') and w['x1']-w['x0']>.8 and (i*7+int(L))%3==0 and w['z0']>low+.5:streaks(f,w['x0'],w['x1'],w['z0']-.1,shade(col,1.03),slot,i+int(L*3),2)
            if n=='tower' and s=='W':
                lamp(f,X(31.95),2.4) if x_(31.95,.2) else None
                if x_(27.0):
                    bx(f,X(27.0)-2.5,X(27.0)+2.5,0,.14,5.85,6.05,DRK,'metal','b')
                    for t in (24.55,29.45):bollard(f,X(t),.4)
                if x_(23.5,.2):spout(f,X(23.35),18.9,TR)
            if n=='tower' and s in 'WE' and L>6:louvre(f,L/2,1.4,17.0,18.0)
            if n=='tower' and s=='E' and x_(32.3,.2):spout(f,X(32.35),18.9,TR)
            if n=='tower' and s=='S' and x_(9.6,.3):ladder(f,X(9.4),11.3,19.3,'#8b8f91')
            if n=='main' and s=='E':
                for t in (-17.2,-.0+-3.1,10.6):
                    if x_(t,.2):spout(f,X(t),top-.3,TR)
                if x_(-3.3):meter(f,X(-3.3),n=2)
                if x_(7.6,.5):condenser(f,X(7.3))
                for t in (-5.8,8.0):
                    if x_(t,.2):lamp(f,X(t),2.45)
            if n=='main' and s=='W' and at(f.low,L/2)<4 and L>6:
                for t in (-2.2,8.2):
                    if x_(t):hood(f,X(t),4.5,.35,'#8f918c')
            if n=='lean' and s=='W':
                for t in (-.1,5.3):
                    if x_(t,.2):lamp(f,X(t),2.5)
                if x_(4.6):gas(f,X(4.6))
            if n=='link' and s=='S':
                if x_(-7.7,.2):lamp(f,X(-7.7),2.35)
            if n in('west','west2') and s=='W':
                if x_(-7.6,.2):lamp(f,X(-7.6),2.6)
                if x_(-12.85,.2):bollard(f,X(-12.85),.4)
                if x_(-8.35,.2):bollard(f,X(-8.35),.4)
                if x_(-15.6,.2):spout(f,X(-15.6),top-.3,DRK)
            if n in('west','west2') and s=='S':
                if x_(-18.9,.2):spout(f,X(-18.95),top-.3,DRK)
                if x_(-16.2):meter(f,X(-16.2))
            if n=='south' and s=='S':
                if x_(-1.4):
                    bx(f,X(-1.4)-2.5,X(-1.4)+4.3,0,.12,4.22,4.36,DRK,'metal','b')
                if x_(1.7,.2):lamp(f,X(1.7),2.7)
                if x_(-6.1,.2):spout(f,X(-6.3),top-.3,DRK)
            if n=='south' and s=='E' and x_(-30.6,.2):spout(f,X(-30.65),top-.3,DRK)
        return dict(color=col,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=shade(TOW,.8),g=g)

    # ---- the canopy before the office: posts, sign, drinks machine, drum
    for u in (-9.8,-6.9):m.box(u-.08,u+.08,-17.62,-17.46,g(u,-17.5)-.3,2.87,'metal',RUST,'du')
    if lod:
        m.box(-15.87,-15.33,-1.87,-1.33,4.9,6.3,'brick','#7d5546','d');return
    m.box(-9.1,-7.6,-17.945,-17.9,2.86,3.17,'paint','#e4e2da','')
    letters(m,'OFFICE',-8.35,-17.95,2.915,.2,depth=.012,slot='paint',color='#2e2b28')
    m.box(-9.98,-9.32,-13.9,-13.02,-.1,1.92,'metal','#8d3b33','d');m.box(-9.319,-9.3,-13.8,-13.25,.7,1.75,'glass','#3a4144','')
    m.tube((-7.35,-13.4,-.1),(-7.35,-13.4,.88),.3,n=12,slot='metal',color='#b06a32')
    # ---- roofs: chimney, vents, dust collector, hatches
    stack(m,-15.6,-1.6,4.85,6.3,.54,.54,lod,'#7d5546')
    vents(m,B,[(1.5,-12),(4.8,-3),(1.0,6),(5.5,12),(-14,-9),(-1,-26)],.4,.11)
    for u,v,z in ((3.4,19.6,10.97),):m.box(u-.5,u+.5,v-.5,v+.5,z,z+.16,'metal','#8c8e88','d')
    # seams on the sheeted roofs
    for i in range(1,12):
        v=-7.0+i*16.0/12;m.poly([(-6.98,v-.025,3.165),(-2.92,v-.025,3.462),(-2.92,v+.025,3.462),(-6.98,v+.025,3.165)],'metal',shade(R_WHITE,.86))
    for i in range(1,9):
        u=-6.7+i*12.35/9;m.poly([(u-.02,-31.08,.038*-31.08+6.735),(u+.02,-31.08,.038*-31.08+6.735),(u+.02,-17.82,.038*-17.82+6.735),(u-.02,-17.82,.038*-17.82+6.735)],'metal',shade(R_SOUTH,1.25))
    for u0,u1,v0,v1 in ((-1.8,.6,17.4,19.8),(2.2,3.1,17.2,21.8),(5.0,7.6,20.3,22.2)):
        m.poly([(u0,v0,10.985),(u1,v0,10.985),(u1,v1,10.985),(u0,v1,10.985)],'roof_membrane',shade(R_PALE,.7))

draw.angle=A
build=turned(draw)
