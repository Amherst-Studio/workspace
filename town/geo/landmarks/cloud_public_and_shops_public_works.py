"""Amherst Department of Public Works (toa-16269): the brick car barn of the street railway with its offices, and a metal garage wing.

FOUND: a trolley barn of 1915 (town one-pager; other sources say 1916 or 1917), used by public works since the 1940s; a metal
 addition with five double-wide bays, and a later office part (gazettenet.com/?p=477019). Town one-pager:
 amherstma.gov/DocumentCenter/View/49521/1Pager-DPW-12-2-19. The record's year 1970 does not fit the old part.
SEEN in photographs: south front (two-storey office gable with stone sill courses, red door on steps, awning over two windows; garage
 gable with the tall vehicle door), the low brick wings with stepped parapets and white copings, the west wall with its upper
 windows and blank brick bays, the metal wing's beige ribbed siding with rust, white sectional doors with two small panes, downpipes
 and gutter, the radio mast; a 1929 photograph of the west wall (bay spacing).
 theamherstcurrent.org/2021/08/09/vital-to-all-but-getting-no-respect/, amherstindy.org/2019/07/05/sites-identified-for-fire-public-works-buildings/,
 commons.wikimedia.org (File:Amherst Trolley Barn, Amherst, Massachusetts.jpg), digitalamherst.org/items/show/5410
MEASURED (2015 public laser scan): roof planes, parapet heights, the plan of the wings, the roof unit.
SEEN (state aerials 2021, 2025): white roofs, dark roofs of the west wings, solar panels on the east wing.
MADE UP: the whole north side, the doors and window on the south and north of the metal wing, lamps, meters, vents, exact window sizes.
SEAT: 0.
"""
import os,sys,math,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_public_works';IDS=['toa-16269'];A=-8.8;SEAT={'toa-16269':0.}
BR='#ab5b45';BR2='#984c3a';CO='#e4e3dc';SILL='#b9b1a0';FR='#e6e5df';RED='#8d3a2e';MET='#d3c09b';MDOOR='#dbdad2';RUST='#a2622f'
WHITE_R='#d3d5d1';DARK_R='#4a4d51';IRONW='#43464a';GL=('#2a363d','#3b4a52','#313d42','#26323a','#55626a')

def ground_(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split('## toa-16269\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()]*(2 if len(r.split())<2 else 1) for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},0.)

def prism(f,x0,x1,y0,y1,b0,b1,t0,t1,slot,color,skip=''):
    """Block in a wall frame whose bottom and top may slope along x. skip: of 'd u f b l r'."""
    P=lambda x,y,z:(x,y,z)
    F=dict(f=[P(x0,y0,b0),P(x1,y0,b1),P(x1,y0,t1),P(x0,y0,t0)],b=[P(x1,y1,b1),P(x0,y1,b0),P(x0,y1,t0),P(x1,y1,t1)],
           u=[P(x0,y0,t0),P(x1,y0,t1),P(x1,y1,t1),P(x0,y1,t0)],d=[P(x0,y1,b0),P(x1,y1,b1),P(x1,y0,b1),P(x0,y0,b0)],
           l=[P(x0,y1,b0),P(x0,y0,b0),P(x0,y0,t0),P(x0,y1,t0)],r=[P(x1,y0,b1),P(x1,y1,b1),P(x1,y1,t1),P(x1,y0,t1)])
    for k,p in F.items():
        if k not in skip:f.poly(p,slot,color)

def parapet(m,p0,p1,bottom,segs,lod,th=.34,color=BR,cope=CO,lift=0.):
    """Brick parapet standing on the wall p0->p1 (outside on the right). bottom(u,v): where the wall below ends.
    segs: [(x0,x1,z0,z1)] the top along the wall."""
    L=math.dist(p0,p1)
    def fn(f,_):
        for i,(a,b,za,zb) in enumerate(segs):
            h=lambda x:bottom(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)-.021
            za+=lift;zb+=lift
            prism(f,a,b,0,th,h(a),h(b),za,zb,'brick',color,'du' if not lod else 'd')
            if lod:continue
            prism(f,a,b,-.06,th+.05,za,zb,za+.11,zb+.11,'metal',cope)
    face(m,p0,p1,fn)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground_(R)
    pT=(-.04,0,6.72);pG1=(.027,0,5.96);pG2=(-.048,0,6.11);pE=(-.085,0,6.185);pA=(.035,0,4.72)
    zT=lambda u,v:pT[0]*u+pT[2];zG=lambda u,v:min(pG1[0]*u+pG1[2],pG2[0]*u+pG2[2]);zE=lambda u,v:pE[0]*u+pE[2];zA=lambda u,v:pA[0]*u+pA[2]
    H=lambda c,s='roof_membrane':dict(slot=s,color=c,trim=CO,thick=0)
    PA=[(-23,-22.22),(-12.8,-22.22),(-12.8,-19.18),(-13.34,-19.18),(-13.34,-12.36),(-23,-12.36)]
    tall=Body((-13.34,-3.5,-19.18,12.2),[pT],**H(WHITE_R))
    gar=Body([(-13.34,12.2),(-3.5,12.2),(-3.5,-19.18),(7.81,-19.18),(7.81,21.33),(-13.34,21.33)],[pG1,pG2],**H(WHITE_R))
    east=Body((7.81,19.86,-16.63,20.2),[pE],**H(DARK_R,'roof_seam'))
    anx=Body(PA,[pA],**H(DARK_R));wing=Body((-18.52,-13.34,-12.36,11.93),[(0,0,4.2)],**H(DARK_R))
    Z=tile(R,[('annex',PA,0,dict(bodies=[anx])),('wing',(-18.52,-13.34,-12.36,11.93),0,dict(bodies=[wing])),('tall',(-13.34,-3.5,-19.18,12.2),0,dict(bodies=[tall])),
        ('north',(-13.34,-3.5,12.2,21.36),0,dict(bodies=[gar])),('garage',(-3.5,7.81,-19.18,21.36),0,dict(bodies=[gar])),('metal',(7.81,19.9,-16.63,20.25),0,dict(bodies=[east]))],
        ('rest',0,dict(open=True,bodies=[gar])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda t,w:lo+w/2+.12<t<hi-w/2-.12
        def win(t,w,z0,z1,v=2,h=3,k=0,**kw):
            if inside(t,w):o.append(shop(X(t),w,z0,z1,v,h,FR,glass=GL[k%5],depth=.16,**kw))
        def dr(t,w,z0,h,leaf,glass=False,**kw):
            if inside(t,w):o.append(door(X(t),z0,w,h,leaf,FR,glass,**kw))
        metal=n=='metal'
        if n=='annex':
            if s=='S':
                for i,t in enumerate((-21.0,-18.0,-15.0)):win(t,1.15,.95,2.7,k=i)
            elif s=='W':
                for i,t in enumerate((-20.3,-17.3,-14.3)):win(t,1.1,.95,2.7,k=i+2)
            elif s=='N':win(-20.8,1.0,1.0,2.5,k=1)
            elif s=='E' and L>2:dr(-20.75,1.0,.06,2.15,RED,True,nostep=True);win(-20.75,.9,2.34,2.85,1,0,k=2)
        elif n=='wing':
            if s=='W':
                for i,t in enumerate((-8.4,-3.4,1.8,7.0)):win(t,1.1,.95,2.6,1,2,k=i)
            elif s=='N':dr(-15.9,.95,.08,2.15,'#6f5a50')
        elif n=='tall':
            if s=='W':
                for i,t in enumerate((.3,-2.85,-5.9,-8.95,-11.9,-14.7,-17.4)):win(t,1.0,4.85,6.5,2,3,k=i)
            elif s=='S' and L>5:
                for i,t in enumerate((-11.75,-10.25,-7.7,-5.3)):win(t,1.1 if i<2 else 1.2,4.6,6.5,2,3,k=i)
                for i,t in enumerate((-11.75,-10.25)):win(t,1.1,1.75,3.55,2,3,k=i+2)
                win(-5.35,1.55,1.75,3.7,2,3,k=4)
                dr(-8.0,1.05,.85,2.15,RED,True,nostep=True);win(-8.0,1.05,3.02,3.5,0,0,k=3)
                for t in (-11.3,-5.5):win(t,1.4,.16,.6,3,0,k=1)
        elif n=='north':
            if s=='N':
                for i,t in enumerate((-11.2,-8.0,-5.3)):win(t,1.2,1.2,3.0,k=i+1)
        elif n=='garage':
            if s=='S':
                win(-1.55,1.35,3.75,5.0,2,1,k=1);win(-1.55,1.7,1.25,2.65,3,1,k=2);dr(.55,.95,.06,2.15,RED,True,nostep=True)
                if inside(4.55,4.0):o.append(roll(X(4.55),4.0,-.08,4.75,'#d9dad6',9,5))
            elif s=='N':
                if inside(2.6,3.8):o.append(roll(X(2.6),3.8,-.14,4.2,'#cfd0ca',8,5))
                dr(-1.5,.95,.06,2.15,'#6f5a50');win(5.9,1.2,1.3,2.8,k=2)
        elif metal:
            if s=='E' and L>20:
                for t in (-12.9,-5.6,1.7,9.0,16.3):
                    if inside(t,4.4):o.append(roll(X(t),4.4,-.2,3.8,MDOOR,8))
            elif s=='S':win(10.6,.9,1.3,2.3,1,0,k=1);dr(16.5,.95,.06,2.15,'#d5d2c6')
            elif s=='N':win(17.0,.9,1.3,2.3,1,0,k=3);dr(11.0,.95,.06,2.15,'#d5d2c6')
        def dress(f,L,o):
            if lod:return
            ws=[w for w in o if not w.get('door')]
            if metal:
                joints(f,o,.34,max(0,at(f.low,L/2)),min(at(f.top,0),at(f.top,L,False))-.02,'#a8946f',.035)
                splash(f,o,RUST,'metal_panel',.16)
                for k,(t,w) in enumerate(((.04,.9),(.3,.4),(.62,.3),(.97,1.1))):
                    x=t*L;x0,x1=max(.1,x-w/2),min(L-.1,x+w/2)
                    for c0,c1 in free(f,o,x0,x1,1.0,at(f.top,x)-.2):
                        if c1-c0>.27:streaks(f,c0,c1,min(at(f.top,c0),at(f.top,c1,False))-.2,'#b89060','metal_panel',k+2,max(1,int((c1-c0)/.27)),.009)
                ta,tb=at(f.top,0),at(f.top,L,False);f.poly([(0,-.012,ta-.2),(L,-.012,tb-.2),(L,-.012,tb-.05),(0,-.012,ta-.05)],'metal_panel','#9c7047')
                for w in o:
                    if w.get('roll'):
                        x0,x1=w['x0'],w['x1']
                        for x,y in ((x0-.14,x0),(x1,x1+.14)):bx(f,x,y,0,.06,0,w['z1'],'#8f8b80','metal','b')
                        bx(f,x0-.14,x1+.14,0,.07,w['z1']+.004,w['z1']+.13,'#7d6a52','metal','b')
                        if s=='E':
                            c=(x0+x1)/2
                            for d in (-.85,.85):bx(f,c+d-.36,c+d+.36,-.155,-.135,1.62,1.9,'#1c1f22','metal','b')
                            T=[x0+.012+(x1-x0-.024)*k/12 for k in range(13)];H=[.1+.025*math.sin(k*1.1+x0) for k in range(13)]
                            for k in range(12):f.poly([(T[k],.14,-.2),(T[k+1],.14,-.2),(T[k+1],.14,H[k+1]),(T[k],.14,H[k])],'metal_panel','#c9bfaa')
                    else:casing(f,w,'#8f8b80',.07,.03)
                return
            splash(f,o,BR2,'brick',.3)
            for w in ws:
                if w['z0']<.7:continue
                bx(f,w['x0']-.09,w['x1']+.09,0,.08,w['z0']-.14,w['z0']-.001,SILL,'concrete','b')
                if not(n=='annex' and s=='E'):bx(f,w['x0']-.08,w['x1']+.08,0,.025,w['z1']+.02,w['z1']+.26,BR2,'brick','b')
            for w in o:
                if w.get('door') and not w.get('roll'):bx(f,w['x0']-.1,w['x1']+.1,0,.05,w['z1']+.004,w['z1']+.14,FR if n!='tall' else RED,'wood','b')
            if n=='wing':
                bx(f,0,L,0,.09,3.92,4.14,'#34373a','metal','b')
                if s=='W':
                    for t in (-10.6,-.8,4.4,10.6):spout(f,X(t),3.92,FR)
                    meter(f,X(-6.0),n=2);streaks(f,X(1.8)-.5,X(1.8)+.5,.9,BR,'brick',3,3)
                if s=='N':lamp(f,X(-15.9)+.85,2.2)
            if n=='tall' and s=='S' and L>5:
                for z0,z1 in ((1.47,1.6),(4.32,4.45)):band(f,o,z0,z1,SILL,.05,'concrete')
                for t,w in ((-12.95,.5),(-9.2,.55),(-3.85,.55)):
                    if lo<t-w/2:piers(f,o,[X(t)],w,-.3,6.9,BR2,.11)
                awning(f,X(-12.45),X(-9.55),3.98,.34,.22,'#7e3b37')
                bx(f,X(-9.05)-.34,X(-9.05)+.34,.11,.16,1.72,2.04,'#2f6b47','metal','b')
                letters_at(f,'OFFICE',X(-9.05),1.79,.16,.16,CO)
                bx(f,X(-9.05)-.3,X(-9.05)+.3,.11,.14,2.35,2.75,CO,'paint','b')
                for i,t in enumerate(('OFFICE HOURS','MON - FRI')):letters_at(f,t,X(-9.05),2.6-i*.14,.065,.142,'#2c2e30')
                lamp(f,X(-6.9),2.5)
                for t in (-11.6,-12.0,-11.8):f.tube((X(-6.6)+(t+11.8)*.5,-.07,.0),(X(-6.6)+(t+11.8)*.5,-.07,.8),.025,n=5,slot='metal',color='#8b9092',caps=False)
                bx(f,X(-6.6)-.3,X(-6.6)+.3,0,.14,.8,1.02,'#8f9492','metal','b')
            if n=='garage' and s=='S':
                w=[w for w in o if w.get('roll')]
                if w:
                    x0,x1,z1=w[0]['x0'],w[0]['x1'],w[0]['z1']
                    for x,y in ((x0-.2,x0),(x1,x1+.2)):bx(f,x,y,0,.07,0,z1,FR,'metal','b')
                    bx(f,x0-.2,x1+.2,0,.08,z1+.004,z1+.22,FR,'metal','b')
                    for t in (x0-.5,x1+.5):bollard(f,t,.45)
                awning(f,X(-2.5),X(-.6),3.05,.6,.35,'#3d6b55')
                piers(f,o,[X(7.45)],.7,-.3,5.55,BR2,.12);piers(f,o,[X(-3.15)],.6,-.3,5.5,BR2,.1)
                lamp(f,X(1.45),2.4);spout(f,X(7.0),5.5,'#c9c8c2')
            if n=='annex':
                if s=='S':
                    for t in (-22.75,-16.55,-13.15):piers(f,o,[X(t)],.5,-.3,4.0,BR2,.11)
                    spout(f,X(-19.5),3.8,FR);streaks(f,X(-18)-.5,X(-18)+.5,.8,BR,'brick',5,3)
                elif s=='W':
                    for t in (-21.9,-18.8,-15.8,-12.8):piers(f,o,[X(t)],.45,-.3,3.8,BR2,.09)
                    spout(f,X(-21.4),3.7,FR)
                elif s=='E' and L>2:
                    d=[w for w in o if w.get('door')]
                    if d:
                        c=(d[0]['x0']+d[0]['x1'])/2
                        bx(f,c-.36,c+.36,-.08,-.06,.82,1.82,'#1d1f21','paint','b')
                        for i,(t,h) in enumerate((('Public Works',.09),('Office',.11),('Mon - Fri',.07))):letters_at(f,t,c,1.62-i*.24,h,-.055,CO)
                        lamp(f,c+1.0,2.1)
                        bx(f,c-.75,c+.75,0,.9,-.5,.05,'#a5a197','concrete','bd')
            if n=='north' and s=='W':
                for t in (t for t in (14.0,16.75,19.5) if lo<t<hi):niche(f,X(t),1.7,1.0,4.3,BR2,.06,.16)
                spout(f,X(21.0),5.4,FR)
            if n=='garage' and s=='N':
                lamp(f,X(-1.5)+.85,2.3);gas(f,X(.3));spout(f,X(7.4),5.5,'#c9c8c2')
            if n=='tall' and s=='W':
                for t in (t for t in (10.2,6.85,3.6) if lo<t<hi):niche(f,X(t),1.6,4.75,6.55,BR2,.05,.14)
        return dict(color=MET if metal else BR,slot='metal_panel' if metal else 'brick',ops=o,extra=dress)

    def letters_at(f,t,x,z,h,d,color):
        letters(f,t,x,-d,z,h,0.,.012,'paint',color,'sans',lod)

    B=stand(m,Z,lod,-.9,look,g=g)

    # ---- parapets with their white copings (all heights from the scan and the photographs)
    flat_=lambda x0,x1,z:(x0,x1,z,z)
    # office gable, south: x = u+13.34
    parapet(m,(-13.34,-19.18),(-3.5,-19.18),zT,[flat_(0,.65,8.22),(.65,2.5,7.85,8.22),(2.5,3.3,8.55,8.62),flat_(3.3,5.6,8.88),(5.6,6.4,8.62,8.55),(6.4,9.2,8.22,7.85),flat_(9.2,9.84,8.15)],lod,lift=0.)
    # garage gable, south: x = u+3.5
    parapet(m,(-3.5,-19.18),(7.81,-19.18),zG,[(.0,3.6,6.45,6.85),flat_(3.6,7.2,7.25),(7.2,10.6,6.85,6.45),flat_(10.6,11.31,6.85)],lod,lift=.013)
    # west wall of the barn: x = 12.2-v
    parapet(m,(-13.34,11.86),(-13.34,-18.84),zT,[flat_(0,22.4,7.88),flat_(22.4,23.0,8.25),(23.0,25.2,7.95,8.45),flat_(25.2,27.4,8.82),(27.4,29.6,8.45,7.95),flat_(29.6,30.7,8.0)],lod,lift=-.011)
    parapet(m,(-3.5,12.2),(-13.34,12.2),zT,[flat_(0,9.84,7.66)],lod,lift=.02)
    parapet(m,(-3.5,-18.84),(-3.5,11.86),zT,[flat_(0,30.7,7.02)],lod,th=.25,lift=.0)
    # north wall
    parapet(m,(7.81,21.33),(-13.34,21.33),zG,[(0,5.8,6.0,6.55),flat_(5.8,9.0,6.6),(9.0,21.15,6.5,5.95)],lod,lift=.0)
    parapet(m,(-13.34,20.99),(-13.34,12.54),zG,[flat_(0,8.45,5.9)],lod,lift=.01)
    parapet(m,(7.81,-18.84),(7.81,20.99),zG,[flat_(0,39.83,5.93)],lod,th=.22,lift=-.014)
    # low offices
    parapet(m,(-23,-22.22),(-12.8,-22.22),zA,[flat_(0,.55,4.62),flat_(.55,3.6,4.35),flat_(3.6,6.0,4.62),flat_(6.0,6.6,5.3),(6.6,8.2,4.95,5.05),flat_(8.2,10.2,5.25)],lod)
    parapet(m,(-23,-12.7),(-23,-21.88),zA,[flat_(0,9.18,4.4)],lod,lift=.012)
    parapet(m,(-12.8,-21.88),(-12.8,-19.18),zA,[flat_(0,2.7,5.05)],lod,lift=-.012)
    parapet(m,(-18.5,-12.36),(-23,-12.36),zA,[flat_(0,4.5,4.35)],lod,th=.3,lift=-.02)

    # ---- piers that run up into the parapets
    def pier(p,axis,z0,z1,w=.55,d=.1):
        u,v=p;hw=w/2
        x0,x1,y0,y1={'W':(u-d,u,v-hw,v+hw),'S':(u-hw,u+hw,v-d,v)}[axis]
        m.box(x0,x1,y0,y1,z0,z1,'brick',BR2,'du')
        if not lod:m.box(x0-.05,x1+.05,y0-.05,y1+.05,z1,z1+.12,'metal',CO,'')
    for v in (12.0,8.5,5.2,1.9):pier((-13.34,v),'W',4.2,8.02,.6,.12)
    for v in (-1.3,-4.4,-7.4,-10.5):pier((-13.34,v),'W',4.2,7.6 if not lod else 7.6,.45,.09)
    pier((-13.34,-10.85),'W',4.2,8.42,.5,.14);pier((-13.34,-18.93),'W',4.25,8.3,.5,.13)
    pier((-12.95,-19.18),'S',6.9,8.34,.5,.11);pier((-3.85,-19.18),'S',6.9,8.27,.55,.11)
    pier((-3.15,-19.18),'S',5.5,6.82,.6,.1);pier((7.45,-19.18),'S',5.55,7.05,.7,.12)
    pier((-22.75,-22.22),'S',4.0,4.82,.5,.11);pier((-16.55,-22.22),'S',4.0,5.45,.5,.11);pier((-13.15,-22.22),'S',4.0,5.42,.5,.11)

    # ---- roof things
    m.box(-5.6,-3.8,-9.9,-8.4,zT(-4.7,0)-.1,9.0,'metal_panel','#8f928f','d')
    for u,v,h in ((-7,6,.35),(-7,9,.35),(-10,-2,.4),(-6,-12,.35),(2,10,.45),(2,2,.45),(1,-9,.45),(3,15,.4),(-10,16,.4),(12,-10,.5),(12,3,.5),(12,13,.5)):
        z=max(height(B,u,v),0);m.tube((u,v,z-.1),(u,v,z+h),.16,n=8,slot='metal',color='#c3c5c2')
        if not lod:m.tube((u,v,z+h),(u,v,z+h+.1),.26,.14,8,'metal','#9b9e9b')
    # black screen and hood on the low office roof
    m.box(-17.9,-15.0,-14.6,-14.45,zA(-16,0)-.1,5.15,'metal_panel','#24262a','d')
    unit(m,-16.4,-16.3,zA(-16.4,0)-.06,1.6,1.1,.8,lod)
    m.box(-7.6,-6.4,1.0,2.2,zT(-7,0)-.1,7.35,'metal','#70736f','d')
    # radio mast on the roof
    cu,cv,top=-2.2,-4.8,16.6;z0=zG(cu,0)-.1
    if lod:m.tube((cu,cv,z0),(cu,cv,top),.12,.06,3,'metal','#a9adab')
    else:
        P=[(cu+.3*math.cos(a),cv+.3*math.sin(a)) for a in (math.pi/2,math.pi*7/6,math.pi*11/6)]
        for x,y in P:m.tube((x,y,z0),(x,y,top),.028,n=4,slot='metal',color='#a9adab',caps=False)
        k=0;z=z0+.3
        while z<top-.6:
            for i in range(3):m.tube((*P[i],z),(*P[(i+1)%3],z+.6 if k%2 else z),.012,n=3,slot='metal',color='#9a9e9c',caps=False)
            z+=.7;k+=1
        m.tube((cu,cv,top-.2),(cu,cv,top+1.2),.02,n=4,slot='metal',color='#a9adab')
        for u,v in ((5.5,-4.8),(-5.9,1.4),(-2.6,-13.5)):m.tube((cu,cv,13.5),(u,v,height(B,u,v)+.02),.008,n=3,slot='metal',color='#6d7072',caps=False)

    # ---- solar panels on the metal wing
    def pz(u,d=.14):return zE(u,0)+d
    U0,U1,V0,V1=8.4,19.45,-15.9,19.5
    def pane(u0,u1,v0,v1,d,c,s):m.poly([(u0,v0,pz(u0,d)),(u1,v0,pz(u1,d)),(u1,v1,pz(u1,d)),(u0,v1,pz(u0,d))],s,c)
    if lod:pane(U0,U1,V0,V1,.14,'#2a333e','metal')
    else:
        nu,nv=8,21;du,dv=(U1-U0)/nu,(V1-V0)/nv
        for i in range(nu):
            for j in range(nv):pane(U0+i*du+.035,U0+(i+1)*du-.035,V0+j*dv+.035,V0+(j+1)*dv-.035,.14,('#27313d','#2c3743','#243039')[(i*3+j)%3],'metal')
        pane(U0,U1,V0,V1,.115,'#8d9296','metal')
        for a,c in (((U0,V0),(U1,V0)),((U1,V0),(U1,V1)),((U1,V1),(U0,V1)),((U0,V1),(U0,V0))):
            m.poly([(*a,pz(a[0],0)),(*c,pz(c[0],0)),(*c,pz(c[0],.115)),(*a,pz(a[0],.115))],'metal','#5d6164')

    # ---- edges of the metal wing: eave gutter, rake trim
    ze=zE(19.86,0)
    m.box(19.87,20.05,-16.68,20.25,ze-.14,ze+.02,'metal','#d4d3cc','')
    for v,o_ in ((-16.63,-1),(20.2,1)):
        face(m,(7.81,v) if o_<0 else (19.86,v),(19.86,v) if o_<0 else (7.81,v),lambda f,L:prism(f,-.03,L+.03,-.05,.12,
            (zE(7.81,0) if o_<0 else ze)-.1,(ze if o_<0 else zE(7.81,0))-.1,(zE(7.81,0) if o_<0 else ze)+.04,(ze if o_<0 else zE(7.81,0))+.04,'metal','#d4d3cc'))
    if not lod:
        for v in (-16.3,-9.25,-1.95,5.35,12.65,19.85):
            z=g(19.86,v);m.tube((19.95,v,z+.15),(19.95,v,ze-.1),.05,n=6,slot='metal',color='#d9d8d0',caps=False)
        for v in (-12.9,-5.6,1.7,9.0,16.3):
            m.box(19.86,20.12,v-2.75,v-2.45,4.0,4.18,'metal',IRONW,'l')
    # ---- front steps of the office, with brick cheeks
    face(m,(-8.75,-19.18),(-7.25,-19.18),lambda f,L:(bx(f,0,L,0,.75,-.5,.835,'#a5a197','concrete','bd'),stair(f,L/2,L,.85,g(-8,-19.2),.75,False,'#a5a197',.3)))
    for u in (-8.98,-7.02):
        m.box(u-.22,u+.22,-20.9,-19.19,-.5,.95,'brick',BR,'du');m.box(u-.28,u+.28,-20.96,-19.19,.95,1.08,'concrete',SILL,'')
    # weathered brick under the copings
    if not lod:
        for k,(u,z) in enumerate(((-11.2,7.75),(-9.0,8.1),(-6.3,7.7),(.2,6.3),(3.8,6.5))):
            face(m,(u,-19.18),(u+1.3,-19.18),lambda f,L,k=k,z=z:streaks(f,0,L,z,BR,'brick',k+2,4,.008) if z>6.0 else None)

draw.angle=A
build=turned(draw)
