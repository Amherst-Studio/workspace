"""Main building of the Sportsman's Marina, Russell Street, Hadley (ma-108028_899113): a long gabled marina house by the river, newer than the 2015 scan.

FOUND (text): marina listings give a store, boat repair and slips here (slipstreamboating.com/marinas/ma/hadley/sportsmans-marina-3/,
 visithampshirecounty.com/places/sportsmans-marina).
SEEN: state aerials of 2021 and 2025 (dark shingle roof, the lower wing towards the river, the walk along the north-west side). One newspaper picture of
 April 2024 from the marina's yard (gazettenet.com/CL-SA-SportsmanMarina-hg-04022024-54619783) has behind it a wall of grey shingle siding on a base of
 stacked stone with a white window; it is taken to be this building, which is likely but not certain.
MEASURED (USGS public lidar, spring 2024, MA_Western_B24): every roof. Main ridge 9.75 m, slopes .415, eaves 7.45 m (south-east) and 5.1 m (north-west);
 river wing ridge 9.3 m; porch roof 3.35 m; lean-to on the north-east end 4.3 to 4.65 m; the small gable high on that end 8.0 m.
INVENTED: every window and door and their places, porch posts and deck, the braces, the blank sign board, lamps, meters, machines, the colour of walls
 the picture does not show. No name on the sign: none is proven on the wall.
SEAT: 0; the ground here is flat at the building.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_marina';IDS=['ma-108028_899113'];A=48.4;SEAT={'ma-108028_899113':0.}
SID='#84878e';STONE_='#8b857c';TR='#e2e0d8';RF='#48484b';FR='#e4e2db';DOOR='#44505a';BOARD='#e6e3d8';DECK='#8c8172';WALK='#aaa69b'
GL=('#27343b','#35464e','#2f3b40','#222e35','#47555a')

def draw(m,b,lod,pieces):
    g=lambda u,v:0.
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22)
    main=Body((-9.7,13.65,-7.4,9.2),[(0,.4143,10.55),(0,-.419,8.94)],**H)
    wing=Body((-19.1,-9.47,-6.0,8.8),[(0,.4167,8.663),(0,-.413,9.913)],**H)
    lean=Body((13.4,15.2,-7.45,7.85),[(-.24,0,7.9)],**H)
    bay=Body((13.4,16.9,-2.1,3.3),[(0,.41,7.82),(0,-.41,8.18)],**H)
    porch=Body((-18.7,-9.6,-7.6,-5.7),[(0,.06,3.75)],**H)
    bod=[main,wing,lean,bay,porch]
    Z=[('main',(-9.6,13.4,-7.1,8.9),0,dict(bodies=[main])),('wing',(-18.8,-9.6,-5.7,8.5),0,dict(bodies=[wing])),
       ('bay',(13.4,15.0,-1.7,2.9),0,dict(bodies=[bay])),('lean',(13.4,15.0,-7.15,7.55),0,dict(bodies=[lean])),
       ('porch',(-18.7,-9.6,-7.6,-5.7),0,dict(open=True,bodies=[porch]))]
    ZZ=tile([(-19.1,-7.6),(16.9,-7.6),(16.9,9.2),(-19.1,9.2)],Z,('rest',0,dict(open=True,bodies=bod)))

    def ledge(f,o,key):
        """Stacked stone: thin courses of pieces in uneven tones on the foot of the wall."""
        r=random.Random(key);a,e=f.ends;z=.02
        for h in (.2,.15,.22,.14,.2,.17):
            for x0,x1 in free(f,o,a+.01,e-.01,z,z+h,.11):
                x=x0
                while x<x1-.04:
                    w=min(x1-x,r.uniform(.25,.75))
                    if x1-x-w<.15:w=x1-x
                    q(f,x+.008,x+w-.008,z+.006,z+h-.006,r.uniform(.014,.034),shade(STONE_,r.uniform(.78,1.2)),'stone');x+=w
            z+=h
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def win(t,w,z0,z1,v=1,h=1,k=0):o.append(shop(X(t),w,z0,z1,v if not lod else 0,h if not lod else 0,FR,glass=GL[k%5],sill=False,depth=.13))
        def dr(t,w,h=2.15,z0=.14,leaf=DOOR,glass=False,**kw):o.append(door(X(t),z0,w,h,leaf,FR,glass,nostep=True,**kw))
        if n=='main':
            if s=='S' and L>10:                                             # the long side on the drive
                dr(-6.3,1.0,glass=True)
                for i,t in enumerate((-2.6,1.6,6.4,10.6)):win(t,1.7,1.45,2.7,2,1,i)
                for i,t in enumerate((-7.2,-3.4,.4,4.6,8.4,11.6)):win(t,1.25,4.25,5.65,1,1,i+2)
            elif s=='N' and L>10:                                           # towards the bridge road: the low eave
                for i,t in enumerate((-6.4,-2.2,2.4,10.4)):win(t,1.25,1.4,2.55,1,1,i+1)
                dr(6.5,.95)
                for i,t in enumerate((-4.3,.2,4.5,8.6)):win(t,.95,3.45,4.35,1,0,i+3)
            elif s=='E':                                                    # gable over the lean-to
                for t,k in ((-4.6,0),(5.6,3)):
                    if lo<t-.7 and hi>t+.7:win(t,1.15,5.15,6.45,1,1,k)
        elif n=='wing':
            if s=='W' and L>8:                                              # the river end
                dr(-1.2,2.2,2.2,glass=True,bars=(1,0))
                for i,t in enumerate((-3.9,2.6,6.0)):win(t,1.7,1.15,2.65,2,1,i)
                for i,t in enumerate((-3.0,1.4,5.6)):win(t,1.7,4.0,5.5,2,1,i+1)
            elif s=='S' and L>6:                                            # under the porch: the way into the store
                dr(-14.2,1.8,2.2,glass=True,bars=(1,0))
                win(-17.0,1.6,1.25,2.65,2,1,1);win(-11.5,1.8,1.25,2.65,2,1,3)
                for i,t in enumerate((-16.5,-12.4)):win(t,1.3,4.1,5.35,1,1,i+2)
            elif s=='N' and L>6:
                win(-16.4,1.3,1.35,2.6,1,1,2);win(-12.2,1.3,1.35,2.6,1,1,4);win(-14.3,1.2,4.0,5.2,1,1,1)
        elif n=='bay':
            if s=='E':                                                      # the entrance from the parking lot
                dr(.6,1.0,glass=True)
                win(.6-.98,.62,.6,2.3,0,2,1);win(.6+.98,.62,.6,2.3,0,2,3)
                win(.6,2.2,5.0,6.3,3,1,0)
        elif n=='lean':
            if s=='E' and L>3:
                c=(lo+hi)/2
                win(c-1.0,1.3,1.35,2.6,1,1,int(lo)%4);win(c+1.2,1.3,1.35,2.6,1,1,int(hi)%4)
            elif s=='N':o.append(W(X(14.2),.95,.14,2.29,door=True,solid=True,frame=FR,leaf='#9da1a0',depth=.12,sill=False,head=None,nostep=True))
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            if lod:return
            for w in o:casing(f,w,TR,.1,.035)
            ledge(f,o,n+s+str(int(L*10)))
            band(f,o,1.2,1.29,'#b4aea2',.06,'concrete')
            if L>1.6:corner_boards(f,1.29,min(at(f.top,.1),at(f.top,L-.1,False))-.05,TR,.16,.032)
            for i,w in enumerate(o):
                if w['z0']>1.3 and not w.get('door') and i%3==0:streaks(f,w['x0'],w['x1'],w['z0']-.1,SID,'clapboard',i+5,3)
            if n=='bay' and s=='E':
                x=X(.6)
                sign(f,x,3.05,2.6,.75,BOARD,.09,'#4a5054')
                lamp(f,x-1.6,1.95);lamp(f,x+1.6,1.95)
                bx(f,x+.3,x+.34,-.14,-.09,1.05,1.3,'#c6c8c6','metal','b')     # handle
                louvre(f,x,.55,6.65,7.05)
            elif n=='main' and s=='S' and L>10:
                lamp(f,X(-6.3)+1.0,2.25);lamp(f,X(4.0),2.55)
                for t in (-9.3,13.05):spout(f,X(t),6.9,TR)
                hood(f,X(-.4),3.3);hood(f,X(8.5),3.3)
            elif n=='main' and s=='N' and L>10:
                meter(f,X(12.4),n=3);gas(f,X(-8.4))
                lamp(f,X(6.5)+.85,2.2)
                for t in (-9.2,13.0):spout(f,X(t),4.7,TR)
                hood(f,X(4.4),2.1);condenser(f,X(-.1),.47)
            elif n=='main' and s=='E':
                for t in (-.0,):
                    if lo<-3 and hi>-2:hood(f,X(-2.8),5.4)
            elif n=='wing' and s=='W' and L>8:
                louvre(f,X(1.5),1.0,7.05,7.95)
                lamp(f,X(-1.2)-1.45,2.25);lamp(f,X(-1.2)+1.45,2.25)
                for t in (-5.3,8.1):spout(f,X(t),5.7,TR)
            elif n=='wing' and s=='S' and L>6:
                pack(f,X(-12.9),2.55);pack(f,X(-15.6),2.55)
                sign(f,X(-14.2),2.55,2.0,.5,BOARD,.08,'#4a5054')
            elif n=='wing' and s=='N' and L>6:
                condenser(f,X(-10.6),.47);spout(f,X(-18.4),5.8,TR)
        return dict(color=SID,slot='clapboard',ops=o,base=(1.2,'stone',STONE_),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- porch posts and deck on the drive side of the river wing
    for u in (-18.45,-15.6,-12.65,-9.9):
        m.box(u-.09,u+.09,-7.45,-7.27,-.4,3.1,'wood',TR,'d')
        if not lod:m.box(u-.13,u+.13,-7.49,-7.23,.1,.4,'wood',TR,'d')
    if not lod:m.box(-18.36,-9.99,-7.43,-7.29,2.93,3.088,'wood',TR,'')
    def slab(u0,u1,v0,v1,up,color=WALK,slot='concrete'):
        m.box(u0,u1,v0,v1,-.35,up,slot,color,'d')
    slab(-18.7,-9.6,-7.58,-5.7,.12,DECK,'wood')
    nk=8 if not lod else 1
    for i in range(nk):                                                 # the walk along the north-west wall and round the river end
        a,c=-20.0+34.4*i/nk,-20.0+34.4*(i+1)/nk
        slab(a,c-.015 if i<nk-1 else c,9.25,10.35,.09+.004*(i%2),shade(WALK,1-.05*(i%3)))
    slab(-20.0,-18.82,-6.0,9.249,.085);slab(-18.82,-9.6,8.5,9.249,.07,shade(WALK,.92));slab(-9.599,14.4,8.9,9.249,.072,shade(WALK,.92))
    slab(15.02,16.6,-.9,2.1,.1)                                          # landing before the entrance
    # ---- braces under the high gable
    if not lod:
        for v in (-1.55,2.75):
            m.tube((14.95,v,5.1),(16.5,v,6.72),.075,n=4,slot='wood',color=TR)
            m.box(14.99,16.75,v-.07,v+.07,6.72,6.86,'wood',TR,'')
        m.box(16.59,16.73,-1.606,2.806,6.733,6.848,'wood',TR,'')
    if lod:return
    # ---- gutters along the eaves
    for u0,u1,v,z,o in ((-9.55,13.62,-7.4,7.47,-1),(-9.55,13.62,9.2,5.08,1),(-19.05,-9.75,8.8,6.27,1),(-19.05,-9.75,-6.0,6.15,-1)):
        gutter(m,u0,u1,v,z-.05,o,TR)
    gutter(m,-18.65,-9.65,-7.6,3.24,-1,TR,.11,.11)
    # ---- by the store door: an ice chest and a bench; a bench towards the river
    m.box(-13.22,-12.5,-6.3,-5.75,.12,1.08,'metal_panel','#d8dbda','d');m.box(-13.24,-12.48,-6.34,-5.75,1.081,1.16,'metal','#9aa3a8','d')
    m.box(-13.12,-12.6,-6.315,-6.301,.55,.82,'paint','#3f6d8f','')
    for u,v0,v1 in ((-19.55,2.9,4.7),):
        m.box(u-.2,u+.22,v0,v1,.45,.52,'wood','#8a6a48','');m.box(u+.18,u+.26,v0,v1,.62,.98,'wood','#80613f','')
        for v in (v0+.12,v1-.12):m.box(u-.14,u+.16,v-.04,v+.04,.07,.449,'metal','#3d3f40','d');m.box(u+.19,u+.24,v-.04,v+.04,.521,.619,'metal','#3d3f40','')
    for v0,v1 in ((-2.1,-1.7),(2.9,3.3)):                               # the lean-to roof's end corner beside the high bay
        z0,z1=7.9-.24*15.0,7.9-.24*15.2
        m.poly([(15.0,v0,z0),(15.2,v0,z1),(15.2,v1,z1),(15.0,v1,z0)],'roof_asphalt',RF)
        m.poly([(15.2,v0,z1-.22),(15.2,v1,z1-.22),(15.2,v1,z1),(15.2,v0,z1)],'wood',TR)
        m.poly([(15.0,v1,z0-.22),(15.2,v1,z1-.22),(15.2,v0,z1-.22),(15.0,v0,z0-.22)],'wood',shade(TR,.9))
    # ---- ridge caps and roof pipes
    for u0,u1,v,z,k in ((-9.6,13.64,-1.93,9.752,.415),(-19.09,-9.62,1.51,9.29,.415)):
        ridgecap(m,u0,u1,v,z,k,shade(RF,1.15))
    vents(m,B,[(2.3,-1.75),(-4.7,-1.85)],.42,.11,'#c3c5c3')
    vents(m,B,[(6.0,1.8),(-14.0,-1.0)],.35,.06)

draw.angle=A
build=turned(draw)
