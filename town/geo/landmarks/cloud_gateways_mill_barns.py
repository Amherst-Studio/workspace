"""Farm buildings off Mill Valley Road, Hadley (ma-113477_900468): two big barns that meet in a corner, with a wing, a porch and an arched tunnel.

READ (text only): the record says mixed use, mostly field crops; the newer map shows the same outline. Nothing else was found, and no farm name is used.
MEASURED (2015 public laser scan): the north barn, ridge 10.9 m, slopes .77 and .73, eaves 4.9 m; the south barn with a double-pitched roof, ridge 9.5 m, breaks at 7.4 and
 7.1 m, eaves 4.8 m, four flat dormers at 7.8 m, three ventilators on the ridge, 11.0 m; the west wing, ridge 8.2 m; the low lean-to roofs in its corner, 4.5 to 3.7 m; the
 gabled porch on the east, 3.75 m; the arched roof in the south-east, 4.95 m, and its link, 3.15 m.
MEASURED (record): the outline. The scan shows the arched roof 8 m longer to the north than the record; the model lets it run on for 5.8 m.
INFERRED: barns for hay, cattle and machines; the arched roof is a growing tunnel or shed on hoops.
INVENTED: board walls, colours, small-paned windows, sliding doors, hatches, the hinged vent boards of the wing in the manner of the valley's tobacco barns, metal
 roofs, lamps, spouts, tank and fence rails. No sign.
SEAT: the model keeps the heights of the scan; the game ground is .11 m lower.
"""
import os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_mill_barns';IDS=['ma-113477_900468'];A=-9.2;SEAT={'ma-113477_900468':-.11}
RED='#8f4a3c';GRY='#93897a';WHT='#dcd7ca';TR='#ebe7dc';RF='#8b9092';RF2='#6d7274';FND='#a09b90';GRN='#43584c'
DV=(-18.2,-7.6)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.11);H=dict(slot='roof_seam',color=RF,trim=TR,thick=.16);H2={**H,'color':RF2}
    north=Body((-10.95,12.5,2.5,18.9),[(0,-.77,19.46),(0,.732,2.81)],**H)
    gam=[(1.2,0,3.75),(.652,0,5.44),(-.644,0,13.55),(-1.25,0,19.6)];south=Body((.75,12.98,-29.8,2.86),gam,**H2);so2=Body((.75,12.05,2.86,9.3),gam,**H2)
    west=Body((-25.95,-10.9,2.45,13.72),[(.636,0,20.83),(-.636,0,-4.44)],**H);wc=Body((-14.4,-10.9,2.45,13.72),[(-.03,0,4.02)],**H)
    l1=Body((-25.95,-15.5,13.5,18.85),[(0,-.11,6.0)],**H2);l2=Body((-15.5,-10.9,13.5,18.85),[(0,-.12,5.83)],**H2)
    por=Body((12.4,19.7,-.5,4.55),[(0,-.476,4.65),(0,.491,2.85)],**H)
    hoop=Body((14.95,21.95,-30.15,-16.95),[(1.0,0,-12.2),(.45,0,-3.2),(-.45,0,13.05),(-1.0,0,23.95)],slot='paint',color='#d9dcd8',trim='#c4c8c5',thick=.07)
    link=Body((12.4,15.6,-28.55,-24.3),[(0,.25,9.9),(0,-.35,-6.3)],**H2)
    Z=[];dw=[]
    for i,v in enumerate(DV):
        a=Body((1.45,4.2,v-1.25,v+1.25),[(.1,0,7.6)],**H2);b_=Body((8.7,11.45,v-1.25,v+1.25),[(-.1,0,8.88)],**H2);Z+=[(f'dw{i}',(1.75,3.9,v-1.05,v+1.05),0,dict(bodies=[a])),(f'de{i}',(9.0,11.15,v-1.05,v+1.05),0,dict(bodies=[b_]))];dw+=[a,b_]
    Z+=[('north',(-10.6,12.1,2.87,18.5),0,dict(bodies=[north,south,so2])),('south',(1.2,12.74,-29.5,2.87),0,dict(bodies=[south,so2,north])),('west',(-25.6,-10.6,2.8,13.5),0,dict(bodies=[west,wc])),
        ('lean',(-25.6,-10.6,13.5,18.5),0,dict(bodies=[l1,l2])),('porch',(12.1,19.4,-.1,4.15),0,dict(open=True,bodies=[por])),('hoop',(15.26,21.7,-29.9,-22.7),0,dict(bodies=[hoop])),('link',(12.7,15.3,-28.3,-24.5),0,dict(bodies=[link]))]
    Z=tile(R,Z,('eave',0,dict(open=True,bodies=[north,south,so2,west,wc,l1,l2,por,hoop,link])))
    sash=lambda x,z=1.15,w=1.05,h=1.0,**k:W(x,w,z,z+h,**{**dict(bars=(2,1),frame=TR,case=TR,sill=False,head=None,depth=.1),**k})
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L;bd=[];ha=[];col=RED;out=nn in(None,'eave')
        if n[:2] in('dw','de'):
            o=[sash(L/2,6.55 if n[:2]=='dw' else 6.75,1.3,.7,bars=(3,0))] if s==('W' if n[:2]=='dw' else 'E') else []
        elif n=='south' and L>5:
            if s in 'WE':
                for v in np.arange(-27.5,2.5,3.2):
                    if lo+.8<v<hi-.8 and not(s=='W' and abs(v+15)<2.6) and not(s=='E' and (v<-24 or abs(v+11.6)<1.6 or v>-1)):o.append(sash(X(v)))
                    if lo+.8<v<hi-.8 and not(s=='W' and abs(v+15)<1.6) and (round((v+27.5)/3.2)%2):ha.append((X(v),1.0,3.1,1.0))
                bd=[(X(-15.0),3.4,3.0)] if s=='W' else [(X(-11.6),1.7,2.3)]
            elif s=='S' and L>9:
                bd=[(X(6.25),3.6,3.3)];ha=[(X(6.25),1.7,5.0,1.9)];o=[sash(X(u)) for u in (2.6,9.9)]+[sash(X(u),5.2,.9,1.1) for u in (4.0,8.5)]
        elif n=='north':
            if s=='N':
                for i,u in enumerate(np.arange(-8.9,12,3.4)):
                    if .8<X(u)<L-.8 and i not in(2,5):o.append(sash(X(u)))
                    if .8<X(u)<L-.8 and i%2==0:o.append(sash(X(u),3.3,.9,.8))
                bd=[(X(-2.1),3.6,3.1),(X(8.1),2.6,2.7)]
            elif s=='S' and lo<0:
                bd=[(X(-3.2),3.2,2.9)];o=[sash(X(u)) for u in (-8.8,-6.6)]
            elif s=='E' and L>4:
                o=[sash(X(v)) for v in (6.2,16.2) if .8<X(v)<L-.8]+[sash(X(v),4.4,.9,1.1) for v in (8.2,14.0) if .8<X(v)<L-.8]
                bd=[(X(11.1),3.2,3.0)] if .5<X(11.1)-1.6 and X(11.1)<L-1.7 else []
                ha=[(X(11.1),1.6,6.4,1.8)] if bd else []
            elif s=='W':o=[sash(X(v),5.6,.9,1.1) for v in (8.6,13.4)]+[sash(X(11.0),7.6,1.0,1.1)]
        elif n=='west':
            col=GRY
            if s=='S':bd=[(X(-19.9),3.6,3.2)];o=[sash(X(u)) for u in (-23.9,-15.6,-12.6)]+[sash(X(-19.9),5.6,1.0,1.0)]
            elif s=='N' and nn=='lean':o=[sash(X(-19.9),5.7,1.0,1.0)] if lo<-20<hi else []
            elif s=='W':o=[sash(X(v)) for v in (4.6,11.6)]+[door(X(8.1),.1,1.1,2.1,GRN,TR)]
        elif n=='lean':
            col=GRY
            if s=='N':
                bd=[(X(-22.6),3.2,2.7),(X(-17.6),3.2,2.7)];o=[sash(X(u)) for u in (-14.0,-12.0)]
            elif s=='W':o=[sash(X(v)) for v in (14.9,17.1)]
        elif n=='hoop':
            col=WHT
            if s=='S':o=[W(X(18.45),2.2,.1,2.3,door=True,frame=TR,leaf=GRN,depth=.08,sill=False,head=None,nostep=True)]+[sash(X(u),1.2,.8,.9) for u in (16.4,20.5)]
            elif s in 'EW' and L>2:o=[sash(x,1.0,1.5,.9,bars=(3,0)) for x in bays(L,3,.3)]
        elif n=='link':
            col=WHT
            if s in 'NS' and L>1.6:o=[door(L/2,.1,1.0,2.0,GRN,TR)] if s=='S' else [sash(L/2)]
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12 and not any(abs((w['x0']+w['x1'])/2-x)<(w['x1']-w['x0'])/2+bw/2+.12 and w['z0']<bh+.6 for x,bw,bh in bd)]
        def dress(f,L,o):
            if lod:return
            for i,(x,w,h) in enumerate(bd):barn_door(f,x,w,max(f.g(x)+.05,.02),h,shade(col,1.12) if col!=RED else TR,TR if col!=RED else RED,track=w*.42);lamp(f,x,h+.62)
            for x,w,z0,h in ha:barn_door(f,x,w,z0,h,shade(RED,.86),TR);bx(f,x-.06,x+.06,0,.55,z0+h+.12,z0+h+.24,'#6b5d4c','wood','b') if n!='south' or s=='S' else None
            if n in('west','lean') and out and s in 'SWN':
                t=min(at(f.top,.3),at(f.top,L-.3,False));O=o+[dict(x0=x-w/2-.3,x1=x+w/2+w*.42+.1,z0=0,z1=h+.75) for x,w,h in bd]
                ventboards(f,O,.3,L-.3,.55,min(t-.35,4.0),col) if t>3 else None
            if n=='south' and s in 'EW' and L>12:
                for x in ((.4,L-.5) if s=='W' else (.4,)):spout(f,x,4.3,TR)
            if n=='north' and s=='N':
                for x in (.4,L*.62):spout(f,x,4.7,TR)
        return dict(color=col,slot='board_batten' if n[:2] not in('dw','de') else 'clapboard',ops=o,base=(.32,'concrete',FND) if out else None,extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=TR,g=g)
    # ---- the arched roof runs on to the north past the outline: hoops, plastic sides, an open end
    for u,s_ in ((15.3,-1),(21.6,1)):
        p,q_=((u,-17.1),(u,-22.72)) if s_<0 else ((u,-22.72),(u,-17.1));face(m,p,q_,lambda f,L:(q(f,0,L,-1,3.0 if s_<0 else 2.3,0,'#cfd4d0','paint'),None if lod else [bx(f,L*t-.04,L*t+.04,0,.06,-1,2.3,'#9da2a0','metal','bd') for t in (.02,.34,.66,.98)]))
    face(m,(21.6,-17.1),(15.3,-17.1),lambda f,L:(f.poly([(0,0,-1),(L,0,-1),(L,0,3.0),(L-1.35,0,4.35),(L/2-.0,0,4.85),(1.0,0,3.35),(0,0,2.3)],'paint','#cfd4d0'),None if lod else barn_door(f,L/2,2.6,.05,2.5,GRN,TR,track=0)))
    # ---- porch posts
    for u in (19.05,15.8):
        for v in (.15,3.85):m.box(u-.1,u+.1,v-.1,v+.1,-1.0,2.68,'wood',TR,'du')
    [cupola(m,6.26,v,9.0,10.5,1.1,TR,RF2,lod,.5) for v in (-23.4,-12.95,-1.6)]
    if lod:return
    for v in (.15,3.85):m.box(12.2,19.2,v-.08,v+.08,2.42,2.66,'wood',TR,'l')
    m.box(12.15,19.5,-.05,4.1,-.9,.06,'concrete',FND,'dl')
    # ---- in the yard corner: water tank and a rail fence
    for z0,z1,r in ((.15,1.7,.75),):m.tube((-2.0,.6,-.1),(-2.0,.6,1.75),.85,n=14,slot='metal',color='#7f8a86')
    for i in range(4):
        u=-9.8-i*2.4;m.box(u-.07,u+.07,-.07,.07,-.7,1.25,'wood','#8a7a64','d')
        if i<3:[m.box(u-2.4,u,-.03,.03,z,z+.13,'wood','#968670','') for z in (.4,.85)]
draw.angle=A
build=turned(draw)
