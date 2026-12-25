"""The mansard "Gothic cottage" on North Prospect Street, Amherst (toa-9711), 1870 to 1871.

READ (town survey form of 2015 and National Register form of the Prospect-Gaylord district, text only): two and a half storeys, three bays, clapboard, brick
 foundation; a mansard-like roof cut on the street side by steep pitched dormers through the eaves; above them two portholes and a half circle in
 shaped frames with finials; 2/2 windows with pointed heads, single at the sides and paired in the middle, with shutters of the same shape; the same
 pairs on the other sides; small paired gabled dormers at attic level on the sides; deep eaves on curved brackets; a full front porch with a mansard
 roof, paired chamfered posts, plain rail and wide beaded frieze with paired brackets; a middle door with half-length sidelights; a hipped one-storey
 bay on the side; a two-storey back wing with narrow dormers through the eaves; chimneys pierced by arched openings with flaring tops.
MEASURED (2015 public laser scan): steep roof slopes 6.3 to 9.7 m and the low hip above, top 10.25 m; side gables at 9.1 m; chimneys of 12 m; porch
 roof 4.4 to 4.7 m; back wing, top 8.2 m, with a mansard end; the lean-to at the back, 3.7 to 4.4 m.
MEASURED (record): the outline, the bay, the front steps.
INFERRED: walls .4 m inside the eaves; where the back wing has its dormers (three small steps in the outline).
INVENTED: pale yellow with white trim and green shutters, window sizes, back doors, cellar door, meters, vents, spouts, lamps, window coolers.
SEAT: the model keeps the heights of the scan; the game ground is .42 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_gothic_cottage';IDS=['toa-9711'];A=12.0;SEAT={'toa-9711':-.42}
WL='#dccf9c';TR='#f0ede2';SH='#3c5a48';RF='#5d5a5e';DR='#5b3a28';BRK='#8f5140';FL='#7d8380';F=1.05;U=4.95

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.42)
    R=[(-3.53,7.09),(-3.53,3.23),(-14.12,3.23),(-14.12,-3.9),(-3.45,-3.9),(-3.45,-6.46),(2.87,-6.46),(2.87,-7.67),(6.6,-7.67),(6.6,-6.46),(7.86,-6.46),(7.86,-5.52),(10.79,-5.52),(10.79,6.01),(8.09,6.01),(8.09,7.09)][::-1]
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.22);L_=dict(H,thick=.15);k=1.72
    ma=Body((-3.7,8.0,-6.55,7.2),[E_(8.0,6.15,k),W_(-3.7,6.35,1.55),S_(-6.55,6.15,k),N_(7.2,6.15,k)],**H)
    cap=Body((-2.0,6.3,-4.9,5.55),[E_(6.05,9.62,.16),W_(-1.7,9.62,.18),S_(-4.55,9.62,.17),N_(5.2,9.62,.17)],**dict(H,thick=.1))
    ma.planes+=cap.planes
    def gb(s,c,w,front,back,top,kk=2.1):
        e=top-w/2*kk;a,bb=c-w/2,c+w/2;lo,hi=min(front,back),max(front,back);return Body((a,bb,lo,hi) if s in 'NS' else (lo,hi,a,bb),[W_(a,e,kk),E_(bb,e,kk)] if s in 'NS' else [S_(a,e,kk),N_(bb,e,kk)],**L_)
    FR=[('E',-3.45,2.0,8.15),('E',.3,2.7,8.9),('E',4.05,2.0,8.15),('S',2.05,2.7,9.1),('N',2.1,2.7,9.1),('W',5.0,2.0,8.1)];fr=dict(E=8.0,S=-6.6,N=7.25,W=-3.75);bk=dict(E=5.9,S=-4.4,N=5.0,W=-1.5)
    G=[gb(s,c,w,fr[s],bk[s],t) for s,c,w,t in FR];Q=[]                 # gables in the wall plane, then the small ones up on the slope
    for s,c,f0,b0 in (('S',-.2,-5.35,-3.5),('S',5.4,-5.35,-3.5),('N',-.8,6.0,4.2),('N',4.9,6.0,4.2)):Q.append((s,c,*dormer(s,c,1.3,f0,b0,8.3,9.75,H)))
    wk=Body((-11.75,-3.3,-4.1,3.4),[(0,-.303,8.03),(0,1.04,9.75),N_(3.4,4.95,2.1),W_(-11.75,4.4,1.7)],**H)
    WD=[('S',-9.95),('S',-5.0),('N',-9.3),('N',-5.6)];wd=[gb(s,c,1.5,-4.15 if s=='S' else 3.45,-1.6 if s=='S' else 1.6,7.45 if s=='S' else 7.6,1.7) for s,c in WD]
    lt=Body((-14.12,-11.3,-3.9,3.23),[(.315,0,8.09)],**L_);bay=Body((2.75,6.72,-7.8,-6),[S_(-7.8,3.86,.5),W_(2.75,3.86,.8),E_(6.72,3.86,.8),(0,0,4.45)],**L_)
    po=Body((7.4,10.62,-5.42,5.92),[E_(10.62,3.95,1.5),S_(-5.42,3.95,1.5),N_(5.92,3.95,1.5),(-.09,0,5.36)],**L_)
    Z=tile(R,[('dorm%d'%i,q_[2],0,dict(bodies=[q_[3],ma])) for i,q_ in enumerate(Q)]+
             [('bay',(3.1,6.37,-7.45,-6.05),0,dict(bodies=[bay])),('main',(-3.2,7.55,-6.05,6.7),0,dict(bodies=[ma]+G+([] if lod else []))),
              ('wing',(-11.3,-3.2,-3.65,2.95),0,dict(bodies=[wk]+wd)),('lean',(-13.75,-11.3,-3.4,2.85),0,dict(bodies=[lt]))],('porch',0,dict(open=True,bodies=[po])))
    one=lambda x,a,c,w=.92,br=(1,1),**kk:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**kk)
    def pr(x,a,c,w=.66,gp=.17,**kk):return [one(x+s*(w+gp)/2,a,c,w,(0,1),only=1 if s<0 else -1,**kk) for s in (-1,1)]
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**kk:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.14),**kk))
    LO=(F+.6,F+2.5)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.75:q_<X(t)<L-q_;P=dict(kind='point')
        if n=='main':
            if s=='E' and ok(.3):o=[one(X(-3.45),U,U+2.05,.86,**P),one(X(4.05),U,U+2.05,.86,**P)]+pr(X(.3),U,U+2.2,**P)+[one(X(t),F+.12,F+2.6,.95) for t in (-4.3,-2.6,3.2,4.9)]+[W(X(.3),1.05,F,F+2.6,door=True,frame=TR,leaf=DR,depth=.16,sill=False,head=None,nostep=True)]+[W(X(.3)+t,.4,F+.95,F+2.35,bars=(0,2),frame=TR,depth=.1,sill=False,head=None,side=1) for t in (-.95,.95)]
            if s=='S':
                if ok(2.05,.8) :o+=pr(X(2.05),U,U+2.2,**P)
                for t in (-1.8,1.2):
                    if ok(t,.7):o+=[one(X(t),*LO)]
                if ok(-1.8):o+=[one(X(-1.8),4.74,5.32,.8,(1,0),lit=1)]
            if s=='N' and ok(2.1):o=pr(X(2.1),U,U+2.2,**P)+[one(X(t),*LO) for t in (-1.8,.8,3.35,5.85)]+[one(X(t),.42,.92,.8,(1,0),low=1) for t in (-.4,4.65)]
            if s=='W' and ok(5.0):o=[one(X(5.0),U,U+2.0,.86,**P),one(X(5.0),*LO)]
        elif n[:4]=='dorm' and s in 'SN':o=[one(L/2,8.4,9.12,.46,(0,1),kind='tri')]
        elif n=='bay':o=[one(L/2+t,F+.55,F+2.08,.76) for t in ((-1.0,0,1.0) if L>2 else (0,))]
        elif n=='wing':
            for ss,t in WD:
                if s==ss and ok(t,.6):o+=[one(X(t),4.75,6.5,.72,(0,1),kind='tri')]
            if s=='S':o+=[one(X(t),F+.6,F+2.4,.85) for t in (-10.2,-7.8) if ok(t,.6)]+([dr(X(-5.2),F)] if ok(-5.2) else [])
            if s=='N':o+=[one(X(t),F+.6,F+2.4,.85) for t in (-9.6,-7.4,-5.0) if ok(t,.6)]
            if s=='W' and L>2:o+=[one(L/2+t,4.85,5.0+.0,.5) for t in ()]
        elif n=='lean':
            if s=='W':o=[one(X(t),F+.65,F+1.95,.85) for t in (-2.3,-.9,2.0)]+[dr(X(.6),F-.15,.95,2.1)]
            else:o=[one(L/2,F+.65,F+1.95,.85)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;low=at(f.low,L/2);V=[w for w in o if w.get('kind')]
            for w in V:topped(f,w,w['kind'],WL,'clapboard',TR,.08,.05)
            if n=='main':blinds(f,V,SH,'point',.1,.42);blinds(f,[w for w in o if not w.get('kind') and not w.get('low') and not w.get('door') and not w.get('side') and not w.get('lit') and s!='E'],SH,'louvre',.13,.44)
            crowned(f,[w for w in o if not w.get('kind') and not w.get('side') and not w.get('low')],TR,'cap' if n in('main','bay') else 'plain',.1 if n!='bay' else .08,.045,.12);crowned(f,[w for w in o if w.get('side') or w.get('low')],TR,'plain',.07,.03)
            if n=='main':
                belt(f,o,a,c,4.42 if nn!='porch' else 4.72,4.56 if nn!='porch' else 4.84,.05,TR,'wood')
                T=sorted((X(t),w/2-.02,top) for ss,t,w,top in FR if ss==s and ok(t,.8));e=a+.02;S_g=[];cn=lambda x:min(abs(X(t)-x) for t in ((-3.2,7.55) if s in 'SN' else (-6.05,6.7)))<.05
                for x,h,top in T:S_g.append((e,x-h));e=x+h
                S_g.append((e,c-.02))
                for i,(p,r) in enumerate(S_g):                              # frieze between the gables, a curved bracket on each side of every gable
                    if r-p>.12:bx(f,p,r,0,.05,5.5,5.95,TR,'wood','bu')
                    if r-p>.5:
                        for x in ([p+.12] if i or cn(f.ends[0]) else [])+([r-.12] if i<len(T) or cn(f.ends[1]) else []):scroll(f,x,5.98,.42,.6,TR,.13)
                for x,h,top in T:
                    v_=Flat(f,[[(x-h,top-h*2.1),(x,top)],[(x,top),(x+h,top-h*2.1)]]);verge(v_,.47,TR,0,.17,'scallop',.3,up=.0);bar(f,(x-.42,top-.75),(x+.42,top-.75),.09,.44,TR)
                    for t in (-1,1):scroll(f,x+t*(h-.16),top-h*2.1+.02,.4,.62,TR,.13)
            if n[:4]=='dorm' and s in 'SN' and L>1:v_=Flat(f,f.top);verge(v_,.2,TR,0,.1,'saw',.18,up=.0)
            if n=='wing':
                for ss,t in WD:
                    if s==ss and ok(t,.6):x=X(t);zp=at(f.top,x);v_=Flat(f,[[(x-.73,zp-1.25),(x,zp)],[(x,zp),(x+.73,zp-1.25)]]);verge(v_,.485,TR,0,.12,'plain',up=.0)
                if s in 'SN' and L>3:belt(f,o,a,c,4.3,4.42,.04,TR,'wood')
            if n=='bay' and s=='S':eaves(f,TR,.26,.05,'bracket',1.2,.3,z=3.66,pair=.2,bh=.32)
            trimmed(f,L,o,TR,F-.1,n[:4]!='dorm')
            if n=='main' and s=='N' and L>4:meter(f,X(-2.7),n=2);spout(f,X(6.6)+.0 if ok(6.6,.05) else .2,None,TR);[cooler(f,w) for w in [w for w in o if not w.get('kind') and not w.get('low')][-1:]]
            if n=='main' and s=='E':[lamp(f,X(.3)+t,F+2.1) for t in (-1.35,1.35)];spout(f,L-.2,None,TR)
            if n=='wing' and s=='S':
                for d_ in o:
                    if d_.get('door'):lamp(f,d_['x0']-.3,F+1.25);hd=(d_['x0']+d_['x1'])/2;f.poly([(hd-.9,-.95,F+2.42),(hd+.9,-.95,F+2.42),(hd+.9,0,F+2.8),(hd-.9,0,F+2.8)],'roof_seam',RF);f.poly([(hd-.9,0,F+2.41),(hd+.9,0,F+2.41),(hd+.9,-.95,F+2.41),(hd-.9,-.95,F+2.41)],'wood',TR);f.poly([(hd-.9,0,F+2.42),(hd-.9,-.95,F+2.42),(hd-.9,0,F+2.8)],'wood',TR);f.poly([(hd+.9,-.95,F+2.42),(hd+.9,0,F+2.42),(hd+.9,0,F+2.8)],'wood',TR);[scroll(f,hd+t,F+2.4,.7,.6,TR) for t in (-.8,.8)]
                condenser(f,X(-8.9));gas(f,X(-7.0))
            if n=='wing' and s=='N':bulkhead(f,X(-7.4)) if ok(-7.4) else None;spout(f,L-.25,None,TR);hood(f,X(-3.9),F+1.7)
            if n=='lean' and s=='W':lamp(f,X(.6)+.8,F+1.7)
        return dict(color=WL,slot='clapboard',ops=o,base=(F-.2,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-.7,look,cope=TR,g=g);fz=F-.09
    ed=None if lod else TR
    deckfloor(m,(7.57,10.42,-5.2,5.7),fz,-.3,FL,'#e3dfd2',edge=ed)
    gallery(m,[(7.7,-5.05),(10.26,-5.05),(10.26,5.55),(7.7,5.55)],fz,4.02,lod,kind='chamfer',r=.075,step=2.6,color=TR,gaps=((6.87,8.87),),rail='square',frieze='bead',brk='curve',beam_=.42,h=.8,bs=.42,twin=True)
    flight(m,(10.42,-.65),(10.42,1.25),fz,g(11.2,.3),color='#a29d92',slot='concrete',rail=None if lod else IRON)
    if not lod:lattice(m,[(10.42,-5.2),(10.42,-.7)],g,fz-.2,TR,'#33322f',.34);lattice(m,[(10.42,1.3),(10.42,5.7)],g,fz-.2,TR,'#33322f',.34);lattice(m,[(7.6,-5.2),(10.42,-5.2)],g,fz-.2,TR,'#33322f',.34)
    for c,kd in ((-3.45,'port'),(4.05,'port'),(.3,'eyebrow')):
        z0=8.42 if kd=='port' else 8.93;fr_=8.0-(z0-6.15)/k+.06;atticlight(m,'E',c,fr_,z0,.32 if kd=='port' else .42,TR,RF,kind=kd,depth=.9)
        finial(m,fr_-.23,c,z0+(.95 if kd=='port' else .66),.42,TR)
    chim(m,1.95,4.15,9.9,12.05,.85,.7,lod,BRK,'pierced');chim(m,1.95,-3.3,9.9,12.0,.85,.7,lod,BRK,'pierced')
    chim(m,-5.6,-.2,7.7,9.35,.8,.6,lod,BRK,'corbel');chim(m,-9.5,-.45,7.5,9.8,.5,.5,lod,BRK,'plain')
    if not lod:
        vents(m,B,((-.6,2.5),(3.9,-1.4),(-8.0,.6)),.5)
        for s,c,w,t in FR:
            p=dict(E=(8.05,c),S=(c,-6.65),N=(c,7.3),W=(-3.8,c))[s];finial(m,*p,t+.02,.6,TR)
        cresting(m,(6.02,-4.5),(6.02,5.15),9.62,.22,TR,.32,'wood')
draw.angle=A
build=turned(draw)
