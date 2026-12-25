"""The large Colonial Revival house on Lincoln Avenue, Amherst (toa-9207), 1914.

READ (National Register form of the Lincoln-Sunset district, text only): large Colonial Revival house on a high brick foundation; a slate hipped roof
 with a balustrade round its crest and hip-roofed dormers; a three-bay front with a middle entrance, full-length sidelights and a rectangular
 portico on paired Doric columns; a polygonal bay above the portico; a wing on the south with a balustrade on its roof that holds a sun porch.
MEASURED (2015 public laser scan): the hipped roof, eaves 7.0 m, flat top 10.4 m with the balustrade round it; two dormers on the south, one each on
 the west and north, 9.8 to 10.2 m; the south wing, flat at 4.05 m; the low strip on the north, 4.0 to 4.4 m; the portico, 4.3 m; chimneys of 11.8 and 11.1 m.
MEASURED (record): the outline, the portico, the steps on the west and south.
INFERRED: walls half a metre inside the eaves; the south wing glazed all round, the north strip closed (pantry and back hall).
INVENTED: white clapboard, black shutters, dark green door, 6/6 windows, the shape of the balustrades, back stair, cellar doors, meters, vents, spouts, lamps.
SEAT: the model keeps the heights of the scan; the game ground is .21 m lower than that.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_4_common import *

NAME='cloud_downtown_4_doric';IDS=['toa-9207'];A=9.7;SEAT={'toa-9207':-.21}
WL='#e9e7de';TR='#f6f4ee';SH='#2c322f';RF='#666c72';DR='#27402f';BRK='#96533f';FL='#8d8f8c';F=1.35;U=4.55

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.21)
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.24);L_=dict(H,thick=.15);M_=dict(slot='roof_membrane',color='#77756f',trim=TR,thick=.2)
    ma=Body((-7.98,8.55,-5.6,6.68),[(.756,0,13.06),(-.77,0,13.56),(0,-.781,12.15),(0,.78,11.32),(0,0,10.43)],**H)
    se=Body((2.75,7.75,-6.72,-4.0),[(0,.3,9.0),(.8,0,4.9),(-.8,0,13.1)],**H)
    D=[('S',-2.3,3.2,-4.95,-1.5,9.05,10.15),('S',2.5,3.5,-4.95,-1.5,9.0,10.1),('W',.45,3.4,-7.35,-3.3,9.2,10.1),('N',-2.45,3.2,6.0,2.6,9.0,9.95)]
    dz=[dormer(s,c,w,f0,b0,e,t,H,'hip',.22) for s,c,w,f0,b0,e,t in D]
    for z_,q_ in dz:q_.cheek=('roof_slate',RF)
    sw=Body((-7.23,2.33,-8.7,-5.0),[(0,0,4.04)],**M_);no=Body((-7.05,5.5,5.5,8.19),[(0,-.195,5.68)],**dict(L_,slot='roof_asphalt',color='#5d5d5c'));pt=Body((-8.95,-7.3,-1.35,2.55),[(0,0,4.3)],**M_)
    Z=tile(R,[('dorm%d'%i,q_[0],0,dict(bodies=[q_[1],ma])) for i,q_ in enumerate(dz)]+
             [('main',(-7.48,8.05,-5.12,6.2),0,dict(bodies=[ma,se])),('sepav',(3.2,7.3,-6.25,-5.12),0,dict(bodies=[se,ma])),('sun',(-6.95,2.05,-8.42,-5.12),0,dict(bodies=[sw])),('north',(-6.8,5.25,6.2,7.9),0,dict(bodies=[no]))],
           ('porch',0,dict(open=True,bodies=[pt])))
    Z=[z for z in Z]
    one=lambda x,a,c,w=1.0,br=(2,1),**k:W(x,w,a,c,bars=br,frame=TR,depth=.12,sill=False,head=None,**k)
    dr=lambda x,z0,w=1.0,h=2.15,leaf=DR,glass=True,**k:door(x,z0,w,h,leaf,TR,glass,**dict(dict(sill=False,head=None,depth=.14),**k))
    LO=(F+.6,F+2.4);UP=(4.86,6.22)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];ok=lambda t,q_=.7:q_<X(t)<L-q_
        pl=lambda t,a,c,w=1.0,**k:[one(X(t),a,c,w,**k)] if ok(t,w/2+.2) else []
        cel=lambda t:pl(t,.5,.95,.85,br=(1,0),low=1)
        if n=='main':
            if s=='W':
                o=[w for t in (-3.35,4.55) for w in pl(t,*UP)+pl(t,*LO,1.15)+cel(t)]
                if ok(.6):o+=[W(X(.6),1.15,F,F+2.45,door=True,frame=TR,leaf=DR,depth=.16,sill=False,head=None,nostep=True)]+[W(X(.6)+t,.42,F+.05,F+2.45,bars=(0,4),frame=TR,depth=.1,sill=False,head=None,side=1) for t in (-1.0,1.0)]
            if s=='S':o=[w for t in (-5.5,-2.4,.7) for w in pl(t,*UP)]+(pl(-5.3,*LO)+pl(.6,*LO)+([W(X(-2.4),1.6,F,F+2.35,door=True,frame=TR,leaf=TR,depth=.1,sill=False,head=None,nostep=True)] if ok(-2.4,1) else []) if nn=='sun' else [])
            if s=='N':o=[w for t in (-5.9,-2.45,1.0,4.3) for w in pl(t,*UP)]+pl(6.9,*UP,.9)+pl(6.7,*LO)
            if s=='E':o=[w for t in (-3.6,1.6,4.6) for w in pl(t,*UP)+pl(t,*LO)]+pl(.12,U-.95,U+.65,.8,br=(1,2),stair=1)+[w for t in (-3.6,1.6,4.6) for w in cel(t)]
        elif n=='sepav':
            if s=='S':o=pl(5.25,4.86,6.22,2.1,br=(5,1))+pl(5.25,*LO,2.1,br=(5,1))+cel(5.25)
            elif L>.9:o=pl(-5.68,*LO,.5,br=(1,1))
        elif n[:4]=='dorm':
            if L>2:o=[one(L/2+t,D[int(n[4:])][5]-.98,D[int(n[4:])][5]-.3,.82,(2,0)) for t in (-.52,.52)]
        elif n=='sun':
            if s=='S':o=[one(X(t),F+.55,F+2.2,1.0,(2,2),row=1) for t in (-6.2,-5.05,-3.9,-1.0+.15,.3,1.4)]+[W(X(-2.35),1.5,F,F+2.2,door=True,frame=TR,leaf=TR,depth=.12,sill=False,head=None,nostep=True)]
            if s in 'WE':o=[one(X(t),F+.55,F+2.2,.86,(2,2),row=1) for t in (-7.75,-6.77,-5.79)]
        elif n=='north':
            if s=='N':o=[w for t in (-5.6,-3.4,3.8) for w in pl(t,F+.75,F+2.1,.85)]+([dr(X(.6),F-.15)] if ok(.6) else [])+pl(-1.3,F+1.1,F+2.05,.7,br=(1,1))
            else:o=[one(L/2,F+.75,F+2.1,.8,(1,1))]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;a+=.012;c-=.012;K=[w for w in o if not w.get('door')]
            crowned(f,[w for w in K if w.get('row') or w.get('low') or w.get('stair') or n[:4]=='dorm'],TR,'plain',.06 if n!='sun' else .055,.03);bigs=[w for w in K if not(w.get('row') or w.get('low') or w.get('side') or w.get('stair') or n[:4]=='dorm')]
            crowned(f,bigs,TR,'cap',.09,.035,.1)
            if n=='main':blinds(f,[w for w in bigs if w['x1']-w['x0']>.95 and nn!='sun' or w['z0']>4.6 and w['x1']-w['x0']>.95],SH,'panel',.13,.42)
            if n in('main','sepav') and at(f.low,L/2)<5.5:
                zz=6.74
                bx(f,a,c,0,.05,zz-.32,zz,TR,'wood','bu');bx(f,a,c,0,.09,zz-.37,zz-.32,TR,'wood','b')
                if at(f.low,L/2)<1:belt(f,o,a,c,U-.2,U-.05,.04,TR,'wood')
            if n=='sun':
                eaves(f,TR,.34,.05,'block',.42,.2,x0=a,x1=c,z=3.82)
                for w,v in zip(sorted(o,key=lambda w:w['x0']),sorted(o,key=lambda w:w['x0'])[1:]):
                    x=(w['x1']+v['x0'])/2
                    if v['x0']-w['x1']>.3:bx(f,x-.09,x+.09,0,.08,F-.1,3.42,TR,'wood','b')
            if n=='main' and s=='W' and ok(.6):
                x=X(.6);[bx(f,x+t-.09,x+t+.09,0,.1,F-.05,F+2.62,TR,'wood','b') for t in (-1.38,-.7,.7,1.38)];bx(f,x-1.52,x+1.52,0,.14,F+2.62,F+2.85,TR,'wood','')
                for t in (-1.75,1.75):lamp(f,x+t,F+1.85)
            trimmed(f,L,o,TR,F-.12,n[:4]!='dorm')
            if n=='main' and s=='E' and ok(-1.55):
                x=X(-1.55);bx(f,x-.55,x+.55,0,.4,-.7,5.4,BRK,'brick','b');bx(f,x-.42,x+.42,0,.36,5.4,7.6,BRK,'brick','b');spout(f,.3,None,TR);meter(f,X(3.2),n=1);condenser(f,X(.4))
            if n=='main' and s=='S' and L>4 and ok(6.9,.3):spout(f,L-.3,None,TR)
            if n=='main' and s=='N' and ok(6.7):bulkhead(f,X(6.9)) if ok(6.9,1.0) else None
            if n=='north' and s=='N':lamp(f,X(1.35),F+1.6);hood(f,X(2.2),F+1.4);gas(f,X(5.0));x=X(.6);bx(f,x-.95,x+.95,0,.95,F+2.3,F+2.42,TR,'wood','');[scroll(f,x+t,F+2.3,.8,.6,TR) for t in (-.8,.8)]
        return dict(color=WL,slot='clapboard' if n[:4]!='dorm' else 'wood',ops=o,base=(F-.14,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-.9,look,cope=TR,g=g);fz=F-.09;rl=None if lod else IRON
    # ---- the portico: paired Doric columns, a plain entablature and the bay above it
    deckfloor(m,(-8.9,-7.5,-1.3,2.5),fz,-.5,FL,BRK,edge=None if lod else '#b7b2a6',slot='stone')
    for v in (-1.05,-.62,1.82,2.25):post(m,-8.68,v,fz,3.68,'column',.13,TR,lod)
    if not lod:
        for v in (-1.05,2.25):bxp=m.box(-7.6,-7.48,v-.13,v+.13,fz,3.68,'wood',TR,'d')
    beam(m,(-8.68,-1.2),(-8.68,2.4),3.68,4.08,.3,TR)
    for v in (-1.05,2.25):beam(m,(-8.55,v),(-7.5,v),3.68,4.08,.28,TR)
    flight(m,(-8.9,1.5),(-8.9,-.4),fz,g(-10.2,.5),color='#a49d92',slot='stone',rail=rl)
    oriel(m,'W',.6,2.9,.72,-7.48,4.75,6.72,'clapboard',WL,TR,(5.05,6.45),lod,.6,RF,.42,(2,1))
    flight(m,(-3.25,-8.42),(-1.45,-8.42),fz,g(-2.3,-9.6),color='#a49d92',slot='stone',rail=rl)
    flight(m,(1.3,7.9),(-.1,7.9),F-.24,g(.6,8.9),color='#a49d92',slot='concrete',rail=rl)
    # ---- balustrades on the crest and on the south wing
    C=[(-3.9,-1.05),(3.9,-1.05),(3.9,2.1),(-3.9,2.1)]
    for a,b_ in zip(C,C[1:]+C[:1]):balustrade(m,a,b_,10.4,.62,TR,.24) if not lod else m.box(min(a[0],b_[0])-.03,max(a[0],b_[0])+.03,min(a[1],b_[1])-.03+(.07 if a[0]==b_[0] else 0),max(a[1],b_[1])+.03-(.07 if a[0]==b_[0] else 0),10.9,11.0,'wood',TR,'')
    S_=[(-7.05,-5.3),(-7.05,-8.52),(2.15,-8.52),(2.15,-5.3)]
    for a,b_ in zip(S_,S_[1:]):balustrade(m,a,b_,4.02,.85,TR,.22) if not lod else m.box(min(a[0],b_[0])-.03,max(a[0],b_[0])+.03,min(a[1],b_[1])-.03+(.07 if a[0]==b_[0] else 0),max(a[1],b_[1])+.03-(.07 if a[0]==b_[0] else 0),4.75,4.85,'wood',TR,'')
    if not lod:
        for p in C+S_:post(m,*p,10.35 if p in C else 4.0,11.12 if p in C else 4.98,'square',.07,TR,lod)
    chim(m,-1.35,3.2,9.2,11.8,.95,.65,lod,BRK,'corbel');chim(m,7.78,-1.55,7.0,11.15,.6,.85,lod,BRK,'panel')
    if not lod:vents(m,B,((3.4,4.0),(6.2,2.2)),.45)
draw.angle=A
build=turned(draw)
