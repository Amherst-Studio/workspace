"""The hipped Italianate house of Amherst College, Grosvenor House (toa-9095), built 1865.

READ (page of the Classics department, amherst.edu, text only): the department is in this house, built in 1865.
MEASURED (2015 public laser scan): a hipped roof with a short ridge (10.35 m, slope 20 degrees, eaves 8.3 m), two chimneys of 11.8 m on either side of the
 ridge; the south wing under a gable, 8.15 m, eaves 6.3 m; the porch along the whole east side (4.2 to 4.7 m), a narrow one along the wing (4.0 to
 4.3 m), a flat-roofed bay on the north, 4.2 m.
MEASURED (record): the outline; the front faces west.
INFERRED: walls a third of a metre inside the eaves; five openings on the front with the door in the middle; two storeys.
INVENTED: soft green clapboard with ivory trim, wooden quoins, segmental window heads, a round-headed window over double doors, louvred shutters, arches
 between the porch posts, tooth moulding under the eaves, hood over the front door, cellar door, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .44 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_college_house';IDS=['toa-9095'];A=-.3;SEAT={'toa-9095':-.44}
WL='#a3ad95';TR='#f0ebdb';SH='#3c4a43';RF='#6a6c6c';DR='#4a2a26';BS='#a39c90';BRK='#96543f';FL='#7c817d';F=.8;U=4.3
C=(-7.14,5.95,-1.97,8.67)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.44)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.26);L_=dict(slot='roof_seam',color='#6f7672',trim=TR,thick=.16)
    ma=Body((-7.55,6.35,-2.38,9.08),[(.387,0,11.17),(-.376,0,10.52),(0,.375,9.09),(0,-.369,11.55)],**H)
    wi=Body((-5.05,3.5,-12.1,-1.5),[(.393,0,8.36),(-.402,0,7.64)],**H)
    ep=Body([(5.6,8.3),(5.6,-1.6),(4.0,-2.0),(4.0,-2.75),(8.4,-2.05),(8.4,8.4),(5.6,8.4)],[(-.234,0,6.1)],**L_);sp=Body((2.8,4.6,-8.75,-1.9),[(-.287,0,5.3)],**L_)
    by=Body([(-2.95,8.5),(-2.95,9.1),(-1.75,10.2),(.75,10.2),(1.95,9.1),(1.95,8.5)],[(0,-.09,5.12)],**L_)
    for q_ in (ma,wi):q_.cheek=('clapboard',WL)
    Z=tile(R,[('main',C,0,dict(bodies=[ma])),('bay',poly_bay('N',-.5,4.2,1.18,8.67,1.0),0,dict(bodies=[by])),('wing',(-4.61,3.08,-11.72,-1.97),0,dict(bodies=[wi,ma]))],('porch',0,dict(open=True,bodies=[ep,sp,ma,wi])))
    one=lambda x,a,c,w=1.0,br=(1,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.13,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.2,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.16),**k))
    LO=(F+.55,F+2.75);UP=(U+.6,U+2.45);WU=(4.35,5.6)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=1.0,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        if n=='main':
            if s=='W':
                o=[w for t in (-.5,1.4,5.3,7.2) for w in pl(t,*LO,.9,seg=1,sh=1)+pl(t,*UP,.9,sh=1)]+pl(3.35,U+.45,U+2.6,1.1,rnd=1)
                if ok(3.35):o+=[W(X(3.35),1.6,F,F+2.75,bars=(1,0),frame=TR,depth=.2,sill=False,head=None,door=True,leaf=DR,main=1)]
            if s=='E':
                o=[w for t in (-.6,1.4,5.3,7.3) for w in pl(t,*UP)]+pl(3.35,U+.95,U+2.45,.75)+[w for t in (-.6,1.2,5.5,7.3) for w in pl(t,*LO,seg=1)]
                if ok(3.35):o+=[dr(X(3.35),F,1.05,2.3,side=1)]
            if s=='N':o=[w for t in (-5.6,-.5,4.4) for w in pl(t,*UP,sh=1)]+[w for t in (-5.6,4.4) for w in pl(t,*LO,seg=1,sh=1)]+pl(-3.55,U+.6,U+2.45,.75)+[one(X(t),.0,.42,.8,(1,0),low=1) for t in (-5.6,4.4) if ok(t)]
            if s=='S':o=pl(-5.85,*UP)+pl(-5.85,*LO,seg=1)+pl(4.5,*UP)+(pl(4.55,*LO,seg=1) if nn=='porch' else [])
        elif n=='bay':o=[one(L/2,F+.6,F+2.65,1.0 if L<2 else .9,(1,1),row=1)] if L<2 else [one(L/2+e,F+.6,F+2.65,.78,(1,1),row=1) for e in (-.52,.52)]
        elif n=='wing':
            if s=='W':o=[w for t in (-10.2,-7.9,-5.6,-3.4) for w in pl(t,*LO)+pl(t,*WU,.95)]
            if s=='E':
                o=[w for t in (-10.3,-7.4,-4.9,-3.0) for w in pl(t,*WU,.95)]+pl(-10.3,*LO)+[w for t in (-7.6,-3.0) for w in pl(t,*LO)]
                if ok(-5.3) and nn=='porch':o+=[dr(X(-5.3),F,1.0,2.2)]
            if s=='S':
                o=[w for t in (-3.1,1.6) for w in pl(t,*LO)]+[w for t in (-2.1,.6) for w in pl(t,U+.05,U+1.7)]+pl(-.75,6.5,7.25,.62,rnd=1)
                if ok(-.75):o+=[dr(X(-.75),F,1.0,2.2,leaf=SH)]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('door')]
            P=[w for w in K if not(w.get('seg') or w.get('rnd') or w.get('low') or w.get('row'))]
            crowned(f,P,TR,'eared' if n=='main' else 'cap',.11,.045,.13)
            for w in K:
                if w.get('seg'):topped(f,w,'seg',WL,'clapboard',TR,.11,.05,.2);bx(f,(w['x0']+w['x1'])/2-.07,(w['x0']+w['x1'])/2+.07,0,.09,w['z1']-.03,w['z1']+.2,TR,'wood','b')
                if w.get('rnd'):topped(f,w,'round',WL,'clapboard',TR,.12,.05)
            crowned(f,[w for w in K if w.get('low')],TR,'plain',.07,.03);crowned(f,[w for w in K if w.get('row')],TR,'plain',.1,.03)
            blinds(f,[w for w in K if w.get('sh')],SH,'louvre',.125,.34)
            for w in o:
                if w.get('main'):
                    x0,x1=w['x0'],w['x1'];z1=F+2.28;bx(f,x0,x1,-.2,-.1,z1,z1+.09,TR,'wood','b');q(f,x0,x1,z1+.09,w['z1'],-.19,'#26313a','glass')
                    for i in (0,1):
                        a0=x0+.03+i*(x1-x0)/2;a1=a0+(x1-x0)/2-.06;bx(f,a0,a1,-.2,-.16,F+.02,z1,DR,'wood','b')
                        q(f,a0+.13,a1-.13,F+1.0,z1-.2,-.155,'#26313a','glass');bx(f,a0+.13,a1-.13,-.16,-.14,F+.2,F+.8,shade(DR,1.2),'wood','b')
                    for x in (x0-.2,x1+.2):bx(f,x-.13,x+.13,0,.1,F-.04,w['z1']+.1,TR,'wood','b');scroll(f,x,w['z1']+.42,.6,.6,TR,.13)
                    bx(f,x0-.42,x1+.42,0,.78,w['z1']+.42,w['z1']+.58,TR,'wood','');lamp(f,x1+.62,F+1.9)
                elif w.get('door'):
                    crowned(f,[w],TR,'cap',.12,.05,.16)
                    if w.get('side'):pass
                    lamp(f,w['x1']+.45,F+1.85)
            zf=8.02 if n=='main' else 6.08
            if n=='main' and at(f.low,L/2)<zf-.8:eaves(f,TR,.5,.06,'bead',.17,.42,z=zf)
            if n=='wing' and s in 'EW':eaves(f,TR,.28,.05,z=zf)
            if n=='wing' and s=='S':verge(f,.36,TR,0,.26,'plain',up=.0)
            if n=='bay':eaves(f,TR,.3,.05,'bead',.17,z=4.08,x0=.05,x1=L-.05)
            trimmed(f,L,o,TR,F-.26,n!='main')
            if n=='main':                                              # wooden corner blocks, long and short in turn
                cr={'W':(C[3],C[2]),'E':(C[2],C[3]),'S':(C[0],C[1]),'N':(C[1],C[0])}[s]
                for t,sg in ((cr[0],1),(cr[1],-1)):
                    x=X(t)
                    if -.05<x<L+.05:
                        i=0;zz=F-.02
                        while zz<7.44:
                            w_=.46 if i%2 else .3;p,r=sorted((x+sg*.004,x+sg*w_))
                            if zz>at(f.low,min(max((p+r)/2,.02),L-.02))-.02 and all(not(p<w['x1']+.13 and r>w['x0']-.13 and zz<w['z1']+.3 and zz+.3>w['z0']-.1) for w in K):bx(f,p,r,0,.045,zz,min(zz+.29,7.45),TR,'wood','')
                            zz+=.325;i+=1
            if n=='main' and s=='N' and ok(-5.6):spout(f,L-.62,None,TR)
            if n=='main' and s=='N':gas(f,X(3.2)) if ok(3.2) else None
            if n=='wing' and s=='W':meter(f,X(-2.4),n=2);spout(f,.3,None,TR)
            if n=='wing' and s=='E' and nn!='porch':spout(f,.35,None,TR);condenser(f,X(-9.2)) if ok(-9.2,.5) else None
            if n=='wing' and s=='S':bulkhead(f,X(1.6),1.4,1.6)
        return dict(color=WL,slot='clapboard',ops=o,base=(F-.28,'stone' if n!='wing' else 'brick',BS if n!='wing' else BRK),extra=dress)
    B=stand(m,Z,lod,-1.0,look,cope=TR,g=g);fz=F-.09;ed=None if lod else TR;rl=None if lod else IRON
    deckfloor(m,[(5.97,8.1),(5.97,-1.99),(3.1,-1.99),(3.1,-8.43),(4.33,-8.43),(4.33,-2.35),(8.06,-1.73),(8.06,8.1)],fz,-1.0,FL,BS,'wood',edge=ed)
    k=dict(kind='chamfer',r=.09,color=TR,frieze='arch',brk=None,rail='turned',beam_=.3,h=.78)
    gallery(m,[(4.2,-2.2),(7.93,-1.58),(7.93,7.97),(6.05,7.97)],fz,4.2,lod,step=2.4,gaps=((7.35,9.95),),ends=(True,False),**k)
    gallery(m,[(3.15,-8.3),(4.2,-8.3),(4.2,-2.2)],fz,3.98,lod,step=2.05,gaps=((3.05,5.15),),ends=(False,False),**k)
    flight(m,(8.06,2.35),(8.06,4.2),fz,g(8.9,3.3),color='#a8a296',slot='stone',rail=rl)
    flight(m,(4.33,-6.1),(4.33,-4.5),fz,g(5.2,-5.3),color='#a8a296',slot='stone',rail=rl)
    flight(m,(-7.15,4.45),(-7.15,2.25),F-.03,g(-8.3,3.3),color='#a8a296',slot='stone',rail=rl);flight(m,(-1.4,-11.73),(-.1,-11.73),F-.03,g(-.7,-12.6),color='#a8a296',slot='concrete',rail=rl)
    for u in (-4.1,3.1):chim(m,u,3.2,9.0,11.85,.62,.95,lod,BRK,'panel')
    if not lod:vents(m,B,((-2.2,-7.2),(1.2,-9.6),(1.9,5.6)),.45)
draw.angle=A
build=turned(draw)
