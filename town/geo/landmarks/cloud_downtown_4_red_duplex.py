"""The red Greek Revival two-family house by Main Street, Amherst (toa-9495), 1863.

READ (record; the National Register form of the Dickinson Historic District, text only): two-family house of 1863; the form lists plain three-bay Greek
 Revival houses of the early 1860s on this part of the street; it is not certain that this house is one of them.
MEASURED (2015 public laser scan): two blocks in line with their gables to the north and south, ridges 9.7 and 8.05 m, eaves 7.1 and 6.4 m; a cross
 gable on the west, 8.7 m; the east wing, ridge 7.0 m, with a lower gabled porch in front of it, 5.7 m, and a gabled link, 6.0 m; porches round the north
 block (4.7 to 4.9 m), on the west of the south block (4.6 to 5.0 m) and at the south end (4.6 to 5.3 m); the bay on the west; chimneys of 10.7 and 10.2 m.
MEASURED (record): the outline, the bay, two outside stairs.
INFERRED: walls a third of a metre inside the eaves; one front door to the north, one to the west porch, one under the gabled porch.
INVENTED: barn red clapboard, cream trim, wide corner boards, gable returns, turned porch posts, screens at the south porch, window sizes (6/6), black
 doors, cellar door, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .67 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_red_duplex';IDS=['toa-9495'];A=2.6;SEAT={'toa-9495':-.67}
WL='#8c4238';TR='#ece4cf';RF='#5a5650';DR='#23272a';BS='#8b857b';BRK='#a0604e';FL='#777a78';F=1.4;U=4.5

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.67)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24);L_=dict(H,thick=.15)
    a_=Body((-6.55,1.85,-.75,10.35),[(.599,0,11.02),(-.592,0,8.17)],**H);w_=Body((-8.05,-3.5,-.35,4.4),[(0,.58,7.45),(0,-.6,9.94)],**H)
    b_=Body((-4.65,1.65,-9.9,.3),[(.534,0,8.88),(-.521,0,7.21)],**H);c_=Body((4.05,12.08,-5.29,1.73),[(.567,0,2.63),(-.547,0,11.16)],**H)
    lk=Body((1.2,7.4,-4.05,1.95),[(0,.603,6.23),(0,-.6,5.9)],**L_);lk2=Body((1.2,4.6,-4.05,-1.5),[(0,0,4.8)],**L_)
    cp=Body((5.0,11.28,1.2,4.21),[(.596,0,.82),(-.568,0,10.41)],**L_);nv=Body([(-7.9,12.12),(-7.9,4.0),(-5.9,4.0),(-5.9,9.7),(1.2,9.7),(1.2,1.7),(3.64,1.7),(3.64,12.12)],[(0,-.111,6.01),(-.144,0,5.08),(.144,0,5.72)],**L_)
    wp=Body((-7.64,-4.0,-11.01,0),[(.137,0,5.5)],**L_);sp=Body((-4.52,1.68,-14.2,-9.4),[(.186,0,5.42),(-.224,0,5.0),(0,.28,8.45)],**L_);by=Body([(-7.5,.2),(-8.95,1.05),(-8.95,2.62),(-7.5,3.4)],[(.35,0,7.65)],**L_)
    for q_ in (a_,w_,b_,c_):q_.cheek=('clapboard',WL)
    Z=tile(R,[('north',(-6.15,1.45,-.35,9.95),0,dict(bodies=[a_,w_])),('cross',(-7.6,-6.15,.05,3.95),0,dict(bodies=[w_,a_])),('bay',[(-7.62,.4),(-8.62,1.2),(-8.62,2.47),(-7.62,3.2)],0,dict(bodies=[by])),
              ('south',(-4.25,1.3,-9.5,-.35),0,dict(bodies=[b_,a_])),('east',(4.4,11.72,-4.9,1.38),0,dict(bodies=[c_,lk])),('link',(1.3,4.4,-3.7,1.6),0,dict(bodies=[lk,lk2]))],
           ('porch',0,dict(open=True,bodies=[nv,wp,sp,cp])))
    one=lambda x,a,c,w=.95,br=(2,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=False,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.16),**k))
    LO=(F+.55,F+2.35);UP=(U+.65,U+2.05);LS=(5.12,6.1)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=.95,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.22) else []
        if n=='north':
            if s=='N':o=[w for t in (-4.7,-2.35,0) for w in pl(t,*UP)]+[w for t in (-4.7,-2.35) for w in pl(t,*LO)]+pl(-2.2,7.55,8.75,.8,br=(1,1),att=1)+([dr(X(.1),F,1.05,2.2,big=1)] if ok(.1) else [])
            if s=='E':o=[w for t in (3.4,5.9,8.4) for w in pl(t,*UP)]+[w for t in (3.4,8.4) for w in pl(t,*LO)]+([dr(X(5.9),F,1.0,2.15)] if ok(5.9) else [])
            if s=='W':o=[w for t in (5.6,8.3) for w in pl(t,*UP)+pl(t,*LO)]
            if s=='S':o=pl(-5.2,*UP,.85)
        elif n=='cross':
            if s=='W':o=[w for t in (.95,3.05) for w in pl(t,*UP,.9)]+pl(2.0,7.2,7.95,.6,br=(1,1),att=1)
            if s=='S':o=pl(-6.9,*UP,.8)
        elif n=='bay':o=[one(L/2,F+.5,F+2.35,.92 if L>1.25 else .74,(1,1),row=1)]
        elif n=='south':
            if s=='W':o=[w for t in (-8.2,-5.6,-3.0) for w in pl(t,*LS,.9,br=(2,1))]+[w for t in (-8.2,-3.0) for w in pl(t,*LO)]+([dr(X(-5.6),F,1.0,2.15,big=1)] if ok(-5.6) else [])
            if s=='E':o=[w for t in (-8.4,-6.4,-1.0) for w in pl(t,U+.35,U+1.65,.9)]+pl(-8.4,*LO)+pl(-6.4,F+.9,F+2.1,.8)+pl(-4.6,U+.35,U+1.65,.9)+[w for t in (-7.4,) for w in pl(t,.0,.5,.8,br=(1,0),low=1)]
            if s=='S':o=[w for t in (-2.9,.0) for w in pl(t,5.42,6.5,.85)]+pl(-2.9,*LO)+pl(.0,*LO)+pl(-1.45,6.75,7.4,.55,br=(1,1),att=1) if ok(-1.45) else []
        elif n=='east':
            if s=='S':o=[w for t in (6.1,8.05,10.0) for w in pl(t,*LO)]+[w for t in (7.35,8.75) for w in pl(t,4.75,5.85,.8)]+[w for t in (6.1,10.0) for w in pl(t,.1,.6,.8,br=(1,0),low=1)]
            if s=='E':o=[w for t in (-3.6,-1.2) for w in pl(t,*LO)]+([dr(X(.4),F,.9,2.05,glass=True)] if ok(.4,.6) else [])
            if s=='N':o=pl(9.9,*LO)+pl(6.2,*LO)+([dr(X(8.05),F,1.0,2.15,big=1)] if ok(8.05) else [])
            if s=='W':o=pl(-4.35,F+.6,F+2.2,.7,br=(1,1))
        elif n=='link':
            if s=='S':o=pl(2.2,*LO,.85)+pl(3.5,*LO,.85)
            if s=='N':o=[]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('door')];low=at(f.low,L/2)
            crowned(f,[w for w in K if not(w.get('low') or w.get('row'))],TR,'ped' if n=='north' and s=='N' else 'cap',.11,.04,.14 if not(n=='north' and s=='N') else .09)
            crowned(f,[w for w in K if w.get('low') or w.get('row')],TR,'plain',.07,.03)
            for w in o:
                if w.get('big'):                                      # door between flat pilasters under a plain entablature
                    for x in (w['x0']-.18,w['x1']+.18):bx(f,x-.12,x+.12,0,.09,F-.04,w['z1']+.02,TR,'wood','b')
                    bx(f,w['x0']-.38,w['x1']+.38,0,.14,w['z1']+.02,w['z1']+.34,TR,'wood','');lamp(f,w['x1']+.62,F+1.8)
                elif w.get('door'):crowned(f,[w],TR,'plain',.1,.04);lamp(f,w['x1']+.4,F+1.75)
            gab=(n=='north' and s=='N')or(n=='south' and s=='S')or(n=='east' and s=='S')or(n=='cross' and s=='W')
            if gab:
                verge(f,.33,TR,0,.24,'plain',up=.0);(returns(f,TR,w=.75,roof=RF) if n!='cross' else None)
                for (p,r) in rakes(f,0):
                    k=(r[1]-p[1])/(r[0]-p[0]);L0=abs(r[0]-p[0]);u_=(r[0]-p[0])/L0;bar(f,(p[0]+u_*.75,p[1]+abs(k)*.75-.42),(r[0]-u_*.12,r[1]-.5),.3,.03,TR,.03)
            elif n in('north','south','east') and L>1.2:
                zz=min(at(f.top,a+.05),at(f.top,c-.05,False))
                if low<zz-1.5 and zz>4.6 and abs(at(f.top,a+.05)-at(f.top,c-.05,False))<.1 and len([1 for q0 in f.top])<3:bx(f,a,c,0,.05,zz-.6,zz-.24,TR,'wood','bu');bx(f,a,c,0,.1,zz-.66,zz-.6,TR,'wood','b')
            if n=='bay':eaves(f,TR,.22,.04,z=4.36,x0=.06,x1=L-.06)
            trimmed(f,L,o,TR,F-.24,True)
            if n in('north','south','east') and L>2.5:             # wide corner boards
                for x,s_ in ((f.ends[0],1),(f.ends[1],-1)):
                    if (x<.01 or x>f.top[-1][1][0]-.01) and at(f.low,x+s_*.2)<1.2 and all(not(w['x0']-.12<x+s_*.2<w['x1']+.12) for w in o):bx(f,*sorted((x+s_*.03,x+s_*.3)),0,.062,F-.05,min(at(f.top,x+s_*.02,s_>0),at(f.top,x+s_*.28,s_>0))-(.62 if gab else .67),TR,'wood','b')
            if n=='south' and s=='E' and ok(-5.4):meter(f,X(-5.4),n=2);bulkhead(f,X(-7.4)+0) if False else None;condenser(f,X(-4.3));spout(f,.35,None,TR)
            if n=='east' and s=='E':spout(f,L-.35,None,TR);hood(f,X(-2.4),F+1.7)
            if n=='east' and s=='S':gas(f,X(11.2))
            if n=='link' and s=='S':bulkhead(f,X(2.85),1.4,1.2)
            if n=='north' and s=='W' and nn!='porch' and L>1:spout(f,.35,None,TR)
        return dict(color=WL,slot='clapboard',ops=o,base=(F-.26,'stone' if n!='south' else 'brick',BS if n!='south' else BRK),extra=dress)
    B=stand(m,Z,lod,-1.0,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    # ---- the veranda round the north block, turned posts
    deckfloor(m,[(-7.65,11.87),(-7.65,4.0),(-6.17,4.0),(-6.17,9.97),(1.47,9.97),(1.47,1.95),(3.39,1.95),(3.39,11.87)],fz,.0,FL,BS,edge=ed)
    k=dict(kind='turned',r=.085,color=TR,rail='turned',frieze=None,brk='curve',beam_=.3,h=.8,bs=.42)
    gallery(m,[(3.24,2.1),(3.24,11.72),(-7.5,11.72),(-7.5,4.15)],fz,4.42,lod,step=2.55,gaps=((12.0,13.6),),**k)
    flight(m,(.9,11.87),(-.8,11.87),fz,g(0,12.9),color='#a19c91',slot='stone',rail=rl)
    # ---- the west porch of the south block and its long stair, the screened south porch and its stair
    deckfloor(m,[(-7.38,-6.35),(-7.38,-.55),(-6.6,-.55),(-6.6,-.37),(-4.27,-.37),(-4.27,-9.52),(-4.27,-10.85),(-6.4,-10.85),(-6.4,-6.35)],fz,-.7,FL,BS,edge=ed)
    gallery(m,[(-7.25,-.6),(-7.25,-6.25),(-6.3,-6.25)],fz,4.3,lod,step=2.4,ends=(True,True),**k);gallery(m,[(-6.3,-6.25),(-6.3,-10.7),(-4.3,-10.7)],fz,4.35,lod,step=2.3,gaps=((.1,1.15),),ends=(False,True),**k)
    if not lod:
        face(m,(-6.42,-6.3),(-6.42,-10.8),lambda f,L:(setattr(f,'g',lambda x,d=.3:g(-6.9,-6.3-x)),woodstair(f,3.9,1.1,g(-6.9,-10.0),fz,.0,.62,'#8f887b',land=.98))[0])
    deckfloor(m,(-4.26,1.42,-13.95,-9.52),fz,-.8,FL,BS,edge=ed);S_=[(-4.1,-10.85),(-4.1,-13.8),(1.27,-13.8),(1.27,-9.6)]
    gallery(m,S_,fz,4.32,lod,step=1.95,**dict(k,kind='square',r=.075,rail='solid',rc=WL,brk=None))
    if not lod:
        for p,r in zip(S_,S_[1:]):face(m,p,r,lambda f,L:(f.poly([(.06,.0,fz+.8),(L-.06,.0,fz+.8),(L-.06,.0,4.05),(.06,.0,4.05)],'metal','#4c5150'),f.poly([(L-.06,.01,fz+.8),(.06,.01,fz+.8),(.06,.01,4.05),(L-.06,.01,4.05)],'metal','#4c5150')))
        def st(f,L):f.g=lambda x,d=.3:g(-4.9,-10.85-x);woodstair(f,2.95,.95,g(-4.8,-13.9),fz,.0,.72,'#8f887b',land=.9)
        face(m,(-4.27,-10.95),(-4.27,-13.95),st)
    # ---- the gabled porch in front of the east wing
    deckfloor(m,(5.4,10.98,1.4,3.95),fz,-.2,FL,BS,edge=ed)
    gallery(m,[(10.83,1.55),(10.83,3.8),(5.55,3.8),(5.55,1.55)],fz,3.98,lod,step=2.5,gaps=((4.2,5.9),),**dict(k,kind='square',r=.1,brk=None))
    if not lod:
        for d,fl in ((3.9,1),(3.72,0)):
            T=[(10.85,d,3.99),(5.53,d,3.99),(8.2,d,5.46)];m.poly(T if fl else T[::-1],'clapboard',WL)
        face(m,(10.98,3.92),(5.4,3.92),lambda f,L:[bar(f,(L/2-2.6,4.18),(L/2+.05,5.57),.18,.03,TR,.04),bar(f,(L/2-.05,5.57),(L/2+2.6,4.13),.18,.035,TR,.04)])
    flight(m,(9.0,3.95),(7.3,3.95),fz,g(8.1,5.0),color='#a19c91',slot='stone',rail=rl)
    chim(m,-3.75,4.4,8.4,10.75,.7,.7,lod,BRK,'corbel');chim(m,-1.7,-5.25,7.6,10.2,.75,.6,lod,BRK,'plain')
    if not lod:vents(m,B,((-.6,7.4),(.4,-3.0),(9.3,-2.5)),.45)
draw.angle=A
build=turned(draw)
