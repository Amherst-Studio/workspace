"""Parish building of Most Holy Redeemer Church, Russell Street, Hadley (ma-109890_899727): a two-storey house block with a hip roof,
a one-storey hipped block across its north end, a low wing along its east side with a gabled porch to the church court. LOOKS UNPROVEN.

FOUND: parish bulletins (parishesonline.com) name a parish hall. Their front photograph of the church shows, far left, a bit of this
 building: buff brick, a brick pier and a tall pale window. No other picture was found.
 Aerials of 2021 and 2025 (MassGIS): brown shingle roofs like the church's, the porch, roof vents, two condensers in a pen on the west.
MEASURED (2015 public laser scan): every roof plane. Long block eaves 6.4, ridge 10.0, slopes .5; north block eaves 3.1, ridge 6.9;
 east wing .32 down to 3.35; the gabled porch (ridge 4.5); the south entry roof; the small gable on the north hip and the block beside it (9.05).
TAKEN FROM THE CHURCH (cloud_hadley_route9_west_church_1973): brick, shingle, dark boarded band under the eaves, window frames and glass.
INFERRED: two floors in the long block (eaves 6.4); walls .3 inside the roof edges; the block at 9.05 is a chimney; the south entry is closed in.
MADE UP: every window and door, porch posts and rails, lamps, spouts, meters, vents' size, the fence of the condenser pen, walks.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *
from shapely.ops import unary_union

NAME='cloud_hadley_route9_west_parish';IDS=['ma-109890_899727'];A=4.5;SEAT={'ma-109890_899727':0.}
BR='#c8bd9d';FA='#817b73';RF='#8a6a5c';FR='#3f3d39';LF='#4a4440';PALE='#cfc9bb';GL=('#26343a','#33454b','#1f2c33','#2d3b3d','#3b4a4c')

def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    H=dict(slot='roof_asphalt',color=RF,trim=FA,thick=.2)
    main=Body((-11.1,3.35,-17.35,6.05),[(.5,0,12.0),(-.5,0,8.0),(0,.5,15.1),(0,-.5,9.5)],**H)
    north=Body((-10.55,13.4,1.7,16.9),[(.5,0,8.4),(-.5,0,9.9),(0,-.5,11.5),(0,.5,2.3)],**H)
    link=Body((-7.4,1.4,5.0,9.2),[(.5,0,8.4),(-.5,0,5.4)],**H)
    wing=Body((2.9,8.25,-15.0,4.5),[(-.32,0,5.95)],**H)
    sen=Body((.9,8.4,-19.9,-15.0),[(-.32,0,5.95),(0,.32,9.78),(.75,0,2.7)],**H)
    por=Body((5.0,10.9,-8.0,-3.2),[(0,.45,7.0),(0,-.45,2.0),(-.45,0,8.35)],**H)
    gab=Body((-6.0,-2.0,-1.0,2.8),[(.5,0,11.6),(-.5,0,7.6)],**H);gab.cheek=('clapboard',FA)
    bod=[main,north,link,wing,sen,por,gab]
    up=[main,north,link,gab];low=[north,link,wing,sen,por,gab]      # apart, so that the upper floor gets real walls above the low roofs
    N_P=[(-10.25,5.75),(3.05,5.75),(3.05,2.0),(13.1,2.0),(13.1,16.6),(-10.25,16.6)]
    Z=[('lb',(-10.8,3.05,-17.05,5.75),0,dict(bodies=up)),('le',(3.05,7.95,-17.05,2.0),0,dict(bodies=low)),
       ('sp',(1.2,8.1,-19.6,-17.05),0,dict(bodies=low)),('nb',N_P,0,dict(bodies=low))]
    R=unary_union([o.poly for o in bod]+[Polygon(N_P)]).simplify(.005)
    ZZ=tile(list(R.exterior.coords)[:-1],Z,('eave',0,dict(open=True,bodies=bod)))

    def win(x,w,z0,z1,i=0,v=1,h=1):return shop(x,w,z0,z1,v,h,FR,glass=GL[i%5])
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.15<c<hi-w/2-.15
        def row(cs,w,z0,z1,**k):return [win(X(c),w,z0,z1,i,**k) for i,c in enumerate(cs) if inside(c,w)]
        def pair(c,glass=True):return [door(X(c)+t,.02,.92,2.15,LF,FR,glass) for t in(-.49,.49)] if inside(c,2.1) else []
        def one(c,glass=True,z=.02):return [door(X(c),z,.95,2.15,LF,FR,glass)] if inside(c,.95) else []
        if n=='lb' and s=='W' and L>8:
            o=row((-14.7,-11.2,-7.7,-3.6,.0,3.5),1.15,.95,2.35)+row((-14.7,-11.2,-7.7,-3.6,.0,3.5),1.15,3.85,5.3)
        elif n=='lb' and s=='S' and L>5:
            o=row((-8.6,-5.4,-2.2),1.2,.95,2.35)+row((-8.6,-5.4,-2.2,1.5),1.15,3.85,5.3)
        elif n=='lb' and s=='N' and L>3:o=row((-7.9,-.9,1.3),1.0,4.6,5.55)
        elif n=='lb' and s=='E' and L>5:o=row((-14.5,-11.0,-7.5,-4.0,-.8),1.0,5.2,5.95,v=1,h=0)
        elif n=='le' and s=='E' and L>5:
            o=row((-15.2,-12.6,-10.0,-1.4),1.25,.95,2.3)
            if inside(-5.6,2.1):o+=pair(-5.6)+[win(X(c),.42,.35,2.35,2,0,2) for c in(-7.0,-4.2) if inside(c,.42)]
        elif n=='sp' and s=='S' and L>4:o=one(3.0)+row((5.3,6.9),1.0,1.05,2.3)
        elif n=='sp' and s=='E' and L>1.5:o=row((-18.3,),.9,1.05,2.3)
        elif n=='sp' and s=='W' and L>1.5:o=row((-18.3,),.9,1.05,2.3)
        elif n=='nb' and s=='N' and L>10:
            o=one(-4.5)+row((-8.3,-1.6,1.4,4.4,7.4,10.4),1.5,.9,2.35,v=2)
        elif n=='nb' and s=='E' and L>6:o=row((4.0,7.0,13.8),1.5,.9,2.35,v=2)+pair(10.4)
        elif n=='nb' and s=='W' and L>6:o=row((8.0,),1.4,.9,2.35,v=1)+one(10.8,False)
        elif n=='nb' and s=='S' and L>3:o=row((9.7,11.6),1.2,.9,2.35)
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        for w in o:
            if w.get('door'):w['nostep']=True
        def dress(f,L,o):
            if L<.3:return
            top=max(at(f.top,L*t) for t in(.02,.5,.98))
            zb=(6.02 if s=='E' else 5.62) if n=='lb' else 2.62                       # the dark boarded band under the eaves, as on the church
            for a,e in f.top:
                x0,x1=a[0],e[0]
                if x1-x0<.02:continue
                za=max(zb,at(f.low,x0));ze=max(zb,at(f.low,x1,False))
                if a[1]-za<.03 and e[1]-ze<.03:continue
                f.poly([(x0,-.012,za),(x1,-.012,ze),(x1,-.012,max(e[1],ze)),(x0,-.012,max(a[1],za))],'clapboard',FA)
            if lod or L<.6:return
            if at(f.low,L/2)<zb-.2:band(f,o,zb-.05,zb+.05,shade(FA,.75),.03,'wood')
            ground_wall=at(f.low,L/2)<.5
            if ground_wall:splash(f,o,BR,'brick')
            for w in o:
                if w.get('door'):
                    x=(w['x0']+w['x1'])/2;bx(f,w['x0']-.08,w['x1']+.08,0,.45,f.g(x)-.3,max(.015,f.g(x)+.03),PAD,'concrete','bd')
                    hx=w['x1']-.14 if x<L/2 else w['x0']+.14
                    bx(f,hx-.025,hx+.025,-.11,-.04,.95,1.35,'#c8c9c6','metal','b');bx(f,w['x0']+.05,w['x1']-.05,-.12,-.08,.2,.28,'#8f9290','metal','b')
                    bx(f,w['x0']-.1,w['x1']+.1,0,.05,w['z1'],w['z1']+.12,PALE,'concrete','b')
                elif w['x1']-w['x0']>.3 and w['z0']>.4:
                    bx(f,w['x0']-.06,w['x1']+.06,0,.07,w['z0']-.1,w['z0'],PALE,'concrete','b');bx(f,w['x0']-.06,w['x1']+.06,0,.025,w['z1'],w['z1']+.16,shade(BR,.9),'brick','b')
                    if w['z0']<4.8:streaks(f,w['x0'],w['x1'],w['z0']-.1,BR,'brick',seed=int(w['x0']*7+w['z0']),n=2)
            if n=='lb' and s=='W' and L>8:
                for x in(.3,L-.3):spout(f,x,None,FA)
                for u in(-9.4,1.8):
                    if .5<X(u)<L-.5:hood(f,X(u),2.0)
                meter(f,X(-16.4),n=2);gas(f,X(-12.9))
            elif n=='lb' and s=='S' and L>5:pack(f,X(-.3),2.3);condenser(f,X(-7.0))
            elif n=='le' and s=='E' and L>5:
                for u in(-16.7,1.6):
                    if .3<X(u)<L-.3:spout(f,X(u),None,FA)
                for u in(-7.6,-3.6):
                    if .3<X(u)<L-.3:pack(f,X(u),2.1)
            elif n=='sp' and s=='S' and L>4:pack(f,X(2.0),2.15)
            elif n=='nb' and s=='N' and L>10:
                pack(f,X(-3.4),2.1)
                for x in(.3,L-.3):spout(f,x,None,FA)
                hood(f,X(-6.3),2.1)
            elif n=='nb' and s=='E' and L>6:
                pack(f,X(11.9),2.1);spout(f,L-.3,None,FA)
            elif n=='nb' and s=='W' and L>6:
                meter(f,X(14.6));hood(f,X(13.3),1.9);spout(f,X(6.6),None,FA)
        return dict(color=BR,slot='brick',ops=o,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=FA,g=g)

    # ---- the porch to the church court: two posts, beams, the boarded gable end, a slab
    pz=lambda u,v:por.z(u,v)-.2
    for v in(-7.6,-3.6):
        column(m,10.35,v,g(10.35,v)-.3,pz(10.35,v)-.22,.11,'#d8d5cb',8,foot=not lod)
    for v in(-7.6,-3.6):m.box(7.95,10.5,v-.09,v+.09,pz(10.35,v)-.22,pz(10.35,v)-.001,'wood',FA,'')
    m.box(10.26,10.44,-7.51,-3.69,pz(10.35,-7.6)-.22,pz(10.35,-7.6)-.001,'wood',FA,'')
    m.box(7.95,10.6,-7.9,-3.3,g(9.3,-5.6)-.4,g(9.3,-5.6)+.05,'concrete','#b0aca2','d')
    # ---- the chimney block on the north hip
    m.box(-5.9,-2.7,2.9,4.2,6.9,8.9,'brick',BR,'d');m.box(-5.98,-2.62,2.82,4.28,8.9,9.05,'concrete','#8f8b82','')
    if not lod:
        for u in(-5.2,-3.4):m.tube((u,3.55,9.05),(u,3.55,9.3),.16,.14,8,'metal','#55585a')
    # ---- the condensers in their pen on the west
    P=[(-10.3,11.8),(-13.3,11.8),(-13.3,17.0),(-10.3,17.0)]
    for a,c in zip(P,P[1:]):
        def panel(f,L,a=a,c=c):
            z=min(g(*a),g(*c));q(f,0,L,z+.1,z+1.25,0,'#6e6a63','wood');f.poly([(L,.04,z+.1),(0,.04,z+.1),(0,.04,z+1.25),(L,.04,z+1.25)],'wood','#66625b')
            if not lod:
                for x in(0,L/2,L):bx(f,max(0,x-.06),min(L,x+.06),-.05,.02,z-.3,z+1.35,'#625e57','wood','bd')
        face(m,a,c,panel)
    for v in(13.1,15.6):
        z=g(-11.8,v);m.box(-12.4,-11.2,v-.6,v+.6,z-.3,z+.08,'concrete','#9d9a92','d');m.box(-12.3,-11.3,v-.48,v+.48,z+.08,z+.95,'metal_panel','#a9aca8','d')
        if not lod:m.tube((-11.8,v,z+.95),(-11.8,v,z+1.0),.34,n=10,slot='metal',color='#5f6362')
    if lod:return
    # ---- walks at the doors
    for u0,u1,v0,v1 in((-5.3,-3.7,16.6,20.5),(13.1,14.6,9.6,11.2),(2.2,3.8,-21.2,-19.6)):
        z=g((u0+u1)/2,(v0+v1)/2);m.box(u0,u1,v0,v1,z-.3,z+.03,'concrete','#aaa79e','d')
    # ---- roofs
    vents(m,B,[(-5.0,14.9),(-6.5,12.4),(-4.2,9.6),(1.9,2.4)],.4,.11,'#c9cbc6')
    vents(m,B,[(2.6,14.2),(5.4,14.2),(-7.6,-6.0)],.14,.14,'#3f3d3b')
draw.angle=A
build=turned(draw)
