"""The old parsonage of the First Congregational Church, Seelye Street, Amherst (toa-9419): a Gothic Revival house of 1867.

READ (National Register form of the Dickinson Historic District, 1977, and papers of the town, text only): built in 1867 with the church beside it and
 designed by the same architect, George Hathorne; Gothic Revival; L-shaped, two and a half storeys; the ends project and one porch runs along the
 first floor between the gabled ends; small gables stand over the windows of the second floor. Later let as a shelter for families.
MEASURED (2015 public laser scan): steep roofs (54 degrees) with their tops at 10.6 m; gables to the south, east and north; three small gables over
 second-floor windows, 8.2 to 8.6 m; the lean-to that fills the inner corner, 7.1 to 9 m; the lower west wing, ridge 8.4 m; the porch round the
 north-east corner, 3.7 to 4.9 m; low roofs at the north-west and south-west; chimneys of 12.2 and 12.4 m; the ground, 2 m lower on the west.
MEASURED (record): the outline, the front steps on the east, the long steps on the south-west.
INFERRED: walls a third of a metre inside the eaves; the low north-west part closed, the south-west one an open porch.
INVENTED: upright boards in dove grey, white trim, plum doors, bargeboards, pointed window heads, porch arches, window sizes and places, the back
 stair, cellar door, meters, vents, spouts, lamps. No sign.
SEAT: the model keeps the heights of the scan; the game ground (raised .76) is .29 m higher than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_parsonage';IDS=['toa-9419'];A=.6;SEAT={'toa-9419':.29}
WL='#a8aeac';TR='#ebe8dd';RF='#4e4b4c';DR='#553242';BS='#85817a';BRK='#7d4a3e';FL='#83817b';F=1.1;U=4.35

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,.29);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2);L_=dict(H,thick=.15)
    S1=(1.42,0,8.45);E1=(-1.383,0,15.8)
    ea=Body((-1.46,6.4,-4.5,4.2),[S1,E1,(0,-1.53,15.33),(0,0,10.6)],**H);so=Body((-1.46,4.43,-8.64,-3.5),[S1,(-1.45,0,12.65)],**H)
    no=Body([(-3.4,-.74),(6.4,-.74),(6.4,6.25),(-6.3,6.25),(-6.3,-.37),(-3.4,-.37)],[(0,-1.53,15.33),(0,.774,9.0),E1,(1.347,0,14.95),(0,0,10.6)],**H)
    nw=Body((-6.3,-.32,1.5,7.5),[(1.347,0,14.95),(-1.441,0,5.95),(0,0,10.45)],**H);se=Body((3,9.0,-7.42,-1.98),[(0,-1.548,3.62),(0,1.321,16.4),(0,0,10.35)],**H)
    fi=Body((-3.4,.5,-4.65,1.8),[(0,.381,8.71)],**H);we=Body((-9.3,-3,-4.35,4.05),[(0,-.84,8.1),(0,.885,8.74)],**H);sn=Body((-9.3,-5.7,3.2,7.5),[(0,-.294,5.75)],**L_)
    p1=Body((-9.3,-1.0,-6.95,-3.6),[(0,.559,7.42)],**L_);p2=Body((-5.35,-2.2,-8.5,-3.95),[(.72,0,7.62),(-.75,0,1.95)],**L_)
    ep=Body([(-.4,5.5),(5.7,5.5),(5.7,-2.45),(9.15,-2.45),(9.15,7.72),(-.4,7.72)],[(-.474,0,7.96),(0,-.525,7.89)],**L_)
    def wg(s,c,w,front,back,top,k=1.4):
        e=top-w/2*k;a,bb=c-w/2-.12,c+w/2+.12;return Body((a,bb,back,front) if s in 'NS' else (min(front,back),max(front,back),a,bb),[W_(c-w/2,e,k),E_(c+w/2,e,k)] if s in 'NS' else [S_(c-w/2,e,k),N_(c+w/2,e,k)],**L_)
    G=[wg('N',3.0,1.9,6.28,3.6,8.6),wg('E',2.7,1.9,6.45,3.8,8.7),wg('W',-6.0,1.9,-1.5,1.0,8.35)]
    for q_ in (ea,so,no,nw,se,fi):q_.cheek=('board_batten',WL) if q_ is fi else ('roof_asphalt',RF)
    Z=tile(R,[('sun',(-8.95,-5.9,3.7,7.1),0,dict(bodies=[sn,we])),('west',(-8.95,-3.0,-3.95,3.7),0,dict(bodies=[we,no,nw,fi])),
              ('main',[(-3.0,-4.25),(-1.05,-4.25),(-1.05,-8.25),(4.05,-8.25),(4.05,-7.05),(8.6,-7.05),(8.6,-2.35),(6.0,-2.35),(6.0,5.85),(-.7,5.85),(-.7,7.1),(-5.9,7.1),(-5.9,3.0),(-3.0,3.0)],0,dict(bodies=[ea,so,no,nw,se,fi]+G))],
           ('porch',0,dict(open=True,bodies=[ep,p1,p2])))
    one=lambda x,a,c,w=.95,br=(1,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.2,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.14),**k))
    G1=(F+.65,F+2.65);G2=(U+.65,U+2.35);GG=[('N',3.0),('E',2.7),('W',-6.0)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.75:q_<X(t)<L-q_
        two=lambda t,w=.95:[one(X(t),*G2,w),one(X(t),*G1,w)] if ok(t) else []
        pt=lambda t,a,c,w=.8:[one(X(t),a,c,w,(1,1),kind='point')] if ok(t,.5) else []
        if n=='main':
            if s=='E':
                o=two(-5.9)+two(-3.5)+pt(-4.72,8.0,9.35)                      # the gabled end
                if ok(2.7):o+=[one(X(t),*G2) for t in (.2,4.7)]+[one(X(2.7),U+.65,U+3.0,1.05,kind='tri')]+[dr(X(-.6),F,1.1,2.35),one(X(1.6),*G1),one(X(4.1),*G1)]
            elif s=='S':
                if ok(1.5,1.5) :o=two(.35)+two(2.7)+pt(1.5,7.85,9.3,.9)+[one(X(t),.0,.6,.8,(1,0)) for t in (.35,)]
                elif ok(6.3):o=two(5.4)+two(7.4)
            elif s=='N':
                if ok(-3.3,1.5):o=two(-4.6)+two(-2.0)+pt(-3.27,7.85,9.3,.9)
                elif ok(3.0):o=[one(X(t),*G2) for t in (.6,5.1)]+[one(X(3.0),U+.65,U+3.0,1.05,kind='tri')]+[one(X(.9),*G1),dr(X(2.6),F),one(X(4.8),*G1)]
            elif s=='W':
                if ok(-6.0):o=[one(X(-6.0),U+.65,U+2.85,1.05,kind='tri'),one(X(-6.0),*G1)]
                elif ok(5.4) and nn!='sun':o=two(5.4)
        elif n=='west':
            if s=='W':o=[one(X(t),U+.55,U+2.1,.85) for t in (-1.4,.75)]+[one(X(t),*G1) for t in (-2.6,-.1,2.4)]+[one(X(t),-.55,.35,.9,(1,0)) for t in (-2.2,2.2)]+[dr(X(.1),-1.5,1.0,2.0,'#5e6262',False)]
            if s=='S':o=[one(X(-7.6),*G1),dr(X(-6.0),F),one(X(-4.3),*G1)]
            if s=='N':o=[]
        elif n=='sun':
            if s=='N':o=[one(X(t),F+.75,F+2.25,.85) for t in (-8.3,-7.4,-6.5)]
            if s=='W':o=[one(X(t),F+.75,F+2.35,.85) for t in (4.3,)]+[dr(X(5.9),F,.95,2.1,nostep=True)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=lambda k:[w for w in o if w.get('kind')==k]
            for w in K('point')+K('tri'):topped(f,w,w['kind'],WL,'board_batten',TR,.1,.05)
            crowned(f,[w for w in o if not w.get('kind') and w['z0']>F-.1],TR,'eared',.1,.045,.12);crowned(f,[w for w in o if w['z0']<F-.1],TR,'plain',.08,.03)
            if L>1.2 and at(f.low,L/2)<1:belt(f,o,a,c,F-.2,F-.04,.05,TR,'wood')
            if n=='main':
                belt(f,o,a,c,U-.12,U+.02,.035,TR,'wood')
                for ss,t,hw,kk,ov in (('S',1.47,2.75,1.43,.39),('E',-4.72,2.65,1.43,.39),('N',-3.27,2.95,1.4,.39)):
                    if s==ss and ok(t,1.4):
                        x=X(t);zp=at(f.top,x);w0=1.0/kk*1.0;v_=Flat(f,[[(x-hw,zp-(hw-.2)*kk),(x-.15,zp)],[(x+.15,zp),(x+hw,zp-(hw-.2)*kk)]])
                        verge(v_,ov+.03,TR,.0,.2,'scallop',.42,up=.0);x_=x;P=[(x-1.05,zp-1.3),(x-.6,zp-.95),(x,zp-.8),(x+.6,zp-.95),(x+1.05,zp-1.3)]
                        for p,r in zip(P,P[1:]):bar(f,p,r,.09,ov-.02,TR)
                        bar(f,(x,zp-1.0),(x,zp-.12),.08,ov-.03,TR)
                for ss,t in GG:
                    if s==ss and ok(t):x=X(t);zp=at(f.top,x);v_=Flat(f,[[(x-1.05,zp-1.47),(x,zp)],[(x,zp),(x+1.05,zp-1.47)]]);verge(v_,.42,TR,0,.12,'saw',.24,up=.0)
            if n=='west' and s=='W':v_=Flat(f,f.top);verge(v_,.37,TR,.3,.14,'saw',.3)
            trimmed(f,L,o,TR,F-.04,True)
            if n=='main' and s=='E' and ok(-.6):[lamp(f,X(-.6)+t,F+1.9) for t in (-.95,)]
            if n=='main' and s=='S' and L>4.8 and ok(1.5,1.5):spout(f,.2,None,TR);meter(f,X(4.7) if ok(4.7,.3) else L-.6,n=2)
            if n=='main' and s=='S' and ok(6.3):condenser(f,X(6.4));spout(f,L-.2,None,TR)
            if n=='west' and s=='W':spout(f,.25,None,TR);hood(f,X(-1.5),F+1.6);lamp(f,X(.1)+.8,.6)
            if n=='west' and s=='S':lamp(f,X(-6.0)+.8,F+1.9)
            if n=='sun' and s=='N':gas(f,L-.5)
        return dict(color=WL,slot='board_batten',ops=o,base=(F-.2,'stone',BS),extra=dress)
    B=stand(m,Z,lod,-2.6,look,cope=TR,g=g);fz=F-.09
    ed=None if lod else TR;rl=None if lod else IRON
    # ---- the porch round the corner: chamfered posts and flat pointed arches
    deckfloor(m,[(5.95,-2.33),(8.8,-2.33),(8.8,7.35),(-.68,7.35),(-.68,5.8),(5.95,5.8)],fz,-.9,FL,BS,edge=ed)
    k=dict(kind='chamfer',r=.08,color=TR,rail='cross',frieze='slats',brk='fan',bs=.6,h=.8,step=2.5)
    gallery(m,[(8.64,-2.2),(8.64,7.2),(-.5,7.2)],fz,3.62,lod,gaps=((1.0,2.35),),**k)
    flight(m,(8.8,-1.25),(8.8,.2),fz,g(9.8,-.6),color='#98948a',slot='stone',rail=rl)
    deckfloor(m,(-8.9,-1.1,-6.45,-3.95),fz,-2.4,FL,BS,edge=ed);gallery(m,[(-8.74,-4.1),(-8.74,-6.3),(-5.2,-6.3)],fz,3.58,lod,ends=(False,True),**dict(k,step=1.8))
    gallery(m,[(-2.45,-6.3),(-1.2,-6.3)],fz,3.58,lod,ends=(True,False),**dict(k,step=1.8))
    for u in (-5.15,-2.5):post(m,u,-8.2,-1.6,3.62,'square',.08,TR,lod);beam(m,(u,-8.25),(u,-6.3),3.4,3.62,.16,TR)
    beam(m,(-5.15,-8.2),(-2.5,-8.2),3.38,3.6,.17,TR)
    if not lod:
        face(m,(-5.15,-8.2),(-2.5,-8.2),lambda f,L:[f.poly([(0,-.05,3.6),(L,-.05,3.6),(L/2+.02,-.05,4.55)],'board_batten',WL),f.poly([(L,.05,3.6),(0,.05,3.6),(L/2+.02,.05,4.55)],'board_batten',WL)])
        for p,q_ in (((8.8,.25),(8.8,7.35)),((8.8,-2.33),(8.8,-1.3)),((8.8,7.35),(-.68,7.35)),((-8.9,-3.95),(-8.9,-6.45)),((-8.9,-6.45),(-5.0,-6.45))):lattice(m,[p,q_],g,fz-.2,TR,'#33322f',.36)
    flight(m,(-4.75,-6.45),(-2.85,-6.45),fz,g(-3.8,-8.6),color='#98948a',slot='concrete',rail=rl)
    if not lod:
        def back(f,L):f.g=lambda x,d=.3:g(-8.95-d,7.1-x);woodstair(f,5.6,1.9,g(-9.6,2.0),fz,.03,1.05,'#8f8a80',land=1.45)
        face(m,(-8.95,7.1),(-8.95,-3.95),back)
        vents(m,B,((-1.2,-1.6),(4.6,1.2),(-7.2,-1.6)),.45)
        for u,v,zz in ((1.47,-8.5,10.5),(8.9,-4.45,10.3),(-3.25,7.4,10.4)):finial(m,u,v,zz,.75,TR)
    chim(m,-.75,2.9,9.6,12.2,.75,.75,lod,BRK,'pierced');chim(m,3.75,-4.3,9.4,12.4,.7,.7,lod,BRK,'corbel')
draw.angle=A
build=turned(draw)
