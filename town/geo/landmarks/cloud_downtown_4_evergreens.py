"""The Evergreens, Main Street, Amherst (toa-9608): the Italian villa next to Emily Dickinson's house, now part of the museum.

READ (National Register form of the Dickinson Historic District, 1977, text only): built in 1856, designed by William Fenno Pratt; two-storey Italian
 villa with an L-shaped plan and a three-storey square tower over the entrance; windows in pairs under flat projecting crowns; the third-storey
 windows of the tower round-arched; a wooden canopy over the second-storey window of the tower; the tower topped by a deep cornice and a short
 bell-curved mansard; porches on the front and the sides. The museum's pages: restored 2019 to 2024, open again since March 2024.
MEASURED (2015 public laser scan): the L-shaped hip roof, eaves 8.45 m, top 9.2 m; the tower, eaves 12.0 m, top 12.9 m, 5.3 m across the eaves; the
 porch roofs west, south and east, 4.3 to 4.5 m; the flat strip on the north, 4.45 m; the back wing with its ridge at 7.4 m, the low kitchen
 wing beside it, 5.8 m, and its lean-to roofs, 3.6 to 4.2 m; three chimneys (12.0, 11.3 and 9.2 m); the low bay roof at the front, 4.35 m.
MEASURED (record): the outline and the porch steps on the west.
INFERRED: walls half a metre inside the measured eaves; which low roofs are open porches; door places; round-headed bay shape.
INVENTED: smooth boards in stone colour, cream trim, green shutters, brown metal roofs, porch posts with arches, brackets, the shape of the canopy,
 window sizes, back doors, cellar doors, meters, spouts, lamps. No sign.
SEAT: the model keeps the heights of the scan; the game ground is .41 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_evergreens';IDS=['toa-9608'];A=2.4;SEAT={'toa-9608':-.41}
WL='#c0ad8a';TR='#e4dcc8';SH='#3f4d3b';RF='#6f625a';DR='#4d3524';BS='#8d8578';BRK='#8c5242';FL='#8a8578';F=.75
TW=(-2.05,2.15,-9.15,-5.0)

def pair(x,z0,z1,w=.74,gap=.2,**k):
    return [W(x+s*(w+gap)/2,w,z0,z1,bars=(0,1),frame=TR,depth=.12,sill=False,head=None,**k) for s in (-1,1)]
def merged(o):
    """Pairs of narrow windows as one opening, for the crown over both."""
    o=sorted((w for w in o if not w.get('door')),key=lambda w:(w['z0'],w['x0']));r=[];i=0
    while i<len(o):
        a=o[i]
        if i+1<len(o) and abs(o[i+1]['z0']-a['z0'])<.01 and o[i+1]['x0']-a['x1']<.3:r.append(dict(a,x1=o[i+1]['x1'],mid=(a['x1'],o[i+1]['x0'])));i+=2
        else:r.append(dict(a));i+=1
    return r

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.41)
    R=R[:9]+[(-9.05,-9.15),(2.15,-9.15),(2.15,-10.53)]+R[14:]      # one straight front for the tower
    H=dict(slot='roof_seam',color=RF,trim=TR,thick=.24);L_=dict(H,thick=.16)
    main=[Body((-7.55,7.3,-7.35,1.45),[W_(-7.5,8.45,.19),E_(7.25,8.45,.19),S_(-7.3,8.45,.19),N_(1.4,8.42,.19),(0,0,9.2)],**H),
          Body((.9,7.3,-10.25,-2),[W_(.9,8.6,.19),E_(7.25,8.45,.19),S_(-10.2,8.45,.19),(0,0,9.2)],**H)]
    u0,u1,v0,v1=TW;o=.6;c_=((u0+u1)/2,(v0+v1)/2)
    tw=[Body((u0-o,u1+o,v0-o,v1+o),[W_(u0-o,12.02,.24),E_(u1+o,12.02,.24),S_(v0-o,12.02,.24),N_(v1+o,12.02,.24),(0,0,12.4)],**dict(H,thick=.3)),
        Body((u0+.45,u1-.45,v0+.45,v1-.45),[W_(u0+.45,12.24,.62),E_(u1-.45,12.24,.62),S_(v0+.45,12.24,.62),N_(v1-.45,12.24,.62),(0,0,12.86)],**dict(H,thick=0))]
    pw=Body((-9.35,-2.05,-9.3,2.7),[W_(-9.3,4.28,.1),S_(-9.25,4.28,.12)],**L_);pe=Body((6.6,8.65,-9.25,1.0),[E_(8.6,4.24,.12),S_(-9.2,4.24,.2)],**L_)
    k1=Body((1.2,6.0,4.25,6.1),[S_(4.3,3.52,.42)],**L_);k2=Body((5.3,8.45,4.25,10.85),[E_(8.4,3.5,.07)],**L_)
    wing=gable(-6.4,-.65,.95,10.2,6.12,7.4,'v',.5,.45,**H);ell=gable(-.65,5.6,5.9,10.2,4.72,5.82,'u',.4,.4,c=8.15,**H)
    sh=Body((-.65,1.6,2.8,5.9),[(0,0,4.08)],**L_);bay=Body(poly_bay('S',4.6,3.4,.8,-9.7)+[],[(0,0,4.34)],**L_)
    bay.poly=bay.poly.buffer(.18,join_style=2)
    Z=tile(R,[('tower',TW,0,dict(bodies=tw)),('bay',poly_bay('S',4.6,3.4,.8,-9.7),0,dict(bodies=[bay])),
              ('main',[(-7,-6.8),(1.6,-6.8),(1.6,-9.7),(6.8,-9.7),(6.8,.95),(-7,.95)],0,dict(bodies=main)),('wing',(-6.4,-.65,.95,10.2),0,dict(bodies=[wing])),
              ('ell',(-.65,5.6,5.9,10.2),0,dict(bodies=[ell])),('link',(-.65,7.3,.95,2.86),4.3,dict(par=.14)),('shed',(-.65,1.36,2.86,5.9),0,dict(bodies=[sh]))],
           ('porch',0,dict(open=True,bodies=[pw,pe,k1,k2])))
    P1=(F+.25,F+2.95);P2=(4.95,7.0)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];por=nn=='porch'
        ok=lambda t,q_=1.0:q_<X(t)<L-q_
        dr=lambda t,z0,w=.95,h=2.15,leaf=DR,**k:[door(X(t),z0,w,h,leaf,TR,**dict(dict(sill=False,head=None,depth=.14),**k))]
        if n=='main':
            C=dict(S=(-4.55,4.6),W=(-4.9,-1.3),E=(-7.8,-4.2,-.95),N=(1.7,5.2))[s]
            for i,t in enumerate(C):
                if not ok(t):continue
                if s=='S' and t>0:o+=pair(X(t),*P2);continue
                if s=='N':o+=pair(X(t),*P2);continue
                o+=pair(X(t),*P2)+(pair(X(t),F+.04 if por else P1[0],P1[1]))
        if n=='tower':
            lone=lambda t,a,b,w=.8:[W(X(t),w,a,b,bars=(0,1),frame=TR,depth=.12,sill=False,head=None)]
            if L>3:o+=pair(L/2,9.35,11.0,.72,.3)
            if s=='W':o+=lone(-7.62 if L>2 else -6.0,9.35,11.0,.72)
            if s=='S':o+=[W(L/2,1.5,F,F+2.65,door=True,frame=TR,leaf=DR,depth=.2,sill=False,head=None,nostep=True)]+pair(L/2,*P2)
            if s=='W' and L>2 and not nn=='main':o+=lone(-8.0,P2[0],P2[1])
        if n=='bay':o=[W(L/2,min(.95,L-.35),P1[0]+.3,P1[1]+.1,bars=(0,1),frame=TR,depth=.1,sill=False,head=None)] if L<1.4 else pair(L/2,P1[0]+.3,P1[1]+.1,.8)
        one=lambda x,a,b,w=.9:W(x,w,a,b,bars=(1,1),frame=TR,depth=.1,sill=False,head=None)
        if n=='wing':
            if s=='W':
                for i,t in enumerate((2.2,4.9,7.6) if L>8.5 else (3.6,6.2,8.8)):
                    if ok(t,.7):o+=[one(X(t),4.35,5.75),one(X(t),F+.7,F+2.55)]
            if s=='N':
                for t in (-5.2,-1.9):o+=[one(X(t),4.35,5.75)]
                o+=[one(X(-5.2),F+.7,F+2.55)]+dr(-1.9,F)
            if s=='E' and L>2 and not nn=='main':o+=[one(X(t),4.62,5.62,.75) for t in (4.4,) if ok(t,.5)]
        if n=='ell':
            if s=='N':o=[one(X(t),F+.8,F+2.5) for t in (.8,3.9)]+[one(X(2.4),F+1.2,F+2.4,.7)]
            if s=='E':o=dr(7.2,F-.1,.9)+[one(X(9.0),F+.8,F+2.4)]
            if s=='S':o=dr(4.4,F-.1,.9)+[one(X(2.6),F+.8,F+2.4)]
        if n=='link':
            if s=='N':o=[one(X(t),F+.8,F+2.6) for t in (2.7,6.1)]+dr(4.4,F)
            if s=='E' :o=[one(L/2,F+.8,F+2.6)]
        if n=='shed' and s=='E':o=[one(L/2,F+.9,F+2.4)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;M=merged(o)
            if n in('main','tower','bay'):
                rd=[w for w in M if n=='tower' and w['z0']>9]
                crowned(f,[w for w in M if w not in rd],TR,'shelf',.12,.05,.18)
                for w in M:
                    if 'mid' in w and w not in rd:bx(f,*w['mid'],0,.046,w['z0'],w['z1'],TR,'wood','bdu')
                for w in (w for w in o if n=='tower' and w['z0']>9):topped(f,w,'round',WL,'paint',TR,.09,.05)
                if n!='bay':blinds(f,[w for w in M if w not in rd and w['z0']>4 and n=='main'],SH,'louvre',.14,.46)
            elif n in('wing','ell','link','shed'):crowned(f,o,TR,'cap',.1,.04,.1)
            low=at(f.low,L/2)
            if n=='main' and L>1.2:
                eaves(f,TR,.5,.05,'bracket',1.25,.42,pair=.24,bh=.38)
                if low<4.6:belt(f,o,a,c,4.45 if not por else 4.62,4.62 if not por else 4.76,.06,TR,'wood')
            if n=='tower':
                if L>3:eaves(f,TR,.62,.06,'bracket',.95,.52,pair=.22,bh=.5,z=11.7);belt(f,o,a,c,8.72,8.9,.08,TR,'wood')
                if s=='S':
                    belt(f,o,a,c,4.45,4.62,.06,TR,'wood');x=L/2
                    # ---- canopy over the second-storey window, and the hood over the door
                    y0,y1,z0,z1,h=x-1.35,x+1.35,7.62,8.3,1.0
                    f.poly([(y0,-h,z0),(y1,-h,z0),(y1-.2,0,z1),(y0+.2,0,z1)],'roof_seam',RF);f.poly([(y0,0,z0),(y0,-h,z0),(y0+.2,0,z1)],'roof_seam',RF);f.poly([(y1,-h,z0),(y1,0,z0),(y1-.2,0,z1)],'roof_seam',RF)
                    f.poly([(y0,0,z0-.001),(y1,0,z0-.001),(y1,-h,z0-.001),(y0,-h,z0-.001)],'wood',TR)
                    for i in range(9):
                        t=y0+(y1-y0)*(i+.5)/9;w=(y1-y0)/18
                        for e,fl in ((h,1),(h-.03,0)):T=[(t-w,-e,z0),(t-w,-e,z0-.12),(t,-e,z0-.26),(t+w,-e,z0-.12),(t+w,-e,z0)];f.poly(T if fl else T[::-1],'wood',TR)
                    [scroll(f,x+t,z0-.01,.8,.75,TR) for t in (-1.15,1.15)]
                    bx(f,x-1.55,x+1.55,0,.95,4.12,4.4,TR,'wood');bx(f,x-1.65,x+1.65,0,1.05,4.402,4.5,RF,'roof_seam');[scroll(f,x+t,4.11,.8,.9,TR) for t in (-1.35,1.35)]
                    for t in (-1.05,1.05):lamp(f,x+t,2.7)
                    for t in (-.98,.98):bx(f,x+t-.14,x+t+.14,0,.12,F,F+3.0,TR,'wood')
                    bx(f,x-1.2,x+1.2,0,.16,F+3.0,F+3.25,TR,'wood','')
            if n in('wing','ell'):
                if s in 'WE' and n=='wing' or s in 'NS' and n=='ell':eaves(f,TR,.24,.04)
                elif n=='wing' and s=='N':louvre(f,L/2,.7,6.3,6.95)
            trimmed(f,L,o,TR,.62,n!='tower')
            if n=='bay':eaves(f,TR,.42,.05,'block',.35,.16,z=4.14)
            if n=='wing' and s=='N':bulkhead(f,L/2+.1);meter(f,.55)
            if n=='wing' and s=='W' and L>4:spout(f,L-.3,None,TR);hood(f,X(6.3),F+2.0)
            if n=='ell' and s=='N':condenser(f,L-1.0);spout(f,.35,None,TR)
            if n=='main' and s=='E':spout(f,.3,None,TR)
            if n=='main' and s=='W':spout(f,L-.3,None,TR)
            if n in('ell','wing','link'):
                for d_ in o:
                    if d_.get('door'):lamp(f,d_['x1']+.35,F+1.9)
        return dict(color=WL,slot='paint' if n in('main','tower','bay') else 'clapboard',ops=o,base=(.62,'brick' if n in('main','tower','bay') else 'stone','#8d5c4c' if n in('main','tower','bay') else BS),extra=dress)
    B=stand(m,Z,lod,-.9,look,cope=TR,g=g)
    # ---- porches
    fz=F-.1
    deckfloor(m,[(-9.05,-9.1),(-2.06,-9.1),(-2.06,-6.75),(-6.95,-6.75),(-6.95,.95),(-6.4,.95),(-6.4,2.55),(-9.05,2.55)],fz,-1.,FL,BS,edge=None if lod else TR)
    deckfloor(m,(6.75,8.41,-9.02,.78),fz,-1.,FL,BS,edge=None if lod else TR);deckfloor(m,(1.36,8.23,4.47,5.95),.68,-.6,FL,BS);deckfloor(m,(5.55,8.23,5.95,10.7),.68,-.6,FL,BS)
    k=dict(kind='square',r=.085,color=TR,frieze='arch',beam_=.34,step=2.3,h=.78)
    gallery(m,[(-6.5,2.35),(-8.85,2.35),(-8.85,-8.9),(-2.2,-8.9)],fz,4.2,lod,gaps=((11.45,12.95),),ends=(False,True),**k)
    gallery(m,[(6.95,-8.82),(8.2,-8.82),(8.2,.6)],fz,4.16,lod,gaps=((5.4,6.9),),ends=(False,True),**k)
    gallery(m,[(1.5,4.62),(8.05,4.62),(8.05,10.5)],.68,3.42,lod,kind='square',r=.06,color=TR,rail=None,brk='knee',step=2.6,beam_=.2,ends=(True,True))
    rl=None if lod else IRON
    flight(m,(-9.05,-6.55),(-9.05,-7.9),fz,g(-9.6,-7.2),rail=rl);v_=-8.82+5.4-1.25;flight(m,(8.41,v_),(8.41,v_+1.5),fz,g(9.2,v_),rail=rl)
    m.box(-1.6,1.7,-10.25,-9.12,-1.,F-.02,'stone','#a29a8a','d');flight(m,(-1.3,-10.25),(1.4,-10.25),F-.02,g(0,-11),color='#a29a8a',slot='stone',rail=rl)
    flight(m,(3.2,4.47),(5.2,4.47),.68,g(4,3.8),rail=None)
    chim(m,-6.2,-2.9,8.3,11.95,.95,.7,lod,BRK,'panel');chim(m,4.45,-3.85,8.6,11.3,.7,.95,lod,BRK,'panel');chim(m,-3.3,5.5,6.9,9.2,.65,.6,lod,BRK,'corbel')
    finial(m,*c_,12.84,.9,TR)
    if lod:return
    vents(m,B,((-1.5,3.4),(3.0,-1.4)),.4)
draw.angle=A
build=turned(draw)
