"""Campus Plaza, the Stop & Shop plaza on Russell Street (Route 9), Hadley (ma-114506_902252). Replaces its box in route9_boxes.py.
Every main feature with its source: records/facts/route9-campus-plaza.json.

MEASURED  state laser scan of spring 2024 (USGS MA_Western_1_B24, tile 18TYM702692), heights above the median ground (the drive in front
          falls from +1.3 at the east end to -.4 at the west end): west box 5.87, flat, no parapet, with a bay 15 m wide standing 2.7 m
          forward; food store 6.2 to 6.5 with a higher strip 7.35 to 8.0 round its west and front; two pyramid roofs cut off flat at the
          back, eaves 8.3 and 8.8, tops 10.1 and 10.9, slope .33; long signboard between them, top 9.5; low roofs 3.87 beside them;
          bowed canopy 4.0 under the eastern one; east shops 5.9 with separate signboards 7.0; next part 6.75 with a rear storey 8.7
          and a front board 7.1 standing 2.9 m before the shops; end shop 6.77, front board 8.35; back rooms 3.5, 5.0 and 5.3.
SEEN      state aerial pictures 2014, 2019, 2021, 2023, 2025: copper-coloured roofs of the two pyramids, white roof on the two west parts
          (dark until 2014), grey-brown roof on the east shops, dark low roofs, white tops of the signboards, roof units, dock on the
          north-west corner with four slanting bays.
READ      the names: T.J. Maxx in the west box and Stop & Shop between the pyramids (OpenStreetMap, src/map.json; broker's page).
INFERRED  covered walk behind the front edge of the east shops (the kerb runs right along the roof edge); doors under the pyramids and in
          the forward bay; the lettering on the long signboard and on the forward bay.
OPEN      boards without a known shop have the colour of the wall and no letters. Liquors 44 is in the plaza too, its place is not known.
GUESSED   wall colours and materials, shop windows, posts, doors at the back. No public picture of the front was found.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign
NAME='cloud_campus_plaza';IDS=['ma-114506_902252'];A=8.87

CR='#cfc5ae';CR2='#bdb298';BLK='#a79c86';WHT='#e6e3da';WHT2='#d3cfc3';COP='#e8b67c';COP2='#a86c48';MEM='#dcdbd5';TAR='#7d776d';LOW='#57534e'
GLS='#33413f';STL='#8b8f8e';DK='#3b3d3e';FOOT=-1.9
def gz(u):                                            # drive along the front, from the scan
    P=[(-146,-.4),(-122,-.25),(-104,.02),(-85,.12),(-30,.18),(5,.2),(18,.42),(30,.72),(60,.78),(90,.9),(110,1.08),(132,1.2),(146,1.5)]
    for (a,p),(b,q_) in zip(P,P[1:]):
        if u<=b:return p+(q_-p)*max(0,(u-a)/(b-a))
    return P[-1][1]
hi=lambda u,v:7.23-.0795*(v+17.4) if v<-17.4 else 7.4+.0135*max(0,v-3)+.012*max(0,3-v)     # higher strip
low=lambda u,v:6.47-.0055*(v+17.4)

WEST=[(-144.5,-30.1),(-122.5,-30.1),(-122.5,-32.6),(-107.3,-32.6),(-107.3,-30),(-83,-30),(-83,8.3),(-138.6,8.4),(-144.5,6.2)]
SHOPS=[(26.3,-17.6),(92.9,-17.6),(92.9,-17.3),(86.3,-17.3),(86.3,30),(62,30),(62,16.2),(26.3,16.2)]
ROOMS=[('N',-61.7,-48.8,33.6,36.8,4.98),('N',-48.8,-42.3,33.6,39,5.0),('N',-23.6,-14,33.6,37.8,3.5),('N',-14,-8,33.6,39,3.6),('N',10.3,15,33.6,41.6,5.05),
       ('N',15,25.9,33.6,38.1,3.48),('N',57,61.8,16.2,23.5,5.32),('N',86.5,92.8,27.1,29.6,4.32)]

def glass(c,w,z0,z1,n=2,h=0,**k):return W(c,w,z0,z1,bars=(n-1,h),head=None,sill=False,frame=STL,glass=GLS,depth=.12,**k)
def edge(m,p0,p1,top,color,lod,ops=(),slot='stucco',foot=FOOT,base=True,cope=WHT2,extra=None,over=.05):
    """One wall with its windows, base course and metal edge."""
    def fn(f,L):
        O=ops(L) if callable(ops) else list(ops);wall(f,L,foot,top,color,O,lod,slot)
        if lod:return
        t=0
        for a,b in [*sorted((o['x0'],o['x1']) for o in O if o['z0']<gz(p0[0])+.7),(L,L)]:
            if a-t>.05 and base and foot<0:bx(f,t,a,0,.042,foot,(gz(p0[0])+gz(p1[0]))/2+.65 if p0[1]<0 else .5,BLK,'block','bd')
            t=max(t,b)
        if cope:bx(f,0,L,0,over,top-.2,top,cope,'metal','b')
        if extra:extra(f,L)
    face(m,p0,p1,fn)
def flat(m,P,z,color=MEM,slot='roof_membrane'):m.poly([(u,v,z(u,v) if callable(z) else z) for u,v in P],slot,color)
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def back(f,x,z,dock=False):
    """A steel door, or a dock door with its rubber frame."""
    if dock:
        q(f,x-1.3,x+1.3,z+.1,z+2.9,.03,'#b9bab3','metal_panel')
        for s in (-1,1):bx(f,x+s*1.5-.2,x+s*1.5+.2,0,.3,z-.2,z+2.9,'#2a2c2b','metal','bd')
        bx(f,x-1.7,x+1.7,0,.3,z+2.9,z+3.3,'#2a2c2b','metal','b')
    else:
        bx(f,x-.6,x+.6,0,.05,z,z+2.22,'#6f7371','metal','bd');q(f,x-.5,x+.5,z+.04,z+2.12,.06,'#9b9d97','metal');bx(f,x-.25,x+.25,0,.2,z+2.65,z+2.87,DK,'metal','b')
def rtu(m,u,v,z,lod,s=1.0,h=1.45):
    m.box(u-.8*s,u+.8*s,v-1.4*s,v+1.4*s,z,z+h,'metal_panel','#a3a6a1','d')
    if lod:return
    m.box(u-.8*s,u+.8*s,v-2.0*s,v-1.4*s,z+.4,z+h-.2,'metal','#878b87','b');m.tube((u,v+.55*s,z+h),(u,v+.55*s,z+h+.12),.42*s,n=8,slot='metal',color='#5d6260')
    m.box(u+.8*s,u+.8*s+.03,v-1.1*s,v+1.0*s,z+.35,z+h-.3,'metal','#777c79','l')

def west(m,lod):
    P=WEST;n=len(P)
    def shop(L,p0):
        X=lambda u:u-p0[0];g=gz(-115)
        if L>15 and p0[1]<-32:return [glass(X(-119.6),3.6,g+.55,g+3.0),W(X(-116.4),2.3,g+.02,g+2.9,bars=(1,1),head=None,sill=False,frame=STL,glass=GLS,depth=.5),
            W(X(-113.4),2.3,g+.02,g+2.9,bars=(1,1),head=None,sill=False,frame=STL,glass=GLS,depth=.5),glass(X(-110.2),3.6,g+.55,g+3.0)]
        if p0[1]==-30.1:return [glass(X(u),4.2,.45,2.7,3) for u in (-140,-133.5,-127)]
        return [glass(X(u),4.2,.75,3.0,3) for u in (-102.5,-96,-89.5)]
    for i in range(n):
        p0,p1=P[i],P[(i+1)%n];ext=None;o=()
        if i in(0,2,4):o=lambda L,p0=p0:shop(L,p0)
        if i==5:p0=(-83,-27.5)
        if i==2:
            def ext(f,L):
                bx(f,0,L,0,.12,3.35,3.6,WHT,'stucco','b');bx(f,2.3,L-2.3,0,.16,3.95,5.4,WHT,'paint','b')
        elif i in(0,4):ext=lambda f,L:bx(f,0,L,0,.06,3.35,3.55,WHT2,'stucco','b')
        elif i==6:
            def ext(f,L):
                for x in (3,19,37,52):back(f,x,-.65)
                back(f,28,-.65,True)
        if i==5:continue                                                       # the food store's wall stands here
        edge(m,p0,p1,5.92,CR if i<5 else CR2,lod,o,'stucco' if i<5 else 'block',extra=ext)
    flat(m,P,5.9);sign(m,'T.J.MAXX',-114.9,-32.76,4.2,.95,0,.12,'paint','#a3263a',lod=lod)
    for u,v in ((-126.3,-4.0),(-99,-3.5),(-126.2,-17.3),(-99,-17.2),(-84.6,-15.0),(-135,-17.6),(-140.4,-15.2)):rtu(m,u,v,5.9,lod,1.0 if u>-130 else .75)
    m.box(-146.2,-144.5,-2.5,5.5,FOOT,2.6,'block',CR2,'dr')

def pyramid(m,u0,u1,vf,vb,ze,sl,lod):
    """Copper roof with three slopes, cut off upright at the back; soffit, gutter and seams."""
    c=(u0+u1)/2;h=(u1-u0)/2;zt=ze+sl*h;va=vf+h;d=min(vb,va)
    F,B=(u0,vf,ze),(u1,vf,ze);top=(c,va,zt)
    if vb<=va:                                                                 # the ridge never forms: the back cuts the front slope
        zb=ze+sl*(vb-vf);a,b=(u0+(vb-vf),vb,zb),(u1-(vb-vf),vb,zb)
        m.poly([F,B,b,a],'roof_seam',COP);m.poly([(u0,vb,ze),F,a],'roof_seam',shade(COP,.93));m.poly([B,(u1,vb,ze),b],'roof_seam',shade(COP,.93));m.poly([(u1,vb,ze),(u0,vb,ze),a,b],'stucco',CR2)
    else:
        r=(c,vb,zt);m.poly([F,B,top],'roof_seam',COP);m.poly([(u0,vb,ze),F,top,r],'roof_seam',shade(COP,.93));m.poly([B,(u1,vb,ze),r,top],'roof_seam',shade(COP,.93))
        m.poly([(u1,vb,ze),(u0,vb,ze),r],'stucco',CR2)
    if lod:return
    for k in range(1,int((u1-u0)/.62)):
        u=u0+k*.62;t=min(h-abs(u-c),d-vf)
        if t>.3:m.poly([(u-.025,vf+.03,ze+.045),(u+.025,vf+.03,ze+.045),(u+.025,vf+t,ze+sl*t+.045),(u-.025,vf+t,ze+sl*t+.045)],'metal',shade(COP,1.12))
    v=vf+.62
    while v<vb-.2:
        t=min(v-vf,h)
        for s,e in ((1,u0),(-1,u1)):
            Q=[(e+s*.03,v+.025,ze+.045),(e+s*.03,v-.025,ze+.045),(e+s*t,v-.025,ze+sl*t+.045),(e+s*t,v+.025,ze+sl*t+.045)];m.poly(Q if s>0 else Q[::-1],'metal',shade(COP,1.05))
        v+=.62

def porch(m,u0,u1,vf,vw,ze,sl,vb,lod,bow):
    """Square entrance block under a pyramid: two corner piers, tall opening, glass doors set back, canopy, blank sign field."""
    e=.45;a,b=u0+e,u1-e;c=(u0+u1)/2;f0=vf+e;g=gz(c)
    m.poly([(u0,vb,ze-.3),(u1,vb,ze-.3),(u1,vf,ze-.3),(u0,vf,ze-.3)],'paint',WHT2)
    for p,q_ in (((u0,vf),(u1,vf)),((u1,vf),(u1,vb)),((u0,vb),(u0,vf))):m.poly([(*p,ze-.3),(*q_,ze-.3),(*q_,ze),(*p,ze)],'metal',COP2)
    def fr(f,L):
        o=[W(L/2,L-4.2,g+.02,3.6,bars=(5,0),head=None,sill=False,frame=STL,glass=GLS,depth=1.5)]
        wall(f,L,FOOT,ze-.3,CR,o,lod,'stucco')
        if lod:return
        for x in (0,L-2.1):
            bx(f,x,x+2.1,0,.1,FOOT,g+.9,BLK,'block','bd');bx(f,x+.02,x+2.08,0,.07,g+.9,g+1.02,WHT2,'stone','b')
        bx(f,1.4,L-1.4,0,.14,5.2,7.2,CR,'stucco','b');bx(f,0,L,0,.09,ze-.62,ze-.32,WHT2,'stucco','b')
        for s in (-1,1):                                                       # frames of the sliding doors
            x=L/2+s*1.75
            for t in (-1.2,1.2):bx(f,x+t-.06,x+t+.06,-1.45,-1.36,g,g+2.4,DK,'metal','bd')
            bx(f,x-1.2,x+1.2,-1.45,-1.36,g+2.3,g+2.45,DK,'metal','b')
    face(m,(a,f0),(b,f0),fr)
    edge(m,(b,f0),(b,vw),ze-.3,CR,lod,cope=None);edge(m,(a,vw),(a,f0),ze-.3,CR,lod,cope=None)
    if bow:                                                                    # bowed canopy
        n=4 if lod else 12;w=(b-a)/2+.25;P=[(c+w*math.sin(t),f0-1.95*(math.cos(t)-math.cos(1.05))/(1-math.cos(1.05))) for t in [-1.05+2.1*i/n for i in range(n+1)]]
        w0=w*math.sin(1.05);P=[(c+(u-c)*w/w0,v) for u,v in P]
        m.poly([(u,v,4.02) for u,v in P],'metal',LOW);m.poly([(u,v,3.62) for u,v in P][::-1],'paint',WHT2)
        for p,q_ in zip(P,P[1:]):m.poly([(*p,3.62),(*q_,3.62),(*q_,4.02),(*p,4.02)],'metal',COP2)
    else:m.box(a-.1,b+.1,f0-1.35,f0,3.62,4.0,'metal',COP2,'b');m.poly([(a-.1,f0-1.35,4.01),(b+.1,f0-1.35,4.01),(b+.1,f0,4.01),(a-.1,f0,4.01)],'metal',LOW)

def lowroof(m,u0,u1,vf,vw,lod,ends):
    """Low dark roof on posts before the food store's front wall (3.87 m)."""
    m.box(u0,u1,vf,vw,3.45,3.87,'metal',WHT2,'bu');flat(m,rect(u0,u1,vf,vw),3.88,LOW)
    n=max(2,round((u1-u0)/6.6))
    for i in range(n+1):
        u=u0+.3+(u1-u0-.6)*i/n;g=gz(u);m.box(u-.22,u+.22,vf+.12,vf+.56,FOOT,3.45,'stucco',CR,'du')
        if not lod:m.box(u-.3,u+.3,vf+.04,vf+.64,FOOT,g+.85,'block',BLK,'d')

def store(m,lod):
    # front wall of the food store, behind the low roofs, and the long signboard
    vw=-27.4;zt=hi(0,vw)+.05
    def front(L):
        X=lambda u:u+83;o=[]
        for u in range(9):o.append(glass(X(-79.5+u*3.55),3.1,.85,3.1,2))
        o+=[glass(X(u),3.2,1.15,3.15,2) for u in (15.6,19.3,23.0)];return o
    edge(m,(-83,vw),(26.3,vw),zt,CR,lod,front)
    a,b,f0=-33.8,-3.4,-31.1
    def board(f,L):
        o=[] if lod else [glass(x,3.3,.95,3.2,2) for x in bays(L,8,.4)]
        wall(f,L,FOOT,9.5,CR,o,lod,'stucco')
        if lod:return
        bx(f,0,L,0,.05,FOOT,.75,BLK,'block','bd');bx(f,0,L,0,.12,3.5,3.75,WHT2,'stucco','b');bx(f,0,L,0,.12,9.2,9.5,WHT2,'metal','b')
        bx(f,1.2,L-1.2,0,.07,4.5,8.7,WHT,'paint','b')
    face(m,(a,f0),(b,f0),board);sign(m,'STOP & SHOP',(a+b)/2,f0-.07,5.7,1.55,0,.16,'paint','#5a2a63',lod=lod)
    edge(m,(b,f0),(b,vw),zt,CR,lod,cope=None);edge(m,(a,vw),(a,f0),zt,CR,lod,cope=None)
    flat(m,rect(a,b,f0,-29.6),9.5,WHT)
    m.poly([(a,-29.6,9.5),(b,-29.6,9.5),(b,-28.0,7.95),(a,-28.0,7.95)],'roof_membrane',MEM)
    for u,s in ((a,-1),(b,1)):                                                 # ends of the board's sloping back
        P=[(u,f0,zt),(u,-28.13,zt),(u,-29.6,9.5),(u,f0,9.5)];m.poly(P if s>0 else P[::-1],'stucco',CR)
    lowroof(m,-82.6,-48.4,-30.8,vw,lod,0);lowroof(m,11.6,26.6,-29.9,vw,lod,0);m.box(-36.4,a,-30.9,vw,3.5,3.9,'metal',WHT2,'r')
    porch(m,-48.6,-36.4,-31.1,vw,8.27,.315,-24.7,lod,False);pyramid(m,-48.6,-36.4,-31.1,-24.7,8.27,.315,lod)
    porch(m,-1.2,11.7,-29.5,vw,8.75,.335,-22.4,lod,True);pyramid(m,-1.2,11.7,-29.5,-22.4,8.75,.335,lod)
    # higher strip, its walls above the roofs around it
    U,I,E=-83,-72,26.3;V=-17.4
    edge(m,(U,33.3),(U,vw),hi(0,28)+.05,CR2,lod,slot='block',base=False);edge(m,(I,33.3),(U,33.3),hi(0,33)+.05,CR2,lod,slot='block',base=False)
    edge(m,(I,V),(I,33.3),hi(0,28)+.02,CR2,lod,slot='metal_panel',foot=6.1,cope=None);edge(m,(E,V),(I,V),hi(0,V)+.02,CR2,lod,slot='metal_panel',foot=6.3,cope=None)
    edge(m,(E,vw),(E,V),zt,CR,lod)
    flat(m,rect(U,E,vw,V),hi)
    flat(m,rect(U,I,V,3),hi);flat(m,rect(U,I,3,33.3),hi)
    flat(m,rect(I,E,V,33.6),low)
    edge(m,(E,V),(E,33.6),6.5,CR2,lod,slot='block',base=False)
    def north(f,L):
        X=lambda u:26.3-u
        for u in (-66,-30,-4,3):back(f,X(u),-.95)
        for u in (-38,-34,-27):back(f,X(u),-.95,True)
        for x in (12,33,55,80):bx(f,x-.3,x+.3,0,.22,4.7,4.95,DK,'metal','b')
    edge(m,(E,33.6),(I,33.6),6.3,CR2,lod,slot='block',base=False,extra=north)
    edge(m,(I,33.6),(I,33.3),6.3,CR2,lod,slot='block',base=False,cope=None)
    # things on the roof
    m.box(-70.2,-66.8,13.3,27.2,6.2,9.07,'metal_panel','#c9cac5','d');m.box(7.8,21,30.3,33.5,6.1,9.05,'metal_panel','#dcdcd8','d')
    for u,v,w,d,h in ((-79.3,22.4,2.6,2.8,1.7),(-75.6,21.5,2.6,5.0,1.8),(-6.5,30.4,2.4,3.8,1.75),(-2.0,30.4,2.0,3.8,1.75),(2.4,30.2,5.0,3.6,1.7)):
        z=hi(u,v) if u<-72 else 6.2;m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.5,z+h,'metal_panel','#a9aca7','d')
        if lod:continue
        for i in range(max(1,round(w/1.25))):
            for j in range(max(1,round(d/1.25))):x=u-w/2+w*(i+.5)/max(1,round(w/1.25));y=v-d/2+d*(j+.5)/max(1,round(d/1.25));m.tube((x,y,z+h),(x,y,z+h+.1),.46,n=8,slot='metal',color='#4f5452')
        for x in (u-w/2+.1,u+w/2-.1):
            for y in (v-d/2+.1,v+d/2-.1):m.box(x-.06,x+.06,y-.06,y+.06,z,z+.5,'metal',STL,'du')
    for u,v,s in ((-46,-15.2,.7),(-46.3,-19.2,.75),(-32.6,-24,.6),(-23.4,-23.8,.8),(-11.5,-23.8,.7),(4.6,-14.5,.7),(-76.3,-12.5,.6)):rtu(m,u,v,(hi if v<-17.4 or u<-72 else low)(u,v),lod,s,1.2)
    if not lod:
        for u,v in ((-79.8,-21.2),(-78.6,-21.2),(-76.9,-21.2),(-75.7,-21.2),(-75.6,-18.6),(-80,-17.5),(-28,-25.2),(-19,-25.6),(-4,-22.6),(-14.6,-17.0)):
            z=hi(u,v) if u<-72 or v<-17.4 else low(u,v);m.tube((u,v,z),(u,v,z+.45),.16,n=6,slot='metal',color='#8f9490');m.tube((u,v,z+.45),(u,v,z+.6),.28,n=6,slot='metal',color='#7e8380')
        for u,v in ((-20,10),(17,20),(18,7),(-38,29.5),(-29,31.5),(-57,29),(-55,-9)):m.tube((u,v,low(u,v)),(u,v,low(u,v)+.5),.09,n=6,slot='metal',color='#6f7371')
    # north-west dock: four slanting bays with rubber seals
    D=[(-83,20.3),(-83,32.4),(-86.9,31.3),(-85.4,28.4),(-86.8,27.4),(-85.2,24.7),(-86.1,23.6),(-84.8,20.8)]
    for i in range(1,8):
        p0,p1=D[i],D[(i+1)%8]
        def ext(f,L,i=i):
            if L>2.6 and i in (2,4,6):x=L/2;q(f,x-1.15,x+1.15,.05,2.8,.03,'#b9bab3','metal_panel');[bx(f,x+s*1.3-.15,x+s*1.3+.15,0,.25,-.2,3.1,'#2a2c2b','metal','bd') for s in (-1,1)]
        edge(m,p0,p1,3.98,CR2,lod,slot='block',base=False,extra=ext)
    flat(m,D,3.96,LOW)

def rooms(m,lod):
    for _,a,b,c,d,z in ROOMS:
        for p,q_,s in (((b,c),(b,d),'E'),((b,d),(a,d),'N'),((a,d),(a,c),'W')):
            if (b,c)==(-48.8,33.6) and s=='E':continue
            if (a,c)==(-14,33.6) and s=='W':p,q_=(a,d),(a,37.8)
            if (a,c)==(10.3,33.6) and s=='E':p,q_=(b,38.1),(b,d)
            if (a,c)==(-48.8,33.6) and s=='W':p,q_=(a,d),(a,36.8)
            zf=-1.0 if b<0 else -.4 if b<30 else .75
            def ext(f,L,s=s,zf=zf,big=z>4.5):
                if s=='N' and L>3:back(f,L/2,zf,big and L>4.4)
            edge(m,p,q_,z,CR2,lod,slot='block',base=False,extra=ext)
        flat(m,rect(a,b,c,d),z-.02,LOW if z!=5.32 else MEM)
    m.poly([(-14,33.6,3.6),(-14,37.8,3.6),(-14,37.8,3.5),(-14,33.6,3.5)],'block',CR2)

BOARDS=[(28.2,38.4),(39.0,49.2),(49.8,61.2),(75.6,86.4)]
def shops(m,lod):
    # wall line of the shops, 2.6 m behind the front edge
    def ops(u0,first,names):
        def fn(L):
            o=[]
            for a,b in names:
                g=gz((a+b)/2)+.1;w=b-a;n=max(2,round(w/3.2));s=w/n
                for i in range(n):
                    c=a+s*(i+.5)-u0
                    if i==n//2:o.append(W(c,min(2.0,s-.3),g,g+2.75,bars=(1,1),head=None,sill=False,frame=DK,glass=GLS,depth=.4))
                    else:o.append(glass(c,s-.35,g+.5,g+2.75,2))
            return o
        return fn
    e=.35
    edge(m,(26.3,-17.6),(92.9,-17.6),5.85,CR,lod,ops(26.3,0,[(27.5,38.5),(39.2,49.4),(50,61.4),(62.2,68.4),(69,75.2),(76,86.2),(87,92.4)]),cope=None)
    zr=5.9;vf=-20.3
    flat(m,rect(26.3,92.9,vf,-17.6),zr,TAR);flat(m,SHOPS,zr,TAR)
    m.poly([(26.3,-17.6,3.95),(92.9,-17.6,3.95),(92.9,vf+.3,3.95),(26.3,vf+.3,3.95)],'paint',WHT2)
    def fascia(f,L):
        q(f,0,L,3.95,6.1,0,CR,'stucco')
        if not lod:bx(f,0,L,0,.06,5.95,6.12,WHT2,'metal','b');bx(f,0,L,0,.05,3.95,4.15,WHT2,'stucco','b')
    face(m,(26.3,vf),(92.9,vf),fascia)
    m.poly([(92.9,vf+.3,3.95),(26.3,vf+.3,3.95),(26.3,vf+.3,6.1),(92.9,vf+.3,6.1)],'stucco',CR2);m.poly([(26.3,vf,6.1),(92.9,vf,6.1),(92.9,vf+.3,6.1),(26.3,vf+.3,6.1)],'metal',WHT2)
    for a,b in BOARDS:
        m.box(a,b,vf-.18,vf+.45,4.3 if not lod else 4.5,7.02,'stucco',CR,'')
        if not lod:m.box(a-.06,b+.06,vf-.24,vf+.5,6.9,7.06,'metal',WHT2,'')
    # the next part: board 7.1 m high before a low roof
    a,b=92.9,131.5;v2=-17.3
    def long(f,L):
        q(f,0,L,4.05,7.1,0,CR,'stucco')
        if lod:return
        bx(f,0,L,0,.08,6.9,7.12,WHT2,'metal','b');bx(f,0,L,0,.05,4.05,4.25,WHT2,'stucco','b')
        for i in range(4):x=L*(i+.5)/4;bx(f,x-3.6,x+3.6,0,.1,4.7,6.3,CR,'stucco','b')
    face(m,(a,vf),(b,vf),long)
    m.box(a,b,vf,vf+.3,4.05,7.1,'stucco',CR2,'f');flat(m,rect(a,b,vf+.3,v2),4.92,TAR)
    m.poly([(a,v2,4.05),(b,v2,4.05),(b,vf+.3,4.05),(a,vf+.3,4.05)],'paint',WHT2)
    m.poly([(b,vf+.3,4.05),(b,v2,4.05),(b,v2,4.92),(b,vf+.3,4.92)],'stucco',CR2);m.poly([(a,v2,4.92),(a,vf+.3,4.92),(a,vf+.3,5.9),(a,v2,5.9)][::-1],'stucco',CR2)
    edge(m,(86.3,v2),(132.5,v2),6.8,CR,lod,ops(86.3,0,[(93.4,102.6),(103.2,112.4),(113,122),(122.6,131.2)]),cope=WHT2,base=True)
    P=[*[28+i*5.35 for i in range(13)],*[94.0+i*6.2 for i in range(7)]]        # posts of the covered walk
    for u in P[::2] if lod else P:
        g=gz(u);z1=3.95 if u<92.9 else 4.05;m.box(u-.2,u+.2,vf+.05,vf+.45,FOOT,z1,'stucco',CR,'du')
        if not lod:m.box(u-.27,u+.27,vf-.02,vf+.52,FOOT,g+.8,'block',BLK,'d')
    # bodies behind
    X,Y=86.3,132.5;vs=18.2
    edge(m,(X,30),(X,29.6),5.92,CR2,lod,slot='block',base=False,cope=None)
    edge(m,(X,30),(62,30),5.92,CR2,lod,slot='block',base=False,extra=lambda f,L:(back(f,6,.75),back(f,16,.75,True)))
    edge(m,(62,30),(62,16.2),5.92,CR2,lod,slot='block',base=False)
    edge(m,(62,16.2),(26.3,16.2),5.92,CR2,lod,slot='block',base=False,extra=lambda f,L:[back(f,x,.75) for x in (9,17,25,32)])
    edge(m,(X,vs),(X,v2),6.8,CR2,lod,slot='block',foot=5.85,cope=WHT2)
    flat(m,rect(X,Y,v2,vs),6.75,TAR)
    edge(m,(X,27.1),(X,vs),8.78,CR2,lod,slot='block',foot=5.85)
    m.poly([(X,vs,6.7),(Y,vs,6.7),(Y,vs,8.68),(X,vs,8.68)],'metal_panel',CR2)
    edge(m,(Y,vs),(Y,27.1),8.78,CR2,lod,slot='block',foot=6.7)
    edge(m,(Y,27.1),(X,27.1),8.78,CR2,lod,slot='block',base=False,extra=lambda f,L:(back(f,16,.05),back(f,24,.05),back(f,31,.05,True)))
    flat(m,rect(X,Y,vs,27.1),8.72,TAR)
    # end shop
    E1=145.2
    edge(m,(Y,v2),(E1,v2),8.35,CR,lod,ops(Y,0,[(133,144.6)]),extra=lambda f,L:(bx(f,1.2,L-1.2,0,.1,5.3,7.5,CR,'stucco','b'),bx(f,0,L,0,.9,4.35,4.6,WHT2,'metal','b')))
    m.box(Y,E1,v2,v2+.35,6.85,8.35,'stucco',CR2,'fd')
    edge(m,(E1,v2),(E1,27.2),6.85,CR2,lod,lambda L:[] if lod else [glass(4.35,3.2,2.0,4.2,2)],slot='block',base=False,extra=lambda f,L:(back(f,14,1.5),back(f,34,1.3)))
    edge(m,(E1,27.2),(Y,27.2),6.85,CR2,lod,slot='block',base=False);flat(m,rect(Y,E1,v2+.3,27.2),6.77,TAR)
    # lean-to roofs at the back
    for u0,u1,v1,z0,z1 in ((120.6,132.5,31.4,5.55,4.62),(132.5,137.6,30.1,5.55,4.85)):
        m.poly([(u0,27.1,z0),(u1,27.1,z0),(u1,v1,z1),(u0,v1,z1)],'roof_asphalt','#6b5a4d')
        m.poly([(u1,v1,z1-.25),(u0,v1,z1-.25),(u0,v1,z1),(u1,v1,z1)],'wood',WHT2)
        m.poly([(u1,27.1,z0-.25),(u1,v1,z1-.25),(u1,v1,z1),(u1,27.1,z0)],'wood',WHT2);m.poly([(u0,v1,z1-.25),(u0,27.1,z0-.25),(u0,27.1,z0),(u0,v1,z1)],'wood',WHT2)
        m.poly([(u0,v1,z1-.25),(u1,v1,z1-.25),(u1,27.1,z0-.25),(u0,27.1,z0-.25)],'wood',CR2)
        for u in (u0+.2,u1-.2):m.box(u-.1,u+.1,v1-.35,v1-.15,-.6,z1-.25,'wood',CR2,'du')
    # roof units
    for u,v,s in ((37.7,4.4,.95),(52.8,4.6,.95),(37.7,-6,.95),(52.8,-6,.95),(57.3,-11.2,.8),(65.3,14.4,1.05),(72.2,11.6,.9),(80.6,12.3,.8)):rtu(m,u,v,5.9,lod,s)
    for u,v,s in ((89.0,10.4,.9),(101.0,11.8,1.0),(117.8,12.1,1.2),(128.2,12,.7),(101.1,-3.5,1.0),(88.6,-4.2,.95),(135.4,12.1,.7),(137.6,-1.4,.85)):rtu(m,u,v,6.77,lod,s)
    rtu(m,99.3,19.8,8.72,lod,.7,1.0)
    if lod:return
    for u,v in ((33.2,10.2),(33.4,-8.2)):m.box(u-1.3,u+1.3,v-1.2,v+1.2,5.9,6.25,'metal','#d9d9d3','d');m.box(u-1.0,u+1.0,v-.9,v+.9,6.25,6.3,'metal','#3f4443','d')
    for u,v in ((43.5,12.6),(48.2,12.7),(50.3,14.4),(76.2,17.3),(80.0,26.4),(60.9,-13.3),(75.3,3.8),(27.3,11.1),(40.2,11.1),(84.2,26.8)):m.tube((u,v,5.9),(u,v,6.4),.14,n=6,slot='metal',color='#d5d5cf')
    for u,v in ((95.8,11.9),(108.4,11.8),(102.6,15.9),(89.6,-1.4),(143.4,-.3),(136.2,22.2)):m.tube((u,v,6.75),(u,v,7.25),.14,n=6,slot='metal',color='#d5d5cf')
    for u in (95.4,103.5,113.6,126.4):m.box(u-.4,u+.4,17.6,18.2,6.75,7.1,'metal','#d9d9d3','df')
    for u in (102.2,115.6,119.9,123.6,130):m.tube((u,23.6,8.72),(u,23.6,9.2),.16,n=6,slot='metal',color='#8f9490')

def draw(m,b,lod,pieces):west(m,lod);store(m,lod);rooms(m,lod);shops(m,lod)
draw.angle=A
build=turned(draw)
