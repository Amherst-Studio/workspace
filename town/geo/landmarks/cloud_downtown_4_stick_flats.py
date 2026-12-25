"""The three-storey apartment house by Main Street, Amherst (toa-9514), 1890.

READ (record): apartments, 1890, three storeys. No public page describes it.
MEASURED (2015 public laser scan): one long gable from north to south (ridge 12.8 m, slope 20 degrees, eaves 10.6 m), a lower cross gable to the west and
 to the east (11.7 m) with flatter roofs south of them (9.9 to 11.1 m); the north porch, 5.3 m; a porch roof on the west, 4.1 m; the east entry, 4.0 m; a
 small chimney of 13.7 m; the ground, which falls 1.8 m from the north to the south, so that the south side shows a basement storey.
MEASURED (record): the outline with the east entry.
INFERRED: three equal storeys of 2.8 m; the main door to the north under the porch; a garden flat on the south.
INVENTED: old-gold clapboard, dark green boards at every floor, russet shingles in the gables and under the eaves, saw-tooth bargeboards, 2/2 sash and their
 places, brick basement, oxblood doors, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .54 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_stick_flats';IDS=['toa-9514'];A=2.7;SEAT={'toa-9514':-.54}
WL='#c3aa72';TR='#4b5e4f';SA='#efe8d3';SG='#93614a';RF='#5b5854';DR='#6b2c28';BRK='#8f5443';FL='#7b7a72';F=1.7;U=4.5;V=7.3

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.54)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24);L_=dict(H,thick=.14)
    ma=Body((-6.55,6.2,-7.4,8.85),[(.356,0,12.84),(-.356,0,12.76)],**H)
    sw=Body((-9.65,-4.2,-7.4,.8),[(.249,0,12.33)],**H);se=Body((4.0,9.55,-7.4,.8),[(-.245,0,12.23)],**H)
    cw=Body((-9.65,-2.9,-3.0,3.7),[(0,-.403,11.88),(0,.45,11.5)],**H);ce=Body((2.9,9.55,-3.0,3.7),[(0,-.405,11.84),(0,.45,11.46)],**H)
    np=Body((-2.15,2.6,8.2,10.7),[(.33,0,5.25),(-.33,0,5.4)],**L_);wp=Body((-10.75,-8.9,-2.95,-.05),[(.17,0,5.9)],**L_);ev=Body((8.8,10.75,-3.3,-.3),[(-.15,0,5.62)],**L_)
    for q_ in (ma,sw,se,cw,ce):q_.cheek=('wall_shingle',SG)
    Z=tile(R,[('main',(-6.0,5.7,-6.95,8.35),0,dict(bodies=[ma,sw,se,cw,ce])),('west',(-9.1,-6.0,-6.95,3.05),0,dict(bodies=[sw,cw,ma])),('east',(5.7,9.05,-6.95,3.05),0,dict(bodies=[se,ce,ma])),
              ('vest',(9.05,10.45,-3.0,-.6),0,dict(bodies=[ev]))],('eave',0,dict(open=True,bodies=[ma,cw,ce,sw,se])))
    one=lambda x,a,c,w=.92,br=(1,1),**k:W(x,w,a,c,bars=br,frame=SA,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,SA,glass,**dict(dict(sill=False,head=None,depth=.14),**k))
    ST=((F+.6,F+2.2),(U+.6,U+2.2),(V+.6,V+2.1))
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.92,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        al=lambda ts,sts=ST,**k:[w for t in ts for st in sts for w in pl(t,*st,**k)]
        if n=='main':
            if s=='N':
                o=al((-4.75,-3.5,3.4,4.65))+pl(.22,V+.75,V+2.1,1.0)+pl(.22,U+.75,U+2.2,1.0)+pl(-.4,10.45,11.6,.75,gab=1)+pl(.6,10.45,11.6,.75,gab=1)
                if ok(.22):o.append(dr(X(.22),F,1.05,2.2,side=1))
            if s=='S':
                o=al((-4.9,-2.9,3.0,4.8))+[w for t in (-1.0,1.1) for a in (U,V) for w in pl(t,a+1.0,a+2.1,.62,br=(0,1))]+al((-1.0,1.1),ST[:1])+pl(-.4,10.45,11.6,.75,gab=1)+pl(.6,10.45,11.6,.75,gab=1)
                o+=[w for t in (-4.9,-2.9,3.0,4.8) for w in pl(t,.35,1.2,.95,br=(1,0),low=1)]+([dr(X(.05),g(.05,-7.4)+.06,.95,1.95)] if ok(.05) else [])
            if s in 'EW':o=al((4.6,6.85))+[w for t in (4.6,) for w in pl(t,.95,1.35,.8,br=(1,0),low=1)]
        elif n in('west','east'):
            if s=='N':o=al((-7.55 if n=='west' else 7.4,))
            if s=='S':o=al((-7.55 if n=='west' else 7.4,))+pl(-7.55 if n=='west' else 7.4,.35,1.2,.95,br=(1,0),low=1)
            if s in 'EW':
                o=al((-5.5,1.65))+al((-3.6,-.35),ST[1:])+pl(-5.5,.3,1.15,.95,br=(1,0),low=1)
                if s=='W' and ok(-1.5):o+=[dr(X(-1.5),F,1.0,2.15)]
                if s=='E':o+=al((-1.8,),ST[1:])
        elif n=='vest':
            if s=='E':o=pl(-1.8,1.7,2.9,.8)
            if s=='N':o=[dr(L/2,g(9.8,-.4)+.06,.9,2.05)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('door')]
            crowned(f,[w for w in o if not w.get('low') and not w.get('gab')],TR,'plain',.11,.045);crowned(f,[w for w in K if w.get('low') or w.get('gab')],TR,'plain',.08,.035)
            if n!='vest':
                for zz in (U-.16,V-.16):belt(f,o,a,c,zz,zz+.17,.035,TR,'wood')
                skin(f,o,wallshape(f,z0=9.88,inset=.03),SG,'wall_shingle',.03,.115);bx(f,a,c,0,.06,9.7,9.88,TR,'wood','b')
                for w in K:                                           # upright boards carry the window sides from floor board to floor board
                    if w.get('low') or w.get('gab'):continue
                    lo_=V if w['z0']>V else U if w['z0']>U else F-.02
                    for x in (w['x0']-.055,w['x1']+.055):
                        bx(f,x-.055,x+.055,0,.03,lo_+.02,w['z0']-.095,TR,'wood','bdu')
                        if w['z1']<9 or V<w['z0']:bx(f,x-.055,x+.055,0,.03,w['z1']+.112,(9.69 if lo_==V else (V if lo_==U else U)-.17),TR,'wood','bdu')
                if rakes(f,0):
                    verge(f,.4,TR,0,.24,'saw',.3)
                    if s in 'NS' and n=='main':truss(f,.36,TR,2.6,'sun')
                    if s in 'EW':p_=peak(f);louvre(f,p_[0],.6,p_[1]-1.15,p_[1]-.55)
            if n=='vest' and s!='N':belt(f,o,a,c,1.35,1.5,.035,TR,'wood')
            trimmed(f,L,o,TR,F-.24 if n!='vest' else .22,True)
            for w in o:
                if w.get('door') and w['z0']<F-.3:hood(f,(w['x0']+w['x1'])/2,w['z1']+.22) if n!='vest' else None;lamp(f,w['x1']+.35,w['z0']+1.75) if n!='vest' else None
            if n=='main' and s=='N' and ok(.22):lamp(f,X(1.2),F+1.8);lamp(f,X(-.75),F+1.8)
            if n=='west' and s=='W' and ok(-1.5):lamp(f,X(-.6),F+1.75)
            if n=='east' and s=='E' and ok(-4.2):meter(f,X(-4.3),n=6)
            if n=='main' and s in 'EW':spout(f,.3 if s=='W' else L-.3,None,TR)
            if n in('west','east') and s in 'EW' and ok(2.5,.2):spout(f,X(-6.7),None,TR)
            if n=='main' and s=='S' and ok(2.0,.3):gas(f,X(1.9))
            if n=='west' and s=='N' and ok(-7.5):cooler(f,[w for w in o if w['z0']>V][0]) if [w for w in o if w['z0']>V] else None
            if n=='east' and s=='S' and ok(8.3,.3):condenser(f,X(8.4))
        return dict(color=WL,slot='clapboard',ops=o,base=((F-.26) if n!='vest' else .2,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-1.3,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    # ---- the north and the west porch: roofs of their own in front of the wall
    for nm,bd,rect in (('n',np,(-1.95,2.4,8.36,10.5)),('w',wp,(-10.55,-9.11,-2.75,-.25))):
        stand(m,tile(box(rect[0],rect[2],rect[1],rect[3]),[],(nm,0,dict(open=True,bodies=[bd]))),lod,-1.3,None,cope=TR,g=g)
    deckfloor(m,(-1.9,2.35,8.36,10.4),fz,-.2,FL,BRK,'brick',edge=ed);deckfloor(m,(-10.45,-9.11,-2.7,-.3),fz,-.3,FL,BRK,'brick',edge=ed)
    k=dict(kind='chamfer',r=.085,color=TR,frieze='slats',brk='knee',rail='square',beam_=.28,h=.8,bs=.45)
    gallery(m,[(2.2,8.45),(2.2,10.25),(-1.75,10.25),(-1.75,8.45)],fz,4.5,lod,step=3.95,gaps=((2.75,5.0),),ends=(False,False),**k)
    gallery(m,[(-9.2,-.45),(-10.3,-.45),(-10.3,-2.55),(-9.2,-2.55)],fz,4.03,lod,step=2.2,gaps=((.0,1.0),),ends=(False,False),**k)
    if not lod:
        for d,fl in ((10.3,1),(10.12,0)):T=[(2.45,d,4.5),(-2.0,d,4.5),(.22,d,5.2)];m.poly(T if fl else T[::-1],'wall_shingle',SG)
        face(m,(2.6,10.3),(-2.15,10.3),lambda f,L:[bar(f,(.1,4.5),(L/2-.02,5.24),.2,.42,TR,.05),bar(f,(L/2+.02,5.24),(L-.1,4.5),.2,.42,TR,.05),bar(f,(L/2,4.52),(L/2,5.1),.12,.03,TR,.03)])
    flight(m,(1.2,10.4),(-.75,10.4),fz,g(.2,11.2),color='#a19c91',slot='stone',rail=rl)
    flight(m,(-10.35,-.3),(-9.25,-.3),fz,g(-9.8,.6),color='#a19c91',slot='concrete',rail=rl) if False else flight(m,(-9.25,-.3),(-10.35,-.3),fz,g(-9.8,.7),color='#a19c91',slot='concrete',rail=rl)
    chim(m,.25,-.05,12.2,13.75,.75,.75,lod,BRK,'corbel')
    if not lod:vents(m,B,((-2.4,-4.2),(2.6,-3.2),(-2.1,4.6),(7.4,-4.6)),.45);skylight(m,2.5,4.6,B.zf(2.5,4.6) if hasattr(B,'zf') else 11.9,.6,.9) if False else None
draw.angle=A
build=turned(draw)
