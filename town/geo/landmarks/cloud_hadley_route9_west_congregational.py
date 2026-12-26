"""First Congregational Church of Hadley (ma-110311_899613): the white meetinghouse of 1808 on Middle Street, its tower and steeple
to the west, facing the common, with the lower parish wing behind.

FOUND (Daily Hampshire Gazette / Amherst Bulletin, photographs and text of October 2025; mass.historicbuildingsct.com):
 white clapboards without shutters; a front pavilion with a pediment and four pilasters; a three-part window with a round head over
 the middle door; three doors with half-round fanlights (middle one, and one in each side of the pavilion); lanterns by the middle
 door; the name board in front; tower with a dark round clock face on each side, a railed deck with four tall pointed finials, an
 arched belfry with green louvres, an eight-sided lantern, a shingled spire that flares at its foot, a gilt ball and a cockerel vane.
 The steeple above the belfry was taken down for repair in October 2025 and no report of its return was found; it is modelled in place.
MEASURED (2015 public laser scan): main ridge 14.1 m and roof slope .43; pavilion pediment about 12.5 m; wing ridge 9.75 m;
 the roof carried out over the south bay; chimney and roof ventilator; low additions; tower decks at 19.1, 24.8 and the top near 34 m.
INFERRED: heights of windows, doors and tower stages from the photographs; five bays on each long side.
INVENTED: the east side and the wing's windows and doors, the ramp's exact line, steps, downpipes, meters, vents, colours of the roofs.
SEAT: 0; the ground beside the walls lies .1 to .3 m under the floor.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_congregational';IDS=['ma-110311_899613'];A=1.9;SEAT={'ma-110311_899613':0.}
WAL='#e9e8e3';TR='#f1f0eb';BAS='#8d877c';RF='#57595b';RF2='#80827f';GRN='#2f4a40';GL=('#27333a','#303d44','#222c33','#38464c');LEAF='#dddcd4'
S0=.43;VC=.1;CV=-.1                                    # main slope and ridge line; axis of the front
CU,TV=-16.85,-.1                                       # tower centre
F=.55                                                  # floor at the doors

# ---------------------------------------------------------------- wall details
def cornice_run(f,L,z=9.35,dent=True,color=TR):
    """Frieze, dentils and corona; a convex corner is filled by the wall that starts there."""
    a=-.32 if f.ends[0]==0 else f.ends[0];b=L if f.ends[1]==L else f.ends[1]
    k=lambda d:max(a,-d) if f.ends[0]==0 else a
    bx(f,k(.06),b,0,.06,z,z+.3,color,'wood','b');bx(f,k(.15),b,0,.15,z+.44,z+.54,color,'wood','b')
    bx(f,k(.32),b,0,.32,z+.54,z+.74,color,'wood','b')
    if dent:
        n=max(1,int((L-.1)/.36))
        for x in bays(L,n):bx(f,x-.09,x+.09,0,.11,z+.3,z+.44,color,'wood','bu')

def rake(f,x0,z0,x1,z1,d=.3):
    """Raking cornice under a gable, from (x0,z0) to (x1,z1) along the roof line, with dentils."""
    for t,b,p in ((-.02,-.2,d),(-.2,-.32,d*.5)):
        P=[(x0,z0+b),(x1,z1+b),(x1,z1+t),(x0,z0+t)]
        f.poly([(x,-p,z) for x,z in P],'wood',TR)
        f.poly([(x0,0,z0+b),(x1,0,z1+b),(x1,-p,z1+b),(x0,-p,z0+b)],'wood',shade(TR,.92))
        f.poly([(x0,-p,z0+t),(x1,-p,z1+t),(x1,0,z1+t),(x0,0,z0+t)],'wood',TR)
        for x,z,s in ((x0,z0,-1),(x1,z1,1)):
            Q=[(x,0,z+b),(x,-p,z+b),(x,-p,z+t),(x,0,z+t)];f.poly(Q if s<0 else Q[::-1],'wood',TR)
    n=int(abs(x1-x0)/.38)
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;z=z0+(z1-z0)*(i+.5)/n
        if z<10.65 and z0>9:continue                       # the level cornice is there
        bx(f,x-.08,x+.08,0,.11,z-.46,z-.33,TR,'wood','bu')

def rakes(f,L,zmin=10.0,d=.3):
    """Raking cornices along every sloping piece of the roof line."""
    for a,b in f.top:
        if abs(b[1]-a[1])<.05 or b[0]-a[0]<.3:continue
        x0,z0,x1,z1=a[0],a[1],b[0],b[1]
        if max(z0,z1)<zmin+.3:continue
        if min(z0,z1)<zmin:
            x=x0+(x1-x0)*(zmin-z0)/(z1-z0)
            if z0<zmin:x0,z0=x,zmin
            else:x1,z1=x,zmin
        lw=max(at(f.low,x0+.01),at(f.low,x1-.01,False))
        if lw>max(z0,z1)-.4:continue
        k=(z1-z0)/(x1-x0)
        if x0<.012:z0+=(.012-x0)*k;x0=.012
        if x1>L-.012:z1-=(x1-L+.012)*k;x1=L-.012
        rake(f,x0,z0,x1,z1,d)

def pilaster(f,x,z0,z1,w=.56):
    bx(f,x-w/2-.07,x+w/2+.07,0,.17,z0-.9,z0+.45,TR,'wood','b');bx(f,x-w/2-.03,x+w/2+.03,0,.13,z0+.45,z0+.55,TR,'wood','b')
    bx(f,x-w/2,x+w/2,0,.09,z0+.55,z1-.28,TR,'wood','bud')
    bx(f,x-w/2-.04,x+w/2+.04,0,.13,z1-.28,z1-.14,TR,'wood','b');bx(f,x-w/2-.08,x+w/2+.08,0,.17,z1-.14,z1,TR,'wood','b')

def lantern(f,x,z):
    """Black hanging coach lamp on a bracket."""
    K='#232425'
    bx(f,x-.03,x+.03,0,.24,z+.64,z+.68,K,'metal','b');bx(f,x-.06,x+.06,0,.03,z+.3,z+.7,K,'metal','b')
    bx(f,x-.14,x+.14,.12,.4,z,z+.05,K,'metal','');bx(f,x-.11,x+.11,.15,.37,z+.05,z+.42,'#cfc6a0','lit_glass','du')
    for dx in (-.125,.11):
        for dd in (.135,.37):bx(f,x+dx,x+dx+.015,dd,dd+.015,z+.05,z+.42,K,'metal','du')
    f.poly([(x-.17,-.09,z+.42),(x+.17,-.09,z+.42),(x,-.26,z+.62)],'metal',K);f.poly([(x+.17,-.43,z+.42),(x-.17,-.43,z+.42),(x,-.26,z+.62)],'metal',K)
    f.poly([(x-.17,-.43,z+.42),(x-.17,-.09,z+.42),(x,-.26,z+.62)],'metal',K);f.poly([(x+.17,-.09,z+.42),(x+.17,-.43,z+.42),(x,-.26,z+.62)],'metal',K)

def win(x,z0,w=1.25,h=2.3,k=0,bars=(4,7),**kw):
    return shop(x,w,z0,z0+h,*bars,TR,glass=GL[k%4],depth=.14,case=TR,**kw)

def fandoor(x,w=1.25,h=2.2,leaf=LEAF):
    r=w/2;return dict(shop(x,w,F,F+h+.14+r,0,0,TR,glass=GL[0]),door=True,solid=True,leaf=leaf,nostep=True,depth=.16,fan=True,zt=F+h)

def panels(f,o):
    """Raised six panels of a door leaf and its knob."""
    x0,x1,z0,zt=o['x0'],o['x1'],o['z0'],o['zt'];d=-.16
    n=2 if x1-x0>1.5 else 1;w=(x1-x0)/n
    f.poly([(x0,.055,z0),(x1,.055,z0),(x1,.055,zt),(x0,.055,zt)],'wood',o['leaf'])
    for i in range(n):
        a=x0+i*w
        for p,q_ in ((a+.14,a+w/2-.04),(a+w/2+.04,a+w-.14)):
            for za,zb in ((z0+.22,z0+.75),(z0+.95,z0+1.6),(z0+1.75,zt-.14)):bx(f,p,q_,-.055,-.03,za,zb,shade(o['leaf'],.95),'wood','b')
        h=a+w-.11 if i==0 else a+.07
        bx(f,h,h+.05,-.055,.005,z0+1.0,z0+1.07,'#a48a4e','metal','b')
    if n==2:q(f,(x0+x1)/2-.01,(x0+x1)/2+.01,z0,zt,-.045,'#8f8e86','wood')

def draw(m,b,lod,pieces):
    g=ground(IDS[0],square(uv(b['ring'],A)),0.)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24);HW=dict(slot='roof_asphalt',color=RF2,trim=TR,thick=.2)
    MP=[(0,S0,14.1-S0*VC),(0,-S0,14.1+S0*VC)]
    main=Body((-15.65,5.35,-9.0,9.1),MP,**H)
    pav=Body((-19.7,-15.0,-5.7,5.5),[(0,.47,12.55-.47*CV),(0,-.47,12.55+.47*CV)],**H)
    bay=Body((1.25,4.75,-11.75,-8.0),MP,**H)
    wing=Body((5.0,19.5,-8.6,3.2),[(0,.475,9.75+.475*2.7),(0,-.475,9.75-.475*2.7)],**HW)
    annex=Body((9.0,13.25,2.6,6.3),[(0,-.08,4.3)],'roof_membrane','#6f706d',TR,.18)
    p1=Body((5.0,8.75,-10.0,-8.0),[(0,.45,3.9+.45*10.0)],**HW);p2=Body((13.0,19.45,-10.0,-8.0),[(0,.28,3.65+.28*10.0)],**HW)
    e1=Body((18.9,20.85,-4.0,-1.1),[(-.25,0,4.5+.25*19.2)],**HW)
    def Z(name,u0,u1,v0,v1,bodies):
        p=shp.geometry.polygon.orient(box(u0,v0,u1,v1));return dict(name=name,poly=p,deck=0,top=.4,roof=True,o=dict(bodies=bodies))
    zones=[Z('pav',-19.35,-15.35,-5.35,5.15,[pav]),Z('main',-15.35,5.0,-8.6,8.7,[main]),Z('bay',1.6,4.4,-11.4,-8.6,[bay,main]),
        Z('wing',5.0,19.2,-8.25,2.85,[wing]),Z('annex',9.3,13.0,2.85,6.0,[annex]),Z('p1',5.2,8.5,-9.7,-8.25,[p1]),
        Z('p2',13.2,19.2,-9.7,-8.25,[p2]),Z('e1',19.2,20.6,-3.7,-1.4,[e1])]
    def look(z,nb,L,s,a0,a1):
        X=along(s,a0);n=z['name'];o=[];lo=min(a0[1],a1[1]) if s in 'EW' else min(a0[0],a1[0]);hi=lo+L;ground_=nb is None
        inside=lambda c,w=1.25:lo+w/2+.25<c<hi-w/2-.25
        if n=='pav':
            if s=='W' and L>8:
                c=X(CV)
                o=[fandoor(c,1.9,2.2)]
                o+=[shop(c,1.12,5.4,8.35,3,7,TR,glass=GL[1],depth=.14,arch_=True)]
                o+=[shop(c+t,.46,5.4,7.35,1,5,TR,glass=GL[1],depth=.14) for t in (-.99,.99)]
            elif s in 'NS' and L>3:
                c=X(-17.35);o=[fandoor(c,1.2,2.2),win(c,5.9,1.05,2.3,1,bars=(3,7))]
        elif n=='main':
            if s=='W' and L<4.5:o=[win(L/2,1.35,k=int(lo)%3),win(L/2,5.9,k=2)]
            elif s in 'NS' and L>2:
                cs=[-13.3,-9.25,-5.2,-1.15,2.95]
                o=[win(X(c),z0,k=i*2+j) for i,c in enumerate(cs) for j,z0 in enumerate((1.35,5.9)) if inside(c)]
            elif s=='E' and L>2:
                o=[win(X(c),5.9,k=1) for c in (-6.2,6.1) if inside(c)]
                if nb is None:o+=[win(X(c),1.35,k=1) for c in (6.1,) if inside(c)]
        elif n=='bay' and s=='S':o=[win(L/2,1.35),win(L/2,5.9,k=1)]
        elif n=='wing':
            if s=='S':o=[win(X(c),z0,1.05,1.75,k=i,bars=(3,3)) for i,c in enumerate((6.8,10.3,13.0,16.2)) for z0 in (1.2,4.35) if inside(c,1.05)]
            elif s=='N':o=[win(X(c),z0,1.05,1.75,k=i+1,bars=(3,3)) for i,c in enumerate((7.2,11.1,14.8,17.4)) for z0 in (1.2,4.45) if inside(c,1.05)]
            elif s=='E' and L>4:o=[win(X(c),z0,1.05,1.75,k=2,bars=(3,3)) for c in (-5.7,-2.7,.3) for z0 in (1.2,4.35) if inside(c,1.05)]
        elif n=='annex':
            if s=='N':o=[door(X(10.3),F,1.05,2.15,'#56615d',TR,glass=False,case=TR,nostep=True),win(X(12.0),1.4,.8,1.2,bars=(1,1))]
            elif s=='E':o=[win(L/2,1.4,.9,1.3,bars=(2,1))]
        elif n=='p1' and s=='S':o=[door(L/2,.2,1.0,2.1,'#cfcec6',TR,case=TR)]
        elif n=='p2' and s=='S':o=[door(X(14.4),.2,1.0,2.1,'#cfcec6',TR,case=TR)]+[win(X(c),1.3,.85,1.2,bars=(2,1)) for c in (16.3,17.9)]
        elif n=='e1' and s=='E':o=[door(L/2,.2,.95,2.1,'#cfcec6',TR,case=TR)]
        o=[w for w in o if w['x0']>.14 and w['x1']<L-.14]
        for w in o:
            if w.get('fan') or w.pop('arch_',False):w['round']=True
        def dress(f,L,o):
            if lod:return
            top=min(at(f.top,.05),at(f.top,L-.05,False));low=at(f.low,L/2)
            for w in o:
                if w.get('round'):
                    if w.get('fan'):
                        panels(f,w);rounded(f,w,WAL,'clapboard',TR,7);bx(f,w['x0']+.003,w['x1']-.003,-.11,.02,w['zt'],w['zt']+.14,TR,'wood','lr')
                    else:rounded(f,w,WAL,'clapboard',TR,7)
            if n in('pav','main') and top>10.0 and low<9.2:cornice_run(f,L,9.338 if n=='main' and s=='W' else 9.35,not(n=='main' and s=='E'))
            if n in('pav','main') and s in 'EW' and L>2:rakes(f,L,10.05 if low<10 else low+.05,.3 if n=='pav' else .27)
            if n=='wing' and s=='E':rakes(f,L,7.1,.22)
            if n=='wing' and s in 'NS' and low<6.4:
                bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.08,top-.34,top-.04,TR,'wood','b')
            if n=='pav' and s=='W' and L>8:
                c=X(CV)
                for t in (-5.25+.3,-2.5,2.5,5.25-.3):pilaster(f,c+t,F,9.35)
                # smooth boards of the pediment
                za=at(f.top,.02);zm=12.55-.02
                f.poly([(.55,-.012,10.1),(L-.55,-.012,10.1),(c,-.012,zm-.3)],'paint','#e7e6df')
                # the three-part window: little pilasters, caps over the side lights, long sill
                for t in (-1.34,-.66,.66,1.34):bx(f,c+t-.055,c+t+.055,0,.085,5.41,7.45,TR,'wood','b')
                for a_,b_ in ((-1.45,-.57),(.57,1.45)):
                    bx(f,c+a_,c+b_,0,.13,7.45,7.62,TR,'wood','b');bx(f,c+a_-.05,c+b_+.05,0,.18,7.62,7.72,TR,'wood','b')
                bx(f,c-1.5,c+1.5,0,.15,5.14,5.27,TR,'wood','b')
                for t in (-1.55,1.55):lantern(f,c+t,2.3)
            if n=='pav' and s in 'NS' and L>3:
                pilaster(f,X(-19.05),F,9.35,.5)
            if n=='main':
                corner_boards(f,.45,9.35,TR,.3,.05)
            elif n in('wing','bay','annex','p1','p2','e1'):corner_boards(f,.45,max(.5,top-(.34 if n=='wing' else .06)),TR,.16)
            if n=='wing' and s=='S' and L>6:spout(f,L-.35,6.75,TR)
            if n=='main' and s in 'NS' and L>8:
                for x in (.45,L-.45):spout(f,x,9.3,TR)
                for i,w in enumerate(o):
                    if w['z0']>4 and i%3==0:streaks(f,w['x0'],w['x1'],w['z0']-.1,WAL,'clapboard',i)
            if n=='wing' and s=='N' and L>3:meter(f,.55,n=2)
            if n=='wing' and s=='E' and L>5:condenser(f,L-1.1)
            if ground_ and low<.5:splash(f,o,WAL,'clapboard',.3)
        return dict(color=WAL,slot='clapboard',ops=o,base=(.42,'stone',BAS),extra=dress)
    B=stand(m,zones,lod,-1.0,look,cope=TR,g=g)
    # the eaves of the pavilion run on under the gable overhang of the main roof, up to its wall
    for v0,v1 in ((-5.7,-5.35),(5.15,5.5)):
        z=lambda v:12.55-.47*abs(v-CV)-.002;P=[(-15.66,v0,z(v0)),(-15.352,v0,z(v0)),(-15.352,v1,z(v1)),(-15.66,v1,z(v1))];m.poly(P,'roof_asphalt',RF)
        o=v0 if v0<0 else v1;E=[(-15.66,o,z(o)-.24),(-15.352,o,z(o)-.24),(-15.352,o,z(o)),(-15.66,o,z(o))];m.poly(E if v0<0 else E[::-1],'wood',TR)
    # ---------------------------------------------------------- chimney, ventilator, ridge
    stack(m,4.75,.25,12.9,15.35,.8,.95,lod,'#7d4a3c',2)
    m.tube((-2.9,VC,13.6),(-2.9,VC,15.45),.42,n=10,slot='metal',color='#6c6f70',caps=False)
    m.lathe([(.78,15.45),(.62,15.7),(0,15.95)],10,(-2.9,VC),'metal','#5d6062',False);m.lathe([(0,15.44),(.78,15.45)],10,(-2.9,VC),'metal','#4a4d4f',False)
    if not lod:
        ridgecap(m,-14.6,4.3,VC,14.1,S0,'#4e5052');ridgecap(m,5.4,19.47,-2.7,9.75,.475,'#767875')
    tower(m,lod)
    entrance(m,lod,g)

# ---------------------------------------------------------------- tower and steeple
def sides(m,h,fn,u=CU,v=TV):
    """fn(f,L,k) on the four faces of a square of half width h; k: 0 south, 1 east, 2 north, 3 west."""
    C=[(u-h,v-h),(u+h,v-h),(u+h,v+h),(u-h,v+h)]
    for k in range(4):face(m,C[k],C[(k+1)%4],lambda f,L,k=k:fn(f,L,k))

def slab_(m,h,z0,z1,color=TR,slot='wood'):m.box(CU-h,CU+h,TV-h,TV+h,z0,z1,slot,color,'')

def crown_mould(m,h,z0,lod):
    """Frieze, dentils and corona round the top of a tower stage; h: half width of the stage."""
    slab_(m,h+.06,z0,z0+.2);slab_(m,h+.2,z0+.32,z0+.44);slab_(m,h+.36,z0+.44,z0+.66)
    if lod:return
    def fn(f,L,k):
        for x in bays(L,int(L/.34)):bx(f,x-.08,x+.08,-.0,.13,z0+.2,z0+.32,TR,'wood','bu')
    sides(m,h+.04,fn)
    slab_(m,h-.01,z0+.2,z0+.32)

def clock(f,x,z,r):
    def ring(r0,r1,d,color,slot='wood',n=24):
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n
            P=[(x+r1*math.cos(a),-d,z+r1*math.sin(a)),(x+r1*math.cos(b),-d,z+r1*math.sin(b))]
            if r0:P+=[(x+r0*math.cos(b),-d,z+r0*math.sin(b)),(x+r0*math.cos(a),-d,z+r0*math.sin(a))]
            else:P+=[(x,-d,z)]
            f.poly(P[::-1],slot,color)
            if d>.04:f.poly([P[1],P[0],(P[0][0],0,P[0][2]),(P[1][0],0,P[1][2])][::-1],slot,color)
    ring(r,r+.15,.07,TR);ring(0,r,.03,'#1c1d20','roof_asphalt')
    G_='#b29a58'
    def stroke(a,r0,r1,w,d):
        c,s=math.sin(a),math.cos(a);px,pz=s*w,-c*w
        P=[(x+c*r0+px,-d,z+s*r0+pz),(x+c*r1+px,-d,z+s*r1+pz),(x+c*r1-px,-d,z+s*r1-pz),(x+c*r0-px,-d,z+s*r0-pz)]
        n=(P[1][0]-P[0][0])*(P[2][2]-P[0][2])-(P[1][2]-P[0][2])*(P[2][0]-P[0][0])
        f.poly(P if n>0 else P[::-1],'metal',G_)
    for i in range(12):
        a=math.pi*i/6;stroke(a,r*.72,r*.9,.035,.042)
        if i%3==0:stroke(a+.075,r*.72,r*.9,.012,.042)
    stroke(math.radians(-55),-.1,r*.55,.045,.055);stroke(math.radians(62),-.14,r*.82,.03,.066)

def arched_face(f,L,w,z0,z1,sill,spring,depth,color=TR,slot='wood',green=True,n=8):
    """A face of width L from z0 to z1 with a round-headed opening of width w, louvres set back in it."""
    c=L/2;r=w/2;a,b=c-r,c+r;A=[(c-r*math.cos(math.pi*i/n),spring+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    q(f,0,a,z0,z1,0,color,slot);q(f,b,L,z0,z1,0,color,slot);q(f,a,b,z0,sill,0,color,slot)
    for (xa,za),(xb,zb) in zip(A,A[1:]):
        f.poly([(xa,0,za),(xb,0,zb),(xb,0,z1),(xa,0,z1)],slot,color)
        f.poly([(xa,depth,za),(xb,depth,zb),(xb,0,zb),(xa,0,za)],slot,shade(color,.85))
    f.poly([(a,0,sill),(b,0,sill),(b,depth,sill),(a,depth,sill)],slot,color)
    f.poly([(a,depth,sill),(a,depth,spring),(a,0,spring),(a,0,sill)],slot,shade(color,.85));f.poly([(b,0,sill),(b,0,spring),(b,depth,spring),(b,depth,sill)],slot,shade(color,.85))
    f.poly([(a,depth,sill),(b,depth,sill)]+[(x,depth,z) for x,z in A[::-1]],'paint',GRN if green else '#222a2b')
    z=sill+.12
    while z<spring+r-.15:
        hw=r if z<=spring else math.sqrt(max(0,r*r-(z+.07-spring)**2))
        if hw>.12:bx(f,c-hw+.02,c+hw-.02,-depth,-depth+.07,z,z+.07,shade(GRN,1.25),'wood','b')
        z+=.19

def tower(m,lod):
    # shaft and clock stage
    def shaft(f,L,k):
        q(f,0,L,9.6,14.6,0,WAL,'clapboard')
        if lod:return
        for x0 in (0,L-.2):bx(f,x0+.002,x0+.198,0,.04,9.6,14.6,TR,'wood','b')
    sides(m,2.3,shaft)
    slab_(m,2.38,14.6,14.74);slab_(m,2.45,14.74,14.9)
    def clk(f,L,k):
        q(f,0,L,14.9,18.45,0,WAL,'clapboard')
        if lod:q(f,L/2-1.05,L/2+1.05,15.75,17.85,.02,'#0e0f11','paint');return
        for x0 in (0,L-.24):bx(f,x0+.002,x0+.238,0,.05,14.9,18.45,TR,'wood','b')
        clock(f,L/2,16.75,1.0)
    sides(m,2.25,clk)
    crown_mould(m,2.25,18.45,lod)
    m.box(CU-2.45,CU+2.45,TV-2.45,TV+2.45,19.11,19.2,'roof_membrane','#8c8d88','d')
    # deck rail with corner pedestals and tall pointed finials
    E=2.36
    for su in (-1,1):
        for sv in (-1,1):
            x,y=CU+su*E,TV+sv*E
            m.box(x-.19,x+.19,y-.19,y+.19,19.2,20.35,'wood',TR,'d');m.box(x-.24,x+.24,y-.24,y+.24,20.35,20.47,'wood',TR,'')
            m.lathe([(.17,20.47),(.1,20.66),(.19,20.85),(.02,22.2),(0,22.22)],6,(x,y),'wood',TR,False)
    def deckrail(f,L,k):
        if lod:q(f,.19,L-.19,19.95,20.15,0,TR,'wood');return
        balustrade(f,(.19,0),(L-.19,0),19.2,.95,TR,.24)
    sides(m,E,deckrail)
    # belfry
    h=1.68
    def plinth(f,L,k):
        arched_face(f,L,.95,19.2,20.55,19.22,19.75,.14,TR,'wood',False) if not lod else q(f,0,L,19.2,20.55,0,TR,'wood')
    sides(m,h,plinth)
    slab_(m,h+.1,20.55,20.7)
    def bel(f,L,k):
        if lod:q(f,0,L,20.7,23.55,0,TR,'wood');q(f,L/2-.75,L/2+.75,20.8,23.2,.02,GRN,'paint');return
        arched_face(f,L,1.5,20.7,23.55,20.72,22.45,.24)
        for x in (.06,.5,L-.72,L-.28):
            bx(f,x,x+.22,0,.09,20.7,23.35,TR,'wood','bud')
            bx(f,x-.04,x+.26,0,.12,23.35,23.5,TR,'wood','b')
        for i in range(8):
            a,b=math.pi*i/8,math.pi*(i+1)/8;c=L/2
            f.poly([(c-.75*math.cos(a),-.05,22.45+.75*math.sin(a)),(c-.75*math.cos(b),-.05,22.45+.75*math.sin(b)),(c-.9*math.cos(b),-.05,22.45+.9*math.sin(b)),(c-.9*math.cos(a),-.05,22.45+.9*math.sin(a))][::-1],'wood',TR)
        bx(f,L/2-.09,L/2+.09,0,.1,23.18,23.5,TR,'wood','b')
        for x0 in (L/2-.95,L/2+.75):bx(f,x0,x0+.2,0,.07,22.38,22.52,TR,'wood','b')
        balustrade(f,(L/2-.78,-.1),(L/2+.78,-.1),20.7,.72,TR,.2)
    sides(m,h,bel)
    crown_mould(m,h,23.55,lod)
    m.box(CU-1.98,CU+1.98,TV-1.98,TV+1.98,24.21,24.3,'roof_membrane','#8c8d88','d')
    # fretwork rail on top of the belfry
    E=1.82
    for su in (-1,1):
        for sv in (-1,1):
            x,y=CU+su*E,TV+sv*E;m.box(x-.12,x+.12,y-.12,y+.12,24.3,25.15,'wood',TR,'d')
            if not lod:m.lathe([(.1,25.15),(.14,25.28),(0,25.45)],6,(x,y),'wood',TR,False)
    def fret(f,L,k):
        bx(f,.12,L-.12,-.04,.04,24.95,25.05,TR,'wood','lr')
        if lod:return
        bx(f,.12,L-.12,-.03,.03,24.4,24.48,TR,'wood','lr')
        n=6;w=(L-.24)/n
        for i in range(n):
            a=.12+i*w
            for p,r_,d in (((a,24.48),(a+w,24.95),.012),((a,24.95),(a+w,24.48),.024)):
                ux,uz=r_[0]-p[0],r_[1]-p[1];l=math.hypot(ux,uz);px,pz=-uz/l*.03,ux/l*.03
                P=[(p[0]-px,p[1]-pz),(r_[0]-px,r_[1]-pz),(r_[0]+px,r_[1]+pz),(p[0]+px,p[1]+pz)]
                f.poly([(x,-d,z) for x,z in P],'wood',TR);f.poly([(x,0,z) for x,z in P[::-1]],'wood',TR)
    sides(m,E,fret)
    # eight-sided lantern
    def octo(ap,i):
        R=ap/math.cos(math.pi/8);a=math.pi/8+i*math.pi/4;return (CU+R*math.cos(a),TV+R*math.sin(a))
    def ringo(prof,color,slot):
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(8):
                P=[(*octo(r0,i),z0),(*octo(r0,i+1),z0),(*octo(r1,i+1),z1),(*octo(r1,i),z1)]
                if r1<1e-6:P=P[:3]
                m.poly(P,slot,color)
    ringo([(1.24,24.3),(1.24,24.75),(1.12,24.8)],TR,'wood')
    for i in range(8):
        def side8(f,L,i=i):
            if i%2==1 and not lod:                       # faces to the four quarters have the arches
                arched_face(f,L,.6,24.75,27.2,24.95,26.55,.12,TR,'wood',True,6)
            else:q(f,0,L,24.75,27.2,0,TR,'wood')
            if lod:return
            for x0 in (.02,L-.12):bx(f,x0,x0+.1,0,.07,24.75,26.95,TR,'wood','bd')
            bx(f,.0,L,0,.09,26.95,27.08,TR,'wood','blr')
        face(m,octo(1.1,i),octo(1.1,i+1),side8)
    ringo([(1.1,27.2),(1.22,27.25),(1.22,27.38),(1.42,27.5),(1.42,27.68),(1.12,27.75)],TR,'wood')
    # spire with a flared foot, in courses of white shingles
    P=[(1.14,27.75),(1.05,27.95),(.86,28.25),(.71,28.7),(.62,29.3),(.52,30.2),(.4,31.2),(.28,32.2),(.14,33.25)]
    for j,(a,b) in enumerate(zip(P,P[1:])):ringo([a,b],'#dfded7' if j%2 else '#d6d5ce','wall_shingle')
    m.lathe([(.14,33.2),(.3,33.34),(.34,33.5),(.3,33.66),(.1,33.8)],10,(CU,TV),'metal','#b7963f')
    m.tube((CU,TV,33.75),(CU,TV,35.0),.035,n=6,slot='metal',color='#3a3a38')
    # cockerel vane, head to the north
    G_='#c1a04a'
    C=[(.5,34.55),(.62,34.62),(.5,34.66),(.46,34.82),(.36,34.9),(.26,34.82),(.24,34.66),(.08,34.56),(-.16,34.6),(-.3,34.82),(-.52,34.98),(-.66,34.86),(-.56,34.72),(-.68,34.6),(-.5,34.54),(-.56,34.42),(-.28,34.38),(-.06,34.26),(.22,34.26),(.42,34.38)]
    for s_ in (1,-1):
        Q=[(CU+.012*s_,TV+y,z+.12) for y,z in C]
        m.poly(Q if s_>0 else Q[::-1],'metal',G_)
    if not lod:
        m.tube((CU,TV,34.1),(CU,TV,34.4),.07,n=6,slot='metal',color=G_)
        m.box(CU-.45,CU+.45,TV-.012,TV+.012,34.08,34.105,'metal','#3a3a38','');m.box(CU-.012,CU+.012,TV-.45,TV+.45,34.055,34.075,'metal','#3a3a38','')

# ---------------------------------------------------------------- the ground: steps, ramp, sign
def entrance(m,lod,g):
    IR='#2b2c2d';U=-19.35
    def step_up(u0,u1,v0,v1,z):m.box(u0,u1,v0,v1,-1.0,z,'concrete','#a7a297','d')
    step_up(-20.55,U,CV-2.1,CV+2.1,F-.02)
    for k in range(1,5):
        z=F-.02-k*.16;u=-20.55-(k-1)*.31
        m.box(u-.31,u,CV-2.1,CV+2.1,-1.0,z,'concrete','#9d988d' if k%2 else '#a7a297','dr')
    for v in (-5.35,5.15):                              # steps to the doors in the sides of the pavilion
        s=1 if v>0 else -1
        step_up(-18.3,-16.4,*sorted((v,v+s*.9)),F-.02)
        for k in range(1,4):
            a,b_=v+s*(.9+(k-1)*.3),v+s*(.9+k*.3)
            m.box(-18.3,-16.4,*sorted((a,b_)),-1.0,F-.02-k*.19,'concrete','#9d988d',('d'+('f' if s>0 else 'b')))
    if not lod:
        for v in (CV-1.95,CV,CV+1.95):
            m.tube((-19.5,v,F+.92),(-21.7,v,.62),.028,n=6,slot='metal',color=IR)
            for u,z0,z1 in ((-19.55,F-.05,F+.93),(-20.55,F-.05,F+.55),(-21.65,-.35,.66)):m.tube((u,v,z0),(u,v,z1),.024,n=5,slot='metal',color=IR,caps=False)
        for v in (-5.35,5.15):
            s=1 if v>0 else -1
            for u in (-18.25,-16.45):
                m.tube((u,v+s*.08,F+.9),(u,v+s*1.75,.6),.025,n=5,slot='metal',color=IR)
                for d,z0,z1 in ((.1,F-.05,F+.9),(1.72,-.35,.62)):m.tube((u,v+s*d,z0),(u,v+s*d,z1),.022,n=5,slot='metal',color=IR,caps=False)
    # ramp on the north side to the door of the little entry
    W_C='#d9d8d0'
    m.box(9.6,11.2,6.0,8.0,-1.0,F-.02,'concrete','#a19d93','d')
    P=[(9.6,6.5,F-.02),(9.6,8.0,F-.02),(4.6,8.0,g(4.6,8)+.03),(4.6,6.5,g(4.6,8)+.03)]
    m.poly(P,'concrete','#a19d93')
    for v,s in ((6.5,-1),(8.0,1)):
        Q=[(4.6,v,-1.0),(9.6,v,-1.0),(9.6,v,F-.02),(4.6,v,g(4.6,8)+.03)];m.poly(Q if s<0 else Q[::-1],'concrete','#97938a')
    if not lod:
        for v in (6.55,7.95):
            zr=lambda u:g(4.6,8)+(F-g(4.6,8))*min(1,max(0,(u-4.6)/5.0))
            for i in range(6):u=4.7+i*.98;m.box(u-.04,u+.04,v-.04,v+.04,zr(u)-.1,zr(u)+1.0,'wood',W_C,'d')
            for dz in (.55,.95):m.tube((4.7,v,zr(4.7)+dz),(9.6,v,zr(9.6)+dz),.035,n=5,slot='wood',color=W_C)
        m.box(11.12,11.2,7.92,8.0,F-.02,F+1.0,'wood',W_C,'d');m.tube((9.6,7.96,F+.95),(11.16,7.96,F+.95),.035,n=5,slot='wood',color=W_C)
    # low deck with the cellar door at the east end
    m.box(19.2,21.9,-.6,4.8,-1.0,.5,'concrete','#99958b','dl')
    if not lod:
        m.box(19.9,21.2,.6,2.4,.5,.62,'wood','#6f6a60','d')
        for v in (-.5,1.0,2.5,3.9,4.7):m.tube((21.8,v,.5),(21.8,v,1.45),.025,n=5,slot='metal',color=IR,caps=False)
        m.tube((21.8,-.5,1.45),(21.8,4.7,1.45),.028,n=5,slot='metal',color=IR)
    # name board on two posts, and the bronze plate on the pilaster
    if lod:return
    u=-21.3;v=3.7
    def board(f,L):
        for x in (.06,L-.06):bx(f,x-.05,x+.05,-.05,.05,-.6,1.95,'#e8e7e0','wood','')
        f.box(.11,L-.11,-.03,.03,.55,1.85,'paint','#e9e8e2','')
        f.poly([(.35,-.03,1.85),(L-.35,-.03,1.85),(L/2,-.03,2.15)],'paint','#e9e8e2');f.poly([(L-.35,.03,1.85),(.35,.03,1.85),(L/2,.03,2.15)],'paint','#e9e8e2')
        for t,z,h in (('FIRST CONGREGATIONAL',1.62,.085),('CHURCH OF HADLEY',1.44,.085),('WELCOME',.98,.085)):
            letters(f,t,L/2,-.032,z,h,0,.012,'paint','#2c3a40','serif',lod)
    face(m,(u,v+.95),(u,v-.95),board)
    m.box(U-.2,U-.17,CV+4.7,CV+5.0,1.1,1.55,'metal','#5a4a36','')

draw.angle=A
build=turned(draw)
