"""Hadley Public Library (ma-110317_899739, OpenStreetMap way 213390457): the one-storey brick library of 2021 on Middle Street.

FOUND (Johnson Roberts Associates, project page and ten photographs, johnson-roberts.com/hadley-public-library/; Massachusetts Board of
 Library Commissioners releases of 2019 and 2021): one storey, steel frame, pitched shingle roofs; red brick on a tall base of pale
 cast stone; pale panelled friezes and gables with wide eaves; a tall middle room with a row of small high windows, with lower
 lean-to wings on both sides; a gabled entrance on two brick piers with the name in dark capitals; three tall gridded windows in the
 east and in the west gable; a hip-roofed wing at the west end; a box window on the south wing; bicycle hoops, yellow posts.
SEEN IN THE STATE AERIALS (2021, 2023, 2025): the plan of the roofs: main ridge east-west, the west wing's ridge north-south at the
 same height, the entrance gable to the south, the lower roofs on both sides.
MEASURED: the roof planes, ridges, eaves and wall lines from the public laser scan of spring 2024 (USGS 3DEP, MA_Western_1_B24,
 tile 18TXM697690): match 0.98, offset -.08 m. Window and door places from a camera fitted to three of the architect's photographs,
 tied to the aerials, then moved with the masses. lib/score.py compares with the 2015 scan, which shows the school that stood here
 before (match 0.10), and says nothing about this building. The record's outline has a false wedge in the south-east; the south
 wing is straight, as the scan, aerials and photographs show it.
INFERRED: the north row of high windows (seen from inside), window sizes on the less visible faces.
INVENTED: the north wall of both wings (windows, back door), the north window of the west block, downpipe places, vents, meters,
 machines at the north-east corner, the colours' exact values.
SEAT: 0; the ground beside the walls is within .4 m of the floor. No street number is modelled.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_library';IDS=['ma-110317_899739'];A=1.3;SEAT={'ma-110317_899739':0.}
BRK='#c2704d';STN='#d0d1d1';WHT='#d8d9da';WHT2='#c6c8ca';RF='#3d3b39';FR='#24292c';MET='#b4b7b6';BLK='#1d1f20'
GL=('#2a3940','#33454d','#253238','#3b4d54')

R,S,VC=10.443,.658,0.                   # ridge height (the same on all three gable roofs), slope and ridge line of the long roof
UW,UE,VS,VN=-25.75,25.15,-4.0,4.0       # the tall middle room with its two gable ends
NH=4.57                                  # half width of the long roof
PU0,PU1,PV0,PV1,PC=-22.7,-11.2,-12.4,12.4,-16.93   # west wing under its own roof
SP=.632;HS,HN=(0,.6389,14.539),(0,-.6376,14.534)   # its side slope and its two hip planes
E0,E1,EV,ED,EC=-5.75,2.35,-12.7,-10.7,-1.70        # entrance gable: piers, front, door wall, ridge
SE=.662                                  # its slope
O0,O1=-3.45,.1                           # the opening between the piers
SV,SU,NV,NU=-11.15,21.8,11.2,21.8        # south and north lean-to wings
LV=-10.9                                 # the low wall between west wing and entrance
ZS0,KS=6.809,.2491;ZN0,KN=6.862,.2529    # lean-to planes: z = ZS0 + KS*v (south), ZN0 - KN*v (north)
ZB,ZT=.87,5.8                            # top of the stone base, top of the brick

# ------------------------------------------------------------ wall details
def clip(f,x0,x1,fn0,color,d,slot='concrete'):
    """Panel from the height fn0 up to the roof, between x0 and x1."""
    for a,b in f.top:
        p,r=max(a[0],x0),min(b[0],x1)
        if r-p<.01:continue
        zt=lambda x:a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])-.03   # stays under the roof where the eave falls outward
        X=[p,r]
        k=(b[1]-a[1])/(b[0]-a[0])
        if abs(k)>1e-6:
            xc=a[0]+(fn0-a[1])/k
            if p<xc<r:X=[p,xc,r]
        for u,v in zip(X,X[1:]):
            lu,lv=max(fn0,at(f.low,u)),max(fn0,at(f.low,v,False));tu,tv=zt(u),zt(v)
            if max(tu-lu,tv-lv)<.01:continue
            tu,tv=max(tu,lu),max(tv,lv)
            P=[(u,-d,lu),(v,-d,lv)]
            if tv-lv>.004:P.append((v,-d,tv))
            if tu-lu>.004:P.append((u,-d,tu))
            f.poly(P,slot,color)

def frieze(f,L,lod,x0=None,x1=None):
    """Pale cast stone above the brick, with its two mouldings."""
    a,b=f.ends;a=a+.004 if x0 is None else x0;b=b-.004 if x1 is None else x1
    clip(f,a,b,ZT,WHT,.035 if not lod else .02)
    if lod:return
    lo=max(at(f.low,a+.01),at(f.low,b-.01,False));top=max(z for s_ in f.top for _,z in s_)
    if lo<ZT-.1:
        bx(f,a,b,0,.085,ZT-.02,ZT+.12,WHT,'concrete','b')
        n=max(1,round((b-a)/1.5))
        for i in range(1,n):
            x=a+(b-a)*i/n;q(f,x-.008,x+.008,ZT+.13,min(at(f.top,x)-.04,7.2),.04,WHT2,'concrete')

def pediment(f,L):
    """Level cornice and the raised frame inside a gable."""
    a,b=f.ends
    xs=[x for x in [a+i*(b-a)/200 for i in range(201)] if at(f.top,min(x,L-.002))>7.5]
    if not xs:return
    bx(f,xs[0],xs[-1],0,.11,7.25,7.4,WHT,'concrete','b')
    for p,r in f.top:
        if abs(r[1]-p[1])<.05:continue
        x0,z0,x1,z1=p[0],p[1]-.5,r[0],r[1]-.5;k=(z1-z0)/(x1-x0)
        if z0<7.4:x0+=(7.4-z0)/k;z0=7.4
        if z1<7.4:x1+=(7.4-z1)/k;z1=7.4
        if x1-x0<.3:continue
        P=[(x0,z0),(x1,z1),(x1,z1+.11),(x0,z0+.11)]
        f.poly([(x,-.09,z) for x,z in P],'concrete',WHT)
        f.poly([(x0,0,z0),(x1,0,z1),(x1,-.09,z1),(x0,-.09,z0)],'concrete',WHT2)
        f.poly([(x0,-.09,z0+.11),(x1,-.09,z1+.11),(x1,0,z1+.11),(x0,0,z0+.11)],'concrete',WHT)

def win(x,z0,z1,w,bars=(1,1),k=0,**kw):
    return shop(x,w,z0,z1,*bars,FR,glass=GL[k%4],depth=.17,**kw)

def lintel(f,o,h=.48):
    bx(f,o['x0']-.04,o['x1']+.04,0,.05,o['z1']+.004,o['z1']+h,STN,'concrete','b')

def sill(f,o):
    bx(f,o['x0']-.03,o['x1']+.03,-.04,.06,o['z0']-.09,o['z0']+.004,STN,'concrete','b')

def upper(f,o,zm,cols=3,rows=2):
    """Small panes in the upper part of a window: a transom bar with bars above it."""
    bx(f,o['x0'],o['x1'],-.15,-.09,zm-.035,zm+.035,FR,'metal','lr')
    for i in range(1,cols):
        x=o['x0']+(o['x1']-o['x0'])*i/cols;q(f,x-.018,x+.018,zm,o['z1']-.03,-.13,FR,'metal')
    for j in range(1,rows):
        z=zm+(o['z1']-zm)*j/rows;q(f,o['x0']+.03,o['x1']-.03,z-.016,z+.016,-.128,FR,'metal')

def doorleaf(f,o,two=False,zh=2.3):
    """Dark frame glass door: transom bar, meeting stile, pulls."""
    x0,x1,z0=o['x0'],o['x1'],o['z0'];c=(x0+x1)/2
    bx(f,x0,x1,-.19,-.11,z0+zh,z0+zh+.09,FR,'metal','lr')
    bx(f,x0+.005,x1-.005,-.19,-.13,z0+.01,z0+.22,FR,'metal','')
    for x in ((c,) if two else ()):bx(f,x-.05,x+.05,-.19,-.12,z0+.22,z0+zh,FR,'metal','bu')
    for x in ((c-.16,c+.12) if two else (x1-.2,)):bx(f,x,x+.04,-.19,-.08,z0+.95,z0+1.3,MET,'metal','')

def hoop(m,u,v,z):
    for du in (-.32,.32):m.tube((u+du,v,z-.2),(u+du,v,z+.68),.04,n=6,slot='metal',color=BLK,caps=False)
    pts=[(u+.32*math.cos(math.pi*i/6),v,z+.68+.2*math.sin(math.pi*i/6)) for i in range(7)]
    for a,b in zip(pts,pts[1:]):m.tube(a,b,.04,n=6,slot='metal',color=BLK,caps=False)

def bench(m,u,v0,v1):
    """Black steel bench facing east."""
    for v in (v0,(v0+v1)/2,v1):
        for du in (-.22,.2):m.box(u+du-.03,u+du+.03,v-.03,v+.03,-.3,.45,'metal',BLK,'d')
        m.box(u-.28,u-.22,v-.03,v+.03,.45,.92,'metal',BLK,'d')
    for du in (-.2,-.06,.08,.19):m.box(u+du,u+du+.09,v0-.05,v1+.05,.43,.47,'metal',BLK,'')
    for z in (.6,.73,.86):m.box(u-.24,u-.21,v0-.05,v1+.05,z,z+.07,'metal',BLK,'')

# ------------------------------------------------------------ the model
def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    H=dict(slot='roof_asphalt',color=RF,trim=WHT,thick=.3);HL=dict(slot='roof_asphalt',color=RF,trim=MET,thick=.2)
    nave=Body((UW-.65,UE+.65,VC-NH,VC+NH),[(0,S,R-S*VC),(0,-S,R+S*VC)],**H)
    pav=Body((-23.35,-10.55,-13.05,13.05),[(SP,0,R-.006-SP*PC),(-SP,0,R-.006+SP*PC),HS,HN],**H)
    ent=Body((EC-4.6,EC+4.6,-13.35,VC),[(SE,0,R-.003-SE*EC),(-SE,0,R-.003+SE*EC)],**H)
    sp=(0,KS,ZS0);np_=(0,-KN,ZN0)
    sl=Body((E1,SU+.25,SV-.25,VS),[sp],**HL);sw=Body((PU1,E0,SV-.25,VS),[sp],**HL);nl=Body((PU1,NU+.27,VN,NV+.25),[np_],**HL)
    zs_=lambda v:ZS0+KS*v;zn_=lambda v:ZN0-KN*v
    def Z(name,u0,u1,v0,v1,bodies,**o):
        p=shp.geometry.polygon.orient(box(u0,v0,u1,v1));return dict(name=name,poly=p,deck=o.pop('deck',0),top=.4,roof=True,o=dict(bodies=bodies,**o))
    zones=[Z('nw',UW,PU0,VS,VN,[nave,pav]),Z('pav',PU0,PU1,PV0,PV1,[pav,nave]),Z('nave',PU1,UE,VS,VN,[nave,ent]),
        Z('ent',E0,E1,ED,VS,[ent]),Z('pl',E0,O0,EV,ED,[ent]),Z('pr',O1,E1,EV,ED,[ent]),Z('porch',O0,O1,EV,ED,[ent],open=True),
        Z('low',PU1,E0,LV,VS,[sw]),Z('sl',E1,SU,SV,VS,[sl]),Z('bay',11.8,17.6,SV-.38,SV,[],par=.5,deck=3.95),Z('nl',PU1,NU,VN,NV,[nl])]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.1<c<hi-w/2-.1
        def row(cs,w,z0,z1,bars=(1,1),**kw):return [win(X(c),z0,z1,w,bars,i,**kw) for i,c in enumerate(cs) if inside(c,w)]
        white=False;tag=None
        if n=='nw':
            if s=='W':o=row([VC+t for t in (-2.25,0,2.25)],1.45,.9,5.72,(1,5));tag='gable'
            elif s in 'SN':o=row([-24.2],1.5,.9,5.72,(1,5))
        elif n=='nave':
            if nn in('sl','nl'):
                white=True;tag='clere'
                cs=[3.1+1.47*i for i in range(13)] if nn=='sl' else [-9.5+1.47*i for i in range(21)]
                o=row(cs,.94,6.15,7.1,(0,0))
            elif s=='E' and L>5:o=row([VC+t for t in (-2.4,0,2.4)],1.22,.87,5.72,(1,5));tag='gable'
            elif s in 'SN' and nb is None and hi>24:o=row([23.45],1.6,.9,5.72,(1,5));tag='block'
            elif nn=='low':white=True
        elif n=='pav':
            if s=='S' and L>8:
                o=row([-21.3,-13.0],.95,.9,3.7,tag_='pane')
                o+=[dict(door(X(-17.4),.02,1.2,3.68,FR,FR,True,nostep=True),set='pav')]+row([-18.65,-16.15],.85,.9,3.7,tag_='pane')
            elif s=='W' and L>3:
                o=row([-10.2,-6.0],1.15,.87,4.15,tag_='pane') if lo<0 else row([9.0],1.0,.9,3.9,tag_='pane')
            elif s=='N' and L>8:o=row([-20.5,-16.95,-13.4],1.15,.95,3.8,tag_='pane')
        elif n=='ent':
            if s=='S' and L>2:
                o=[dict(door(X(EC),.02,1.95,3.0,FR,FR,True,nostep=True),set='main')]
                o+=[win(X(EC+t),.02,3.02,.62,(0,0),1) for t in (-1.38,1.38)]
                o+=[win(X(EC),3.25,5.3,1.95,(1,1),2)]+[win(X(EC+t),3.25,5.3,.62,(0,1),2) for t in (-1.38,1.38)]
        elif n=='pl' or n=='pr':pass
        elif n=='low':
            if s=='S' and L>2:o=row([-7.9],.8,.9,3.45)
        elif n=='sl':
            if s=='S':
                o=row([2.95,3.85],.5,.87,3.45,(0,2))+row([9.2],1.05,.87,3.45,(1,2),tag_='pane')+row([20.7],.95,.87,3.45,(1,2),tag_='pane')
            elif s=='E' and L>3:
                o=row([-8.85],1.0,.9,3.4,(1,2),tag_='pane')+[dict(door(X(-5.35),.02,1.05,3.35,FR,FR,True,nostep=True),set='side')]
        elif n=='bay':
            if s=='S':o=[dict(win(X(13.95),.87,3.5,3.6,(4,0),1),tag_='bay')]
        elif n=='nl':
            if s=='N' and L>8:
                o=row([-8.2,-3.5,1.2,10.6,15.2,19.7],1.1,.95,3.3,(1,1),tag_='pane')+[dict(door(X(6.0),.02,1.0,2.15,'#4a4f52',FR,False,nostep=True),set='back')]
            elif s=='E' and L>3:o=[dict(door(X(8.3),.02,1.05,2.55,FR,FR,True,nostep=True),set='side')]
        o=[w for w in o if w['x0']>.06 and w['x1']<L-.06]
        def dress(f,L,o):
            top=max(z_ for s_ in f.top for _,z_ in s_);low=at(f.low,L/2);ground_=low<.3
            if lod:
                if not white and top>ZT+.2 and n not in('bay',):frieze(f,L,lod)
                return
            a,b_=f.ends
            if white:
                if tag=='clere':
                    bx(f,a+.004,b_-.004,0,.06,7.32,7.46,WHT,'concrete','b')
                    for w in o:bx(f,w['x0']-.03,w['x1']+.03,0,.05,w['z0']-.07,w['z0']+.004,WHT,'concrete','b')
            elif n!='bay' and top>ZT+.2:
                frieze(f,L,lod)
                if tag=='gable' or (n in('pl','pr') and s=='S'):pediment(f,L)
            for w in o:
                t=w.get('tag_');kind=w.get('set')
                if t=='pane':lintel(f,w);sill(f,w);upper(f,w,w['z1']-.95)
                elif t=='bay':
                    upper(f,w,w['z1']-1.05,15,2);sill(f,w)
                elif kind=='main':doorleaf(f,w,True,2.35)
                elif kind=='pav':lintel(f,w);doorleaf(f,w,False,2.3)
                elif kind=='side':lintel(f,w);doorleaf(f,w,False,2.2)
                elif kind=='back':doorleaf(f,w,False,1.86)
                elif tag not in('clere','gable','block') and n in('sl','low') and w['z0']>.5:lintel(f,w);sill(f,w)
            # stone base: joints and the small ledge at its top
            if ground_ and n not in('porch',):
                for p,r in free(f,o,a+.01,b_-.01,.4,ZB+.02,.01):
                    bx(f,p,r,0,.035,ZB-.05,ZB+.03,STN,'concrete','b')
                    k=max(1,round((r-p)/1.2))
                    for i in range(1,k):x=p+(r-p)*i/k;q(f,x-.007,x+.007,-.2,ZB-.06,.006,'#a5a298','concrete')
                splash(f,o,STN,'concrete',.16,.012)
            if n=='bay' and s=='S':
                bx(f,-.008,L+.008,0,.12,3.95,4.1,WHT,'concrete','b');bx(f,-.012,L+.012,0,.2,4.29,4.466,MET,'metal','b')
            has=lambda c,w=.3:lo+w<c<hi-w
            if n=='sl' and s=='S':
                if has(2.6,.1):spout(f,X(2.6),3.75,MET)
                if has(17.9):spout(f,X(17.9),3.7,MET)
                if has(6.2):
                    streaks(f,X(5.2),X(7.6),3.8,BRK,'brick',3,2)
                    bx(f,X(6.2),X(6.42),0,.09,2.5,2.72,'#a3302a','metal','b')
                if has(19.1):pack(f,X(19.1),2.7)
            if n=='sl' and s=='E' and L>3:
                bx(f,X(-6.85),X(-6.6),0,.03,1.4,1.75,'#dedcd4','paint','b');pack(f,X(-6.35),2.9);spout(f,.2,3.7,MET)
            if n=='nl' and s=='N':
                if has(20.6,.6):meter(f,X(20.6),n=2)
                if has(-6.0,.6):condenser(f,X(-6.0),.5)
                if has(4.0):gas(f,X(4.0))
                if has(7.2):pack(f,X(7.2),2.6)
                for c in (-1.2,12.9,17.4):
                    if has(c,1.4):spout(f,X(c),3.55,MET);streaks(f,X(c)+.3,X(c)+1.4,3.3,BRK,'brick',int(c)+9,2)
            if n=='nl' and s=='E' and L>3:
                for i in range(6):bx(f,X(7.75),X(8.85),0,.04,2.62+i*.1,2.69+i*.1,'#3b4044','metal','b')
                lintel(f,dict(x0=X(7.75),x1=X(8.85),z1=3.24),.4)
            if n=='pav' and s=='W' and L>3:spout(f,(.16 if lo<0 else L-.16),6.0,MET)
            if n=='pav' and s=='S' and L>8:spout(f,.18,6.0,MET);spout(f,L-.18,6.0,MET);pack(f,X(-19.6),3.0)
            if n=='nw' and s=='W':streaks(f,.4,L-.4,.9,STN,'concrete',5,4)
            if n=='pl' and s=='E':
                c=L/2;bx(f,c-.45,c+.45,0,.04,1.25,1.72,'#8b8d86','metal','b')
                letters(f,'LIBRARY RETURNS',c,-.043,1.56,.075,0,.008,'paint','#1f2224','sans',lod)
                letters(f,'BOOKS',c,-.043,1.34,.07,0,.008,'paint','#1f2224','sans',lod)
                bx(f,c-.3,c+.3,.04,.06,1.45,1.5,BLK,'metal','b')
                bx(f,L-.6,L-.45,0,.08,2.3,2.45,'#a3302a','metal','b')
            if n=='pr' and s=='S':bx(f,.35,.47,0,.05,1.05,1.17,MET,'metal','b')
        base=(ZB,'concrete',STN)
        if n=='bay':base=(ZB,'concrete',STN)
        return dict(color=WHT if white else BRK,slot='concrete' if white else 'brick',ops=o,base=None if white else base,extra=dress)
    B=stand(m,zones,lod,-1.0,look,cope=MET,g=g)
    # ------------------------------------------------ entrance front over the opening
    zr=lambda u:R-SE*abs(u-EC)-.02
    def head(f,L):
        x=lambda u:u-O0
        P=[(0,0,5.45),(L,0,5.45),(L,0,zr(O1)),(x(EC),0,zr(EC)),(0,0,zr(O0))];f.poly(P,'concrete',WHT)
        if lod:return
        bx(f,0,L,0,.05,ZT-.02,ZT+.12,WHT,'concrete','b');bx(f,0,L,0,.075,7.25,7.4,WHT,'concrete','b')
        for u0,z0,u1,z1 in ((O0,zr(O0)-.5,EC,zr(EC)-.5),(EC,zr(EC)-.5,O1,zr(O1)-.5)):
            Q=[(x(u0),z0),(x(u1),z1),(x(u1),z1+.11),(x(u0),z0+.11)];f.poly([(a,-.09,b_) for a,b_ in Q],'concrete',WHT)
            f.poly([(Q[0][0],0,Q[0][1]),(Q[1][0],0,Q[1][1]),(Q[1][0],-.09,Q[1][1]),(Q[0][0],-.09,Q[0][1])],'concrete',WHT2)
    face(m,(O0,EV-.035),(O1,EV-.035),head)
    m.poly([(O0,EV-.035,5.45),(O0,ED,5.45),(O1,ED,5.45),(O1,EV-.035,5.45)],'paint',WHT)
    face(m,(E0,EV-.036),(E1,EV-.036),lambda f,L:letters(f,'HADLEY PUBLIC LIBRARY',EC-E0,-.012,6.24,.45,0,.05,'metal','#1b1e20','serif',lod))
    # walk under the entrance
    m.box(O0,O1,EV,ED,-.4,.02,'concrete','#aaa89f','d')
    # the lean-to eaves run on under the wide eaves of the higher roofs, up to their walls
    for u0,u1,v,w,zf in ((E1,EC+4.6,SV-.25,SV,zs_),(PU1,-10.55,SV-.25,LV,zs_),
                         (EC-4.6,E0,SV-.25,LV,zs_),(PU1,-10.55,NV+.25,NV,zn_)):
        a,c=sorted((v,w));d=.004
        m.poly([(u0,a,zf(a)-d),(u1,a,zf(a)-d),(u1,c,zf(c)-d),(u0,c,zf(c)-d)],'roof_asphalt',RF)
        P=[(u0,v,zf(v)-.2),(u1,v,zf(v)-.2),(u1,v,zf(v)-d),(u0,v,zf(v)-d)];m.poly(P if v<w else P[::-1],'wood',MET)
        P=[(u0,a,zf(a)-.2),(u0,c,zf(c)-.2),(u1,c,zf(c)-.2),(u1,a,zf(a)-.2)];m.poly(P,'wood',MET)
    if lod:return
    m.box(E0,E1,EV-1.3,EV-.004,-.4,.012,'concrete','#a5a399','d')
    m.tube((EC+.9,ED-.6,5.45),(EC+.9,ED-.6,5.38),.12,n=10,slot='lit_glass',color='#e9e0bd')
    # yellow posts with their signs, bicycle hoops
    for u in (EC-2.25,EC+2.3):
        m.tube((u,EV-.75,-.3),(u,EV-.75,1.0),.085,n=8,slot='metal',color=YEL)
        m.tube((u,EV-.75,1.0),(u,EV-.75,2.35),.025,n=5,slot='metal',color='#8b9092',caps=False)
        m.box(u-.18,u+.18,EV-.79,EV-.77,1.95,2.4,'paint','#35577a','')
    for u in (-9.4,-8.5,-7.6):hoop(m,u,-11.75,0.)
    # ------------------------------------------------ east end: bench, transformer, machines
    bench(m,UE+.75,-1.2,.9)
    transformer(m,23.9,6.6,-.05,1.4,1.5,1.35)
    for v in (8.9,10.2):
        m.box(22.35,23.55,v-.5,v+.5,-.3,.12,'concrete','#9d9a92','d');m.box(22.5,23.4,v-.4,v+.4,.12,1.15,'metal_panel','#c3c5c0','d')
        m.tube((22.95,v,1.15),(22.95,v,1.19),.32,n=10,slot='metal',color='#5f6362')
    for u,v in ((25.0,5.4),(25.0,6.6),(25.0,7.8),(23.9,8.2)):
        m.tube((u,v,-.3),(u,v,1.15),.085,n=8,slot='metal',color=YEL)
    # ------------------------------------------------ roofs: ridge caps, snow guards, pipes
    ridgecap(m,UW-.63,UE+.63,VC,R,S,'#414347')
    m.box(PC-.12,PC+.12,-6.42,6.42,R-.05,R+.04,'roof_asphalt','#414347','')
    for u in [UE-.3-i*.45 for i in range(9)]:m.box(u-.04,u+.04,-4.3,-4.22,R-S*4.3,R-S*4.22+.09,'metal',MET,'d')
    for u in [3.2+i*.9 for i in range(21)]:
        v=SV+.35;z=zs_(v);m.box(u-.04,u+.04,v-.04,v+.04,z-.02,z+.09,'metal',MET,'d')
    for u,v in ((3.6,-6.4),(17.1,-6.8),(7.2,7.4),(14.2,7.6),(-5.6,7.0)):
        z=zs_(v) if v<0 else zn_(v);m.tube((u,v,z-.1),(u,v,z+.5),.07,n=7,slot='metal',color=MET)
    # metal valleys: a cross where the two long roofs cross, a vee behind the entrance gable
    k=S*(NH-.03)
    for c,slope,sides,vs_ in ((PC,SP,(-1,1),(-1,1)),(EC,SE,(-1,1),(-1,))):
        for su in sides:
            for sv in vs_:
                e=(c+su*k/slope,VC+sv*(NH-.03));du,dv=e[0]-c,e[1]-VC;n_=math.hypot(du,dv);du,dv=du/n_,dv/n_
                line=[(c+du*.16,VC+dv*.16),e]
                for o in (-.1,.1):
                    edge=[(a-dv*o,b_+du*o) for a,b_ in line]
                    P=[(*q_,height(B,*q_)+.02) for q_ in (line[0],line[1],edge[1],edge[0])]
                    a_=(P[1][0]-P[0][0])*(P[2][1]-P[0][1])-(P[1][1]-P[0][1])*(P[2][0]-P[0][0])
                    m.poly(P if a_>0 else P[::-1],'metal',MET)

draw.angle=A
build=turned(draw)
