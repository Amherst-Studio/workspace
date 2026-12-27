"""House of the early 1900s on West Street, Hadley (ma-109556_900079): front gable to the street, a broad cross gable to the south, a porch round the east
and south sides, a low rear wing with a single-pitch roof, black solar panels. A home: outside only.

LOOKS UNPROVEN: no picture of any side from the ground was found (see out/research/ma-109556_900079.md).
READ (text only): National Register nomination, Hadley Center Historic District boundary increase (npgallery.nps.gov): the data sheet has a Queen Anne
 house of 1909 at this place in West Street (matched by position on a public map); no description and no photograph of it.
SEEN (public aerials, MassGIS 2021 and 2025): plan, light grey roofs, black solar panels on the south slopes, a roof window on the north slope, pale
 terrace south of the rear wing, the looping drive. The western end of the record outline is open paving today.
MEASURED (public laser scan of spring 2024): main roof (ridge 9.58, slopes .66/.65, eaves 6.2), south cross gable (ridge 9.55, slopes .79), porch roof
 (3.3 to 4.1, hipped ends), rear wing roof (one pitch, .2, 3.2 to 5.0), the chimney (10.8). In the 2015 scan the wing had a gable roof and there was a
 further low part to the west; both are gone, so this model follows 2024.
INVENTED: every wall, window, door and colour, shingled gables, porch posts, rails, lattice and steps, chimney brick, lamps, meters, downpipes.
SEAT: 0."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_antique_house';IDS=['ma-109556_900079'];A=4.69;SEAT={'ma-109556_900079':0.}
WAL='#dcd9ca';ELL='#d5d2c4';TR='#efede4';STN='#837870';DOORC='#37463d';RH='#9d9f9c';RW='#8f918e';RP='#989a97';DECK='#8b857a';LAT='#e2e0d6';PV='#1b1e24';BRK='#8b5042'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#56646b')
FL=.58                                                                    # porch deck and ground floor

def draw(m,b,lod,pieces):
    g=ground(IDS[0],square(uv(b['ring'],A)),0.)
    H=dict(slot='roof_asphalt',trim=TR,thick=.2)
    mb=Body((-1.75,13.5,-5.8,4.75),[(0,.66,10.1),(0,-.65,9.2)],color=RH,**H)
    xg=Body((-1.75,6.65,-5.8,-.3),[(.79,0,7.68),(-.79,0,11.55)],color=RH,**H)
    wb=Body((-10.95,-1.43,-1.55,7.85),[(0,-.2,4.76)],color=RW,**H)
    PO=[(-3.95,-8.65),(15.55,-8.65),(15.55,4.1),(13.2,4.1),(13.2,-5.5),(-1.45,-5.5),(-1.45,-4.4),(-3.95,-4.4)]
    pb=Body(PO,[(0,.245,5.42),(-.35,0,8.73),(.2,0,4.11),(0,0,4.25)],slot='roof_asphalt',color=RP,trim=TR,thick=.16)
    foot=[(-1.45,-8.3),(15.3,-8.3),(15.3,4.45),(-1.45,4.45),(-1.45,7.35),(-10.7,7.35),(-10.7,-1.2),(-1.45,-1.2),(-1.45,-4.3),(-3.8,-4.3),(-3.8,-8.3)]
    Z=[('house',(-1.45,13.2,-5.5,4.45),0,dict(bodies=[mb,xg])),('wing',(-10.7,-1.45,-1.2,7.35),0,dict(bodies=[wb])),
       ('porch',PO,0,dict(open=True,bodies=[pb]))]
    ZZ=tile(foot,Z,('rest',0,dict(open=True,bodies=[])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];gr=nb is None or nb['o'].get('open')
        def win(t,w,z0,z1,v=1,h=1,**kw):
            x=X(t)
            if x-w/2>.18 and x+w/2<L-.18:o.append(shop(x,w,z0,z1,v,h,TR,glass=GL[int(abs(t*3+z0*2))%5],depth=.13,**kw))
        def dr(t,w=.95,leaf=DOORC,glass=True,z0=FL+.03,**kw):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(door(x,z0,w,2.15,leaf,TR,glass,nostep=True,**kw))
        W1=(1.25,2.85);W2=(4.4,5.8)
        if n=='house':
            if s=='E':
                dr(-2.9,1.05)
                for t in (.6,1.7):win(t,.85,*W1)
                for t in (-3.3,-.4,2.6):win(t,.92,*W2)
                win(-1.22,.6,7.25,8.35,0,1);win(-.24,.6,7.25,8.35,0,1)
            elif s=='S':
                for t in (.3,1.45,2.6):win(t+1.0,.85,*W1)
                dr(7.2,.95,leaf='#6c3f36')
                for t in (9.7,11.7):win(t,.95,*W1)
                for t in (1.0,3.9):win(t,.95,*W2)
                for t in (8.3,11.3):win(t,.92,*W2)
                win(2.45,1.1,7.1,8.25,1,1)
            elif s=='N':
                for t in (.6,3.9,7.6,11.3):win(t,.92,1.3,2.85);win(t,.92,*W2)
            elif s=='W' and L>2:
                t=(p0[1]+p1[1])/2
                if L>7:win(-.7,.7,7.2,8.2,0,1)
                win(t,.85,*W1) if t<-2 else None
                win(t,.85,*W2) if L>2.6 else None
        elif n=='wing':
            if s=='S':
                dr(-2.9,.95,z0=.12)
                for t in (-5.4,-6.5):win(t,.85,1.0,2.4)
                win(-9.2,.95,1.0,2.4)
                for t in (-4.4,-8.0):win(t,.8,3.2,4.35)
            elif s=='N':
                for t in (-3.2,-6.0,-8.8):win(t,.9,.95,2.3)
            elif s=='W' and L>3:
                for t in (.6,3.0,5.4):win(t,.9,.95,2.35)
                win(1.2,.7,3.15,4.05,0,1)
        def dress(f,L,o):
            if L<.45 or lod:return
            has=lambda t,r=.5:r<X(t)<L-r
            for w in o:casing(f,w,TR,.1,.035)
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            base=max(g(*p0),g(*p1))+(.5 if n=='house' else .3)
            if gr:splash(f,o,STN,'stone',.08,.014)
            low=base if gr else at(f.low,L/2)
            col=WAL if n=='house' else ELL
            corner_boards(f,low,top-.05,TR,.18,.035)
            x0,x1=None if f.seam[0] else .2,None if f.seam[1] else L-.2
            if gr:band(f,o,base-.02,base+.14,TR,.045,'wood',x0=x0,x1=x1)
            if n=='house':
                hi=max(at(f.top,L*k/8) for k in range(1,8))
                if s=='E' or (s=='S' and f.seam[0] is False) or (s=='W' and L>7):
                    # flared belt and courses of shingles in the gable
                    bx(f,0,L,0,.11,6.0,6.1,TR,'wood','') if s=='E' else None
                    zz=6.32
                    while zz<hi-.25:
                        a=None
                        for i in range(0,int(L*10)+1):
                            x=min(L-.02,max(.02,i/10))
                            inside=at(f.top,x)>zz+.1 and all(not(w['x0']-.14<x<w['x1']+.14 and w['z0']-.14<zz<w['z1']+.18) for w in o)
                            if inside and a is None:a=x
                            if a is not None and (not inside or i==int(L*10)):
                                if x-a>.25:q(f,a,x-.04,zz,zz+.035,.012,shade(col,.86),'wood')
                                a=None
                        zz+=.24
                if s=='N':
                    band(f,o,top-.3,top-.03,TR,.045,'wood',x0=x0,x1=x1)
                    spout(f,.28,top-.3,TR);spout(f,L-.28,top-.3,TR)
                    if has(2.3):meter(f,X(2.3))
                    if has(5.8):hood(f,X(5.8),1.6)
                    if has(9.4):gas(f,X(9.4))
                    for t in (3.9,11.3):has(t,.6) and streaks(f,X(t)-.4,X(t)+.4,1.22,col,'clapboard',int(t*5),2)
                if s=='E':
                    if has(-1.9,.2):lamp(f,X(-1.9),2.15)
                if s=='S' and has(6.3,.2):lamp(f,X(6.3),2.15)
            else:
                if s=='S' and has(-1.95,.15):lamp(f,X(-1.95),2.0)
                if s=='N':
                    spout(f,.22,top-.2,TR);spout(f,L-.22,top-.2,TR)
                    if has(-7.4):condenser(f,X(-7.4))
                if s=='W' and L>3:
                    if has(4.2,.2):meter(f,X(4.2),n=1)
                    for t in (.6,5.4):has(t,.6) and streaks(f,X(t)-.4,X(t)+.4,.9,col,'clapboard',int(t*9)+3,2)
        return dict(color=WAL if n=='house' else ELL,slot='clapboard',ops=o,base=((.5 if n=='house' else .28),'stone',STN),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- porch: deck, posts, beam, rails, lattice, steps
    DK=[(-3.8,-8.3),(15.3,-8.3),(15.3,3.9),(13.2,3.9),(13.2,-5.5),(-1.45,-5.5),(-1.45,-4.5),(-3.8,-4.5)]
    floor(m,DK,FL,-.8,DECK,'wood','#6e6a62')
    zr=lambda u,v:pb.z(u,v)-.16
    P=[(-3.65,-4.65),(-3.65,-8.15),(-.2,-8.15),(3.4,-8.15),(6.3,-8.15),(8.2,-8.15),(11.7,-8.15),(15.15,-8.15),(15.15,-4.2),(15.15,-1.9),(15.15,1.0),(15.15,3.75)]
    for u,v in P:
        top=zr(u,v)-.27
        m.box(u-.09,u+.09,v-.09,v+.09,FL,FL+.55,'wood',TR,'d')
        if not lod:
            m.tube((u,v,FL+.55),(u,v,top-.2),.07,.058,8,'wood',TR,caps=False)
            m.box(u-.1,u+.1,v-.1,v+.1,top-.2,top,'wood',TR,'')
        else:m.box(u-.07,u+.07,v-.07,v+.07,FL+.55,top,'wood',TR,'du')
    ring=[(-3.65,-4.5),(-3.65,-8.15),(15.15,-8.15),(15.15,3.9)]
    for a,c in zip(ring,ring[1:]):                                        # beam under the eaves
        du,dv=c[0]-a[0],c[1]-a[1]
        if abs(du)>abs(dv):m.box(min(a[0],c[0])-.08,max(a[0],c[0])+.08,a[1]-.08,a[1]+.08,zr(3,a[1])-.27,zr(3,a[1])-.005,'wood',TR,'')
        else:
            z0=zr(a[0],-7.2)-.29
            m.box(a[0]-.07,a[0]+.07,min(a[1],c[1])+.085,max(a[1],c[1])-.085,z0,z0+.25,'wood',TR,'')
    if lod:return
    # rails between the posts; open at the front steps and at the south steps
    for a,c in zip(P,P[1:]):
        if (a,c) in (((6.3,-8.15),(8.2,-8.15)),((15.15,-4.2),(15.15,-1.9))):continue
        L=math.dist(a,c);d=((c[0]-a[0])/L,(c[1]-a[1])/L)
        balustrade(m,(a[0]+d[0]*.09,a[1]+d[1]*.09),(c[0]-d[0]*.09,c[1]-d[1]*.09),FL,.82,TR,.17)
    # lattice under the deck
    for p0_,p1_ in (((-3.8,-8.3),(6.3,-8.3)),((8.2,-8.3),(15.3,-8.3)),((15.3,-8.3),(15.3,-4.15)),((15.3,-1.95),(15.3,3.9)),((-3.8,-4.5),(-3.8,-8.3))):
        def lat(f,L):
            q(f,0,L,-.45,FL-.1,.012,'#4a4a44','wood')
            x=.1
            while x<L-.1:q(f,x,x+.05,-.45,FL-.1,.026,LAT,'wood');x+=.22
            bx(f,0,L,.0,.05,FL-.12,FL-.02,TR,'wood','')
        face(m,p0_,p1_,lat)
    flight(m,(15.3,-4.1),(15.3,-2.0),FL,g(15.3,-3.0),color='#8f8a80',slot='wood',rail=TR)
    flight(m,(6.35,-8.3),(8.15,-8.3),FL,g(7.2,-8.3),color='#8f8a80',slot='wood',rail=TR)
    # ---- terrace south of the rear wing, step at its door
    floor(m,(-10.4,-3.81,-4.4,-1.21),g(-7,-2.5)+.05,-.8,'#b5b1a6','concrete','#908c82')
    m.box(-3.6,-2.2,-1.75,-1.21,-.5,.11,'concrete','#a5a197','d')
    # ---- chimney, roof windows, solar panels, vents, gutters, ridge
    stack(m,8.65,-.72,8.9,10.85,.72,.62,color=BRK,pots=1)
    skylight(m,6.4,2.3,.8,1.1,mb.z)
    def panel(u0,u1,v0,v1):
        Pn=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];up=lambda p,e:(p[0],p[1],mb.z(*p)+e)
        m.poly([up(p,.09) for p in Pn],'glass',PV)
        for i in range(4):a,c=Pn[i],Pn[(i+1)%4];m.poly([up(a,.03),up(c,.03),up(c,.09),up(a,.09)],'metal','#4a4c50')
    for i in range(6):
        u=6.1+i*1.08
        for j,(v0,v1) in enumerate(((-4.55,-2.95),(-2.88,-1.28))):
            if not(j==1 and i==2):panel(u,u+1.02,v0,v1)
    panel(-1.25,-.3,-2.75,-1.15);panel(-.22,.72,-2.75,-1.15)
    for u,v in ((8.5,-2.1),):
        z0=mb.z(u,v);m.box(u-.25,u+.25,v-.22,v+.22,z0,z0+.17,'metal','#dcdcd6','d')
    ridgecap(m,-1.72,8.28,-.69,9.645,.65,shade(RH,.86),.2);ridgecap(m,9.02,13.47,-.69,9.645,.65,shade(RH,.86),.2)
    for u0,u1,v,out,zf in ((6.66,13.45,-5.8,-1,mb),(-1.7,13.45,4.75,1,mb),(-10.9,-1.5,7.85,1,wb)):
        gutter(m,u0,u1,v,zf.z((u0+u1)/2,v)-.05,out,'#d8d7cf',.1,.11)
    vents(m,B,[(3.2,2.0),(10.8,1.4),(-6.5,3.5)],.35,.055)

draw.angle=A
build=turned(draw)
