"""Former specialty food market by the Norwottuck Rail Trail, Hadley (ma-113456_900885): a tan clapboard warehouse with a tall false-front gable and a
low shop wing with striped awnings and a deck on its west side.

FOUND (text): the market here (Maple Farm Foods, opened 2006 in a repurposed warehouse) closed in 2025 and the property is offered for lease or sale with
 loading docks and a drive-in door (gazettenet.com/2025/10/10/maple-farm-foods-in-hadley-shuts-down-after-two-decades/).
SEEN (one listing photograph of the west front; state aerial 2025): tan clapboard, row of small white windows high on the false front, small
 striped hood over its two middle windows, grey-green shingle pent roof, white trim boards, six domed awnings in yellow, green and maroon, a red and
 white awning over the north entrance, a purple, green and white one at the south end, deck with white pickets and dark red rail, fascia and stair,
 ramp to the north, roof vents, machines on the south side.
MEASURED (laser scans of 2015 and 2024): main gable ridge 9.23 m, slope .078; pent roof 4.45 to 6.0 m, slope .335, round the west and north; east wing
 ridge 8.2 m with slopes .28 and .36; walls; deck about .45 m.
INFERRED: window, door and awning positions along the west front from the photograph.
MADE UP (no photograph): every opening and detail on the north, east and south sides, colours there, stair and ramp sizes, lamps, meters, machines,
 table positions. The business is closed, so its sign boards and picture boards are blank.
SEAT: 0.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_store';IDS=['ma-113456_900885'];A=17.0;SEAT={'ma-113456_900885':0.}
WAL='#d2c196';TR='#e8e5da';RF='#c2c4c0';PR='#848272';WR='#55585a';FR='#e7e5dd';BAS='#7d5a4a';DOOR='#4a4a46';RED='#74282b';BOARD='#d9d6ca'
YEL_='#cfa93a';GRN='#5c9e7c';MAR='#7a2c3a';PUR='#6a5084';SAGE='#8aad9a';WHT='#e2e0d8'
GL=('#29363c','#3c4a50','#333f44','#27323a','#58625f')
UW,UF,UE,VS,VN,VM=-23.9,-19.4,18.9,-13.09,16.45,12.16
DK=.45;DU=-29.3;DN=1.8                                            # deck: height, west edge, north end

def ground_(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt')
    s=open(p).read().split('## ma-113456_900885\n')[1].split('## ')[0];E=[]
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

def dome(f,x,half,z0,h,out,lod):
    """Domed awning on a wall: meridian stripes in three colours."""
    na,ne=(4,2) if lod else (9,4);cols=(YEL_,GRN,MAR)
    def P(i,j,k=1.):
        a=math.pi*i/na;e=math.pi/2*j/ne
        return (x-half*k*math.cos(a)*math.cos(e),-(.02+out*k*math.sin(a)*math.cos(e)),z0+h*k*math.sin(e))
    for i in range(na):
        c=cols[i%3]
        for j in range(ne):
            Q=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]
            if j==ne-1:Q=Q[:3]
            f.poly(Q,'paint',c)
            if not lod:
                R=[P(i,j,.985),P(i+1,j,.985),P(i+1,j+1,.985),P(i,j+1,.985)]
                if j==ne-1:R=R[:3]
                f.poly(R[::-1],'paint',shade(c,.6))
        if not lod:
            a,b=P(i,0),P(i+1,0);f.poly([(a[0],a[1],z0-.14),(b[0],b[1],z0-.14),b,a],'paint',shade(c,.9))
            f.poly([a,b,(b[0],b[1],z0-.14),(a[0],a[1],z0-.14)],'paint',shade(c,.6))

def striped(f,x0,x1,z,out,drop,cols,lod,step=.42):
    n=max(2,round((x1-x0)/step))
    if lod:n=2
    for i in range(n):
        a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;c=cols[i%len(cols)];T=[(a,-out,z-drop),(b,-out,z-drop),(b,-.02,z),(a,-.02,z)]
        f.poly(T,'paint',c);f.poly([(p,q_,r-.02) for p,q_,r in T[::-1]],'paint',shade(c,.6))
        V=[(a,-out,z-drop-.18),((a+b)/2,-out,z-drop-.26),(b,-out,z-drop-.18),(b,-out,z-drop),(a,-out,z-drop)]
        f.poly(V,'paint',c);f.poly(V[::-1],'paint',shade(c,.65))
    for x,s in ((x0,1),(x1,-1)):
        T=[(x,-.02,z-drop-.1),(x,-out,z-drop-.18),(x,-out,z-drop),(x,-.02,z)];f.poly(T,'paint',cols[0]);f.poly(T[::-1],'paint',cols[0])

def picket(m,a,b,za,zb,lod,h=.95,posts_=1.8,skip=()):
    """White picket rail with a dark red hand rail, from a (height za) to b (height zb)."""
    L=math.dist(a,b)
    if L<.2 or lod:return
    k=max(1,round(L/posts_));n=max(1,round(L/k/.17))
    P=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,za+(zb-za)*t)
    def bar(t0,t1,dz,r,c):
        p,q_=P(t0),P(t1);m.tube((p[0],p[1],p[2]+dz),(q_[0],q_[1],q_[2]+dz),r,n=4,slot='wood',color=c,caps=False)
    bar(0,1,h,.055,RED);bar(0,1,h-.14,.03,TR);bar(0,1,.12,.03,TR)
    for i in range(k+1):
        if (i==0 and 0 in skip) or (i==k and 1 in skip):continue
        x,y,z=P(i/k);m.box(x-.065,x+.065,y-.065,y+.065,z-.05,z+h+.07,'wood',TR,'d')
    for i in range(k):
        for j in range(1,n):
            x,y,z=P((i+j/n)/k);m.box(x-.024,x+.024,y-.024,y+.024,z+.12,z+h-.14,'wood',TR,'du')

def draw(m,b,lod,pieces):
    ring=uv(b['ring'],A);g=ground_(ring)
    R=[(UW,VS),(34.2,VS),(34.2,-6.3),(25.0,-6.3),(25.0,-2.8),(UE,-2.8),(UE,VM),(1.97,VM),(1.97,VN),(UW,VN)]
    main=Body((UF-.08,UE+.15,VS-.18,VM+.18),[(0,.077,9.253),(0,-.079,9.206)],slot='roof_membrane',color=RF,trim=TR,thick=.22)
    pent=Body([(-24.2,VS-.15),(UF,VS-.15),(UF,VM),(2.2,VM),(2.2,VN+.3),(-24.2,VN+.3)],[(.335,0,12.557),(0,-.335,10.06)],slot='roof_asphalt',color=PR,trim=TR,thick=.2)
    wing=Body([(UE,VS-.15),(34.45,VS-.15),(34.45,-6.1),(25.25,-6.1),(25.25,-2.6),(UE,-2.6)],[(0,.28,9.99),(0,-.36,5.896)],slot='roof_asphalt',color=WR,trim=TR,thick=.2)
    Z=[('main',(UF,UE,VS,VM),0,dict(bodies=[main])),('pw',(UW,UF,VS,VN),0,dict(bodies=[pent])),('pn',(UF,1.97,VM,VN),0,dict(bodies=[pent])),
       ('wa',(UE,34.2,VS,-6.3),0,dict(bodies=[wing])),('wb',(UE,25.0,-6.3,-2.8),0,dict(bodies=[wing]))]
    ZZ=tile(R,Z,('rest',0,dict(open=True,bodies=[main])))
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[];n=z['name'];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def inside(t,w):return lo+.12+w/2<t<hi-.12-w/2
        def win(t,w,z0,z1,v=1,h=1,k=0):
            if inside(t,w):o.append(shop(X(t),w,z0,z1,v if not lod else 0,h if not lod else 0,FR,glass=GL[k%5],sill=False,depth=.13))
        def dr(t,w,z0=.05,h=2.15,leaf=DOOR,glass=False,**kw):
            if inside(t,w):o.append(door(X(t),z0,w,h,leaf,FR,glass,nostep=True,**kw))
        def big(t,w,z0,z1):
            if inside(t,w):o.append(dict(roll(X(t),w,z0,z1,'#a9ada9',rows=8),door=True,nostep=True))
        front=(n=='main' and s=='W')
        if front:
            for i,t in enumerate((11.05,9.9,8.8,7.65,5.35,4.15,2.98,.6,-.6,-3.0,-4.2,-5.5,-7.9,-9.2,-10.4,-11.5)):
                if i!=3:win(t,.76,6.25,7.55,1,2,(i*2+1)%4)
        elif n=='pw' and s=='W':
            for i,t in enumerate((15.45,14.2)):win(t,.82,1.15,2.85,0,1,i)
            dr(12.3,2.0,.08,2.55,glass=True,bars=(1,0))
            for i,t in enumerate((-.9,-3.15)):win(t,1.4,1.45,2.68,1,0,i)
            dr(-5.95,1.7,DK+.02,2.3,glass=True,bars=(1,0))
            for i,t in enumerate((-8.65,-10.55)):win(t,1.35,1.35,2.62,1,0,i+2)
        elif n=='pw' and s=='S':win((lo+hi)/2,1.2,1.4,2.7)
        elif n in('pw','pn') and s=='N':
            for i,t in enumerate((-21.0,-17.0,-13.0,-7.0,-3.0)):win(t,1.5,1.2,2.7,1,1,i)
            dr(-10.0,1.0);dr(-.2,1.0,glass=True)
        elif n=='main' and s=='N':
            if nb and nb['name']=='pn':
                for i,t in enumerate((-15.0,-11.5,-8.0,-4.5,-1.0)):win(t,.76,6.35,7.55,1,2,i)
            else:
                for i,t in enumerate((4.6,8.2,11.8,15.4)):win(t,.9,5.9,7.3,1,1,i)
                for i,t in enumerate((5.4,9.0)):win(t,1.7,1.2,2.7,2,1,i+1)
                dr(13.6,1.0,.1)
        elif n=='main' and s=='S':
            for i,t in enumerate((-16.0,-13.6,-5.0,-2.6,3.0,9.0,15.0)):win(t,1.0,1.55,2.85,1,1,i)
            for i,t in enumerate((-15.0,-10.0,-5.0,0.,5.0,10.0,15.0)):win(t,.76,5.6,6.9,1,2,i+2)
            dr(6.2,1.0,.1)
        elif n=='main' and s=='E':
            big(8.4,3.2,0.,3.4);dr(3.0,1.0,.1);win(.9,.9,1.3,2.5)
            for i,t in enumerate((3.0,8.4)):win(t,.9,5.2,6.4,1,1,i)
        elif n=='wa' and s=='E':dr(-11.0,1.0,.1);win(-8.4,1.0,1.3,2.5)
        elif n=='wa' and s=='N':big(29.8,2.6,.05,2.9);dr(32.6,1.0,.1)
        elif n=='wb' and s=='N':big(21.8,2.4,.05,2.8)
        elif n=='wa' and s=='S':
            for i,t in enumerate((21.5,26.0,30.5)):win(t,1.0,1.5,2.7,1,1,i+3)
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            west=(n=='pw' and s=='W')
            if west:                                                      # awnings, the look of this front
                for t in (9.4,5.75,2.3,-.9,-3.15,-5.95):dome(f,X(t),1.17,2.85,1.34,.92,lod)
                striped(f,X(16.7),X(11.25),3.92,1.25,.72,(MAR,MAR,MAR,WHT),lod,.34)
                striped(f,X(-7.35),X(-12.45),3.95,1.15,1.05,(PUR,WHT,SAGE,WHT),lod,.32)
            if front:
                striped(f,X(.92),X(-.92),8.62,.5,.5,(MAR,MAR,SAGE),lod,.4)
                for t in (1.0,-1.0):bx(f,X(t)-.06,X(t)+.06,0,.04,6.1,8.66,MAR,'wood','b')
            if lod:return
            if front:                                                     # one window is boarded up
                x=X(7.65);q(f,x-.38,x+.38,6.25,7.55,.02,'#9b7049','wood');casing(f,dict(x0=x-.38,x1=x+.38,z0=6.25,z1=7.55),TR,.09,.035)
            for w in o:casing(f,w,TR,.09,.035)
            splash(f,o,'#8b7c60','clapboard',.2)
            corner_boards(f,.1,8.0 if n=='main' else 4.2,TR,.18,.035)
            if west:
                for t in (13.5,11.0,7.55,4.1,-7.2):
                    x=X(t)
                    if not any(w['x0']-.1<x+.07 and w['x1']+.1>x-.07 for w in o):bx(f,x-.07,x+.07,0,.04,f.g(x)+.1,4.25,TR,'wood','b')
                for t,z0 in ((10.6,2.05),(9.4,1.9),(8.1,2.0),(6.6,1.95),(4.9,1.9),(3.45,2.0),(1.2,1.9),(-2.02,1.9),(-4.4,1.9)):   # blank picture boards
                    bx(f,X(t)-.28,X(t)+.28,0,.035,z0,z0+.62,TR,'paint','b');q(f,X(t)-.23,X(t)+.23,z0+.05,z0+.57,.038,BOARD,'paint')
                bx(f,X(16.2)-.34,X(16.2)+.34,0,.28,.55,2.0,'#a6a9a5','metal_panel','b')           # electric cabinet on the corner
                for k in (0,1):f.tube((X(16.2)-.15+.3*k,-.1,f.g(X(16.2))-.2),(X(16.2)-.15+.3*k,-.1,.56),.03,n=6,slot='metal',color='#8b9092',caps=False)
                for t in (7.55,-7.2):lamp(f,X(t),3.2)
            elif n=='pw' and s=='S':spout(f,.3,4.3,TR)
            elif n in('pw','pn') and s=='N':
                for t in (-9.05,.75):
                    if inside(t,.4):lamp(f,X(t),2.35)
                for t in (-19.0,-5.0):
                    if inside(t,.3):spout(f,X(t),4.3,TR)
            elif n=='main' and s=='N' and not(nb and nb['name']=='pn'):
                lamp(f,X(14.55),2.4);bx(f,X(9.0)-2.0,X(9.0)+2.0,0,.07,3.4,4.3,TR,'paint','b');q(f,X(9.0)-1.9,X(9.0)+1.9,3.48,4.22,.074,BOARD,'paint')
                for t in (2.6,17.6):
                    if inside(t,.3):spout(f,X(t),8.0,TR)
            elif n=='main' and s=='S':
                for t in (-17.8,-7.4,12.0,17.6):
                    if inside(t,.3):spout(f,X(t),8.0,TR)
                for t in (-12.6,-11.2,-9.8):
                    if inside(t,1.0):condenser(f,X(t),.52)
                for t in (-8.2,):
                    if inside(t,.8):meter(f,X(t),n=2)
                for t in (-1.0,12.0+.9):
                    if inside(t,.4):hood(f,X(t),3.3)
                lamp(f,X(7.15),2.4)
            elif n=='main' and s=='E':
                if inside(8.4,3.2):
                    for d in (-1.85,1.85):bollard(f,X(8.4)+d,.45)
                    lamp(f,X(8.4),3.8);meter(f,X(11.0),n=3);spout(f,X(11.8),8.0,TR)
                if inside(3.0,1.0):lamp(f,X(3.85),2.4)
            elif n in('wa','wb'):
                if s=='E':lamp(f,X(-10.0),2.4);spout(f,.3,5.9,TR)
        return dict(color=WAL,slot='clapboard',ops=o,base=(.22,'concrete','#8d887e'),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- deck, stair and ramp on the west
    def plank(u0,u1,v0,v1,z,color='#8a4a40'):
        m.poly([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],'wood',color)
    plank(DU,UW,VS,DN,DK)
    def skirt(a,b,za,zb):
        m.poly([(*a,g(max(a[0],UW),a[1])-.45),(*b,g(max(b[0],UW),b[1])-.45),(*b,zb),(*a,za)],'wood',RED)
    skirt((DU,DN),(DU,VS),DK,DK);skirt((DU,VS),(UW,VS),DK,DK);skirt((UW-.0,DN),(DU,DN),DK,DK)
    RW=-26.2
    m.poly([(RW,DN,DK),(UW,DN,DK),(UW,11.0,.06),(RW,11.0,.06)],'wood','#8a4a40');skirt((RW,11.0),(RW,DN),.06,DK)
    skirt((UW,11.0),(RW,11.0),.06,.06)
    if not lod:
        for dz in (-.14,):m.box(DU-.04,DU,VS,DN,DK+dz,DK+.012,'wood',shade(RED,.85),'')
    SV0,SV1=-11.1,-8.5;zg=g(UW,-9.8)-.05;n=5;r=(DK-zg)/n
    for i in range(n):
        u1=DU-.3*i;z=DK-r*(i+1)
        m.box(u1-.3,u1,SV0,SV1,z-.5,z,'wood',shade(RED,.9),'d')
    ue=DU-.3*n
    for v in (SV0+.07,SV1-.07):picket(m,(DU-.1,v),(ue+.15,v),DK,zg+r*.5,lod,posts_=2.0)
    picket(m,(DU+.07,DN-.07),(DU+.07,SV1),DK,DK,lod,skip=(1,));picket(m,(DU+.07,SV0),(DU+.07,VS+.07),DK,DK,lod,skip=(0,));picket(m,(DU+.07,VS+.07),(UW-.1,VS+.07),DK,DK,lod,skip=(0,))
    picket(m,(DU+.07,DN-.07),(RW+.07,DN-.07),DK,DK,lod,skip=(0,));picket(m,(RW+.07,DN-.07),(RW+.07,10.9),DK,.07,lod,skip=(0,))
    if not lod:
        def table(u,v,z=DK):
            m.tube((u,v,z),(u,v,z+.72),.035,n=6,slot='metal',color='#3c3e40',caps=False);m.tube((u,v,z+.72),(u,v,z+.75),.45,n=12,slot='metal',color='#b9bcb8')
            for s in (-1,1):
                x=u;y=v+s*.75;m.box(x-.21,x+.21,y-.21,y+.21,z+.44,z+.47,'metal','#55585a','')
                m.box(x-.21,x+.21,y+s*.18-.02,y+s*.18+.02,z+.47,z+.9,'metal','#55585a','d')
                for a in (-.18,.18):
                    for c in (-.18,.18):m.box(x+a-.015,x+a+.015,y+c-.015,y+c+.015,z,z+.44,'metal','#3c3e40','du')
        for u,v in ((-27.6,-.4),(-27.9,-3.6),(-26.4,-12.0),(-27.8,-6.3)):table(u,v)
    # ---- roof things
    V=[(-15.3,10.0),(-14.8,6.4),(-14.9,-3.4),(-14.3,-7.4),(-10.7,-7.7),(-7.1,-.9),(.4,6.9),(.7,-2.8),(6.5,-.4),(10.1,-.4),(14.2,-3.2),(14.6,6.8)]
    for i,(u,v) in enumerate(V):
        z=height(B,u,v)
        if i in(5,8):
            m.box(u-.55,u+.55,v-.45,v+.45,z-.15,z+.55,'metal_panel','#aeb0ac','d')
        else:
            m.tube((u,v,z-.15),(u,v,z+.32),.17,n=7,slot='metal',color='#83878a',caps=False);m.tube((u,v,z+.3),(u,v,z+.45),.3,.12,8,'metal','#9a9e9f')
    if lod:return
    z=height(B,-18.6,7.8);m.tube((-18.6,7.8,z-.1),(-18.6,7.8,z+.45),.035,n=5,slot='metal',color='#6f7274');m.tube((-18.6,7.8,z+.45),(-18.72,7.8,z+.5),.36,.34,12,'metal','#c6c8c6')

draw.angle=A
build=turned(draw)
