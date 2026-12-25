"""The Italianate house split into three flats, South Prospect Street, Amherst (toa-9239), about 1870.

READ (National Register form of the Lincoln-Sunset district, text only; the house is very likely this one): Italianate, two storeys, hipped roof covered
 with metal, a small gable in the middle of the front with a round-headed 6/6 attic window; three-bay front; moulded window crowns with corners that
 flare out; walls covered with asphalt shingles in the 20th century; a hip-roofed porch with a low gable in the middle, a frieze with round holes,
 square posts with scalloped brackets and a solid battered rail; an outside chimney on the north that goes up through the eaves; long additions at
 the back that stand on a cellar storey because the ground falls away; a sun room on the south; on the north an addition of two storeys with a one-storey front.
READ (record): three-family house.
MEASURED (2015 public laser scan): eaves 7.4 m, top 9.5 m; the front gable, 9.5 m; the porch 4.1 to 4.6 m; the back additions, 6.4 to 7.0 m; the low
 parts at the north (3.9 m) and south (3.8 to 4.1 m); chimneys of 10.6, 9.6, 8.8 and 8.4 m; the ground, 1.9 m lower at the back.
MEASURED (record): the outline, the back landing on the south.
NOT IN THE SCAN: the part at the west in the outline shows bare ground in 2015; built here as a paved terrace.
INFERRED: walls .35 m inside the eaves; front steps in the gap between the bushes.
INVENTED: tan shingle colour, cream trim, blue doors, window sizes, the fire stair to the upper flat, back stair, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground (raised .83) is .60 m higher than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_three_flats';IDS=['toa-9239'];A=5.4;SEAT={'toa-9239':.60}
WL='#b39c7c';TR='#efe8d8';RF='#6f7a78';DR='#3f5b78';BS='#938d82';BRK='#94574a';FL='#8c867b';F=1.1;U=4.25

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,.60)
    H=dict(slot='roof_seam',color=RF,trim=TR,thick=.22);L_=dict(H,thick=.15);T_=dict(slot='roof_membrane',color='#75736d',trim=TR,thick=.2)
    ma=Body((.6,10.1,-8.06,3.76),[(.45,0,7.13),(-.4,0,11.5),(0,-.46,9.2),(0,.42,10.75)],**H)
    gb=Body((4.5,10.1,-4.1,.1),[S_(-4.1,7.5,.95),N_(.1,7.5,.95)],**H)
    ws=Body((-8.65,1.2,-5.12,1.3),[(0,.13,7.25),(0,-.16,6.68)],**dict(H,slot='roof_asphalt',color='#5d5b58'));wn=Body((-10.0,-2.1,.2,9.48),[(0,0,6.45)],**T_)
    nl=Body((-2.3,.6,.9,8.9),[(-.09,0,3.9)],**dict(T_,thick=.15));sn=Body((-5.14,.75,-8.06,-4.6),[(0,.13,4.8)],**dict(L_,slot='roof_asphalt',color='#5d5b58'))
    po=Body((9.6,12.65,-7.69,3.76),[(-.2,0,6.55),(0,-.25,4.95),(0,.25,6.1)],**L_);pg=Body((9.6,12.65,-3.35,-.65),[S_(-3.35,3.98,.42),N_(-.65,3.98,.42)],**L_)
    ma.cheek=gb.cheek=('wall_shingle',WL)
    Z=tile(R,[('main',(.95,9.75,-7.7,3.4),0,dict(bodies=[ma,gb])),('back',(-8.3,.95,-4.8,1.0),0,dict(bodies=[ws,wn])),('north',(-9.65,-2.45,1.0,9.12),0,dict(bodies=[wn])),
              ('front1',(-2.45,.3,1.0,8.6),0,dict(bodies=[nl])),('sun',(-4.85,.95,-7.75,-4.8),0,dict(bodies=[sn]))],('porch',0,dict(open=True,bodies=[po,pg])))
    Z=[z for z in Z]
    one=lambda x,a,c,w=.95,br=(1,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.14),**k))
    LO=(F+.55,F+2.45);UP=(U+.55,U+2.25);V=3.95
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.95,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        cel=lambda t:pl(t,-.55,.35,.9,br=(1,0),low=1)
        if n=='main':
            if s=='E':o=pl(-2.0,7.7,8.85,.78,br=(2,3),kind='round')+[w for t in (-6.1,-2.0,2.1) for w in pl(t,*UP)]+[w for t in (-6.1,2.1) for w in pl(t,*LO,1.05)]+([W(X(-2.0),1.5,F,F+2.4,door=True,frame=TR,leaf=DR,depth=.16,sill=False,head=None,nostep=True)] if ok(-2.0) else [])
            if s=='N':o=[w for t in (2.6,8.0) for w in pl(t,*UP)+pl(t,*LO)]
            if s=='S':o=[w for t in (2.4,5.35,8.3) for w in pl(t,*UP)+pl(t,*LO)]+[w for t in (3.8,7.0) for w in pl(t,.1,.55,.8,br=(1,0),low=1)]
        elif n=='back':
            if s=='S':o=[w for t in (-7.4,-3.9,-1.2) for w in pl(t,V+.9,V+2.05,.85)]+pl(-7.5,F+.7,F+2.2,.85)+([dr(X(-5.95),F,.95,2.1,nostep=True)] if ok(-5.95) and nn!='sun' else [])+([dr(X(-7.6),-1.75,.9,1.95,leaf='#6d6a5f',glass=False)] if ok(-7.6) else [])
            if s=='W':o=[w for t in (-3.4,-1.0) for w in pl(t,V+.6,V+1.88,.85)+pl(t,F+.6,F+2.2,.85)]+cel(-2.2)
        elif n=='north':
            if s=='W':o=pl(2.4,V+.6,V+1.88,.85)+pl(4.4,V+.6,V+1.88,.85)+([dr(X(7.4),V,.9,2.05,nostep=True)] if ok(7.4) else [])+pl(2.4,F+.6,F+2.2,.85)+pl(5.0,F+.6,F+2.2,1.6,br=(3,1))+[w for t in (2.4,6.6) for w in cel(t)]
            if s=='N':o=[w for t in (-8.3,-3.7) for w in pl(t,V+.6,V+1.88,.85)+pl(t,F+.6,F+2.2,.85)]+cel(-8.3)
            if s=='E':o=[w for t in (2.4,4.9,7.4) for w in pl(t,V+.65,V+1.88,.8)]
        elif n=='front1':
            if s=='E':o=[dr(X(5.1),F-.3,1.0,2.1)]+pl(6.9,F+.5,F+1.95,1.2,br=(3,1))
            if s=='N':o=pl(-1.1,F+.5,F+1.95,.85)
        elif n=='sun':
            if s=='S':o=[one(X(-4.85+.62+i*.93),F+.75,F+2.2,.78,(2,1),row=1) for i in range(6)]+[one(X(t),-.7,.2,.9,(1,0),low=1) for t in (-3.6,-.6)]
            if s=='W':o=[one(X(t),F+.75,F+2.2,.8,(2,1),row=1) for t in (-7.05,-6.1)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if w.get('kind')];J=[w for w in o if not w.get('kind')]
            for w in K:topped(f,w,'round',WL,'wall_shingle',TR,.09,.05)
            if n=='main':crowned(f,[w for w in J if not w.get('low')],TR,'eared',.12,.05,.2);crowned(f,[w for w in J if w.get('low')],TR,'plain',.07,.03)
            else:crowned(f,J,TR,'plain',.09 if n!='sun' else .06,.035)
            if n=='main':
                z_=7.0 if s in 'W' else 6.98
                if s=='E' and ok(-2.0):
                    for p,r in ((a,X(-4.1)),(X(.1),c)):eaves(f,TR,.3,.05,'bracket',1.15,.34,x0=p,x1=r,z=z_,pair=0,bh=.34)
                    v_=Flat(f,[[(X(-4.1),7.5),(X(-2),9.49)],[(X(-2),9.49),(X(.1),7.5)]]);verge(v_,.37,TR,0,.22,'plain',up=.0)
                    belt(f,o,X(-4.1)+.02,X(.1)-.02,7.0,7.14,.06,TR,'wood');[scroll(f,X(t),7.42,.34,.42,TR) for t in (-3.95,-.05)]
                elif at(f.low,L/2)<6:eaves(f,TR,.3,.05,'bracket',1.15,.34,x0=a,x1=c,z=z_-.0,pair=0,bh=.34)
            elif n in('back','north') and at(f.low,L/2)<5.6:eaves(f,TR,.24,.04,x0=a,x1=c)
            if n=='sun':eaves(f,TR,.18,.04,x0=a,x1=c,z=3.55 if s=='S' else None)
            if n=='main' and s=='N':
                x=X(5.45);bx(f,x-.42,x+.42,.0,.5,-.4,2.4,BRK,'brick','b');bx(f,x-.36,x+.36,.0,.42,2.4,9.4,BRK,'brick','b');bx(f,x-.44,x+.44,-.08,.5,9.4,9.58,shade(BRK,.85),'brick','');bx(f,x-.42,x+.42,.42,.5,2.38,2.44,STONE2,'stone','')
            trimmed(f,L,o,TR,F-.24,n!='front1' or True)
            if n=='main' and s=='N':meter(f,X(1.6) if ok(1.6,.3) else L-.5,n=3)
            if n=='main' and s=='S':spout(f,.3,None,TR);cooler(f,J[0]) if J else None
            if n=='main' and s=='E':[lamp(f,X(-2.0)+t,F+1.9) for t in (-1.05,1.05)] if ok(-2.0) else None
            if n=='north' and s=='W':spout(f,L-.25 if X(9)>X(2) else .25,None,TR);lamp(f,X(8.2),V+1.8);cooler(f,[w for w in J if w['z0']>4][0])
            if n=='north' and s=='N':condenser(f,X(-5.0));gas(f,X(-6.4));hood(f,X(-6.0),F+1.6);chx=X(-6.0)
            if n=='front1' and s=='E':
                x=X(5.1);lamp(f,x+.75,F+1.5);zz=F+2.02;f.poly([(x-.95,-.9,zz),(x+.95,-.9,zz),(x+.95,0,zz+.32),(x-.95,0,zz+.32)],'roof_seam',RF);f.poly([(x-.95,0,zz-.01),(x+.95,0,zz-.01),(x+.95,-.9,zz-.01),(x-.95,-.9,zz-.01)],'wood',TR)
                f.poly([(x-.95,0,zz),(x-.95,-.9,zz),(x-.95,0,zz+.32)],'wood',TR);f.poly([(x+.95,-.9,zz),(x+.95,0,zz),(x+.95,0,zz+.32)],'wood',TR);[scroll(f,x+t,zz-.02,.6,.5,TR) for t in (-.8,.8)]
            if n=='back' and s=='S' and ok(-5.95):lamp(f,X(-5.2),F+1.8)
        return dict(color=WL,slot='wall_shingle',ops=o,base=(F-.24,'stone' if n!='north' else 'block',BS),extra=dress)
    B=stand(m,Z,lod,-2.4,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    # ---- the front porch: square posts, a solid rail that leans in, a frieze with round holes, a low gable over the steps
    deckfloor(m,(9.77,12.4,-7.45,3.5),fz,-.7,FL,BS,edge=ed)
    P=[(9.95,-7.3),(12.25,-7.3),(12.25,3.35),(9.95,3.35)]
    gallery(m,P,fz,3.95,lod,kind='square',r=.09,step=2.45,color=TR,gaps=((6.75,8.45),),rail='solid',rc=WL,frieze=None,brk='curve',beam_=.42,h=.78,bs=.44)
    if not lod:
        def holes(f,L):
            k=max(2,int(L/.42))
            for i in range(k):
                x=(i+.5)*L/k;f.poly([(x+.085*math.cos(-2*math.pi*j/10),-.075,3.74+.085*math.sin(2*math.pi*j/10))for j in range(10)][::-1],'wood','#4b463c')
        face(m,(12.3,-7.3),(12.3,3.35),holes);face(m,(9.95,-7.35),(12.25,-7.35),holes);face(m,(12.25,3.4),(9.95,3.4),holes)
        def gab(f,L):f.poly([(0.04,0,3.99),(2.62,0,3.99),(1.33,0,4.51)],'wood',TR);[bar(f,(1.33+t,4.0),(1.33+t,4.47-abs(t)*.42),.03,.02,shade(TR,.8),.02) for t in (-.8,-.4,0,.4,.8)]
        face(m,(12.42,-3.33),(12.42,-.67),gab)
    flight(m,(12.4,-2.85),(12.4,-1.15),fz,g(13.3,-2.0),color='#a19c91',slot='concrete',rail=rl)
    # ---- back landing with its stair, the fire stair of the upper flat, the terrace
    WD='#8f8069'
    if not lod:
        def back(f,L):f.g=lambda x,d=.3:g(x-8.3,-5.6);woodstair(f,-1.1,1.55,g(-9.4,-5.6),fz,.03,.85,WD,land=1.6)
        face(m,(-8.3,-4.8),(-4.85,-4.8),back)
        def fire(f,L):f.g=lambda x,d=.3:g(-10.6,9.12-x);woodstair(f,L-.1,2.4,g(-10.6,.9),V-.05,.03,1.0,WD,land=1.5)
        face(m,(-9.65,9.12),(-9.65,1.0),fire)
    zt=max(g(-12.9,.1),g(-10.8,6.4))+.12;deckfloor(m,(-13.1,-9.66,-.15,6.65),zt,-2.4,'#a39c90','#8d867a','concrete')
    chim(m,5.0,-5.0,8.4,10.6,.7,.7,lod,BRK,'corbel');chim(m,-3.45,-1.95,6.6,8.8,.55,.55,lod,BRK,'plain');chim(m,-6.1,8.75,6.3,8.4,.7,.55,lod,BRK,'plain')
    if not lod:
        vents(m,B,((3.0,1.0),(-6.5,-2.8),(-5.0,4.0)),.45);unit(m,-4.5,6.2,6.45,1.1,.9,.6) if 'unit' in globals() else None
draw.angle=A
build=turned(draw)
