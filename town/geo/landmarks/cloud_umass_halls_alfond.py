"""Alfond Hall (the Alfond Management Center of the Isenberg School of Management), UMass Amherst, toa-14974.

MEASURED (2015 laser scan): main flat roof 13.0 m, parapet 13.55; the block across the south wing 15.0 m; the low parts 9.0 m (west wing
 along the court, bays at the south-west, south-east and east); the round drum in the inner corner, centre and radius, roof 10.1 m; the
 curved wall behind the drum; the screened plant well on the north wing; the long screen on the south roof, 14.9 m.
FOUND (pictures of the school: south front with entrance, south lawn, an aerial of the finished building from the west, an aerial during
 building, https://www.isenberg.umass.edu/gallery/virtual-building-tour and .../timeline/harold-alfond-management-center-opens): buff
 ashlar with a rock-faced base; three tall windows each side of the entrance block, lower panes white; grey metal top storey with teal
 ribbon windows and a seamed grey parapet; the entrance block with stone piers, a glass strip, a flat grey cap, a double white door, a
 grey canopy and the school's name on a black panel; glazed end bays with a grey cap; stone west end with two slot windows; the glazed
 drum with a ring roof. The Business Innovation Hub of 2019 is another part (landmarks/cloud_extra_isenberg_hub.py, beside toa-10618) and
 is not in this record.
INFERRED: storey heights from the photographs' proportions; the drum's floor bands; glazing of the west wing.
MADE UP: the whole east side and its service door, the courtyard door of the drum, lamps, benches, planters, bins, downspouts, units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_north import *
from letters import sign as word
from cloud_umass_center_common import rtu,vent,hatch

NAME='cloud_umass_halls_alfond';IDS=['toa-14974'];A=18
STONE_='#cbc7b8';ROCK='#cdcac3';RUST='#c0bcae';ZINC='#89929a';ZINC2='#7c858e';FR='#cdd1d2';WHITE='#c6cfd3';DRK='#2f3436'
GL=('#427684','#4f8793','#3a6b7a','#477d8a');MEM='#77726a';CAP='#a9aba8'
MAIN,TOP,LOW,LTOP=13.0,13.55,9.0,9.35
DC,DR=(0.7,6.9),6.35

def circ(r,a):return (DC[0]+r*math.cos(a),DC[1]+r*math.sin(a))

MAINP=[(-22.8,-15.8),(10.7,-15.8),(10.8,-11.9),(13.3,-11.9),(16.0,-8.7),(19.4,-6.35),(19.5,-3.6),(22.4,-3.6),(22.4,11.2),(19.5,11.3),
       (19.7,20.2),(3.9,20.2),(4.8,19.0),(4.8,13.9),(7.2,13.0),(7.2,8.0),(6.8,5.4),(5.8,3.2),(4.2,1.4),(2.4,0.4),(0.6,-0.1),(-7.8,-0.4),(-7.75,2.8),(-23.0,2.8),
       (-23.0,0.3),(-26.3,0.3),(-26.3,-6.0),(-22.8,-6.0)]
TW=(-9.4,-3.0,-16.1,-3.6)

def glass_quads(f,x0,x1,z0,z1,n,rows,d,white=None,mull=FR,seed=0,t=.045):
    """Recessed or flush glazing with mullions: n columns, row edges `rows` between z0 and z1; below z=white the panes are white."""
    Z=[z0]+[r for r in rows if z0+.15<r<z1-.15]+[z1];w=(x1-x0)/n
    for i in range(n):
        for j,(a,b) in enumerate(zip(Z,Z[1:])):
            wh=white is not None and b<=white+.05
            q(f,x0+i*w,x0+(i+1)*w,a,b,d,WHITE if wh else GL[(i*3+j*5+seed)%4],'metal_panel' if wh else 'glass')
    for i in range(n+1):
        x=x0+i*w;bx(f,max(x0,x-t),min(x1,x+t),d,d+.06,z0,z1,mull,'metal','bdu')
    for z in Z:bx(f,x0,x1,d,d+.045,max(z0,z-.035),min(z1,z+.035),mull,'metal','blr')

def tallwin(f,x,w,z0,z1,lod,white=5.25,nc=2,nr=6,seed=0):
    """Frame, sill and lintel round a recessed glazing set in the stone (the hole is made by the wall)."""
    if lod:return
    x0,x1=x-w/2,x+w/2;h=(z1-z0)/nr
    glass_quads(f,x0,x1,z0,z1,nc,[z0+h*i for i in range(1,nr)],-.2,white,seed=seed)
    bx(f,x0-.04,x1+.04,0,.09,z0-.14,z0,CAP,'concrete','b');bx(f,x0,x1,0,.03,z1,z1+.22,shade(STONE_,1.05),'concrete','b')

def holes(f,L,z0,z1,ops,lod,color=STONE_,slot='block',depth=.22):
    """Stone wall with openings left open and their four reveals."""
    ops=[o for o in ops if o[2]>z0-.01]
    if lod:
        q(f,0,L,z0,z1,0,color,slot)
        for x0,x1,a,b in ops:q(f,x0,x1,a,min(b,z1),.03,GL[0],'glass')
        return
    cuts=sorted({0,L,*[o[0] for o in ops],*[o[1] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        z=z0
        for o in sorted([o for o in ops if o[0]<a+.001 and o[1]>b-.001],key=lambda o:o[2]):
            q(f,a,b,z,o[2],0,color,slot);z=max(z,o[3])
        q(f,a,b,z,z1,0,color,slot)
    d=depth;c=shade(color,.9)
    for x0,x1,a,b in ops:
        f.poly([(x0,d,b),(x1,d,b),(x1,0,b),(x0,0,b)],slot,c);f.poly([(x0,0,a),(x1,0,a),(x1,d,a),(x0,d,a)],'concrete',CAP)
        f.poly([(x0,d,a),(x0,d,b),(x0,0,b),(x0,0,a)],slot,c);f.poly([(x1,0,a),(x1,0,b),(x1,d,b),(x1,d,a)],slot,c)

def rocks(f,a,b,z1,lod):
    """The entrance side's base: single rock-faced blocks, staggered, each standing out a little differently."""
    if lod:q(f,a,b,0,z1,.02,ROCK,'block');return
    h=z1/9
    for k in range(9):
        x=a;i=0
        while x<b-.02:
            w=(1.15,1.5,.95,1.3)[(k*3+i)%4]*(.55 if k%2 and i==0 else 1);e=b if b-x-w<.4 else x+w
            bx(f,x,e-.025,0,(.07,.11,.09,.13,.08)[(k*2+i*3)%5],k*h+(-.4 if k==0 else .025),(k+1)*h-.02,shade(ROCK,(1,.95,1.04,.98)[(k+i*3)%4]),'block','b')
            x=e;i+=1
    bx(f,a,b,0,.15,z1,z1+.14,CAP,'concrete','b')

def rustic(f,a,b,z1,lod,skip=()):
    """Rock-faced base courses, proud of the wall."""
    if lod:q(f,a,b,0,z1,.02,RUST,'block');return
    n=int(round(z1/.68));h=z1/n
    for k in range(n):
        s=a
        for g0,g1 in sorted(skip)+[(b,b)]:
            if g0-s>.1:bx(f,s,g0,0,.07 if k%2 else .09,k*h+(-.4 if k==0 else .04),(k+1)*h-.03,shade(RUST,1.03 if k%3==1 else .97),'block','b')
            s=max(s,g1)
    bx(f,a,b,0,.11,z1,z1+.14,CAP,'concrete','b')

def metaltop(f,L,z0,top,lod,x0=0,x1=None,groups=True,sill=10.15,head=12.35,seed=0):
    """Grey metal top storey: panels, a ribbon of windows in groups, seamed parapet."""
    x1=L if x1 is None else x1
    q(f,x0,x1,z0,top,0,ZINC,'metal_panel')
    w=x1-x0
    if w>1.0 and groups and head<top-.3:
        n=max(1,int(round((w-.3)/3.1)));gw=(w-.3)/n
        for i in range(n):
            a,b=x0+.15+i*gw+.1,x0+.15+(i+1)*gw-.1
            if lod:q(f,a,b,sill,head,.03,GL[1],'glass');continue
            glass_quads(f,a,b,sill,head,max(1,int(round((b-a)/.95))),[sill+.73,sill+1.46],.03,seed=seed+i)
            bx(f,a-.06,b+.06,0,.11,sill-.1,sill,ZINC2,'metal','b');bx(f,a-.06,b+.06,0,.11,head,head+.1,ZINC2,'metal','b')
    if not lod:
        for i in range(int(w/1.25)+1):
            x=x0+.1+i*1.25
            if x<x1-.05 and top-12.45>.3:bx(f,x-.02,x+.02,0,.05,12.55,top-.08,ZINC2,'metal','bd')
        a_,e_=inner(f,L,.09)
        if top>12.6 and min(x1,e_)-max(x0,a_)>.1:bx(f,max(x0,a_),min(x1,e_),0,.09,12.45,12.55,ZINC2,'metal','b')

def cornice_(f,x0,x1,lod,z=9.6,d=.22):
    if lod:q(f,x0,x1,z,z+.45,.04,CAP,'metal_panel');return
    q(f,x0,x1,z,z+.45,0,ZINC,'metal_panel')
    a_,e_=inner(f,f.L,d);x0,x1=max(x0,a_),min(x1,e_)
    if x1-x0<.1:return
    bx(f,x0,x1,0,d,z+.12,z+.45,ZINC2,'metal','b');bx(f,x0,x1,0,d*.55,z,z+.12,CAP,'metal','b')

def wing(f,L,lod,mirror):
    """One side of the south front, measured from the entrance block outwards."""
    X=(lambda d:L-d) if mirror else (lambda d:d)
    def span(a,b):return tuple(sorted((X(a),X(b))))
    slot_=span(.25,1.15);panel=span(1.15,11.0);bay=span(11.0,L)
    wx=[X(2.85),X(5.95),X(9.05)];ops=[(x-.85,x+.85,3.55,8.8) for x in wx]
    class P:pass
    # stone panel, standing 0.25 proud of the grey wall
    g=Mesh();holes(g,panel[1]-panel[0],0,9.6,[(a-panel[0],b-panel[0],c,e) for a,b,c,e in ops],lod)
    for i,x in enumerate(wx):tallwin(g,x-panel[0],1.7,3.55,8.8,lod,seed=i)
    rocks(g,0,panel[1]-panel[0],3.4,lod)
    if not lod:
        for x in wx:bx(g,x-panel[0]-.85,x-panel[0]+.85,.07,.165,2.75,3.3,CAP,'concrete','b')
    f.add(g,at=(panel[0],-.25,0));f.L=L
    for x,s in ((panel[0],1),(panel[1],-1)):
        pts=[(x,0,0),(x,-.25,0),(x,-.25,9.6),(x,0,9.6)];f.poly(pts if s>0 else pts[::-1],'block',STONE_)
    # narrow slot next to the entrance block, grey with glass above a dark foot
    a,b=sorted((X(0),X(1.15)));q(f,a,b,0,9.6,0,ZINC,'metal_panel')
    if lod:q(f,*slot_,3.55,8.8,.03,GL[0],'glass')
    else:
        glass_quads(f,*slot_,3.55,8.8,1,[4.45,5.25,6.15,7.0,7.9],.03,5.25);q(f,*slot_,.3,3.3,.02,'#4a5054','metal_panel')
    # end bay: glazed from the ground up
    a,b=sorted((X(11.0),X(L)));q(f,a,b,0,9.6,0,ZINC,'metal_panel')
    if lod:q(f,a+.1,b-.1,.4,8.8,.03,GL[2],'glass')
    else:
        glass_quads(f,a+.12,b-.12,.45,8.8,2,[1.6,2.5,3.45,4.35,5.25,6.15,7.0,7.9],.03,None,seed=3)
        bx(f,a,b,0,.12,0,.45,CAP,'concrete','bd');bx(f,a-.012,b+.012,0,.14,3.4,3.55,FR,'metal','b')
    cornice_(f,0,L,lod,9.6,.36)
    a,b=sorted((X(1.2),X(L)));metaltop(f,L,10.05,TOP,lod,a,b,seed=1)
    a,b=sorted((X(0),X(1.2)));q(f,a,b,10.05,TOP,0,ZINC,'metal_panel')
    if lod:q(f,a+.25,b-.1,10.15,12.35,.03,GL[1],'glass')
    else:glass_quads(f,a+.25,b-.1,10.15,12.35,1,[10.9,11.65],.03)

def front(f,L,lod):
    """The entrance block: two stone piers, a strip of glass to the top, the door under its canopy."""
    a,b,c=1.55,L-1.55,L/2;D=-.28
    for x0,x1 in ((0,a),(b,L)):
        q(f,x0,x1,0,13.9,0,STONE_,'block');q(f,x0,x1,13.9,14.4,0,ZINC,'metal_panel');rocks(f,x0,x1,3.4,lod)
    if lod:
        q(f,a,b,0,14.4,D,GL[1],'glass');q(f,c-1.05,c+1.05,0,2.9,D+.03,WHITE,'metal_panel');bx(f,c-2.0,c+2.0,0,.9,3.35,3.75,ZINC2,'metal');return
    f.poly([(a,0,0),(a,-D,0),(a,-D,14.4),(a,0,14.4)],'block',shade(STONE_,.9));f.poly([(b,-D,0),(b,0,0),(b,0,14.4),(b,-D,14.4)],'block',shade(STONE_,.9))
    glass_quads(f,a,b,3.75,8.85,4,[4.75,5.7,6.75,7.8],D,seed=2)
    q(f,a,b,8.85,9.75,D,WHITE,'metal_panel')
    glass_quads(f,a,b,9.75,12.65,4,[10.7,11.7],D,seed=1)
    q(f,a,b,12.65,13.45,D,WHITE,'metal_panel')
    glass_quads(f,a,b,13.45,14.4,4,[],D)
    for x in (a+.825,c,b-.825):
        for z0,z1 in ((8.85,9.75),(12.65,13.45)):bx(f,x-.04,x+.04,D,D+.05,z0,z1,FR,'metal','bdu')
    # door wall: white frame, two leaves 2.1 m high with glazed grids, side lights, the name above
    q(f,a,b,0,3.75,D,shade(STONE_,.95),'block')
    bx(f,c-1.18,c+1.18,D,D+.12,2.12,2.24,FR,'metal','b')
    for x0,x1 in ((c-1.18,c-1.06),(c+1.06,c+1.18)):bx(f,x0,x1,D,D+.12,0,2.12,FR,'metal','bd')
    for s in (-1,1):
        x0,x1=sorted((c+s*.03,c+s*1.06))
        q(f,x0,x1,.03,2.12,D+.02,'#d9dcdc','metal_panel')
        for i in range(2):
            for j in range(3):
                u=x0+.14+i*.4;z=.5+j*.52
                q(f,u,u+.35,z,z+.46,D+.035,GL[(i+j)%4],'glass')
        bx(f,c+s*.12-.025,c+s*.12+.025,D+.07,D+.11,.95,1.35,'#8e9294','metal','')
        for z in (.97,1.33):bx(f,c+s*.12-.02,c+s*.12+.02,D+.02,D+.07,z-.02,z+.02,'#8e9294','metal','b')
    bx(f,c-1.5,c+1.5,D,D+.08,2.36,3.14,'#1c1e20','metal','b')
    for s,z,h in (('ISENBERG',2.84,.2),('SCHOOL OF MANAGEMENT',2.54,.1)):word(f,s,c,-(D+.09),z,h,0,.02,'paint','#e8e6de','serif')
    bx(f,c-2.0,c+2.0,D,.85,3.42,3.73,ZINC2,'metal','');bx(f,c-2.12,c+2.12,D,.97,3.73,3.87,CAP,'metal','')
    for x in (c-1.45,c+1.45):bx(f,x-.3,x+.3,.2,.6,3.39,3.42,'#e8dcae','lit_glass','u')
    for x in (a-.35,b+.35):
        bx(f,x-.09,x+.09,.07,.19,1.75,2.5,'#e8dcae','lit_glass','b');bx(f,x-.11,x+.11,.07,.21,2.5,2.56,DRK,'metal','b');bx(f,x-.11,x+.11,.07,.21,1.69,1.75,DRK,'metal','b')
    bx(f,c-1.9,c+1.9,D,1.6,-.2,.025,'#b9b5ab','concrete','bd')

def bayglass(f,L,lod,seed=0,piers=False):
    """Lower glazed bay with a grey cap at the second floor's head."""
    q(f,0,L,0,LTOP,0,ZINC,'metal_panel')
    a,b=(.45,L-.45) if piers and L>2.4 else (.08,L-.08)
    if lod:
        if L>.6:q(f,a,b,.4,8.35,.03,GL[2],'glass')
        return
    if b-a>.4:
        glass_quads(f,a,b,.45,8.35,max(1,int(round((b-a)/1.15))),[1.6,2.5,3.45,4.35,5.25,6.15,7.0,7.7],.03,seed=seed)
        bx(f,a-.012,b+.012,0,.14,3.4,3.55,FR,'metal','b')
    bx(f,0,L,0,.1,0,.45,CAP,'concrete','bd');bx(f,0,L,0,.16,8.4,8.6,ZINC2,'metal','b')
    for i in range(int(L/.85)+1):
        x=.1+i*.85
        if x<L-.05:bx(f,x-.02,x+.02,0,.04,8.6,9.25,ZINC2,'metal','bd')

def punched(f,L,lod,low,rows,pitch=3.1,w=1.7,doors=(),seed=0,z1=9.6):
    """Stone lower storeys with windows by floor (made up where no picture shows the wall)."""
    ops=[];n=int((L-.6)/pitch) if L>2.3 else 0
    if L>2.3:n=max(1,n)
    X=[L*(i+.5)/n for i in range(n)] if n else []
    ww=min(w,L-1.0)
    for x in X:
        for z0,z1_ in rows:
            if z0>low+.3 and not any(abs(x-d)<1.6 and z0<3 for d in doors):ops.append((x-ww/2,x+ww/2,z0,z1_))
    for d in doors:ops.append((d-.6,d+.6,0.0,2.35))
    holes(f,L,max(low,0),z1,ops,lod)
    if low<0:q(f,0,L,low,0,0,RUST,'stone')
    if lod:return
    for i,(x0,x1,a,b) in enumerate(ops):
        if a>.1:tallwin(f,(x0+x1)/2,x1-x0,a,b,lod,white=None,nr=max(1,round((b-a)/.8)),seed=seed+i)
    if low<1:rustic(f,0,L,.9,lod,[(d-.75,d+.75) for d in doors])
    for d in doors:
        q(f,d-.6,d+.6,0,2.35,-.2,'#596064','metal_panel');q(f,d-.45,d+.45,.05,2.15,-.18,'#6e767a','metal_panel')
        bx(f,d+.25,d+.3,-.18,-.1,.95,1.2,'#b9bcbd','metal','b');bx(f,d-.9,d+.9,0,.9,2.5,2.62,ZINC2,'metal','b');lamp(f,d+1.0,2.0);bx(f,d-.9,d+.9,0,1.3,-.2,.03,'#b9b5ab','concrete','bd')

def walls(m,Z,lod):
    for z,nb,p0,p1 in runs(Z):
        low=0.0 if nb is None else nb['deck']-.06
        if z['top']<low+.12 or (nb is not None and z['deck']<nb['deck']+.12):continue
        L=math.dist(p0,p1);s=side(p0,p1);n=z['name'];mu,mv=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2;top=z['top']
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;G=z['poly'].buffer(.01)
        a_=.1 if G.contains(Point(p0[0]-ux*.05+uy*.05,p0[1]-uy*.05-ux*.05)) else 0;b_=.1 if G.contains(Point(p1[0]+ux*.05+uy*.05,p1[1]+uy*.05-ux*.05)) else 0
        def fn(f,L):
            f.ends=(a_,L-b_);f.L=L
            if n=='tower':
                if s=='S' and nb is None and L>5:front(f,L,lod);return
                if nb is None:
                    q(f,0,L,0,13.9,0,STONE_,'block');q(f,0,L,13.9,top,0,ZINC,'metal_panel');rustic(f,0,L,3.4,lod);return
                q(f,0,L,low,13.9,0,STONE_,'block') if low<13.9 else None;q(f,0,L,max(low,13.9),top,0,ZINC,'metal_panel');return
            if n=='well':
                if nb is None:punched(f,L,lod,low,((1.0,2.9),(4.6,7.6)));cornice_(f,0,L,lod);q(f,0,L,10.05,top,0,ZINC,'metal_panel');return
                q(f,0,L,low,top,0,ZINC,'metal_panel')
                if not lod:
                    for i in range(int(L/.3)):bx(f,.1+i*.3,.18+i*.3,0,.04,low+.1,top-.1,ZINC2,'metal','bdu')
                return
            if n=='low':
                if nb is not None:q(f,0,L,low,top,0,ZINC,'metal_panel');return
                if (mu>10 and mv<-5) or (mu<-22 and mv<-5):bayglass(f,L,lod,int(abs(mu)));return
                if mu>21:bayglass(f,L,lod,2,True);return
                if mu<-8 and L>1.2:                              # west wing: rock-faced foot, two floors of ribbon windows
                    q(f,0,L,0,8.3,0,STONE_,'block');rustic(f,0,L,3.4,lod);q(f,0,L,8.3,top,0,ZINC,'metal_panel')
                    k=max(1,int(round(L/3.4)));gw=L/k
                    for i in range(k):
                        a,b=i*gw+.35,(i+1)*gw-.35
                        if b-a<.5:continue
                        for z0,z1 in ((4.0,5.9),(6.4,8.1)):
                            if lod:q(f,a,b,z0,z1,.03,GL[1],'glass');continue
                            glass_quads(f,a,b,z0,z1,max(1,int(round((b-a)/.9))),[z0+1.1],.1,seed=i)
                            bx(f,a-.08,b+.08,0,.17,z0-.14,z0,CAP,'concrete','b');bx(f,a-.08,b+.08,0,.14,z1,z1+.14,CAP,'concrete','b')
                        if not lod and i%2==0:glass_quads(f,a,b,1.1,2.7,max(1,int(round((b-a)/.9))),[],.11,seed=i);bx(f,a-.08,b+.08,0,.18,.96,1.1,CAP,'concrete','b')
                    if not lod:bx(f,0,L,0,.15,8.35,8.55,ZINC2,'metal','b')
                    return
                punched(f,L,lod,0,((1.0,2.9),(4.4,6.4),(6.9,8.3)),3.0,1.6,z1=top);return
            # main block
            if nb is not None:
                if nb['deck']<9.5:
                    metaltop(f,L,low,top,lod,groups=L>1.6,seed=int(abs(mu)))
                else:q(f,0,L,low,top,0,ZINC,'metal_panel')
                return
            if s=='S' and mv<-14 and L>10:wing(f,L,lod,mu<-6);return
            if s=='W' and mu<-25:                                # the stone west end with its two slots
                ops=[(x-.4,x+.4,3.55,12.3) for x in (L*.3,L*.7)]
                holes(f,L,0,top,ops,lod)
                for x in (L*.3,L*.7):tallwin(f,x,.8,3.55,12.3,lod,white=None,nc=1,nr=10)
                rustic(f,0,L,3.4,lod)
                if not lod:bx(f,0,L,0,.12,12.55,12.75,CAP,'concrete','b');spout(f,.35,0,12.5)
                return
            if mv>19.4:                                          # against the old building
                q(f,0,L,0,top,0,STONE_,'block');return
            doors=[]
            if s=='E' and mu>21 and L>4:doors=[L*.82]
            if L<1.4:q(f,0,L,0,9.6,0,STONE_,'block')
            else:punched(f,L,lod,0,((1.0,2.9),(4.3,6.6),(7.2,8.9)) if s=='E' else ((1.0,2.9),(4.0,6.0),(7.0,8.9)),3.1,1.7,doors,int(abs(mu)))
            cornice_(f,0,L,lod);metaltop(f,L,10.05,top,lod,groups=L>2.0,seed=int(abs(mv)))
            if not lod and s=='E' and L>6:
                spout(f,.4,0,9.5);louvre(f,L*.5,1.6,.15,.8)
        face(m,p0,p1,fn)

def drum(m,lod):
    R=5.55;n=8 if lod else 20
    for i in range(n):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;p0,p1=circ(R,a0),circ(R,a1)
        def fn(f,L):
            if lod:q(f,0,L,0,9.2,0,GL[i%4],'glass');return
            glass_quads(f,0,L,.3,3.3,2,[2.45],0,seed=i)
            q(f,0,L,0,.3,0,CAP,'concrete');q(f,0,L,3.3,4.1,0,ZINC,'metal_panel')
            glass_quads(f,0,L,4.1,6.6,2,[5.0],0,seed=i+1);q(f,0,L,6.6,7.4,0,ZINC,'metal_panel')
            glass_quads(f,0,L,7.4,9.2,2,[],0,seed=i+2)
            for z in (3.3,4.02,6.6,7.32):bx(f,0,L,0,.06,z,z+.08,CAP,'metal','b')
            if i==int(n*.36):                                   # door to the court (made up)
                q(f,L/2-.62,L/2+.62,0,2.3,.08,FR,'metal_panel')
                for s in (-1,1):
                    x0,x1=sorted((L/2+s*.04,L/2+s*.55));q(f,x0,x1,.25,2.12,.1,'#2b3f47','glass');bx(f,L/2+s*.09-.02,L/2+s*.09+.02,.1,.17,.95,1.4,'#8e9294','metal','b')
                bx(f,L/2-.9,L/2+.9,0,.95,2.45,2.57,ZINC2,'metal','b');bx(f,L/2-.9,L/2+.9,0,1.1,-.2,.03,'#b9b5ab','concrete','bd')
        face(m,p0,p1,fn)
    n=12 if lod else 32
    ring=[circ(DR,2*math.pi*i/n) for i in range(n)]
    for i in range(n):
        a,b=ring[i],ring[(i+1)%n]
        m.poly([(*a,9.2),(*b,9.2),(*b,10.07),(*a,10.07)],'metal_panel','#b9b8ae')
    m.poly([(*p,9.2) for p in ring[::-1]],'metal_panel','#a5a49c')
    m.poly([(*p,10.07) for p in ring],'roof_membrane','#9a9a96')
    if lod:return
    for i in range(n):                                           # raised inner ring
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n;o0,o1,i0,i1=circ(4.6,a0),circ(4.6,a1),circ(4.3,a0),circ(4.3,a1)
        m.poly([(*o0,10.07),(*o1,10.07),(*o1,10.35),(*o0,10.35)],'metal_panel','#d2cdbd')
        m.poly([(*i1,10.07),(*i0,10.07),(*i0,10.35),(*i1,10.35)],'metal_panel','#d2cdbd')
        m.poly([(*i0,10.35),(*o0,10.35),(*o1,10.35),(*i1,10.35)],'metal_panel','#dcd7c6')

def draw(m,b,lod,pieces):
    ring=uv(b['ring'],A)
    cut=Polygon(ring).difference(Polygon([circ(6.6,2*math.pi*i/28) for i in range(28)]))
    cut=cut.intersection(box(-40,-30,40,19.62))             # clear of the old building's south wall
    cut=max(parts(cut),key=lambda p:p.area)
    O=list(S.geometry.polygon.orient(cut).exterior.coords)[:-1]
    disc=Polygon([circ(6.6,2*math.pi*i/28) for i in range(28)])
    main=Polygon(MAINP).difference(disc)
    well=Polygon([(13.8,11.6),(20.2,11.6),(20.2,18.6),(13.8,18.6)])
    Z=tidy(tile(O,[('tower',TW,14.4,dict(top=.5)),('well',well,12.2,dict(top=1.45)),('main',max(parts(main),key=lambda p:p.area),MAIN,dict(top=.55))],('low',LOW,dict(top=.35))))
    Z=[z for z in Z if z['name']!='low' or not z['poly'].buffer(-.2).is_empty]
    for z in Z:
        if z['name']=='low':z['poly']=S.geometry.polygon.orient(z['poly'].simplify(.08))
    mass(m,Z,lod,0,lambda *a:None,deckcol=MEM,cope=CAP,copeslot='metal_panel',back=ZINC2)
    walls(m,Z,lod);drum(m,lod)
    # flat grey cap of the entrance block
    u0,u1,v0,v1=TW
    for x0,x1,y0,y1 in ((u0-.35,u1+.35,v0-.55,v0+.35),(u0-.35,u1+.35,v1-.35,v1+.3),(u0-.35,u0+.35,v0+.35,v1-.35),(u1-.35,u1+.35,v0+.35,v1-.35)):
        m.box(x0,x1,y0,y1,14.38,14.98,'metal_panel',ZINC2,'')
    # roof: the long screen on the south roof and what stands round it
    m.box(9.7,11.0,-4.3,2.9,13.0,14.9,'metal_panel','#77797a','d');m.box(8.6,9.7,1.2,2.4,13.0,14.8,'metal_panel','#77797a','d')
    if lod:m.box(14.6,18.2,12.6,17.2,12.2,13.5,'metal_panel','#9aa0a0','d');return
    m.box(11.0,11.9,1.2,2.4,13.0,14.8,'metal_panel','#77797a','d')
    for k in range(10):m.box(9.66,9.7,-4.0+k*.7,-3.6+k*.7,13.3,14.7,'metal','#5d6061','r')
    rtu(m,16.3,14.0,12.2,3.4,2.0,1.35,lod);rtu(m,16.4,16.9,12.2,2.6,1.6,1.1,lod)
    for x,y in ((-18,-3),(-14,-9),(4,-9),(14,-2),(17,6),(11,15),(8,-10)):vent(m,x,y,13.0,.18,.55)
    hatch(m,-19.5,-8,13.0);hatch(m,13,8,13.0);rtu(m,-16,6.3,9.0,2.2,1.4,1.0,lod)
    # ---- the walk before the entrance: benches, planters, bins
    c=(u0+u1)/2
    for s in (-1,1):
        x=c+s*2.3;m.tube((x,v0-.9,0),(x,v0-.9,.55),.34,.48,n=12,slot='concrete',color='#cfcac0');m.lathe([(.42,.5),(.36,.72),(.0,.95)],n=10,center=(x,v0-.9),slot='paint',color='#56663a')
        face(m,(c+s*6.2-1,-15.45),(c+s*6.2+1,-15.45),lambda f,L:bench(f,1,1.4))
    for s,d in ((1,8.8),(1,10.0)):m.tube((c+s*d,-17.0,0),(c+s*d,-17.0,.95),.3,n=10,slot='metal',color='#34383a')
draw.angle=A
build=turned(draw)
