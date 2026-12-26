"""Manny's TV & Appliances, Russell Street, Hadley (ma-108753_899351): a white metal gable roof with cross gables and a cupola, built 2017-18.

FOUND (text): the store moved in 2018 into a new building of about 7,200 sq ft at the western end of the Hadley Village Barn Shops; the town's historic
 overlay asked for a pitched roof, a cupola was foreseen (Daily Hampshire Gazette, August 2017,
 gazettenet.com/2017/08/03/new-retail-store-eyed-for-village-barns-site-in-hadley-11661596/).
MEASURED (USGS public lidar, spring 2024, MA_Western_B24): ridge 9.6 m, slope .5, roof edges; three small cross gables on the east and three on the west
 (ridge 5.2), the wide east cross gable (ridge 7.05) with a smaller porch gable in front of it (5.3), the hood on the north (3.9), the cupola (top 11.75),
 the faces of the east and west walls. The 2015 scan of scan/ shows bare ground here: the building is newer.
SEEN (state aerials 2021 and 2025, from above only): white roof, cupola, walk and two planting beds along the east side with the path to the door under
 the wide gable, walk and planting along the south side, grass on the west.
MADE UP (no photograph of any side was found): wall, base and trim colours, every window and door, porch posts, sign boards and where they hang (the
 name is the business's, set in plain red letters), loading door and everything on the back, lamps, meters, machines.
SEAT: 0; the floor is .12 m over the ground of the lidar.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_whiteroof';IDS=['ma-108753_899351'];A=2.69;SEAT={'ma-108753_899351':0.}
SID='#cbc7bd';BAS='#877f74';TR='#edece6';RF='#dcdfde';FR='#e9e7e0';DOOR='#3f4648';RED='#a81f27';BOARD='#f1efe8';IRONW='#44474a'
GL=('#2b383e','#3f5057','#313c40','#27333a','#566066')
U0,U1,V0,V1=-10.25,11.25,-16.0,14.9          # walls
E0,E1,VS,VN=-11.1,12.1,-16.5,15.4            # roof edges
RU=.67;CV=-.45                               # ridge line, middle of the wide east gable
SM=(-12.6,-.6,11.3);SE=(-12.6,11.3)          # small cross gables, west and east

def draw(m,b,lod,pieces):
    R=[(u+.55,v-.55) for u,v in uv(b['ring'],A)];g=ground(IDS[0],R,0.)
    H=dict(slot='roof_seam',color=RF,trim=TR,thick=.2)
    main=Body((E0,E1,VS,VN),[(.499,0,9.247),(-.5007,0,9.919)],**H)
    gab=lambda u0,u1,c,h,z,k=.5:Body((u0,u1,c-h,c+h),[(0,k,z-k*c),(0,-k,z+k*c)],**H)
    bod=[main,gab(3.5,11.9,CV,6.3,7.05)]+[gab(E0,-7.5,c,3.0,5.2) for c in SM]+[gab(7.6,E1,c,2.9,5.2) for c in SE]
    Z=[('main',(U0,U1,V0,V1),0,dict(bodies=bod))]
    ZZ=tile([(U0,V0),(U1,V0),(U1,V1),(U0,V1)],Z,('rest',0,dict(open=True,bodies=[main])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[]
        def win(t,w,z0,z1,v=2,h=1,k=0):o.append(shop(X(t),w,z0,z1,v if not lod else 0,h if not lod else 0,FR,glass=GL[k%5],sill=False,depth=.14))
        def dr(t,w,h=2.15,leaf=DOOR,glass=False,**kw):o.append(door(X(t),.1,w,h,leaf,FR,glass,nostep=True,**kw))
        if s=='E':                                                      # the shop front on the parking lot
            for i,t in enumerate((-13.1,-9.7,-6.0,5.0,8.6,12.0)):win(t,2.5,.85,2.95,3,1,i)
            dr(CV,1.9,2.3,glass=True,bars=(1,0))
            for t,k in ((CV-1.56,1),(CV+1.56,3)):win(t,.78,.36,2.4,0,1,k)
            win(CV,3.6,2.45,3.05,5,0,2)
        elif s=='N':
            dr(0.,1.0,glass=True)
            for i,t in enumerate((-7.4,-4.1,4.2,7.6)):win(t,1.9,.85,2.75,2,1,i+1)
            for i,t in enumerate((-2.0,2.2)):win(t,1.15,4.5,5.85,1,1,i)
        elif s=='S':
            for i,t in enumerate((-7.6,-4.4,-1.2,2.0,5.2)):win(t,1.7,1.0,2.7,1,1,i+2)
            dr(8.9,1.0,glass=True)
            for i,t in enumerate((-2.0,2.2)):win(t,1.15,4.5,5.85,1,1,i+3)
        else:
            for i,t in enumerate((-13.0,-7.0,-3.0,9.5,13.0)):win(t,1.2,1.7,2.8,1,0,i)
            dr(1.5,1.6,2.2)
            o.append(W(X(-10.2),2.5,.06,2.9,door=True,solid=True,frame=FR,leaf='#a3a7a5',depth=.14,sill=False,head=None,nostep=True))
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            if lod:return
            for w in o:casing(f,w,TR,.1,.035)
            splash(f,o,BAS,'stone',.18)
            band(f,o,.75,.84,TR,.05,'wood')
            corner_boards(f,.84,3.55,TR,.2,.035)
            for w in o:                                                 # sills, and rain marks under some
                if w['z0']>.7 and w['z1']<3.0 and not w.get('door'):bx(f,w['x0']-.14,w['x1']+.14,0,.09,w['z0']-.16,w['z0']-.1,TR,'wood','b')
            for i,w in enumerate(o):
                if i%2==0 and 1.3<w['z0']<2.0:streaks(f,w['x0'],w['x1'],w['z0']-.18,SID,'clapboard',i+3,3)
            if s=='E':
                x=X(CV)
                for d in (-.14,.14):bx(f,x+d-.022,x+d+.022,-.1,-.05,.95,1.45,'#b9bcbb','metal','b')
                for d in (-1.35,1.35):lamp(f,x+d*1.55,2.2)
                for c in SE:louvre(f,X(c),.6,4.42,4.82)
                for t in (-15.4,-11.4,-7.85,6.8,10.3,14.3):lamp(f,X(t),2.65)
                for t in (-4.1,3.2):lamp(f,X(t),2.45)
                for t,w in ((V0+.34,0),(V1-.34,0)):spout(f,X(t),3.9,TR)
            elif s=='W':
                for c in SM:louvre(f,X(c),.6,4.3,4.75)
                for t in (V0+.34,-6.0,6.0,V1-.34):spout(f,X(t),3.8,TR)
                x=X(-10.2);bx(f,x-1.24,x+1.24,-.11,-.012,.07,2.89,'#a9adab','metal_panel','b')      # roll-up door for deliveries
                for k in range(1,9):q(f,x-1.22,x+1.22,.07+k*.31,.1+k*.31,-.004,'#777b7a','metal')
                meter(f,X(5.6),n=3);gas(f,X(7.4))
                for t in (-10.2,1.5):pack(f,X(t),3.15)
                for t in (4.0,11.3):hood(f,X(t),3.1)
                for t,k in ((-13.0,4),(9.5,7)):streaks(f,X(t)-.5,X(t)+.5,1.55,SID,'clapboard',k,2)
            else:
                for t in (U0+.3,U1-.3):spout(f,X(t),3.8,TR)
                louvre(f,X(RU),1.1,7.35 if s=='S' else 8.0,8.3 if s=='S' else 8.65)
                if s=='S':
                    lamp(f,X(8.9)+.85,2.3);gas(f,X(-9.3))
                else:
                    lamp(f,X(0.)-.85,2.3);lamp(f,X(0.)+.85,2.3)
        return dict(color=SID,slot='clapboard',ops=o,base=(.75,'stone',BAS),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    cupola(m,RU,-.5,9.0,11.05,1.38,TR,'#53585a',lod,.7)
    if not lod:
        for u in (-.7,.7):
            for v in (-.7,.7):m.box(RU+u-.07,RU+u+.07,-.5+v-.07,-.5+v+.07,9.1,11.05,'wood',TR,'du')
        m.tube((RU,-.5,11.72),(RU,-.5,12.05),.03,n=6,slot='metal',color=IRONW)
    # ---- ridge cap
    m.box(RU-.14,RU+.14,VS+.01,-1.22,9.55,9.65,'metal',RF,'');m.box(RU-.14,RU+.14,.22,VN-.01,9.55,9.65,'metal',RF,'')

    def hood_roof(axis,w0,w1,c,half,ridge,k,posts,face_slot=True):
        """Small gable roof on posts in front of a wall. axis 'u': it runs out along u from w0 to w1, centred on v=c."""
        P=(lambda d,t,z:(d,c+t,z)) if axis=='u' else (lambda d,t,z:(c-t,d,z))
        ze=ridge-k*half;th=.14
        for sg in (1,-1):
            Q=[P(w0,0,ridge),P(w1,0,ridge),P(w1,sg*half,ze),P(w0,sg*half,ze)]
            if sg<0:Q=Q[::-1]
            Q=Q[::-1]
            m.poly(Q,'roof_seam',RF);m.poly([(x,y,z-th) for x,y,z in Q[::-1]],'wood',TR)
            E=[P(w1,0,ridge-th),P(w1,sg*half,ze-th),P(w1,sg*half,ze),P(w1,0,ridge)];m.poly(E if sg>0 else E[::-1],'wood',TR)
            S=[P(w1,sg*half,ze-th),P(w0,sg*half,ze-th),P(w0,sg*half,ze),P(w1,sg*half,ze)];m.poly(S if sg>0 else S[::-1],'wood',TR)
        d=w1-.22;z0=ze-th-.05
        for dd,flip in ((d,False),(d-.08,True)):                        # boarded gable
            T=[P(dd,-half+.3,z0),P(dd,half-.3,z0),P(dd,0,ridge-th-.01)];m.poly(T[::-1] if flip else T,'clapboard',SID)
        for sg in (-1,1):
            a=P(d-.05,sg*(half-.25),0);zg=g(min(a[0],U1),min(a[1],V1))
            x,y=a[0],a[1];m.box(x-.11,x+.11,y-.11,y+.11,zg-.4,z0-.22,'wood',TR,'du') if posts else None
            if posts and not lod:m.box(x-.16,x+.16,y-.16,y+.16,zg-.3,zg+.3,'stone',BAS,'d')
        lo,hi=sorted((P(d-.19,-half+.14,0)[:2],P(d+.04,half-.14,0)[:2]))
        m.box(min(lo[0],hi[0]),max(lo[0],hi[0]),min(lo[1],hi[1]),max(lo[1],hi[1]),z0-.22,z0,'wood',TR,'')
        return z0
    # porch gable over the main door, under the wide cross gable
    zp=hood_roof('u',U1-.02,12.95,CV,3.4,5.3,.45,True)
    hood_roof('v',V1-.02,17.45,0.,2.25,3.9,.42,True)
    m.box(U1+.3,U1+1.35,CV-.85,CV+.85,g(U1,CV)+.05,.14,'paint','#3a3432','d')         # mat at the door
    if not lod:
        for d in (-.9,.9):m.box(U1+.85,U1+1.05,CV+d-.1,CV+d+.1,zp-.3,zp-.24,'lit_glass','#eee4bd','')
    # ---- signs: a board across the porch front, and one in the north gable towards Route 9
    x=12.82;zb=zp-.74
    m.box(x-.05,x+.03,CV-2.55,CV+2.55,zb,zp-.2,'paint',BOARD,'')
    letters(m,"Manny's",x+.03,CV-1.25,zb+.1,.4,math.pi/2,.035,'paint',RED,'sans',lod)
    letters(m,'TV & APPLIANCES',x+.03,CV+1.05,zb+.15,.2,math.pi/2,.02,'paint',RED,'sans',lod)
    m.box(RU-2.9,RU+2.9,V1,V1+.07,6.1,7.75,'paint',BOARD,'')
    letters(m,"Manny's",RU,V1+.07,6.72,.82,math.pi,.05,'paint',RED,'sans',lod)
    letters(m,'TV & APPLIANCES',RU,V1+.07,6.27,.3,math.pi,.025,'paint',RED,'sans',lod)
    # ---- walks, planting beds and back steps
    def slab(u0,u1,v0,v1,color='#aba79d',up=.05,slot='concrete'):
        nu=max(1,round((u1-u0)/3));nv=max(1,round((v1-v0)/3))
        for i in range(nu):
            for j in range(nv):
                a,c=u0+(u1-u0)*i/nu,u0+(u1-u0)*(i+1)/nu;d,e=v0+(v1-v0)*j/nv,v0+(v1-v0)*(j+1)/nv
                m.poly([(p,q_,g(p,q_)+up) for p,q_ in ((a,d),(c,d),(c,e),(a,e))],slot,color)
                if lod:continue
                for on,P,Q in ((j==0,(a,d),(c,d)),(i==nu-1,(c,d),(c,e)),(j==nv-1,(c,e),(a,e)),(i==0,(a,e),(a,d))):      # edges down into the ground
                    if on:h,k=g(*P)+up,g(*Q)+up;m.poly([(*P,h-.35),(*Q,k-.35),(*Q,k),(*P,h)],slot,shade(color,.9))
    slab(U1+.01,U1+1.1,V0,V1,up=.07);slab(13.0,14.3,V0,V1,up=.07);slab(U1+1.1,13.0,CV-2.4,CV+2.4,up=.072)
    slab(U0+.5,U1+1.1,V0-1.5,V0-.7,up=.07);slab(-1.0,1.0,V1+.01,17.6,up=.07);slab(7.9,9.9,V0-.7,V0-.01,up=.075)
    slab(U0-1.5,U0-.01,-12.0,-8.4,up=.06);slab(U0-1.3,U0-.01,.4,2.6,up=.062)
    for v0,v1 in ((V0+.1,CV-2.5),(CV+2.5,V1-.1)):slab(U1+1.1,13.0,v0,v1,'#5c4a3b',.045,'stone')
    slab(U0+.5,7.8,V0-.7,V0-.01,'#5c4a3b',.045,'stone')
    if lod:return
    def shrub(u,v,r,h,color):
        z=g(min(u,U1),max(v,V0));m.tube((u,v,z-.1),(u,v,z+h*.55),r*.75,r,7,'paint',color,caps=False);m.tube((u,v,z+h*.55),(u,v,z+h),r,r*.3,7,'paint',shade(color,1.08))
    for i,v in enumerate((-14.6,-13.0,-11.4,-9.8,-8.2,-6.6,-5.0,4.2,5.8,7.4,9.0,10.6,12.2,13.6)):shrub(12.5,v,.34+.05*(i%3),.55+.08*((i*2)%3),('#4a5638','#59603d','#44503a')[i%3])
    for i,u in enumerate((-9.0,-7.4,-5.8,-4.2,-2.6,-1.0,.6,2.2,3.8,5.4)):shrub(u,V0-.38,.27+.04*(i%3),.45+.07*(i%2),('#55603c','#465237')[i%2])
    for t in (-12.2,-8.2):m.tube((U0-1.2,t,g(U0,t)-.3),(U0-1.2,t,g(U0,t)+1.0),.09,n=8,slot='metal',color=YEL)
    for t in (3.9,5.0):                                                  # air handling machines at the back
        z=g(U0,t)-.02;m.box(U0-1.15,U0-.25,t-.45,t+.45,z-.3,z+.1,'concrete','#99958c','d');m.box(U0-1.08,U0-.32,t-.38,t+.38,z+.101,z+.95,'metal_panel','#a9aca8','d')
        m.tube((U0-.7,t,z+.95),(U0-.7,t,z+1.0),.3,n=10,slot='metal',color='#5f6362')
    for u,v in ((-4.5,6.0),(5.0,-8.5)):vents(m,B,[(u,v)],.35,.09,'#b9bcbb')

draw.angle=A
build=turned(draw)
