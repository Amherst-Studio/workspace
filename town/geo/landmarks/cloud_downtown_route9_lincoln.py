"""Greek Revival house on Lincoln Avenue, Amherst (toa-9248), with a colonnaded porch and several later parts behind it.

READ (National Register form for the Lincoln-Sunset district, text only; matched to this house by its shape): built about
 1826, ridge along the street, five bays, smooth boards on the front; a porch across the front with dentils, triglyphs and
 metopes on six fluted columns; an unusual cresting over the entrance and the windows, like a pineapple; full-length windows
 on the first floor; the front door between full-length side lights; a later three-sided bay and a rear part on brick.
MEASURED (2015 public laser scan): main ridge 10.1 m, front eave 7.2 m; a long raised dormer behind at 9.7 to 10.0 m; the
 south end's gable 9.05 m; the porch roof 4.0 to 4.5 m; the rear block 6.6 to 7.1 m with a small gable to 7.95 m; flat
 roofs at 3.75 m; a small north part at 5.95 m; five chimneys, the tallest 12 m.
MEASURED (record): the outline and two rear stairs.
INFERRED: the five bays are the part behind the porch, the wing south of it is later; the low strip beside the south end is
 the three-sided bay.
INVENTED: white paint, shutters and their colour, side and rear windows and doors, the shape of the cresting, lamps. Trees
 hide the north-east corner in the scan. A lean-to and a balcony that stand outside the recorded outline are left out.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_lincoln';IDS=['toa-9248'];A=9.9
SEAT={'toa-9248':-.46}   # the model keeps the heights of the scan; the game ground here is that much lower
SID='#dedbd0';RF='#55534f';SHT='#33463b';DR='#33463b';BRK='#8d5c4b';STN='#9a968c';PAINT='#e4e1d7'
G0={0:[.02,-.27],1:[-.27,-.27],2:[-.27,-.57],3:[-.57,-.79],4:[-.79,-.33],5:[-.33,-.41],6:[-.41,.08],7:[.08,-.05],8:[-.05,.2,.15],9:[.15,.03,-.15],10:[-.15,-.22],11:[-.22,-.39],12:[-.39,-.54],13:[-.54,-.62],
 14:[-.62,-.48],15:[-.48,-.56],16:[-.56,-.31,-.2,-.25],17:[-.25,-.06,.02]}
UW,UE,VS,VP,VN=-1.8,8.82,-11.34,-4.2,8.46       # main block; VP: south end of the porch
RU=3.6;F=.98;CV=(VP+VN)/2;BAYS=[CV+2.45*i for i in (-2,-1,0,1,2)]

def fluted(m,u,v,z0,z1,r,n=14,color=PAINT):
    """Fluted shaft with a square foot and a plain capital."""
    m.box(u-r*1.4,u+r*1.4,v-r*1.4,v+r*1.4,z0,z0+.1,'wood',color,'d');m.tube((u,v,z0+.1),(u,v,z0+.2),r*1.22,r*1.12,12,'wood',color,False)
    P=[(math.cos(math.pi*i/n),math.sin(math.pi*i/n),1 if i%2 else .87) for i in range(2*n)]
    for (a,b,k),(c,d,j) in zip(P,P[1:]+P[:1]):
        m.poly([(u+a*k*r,v+b*k*r,z0+.2),(u+c*j*r,v+d*j*r,z0+.2),(u+c*j*r*.84,v+d*j*r*.84,z1-.2),(u+a*k*r*.84,v+b*k*r*.84,z1-.2)],'wood',color)
    m.tube((u,v,z1-.2),(u,v,z1-.09),r*.86,r*1.2,12,'wood',color,False);m.box(u-r*1.35,u+r*1.35,v-r*1.35,v+r*1.35,z1-.09,z1,'wood',color,'')

def crest(f,x,z,w=.5):
    """The carved piece over a moulding: a stepped, pointed knob between two low scrolls."""
    f.poly([(x-w/2,-.05,z),(x+w/2,-.05,z),(x+w*.3,-.05,z+.07),(x+.09,-.05,z+.09),(x+.075,-.05,z+.2),(x,-.05,z+.3),(x-.075,-.05,z+.2),(x-.09,-.05,z+.09),(x-w*.3,-.05,z+.07)],'wood',PAINT)
    bx(f,x-.05,x+.05,.05,.1,z,z+.2,PAINT,'wood','b')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.46);k=dict(color=RF,thick=.26,trim=PAINT)
    main=Body((UW-.32,UE+.3,VS-.3,VN+.3),[slope_('u',RU,10.1,.475),slope_('u',RU,10.1,-.555)],**k)
    dorm=Body((-1.35-.2,RU,-10.0-.15,-1.7+.15),[(.09,0,9.79)],color=RF,trim=PAINT,thick=.18)
    south=Body((.06-.2,5.95+.25,-14.86-.3,VS+.1),[slope_('u',3.35,9.05,.55),slope_('u',3.35,9.05,-.55)],**k)
    bay=Body([(5.85,-13.95),(6.85,-13.35),(6.85,-12.1),(5.85,-11.5)],[(-.3,0,6.1),(0,.6,4.05+.6*13.8),(0,-.6,4.05-.6*11.7)],color=RF,trim=PAINT,thick=.2)
    rear=Body((-10.75-.3,.96+.25,3.1-.15,10.29+.3),[slope_('v',7.1,7.08,.13),slope_('v',7.1,7.08,-.13)],**k)
    box_=Body((-5.95-.25,UW+.1,-.55-.25,7.0),[slope_('v',2.7,7.95,.46),slope_('v',2.7,7.95,-.35)],**k)
    north=Body((-7.43-.2,-3.93+.2,10.2,12.68+.25),[slope_('u',-5.68,6.05,.08),slope_('u',-5.68,6.05,-.08)],**k)
    po=hipped(UE,10.95,VP+.1,VN-.1,4.0,.24,None,over=.14,sides='ESN',color=RF,trim=PAINT,thick=.16)
    Z=tile(R,[('dorm',(-1.35,RU-.05,-10,-1.7),0,dict(bodies=[dorm,main])),('main',(UW,UE,VS,VN),0,dict(bodies=[main])),('south',(.06,5.95,-15,VS),0,dict(bodies=[south])),
        ('bay',[(5.95,-13.8),(6.74,-13.25),(6.74,-12.2),(5.95,-11.65)],0,dict(bodies=[bay])),('porch',(UE,12,VP-.1,VN+.1),0,dict(open=True,bodies=[po])),
        ('box',(-5.95,UW,-.55,5.7),0,dict(bodies=[box_,rear])),
        ('rear',[(-10.75,3.1),(UW,3.1),(UW,VN),(2,VN),(2,10.32),(-10.75,10.32)],0,dict(bodies=[rear])),('north',(-7.5,-3.9,10.3,13),0,dict(bodies=[north])),
        ('void',(5.95,7,-15,VS),0,dict(void=True)),('void',(5,9,-15,VS-.02),0,dict(void=True))],('flat',3.72,dict(par=.12,copeslot='wood')))
    sash=lambda x,z0,z1,w=.95,**q_:W(x,w,z0,z1,bars=(1,2),frame=PAINT,case=PAINT,depth=.1,sill=False,head=None,**q_)
    A1,A2=(F+.75,F+2.45),(4.95,6.55)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];sh=[];slot=CLAP;color=SID;base=(F-.2,'stone',STN);z0=F-.05;front=n=='main' and s=='E'
        X=(lambda t:p0[1]-t) if s=='W' else (lambda t:t-p0[1]) if s=='E' else (lambda t:t-p0[0]) if s=='S' else (lambda t:p0[0]-t)
        if n in('main','rear','box') and nb is not None and nb['name'] in('dorm','main','rear','box'):return None if nb['name']=='dorm' else dict(color=SID,slot=CLAP)
        if n=='dorm':
            if s=='W':o=[W(x,1.0,8.25,9.3,bars=(1,1),frame=PAINT,case=PAINT,depth=.1,sill=False) for x in bays(L,5,.3)]
            return dict(color=SID,slot=CLAP,ops=o,extra=lambda f,L,o:None)
        if front:
            slot='wood';color=PAINT
            for i,v in enumerate(BAYS):
                if i!=2:o.append(W(X(v),1.05,F+.06,F+2.35,bars=(1,3),frame=PAINT,case=PAINT,depth=.12,sill=False))
                o.append(sash(X(v),*A2,1.0))
            c=X(CV);o+=[W(c,1.05,F+.02,F+2.35,door=True,solid=True,frame=PAINT,leaf=DR,depth=.14)]+[W(c+t*.86,.34,F+.1,F+2.35,bars=(0,4),frame=PAINT,depth=.14,sill=False) for t in (-1,1)]
            o+=[sash(X(v),*A1) for v in (-9.9,-7.7,-5.5)]+[sash(X(v),*A2) for v in (-9.9,-7.7,-5.5)];o=[v for v in o if v['x0']>.05 and v['x1']<L-.05]
            sh=[v for v in o if v['z0']>4 or p0[1]<VP-1]
        elif n=='main' and s=='N':o=[sash(X(u),*q_) for q_ in (A1,A2) for u in (2.6,5.0,7.3)]+[W(X(u),.75,8.0,9.1,bars=(1,1),frame=PAINT,case=PAINT,depth=.1,sill=False) for u in (RU-.75,RU+.75)]
        elif n=='main' and s=='S':o=[sash(X(7.8),*A1),sash(X(7.8),*A2)] if p1[0]>7 else []
        elif n=='main' and s=='W':o=[sash(X(v),*q_) for q_ in (A1,A2) for v in (-10.2,-8.4,-6.4)]
        elif n=='south':
            if s=='S':o=[sash(X(u),*q_) for q_ in (A1,A2) for u in (1.7,4.4)]+[W(X(3.0),.8,7.35,8.35,bars=(1,1),frame=PAINT,case=PAINT,depth=.1,sill=False)]
            elif s=='W':o=[sash(L/2,*A1),sash(L/2,*A2)]
            elif s=='E' and L>1.5:o=[sash(L/2,5.0,6.55)]
        elif n=='bay':o=[sash(L/2,F+.75,F+2.5,min(.85,L-.3))] if L>.7 else []
        elif n=='box':
            base=(F-.35,'brick',BRK);z0=F-.2;o=[sash(X(u),4.6,5.9) for u in (-4.9,-2.9)] if s=='S' else [sash(X(1.2),4.75,6.15)] if s=='W' else []
        elif n=='rear':
            base=(F-.35,'brick',BRK);z0=F-.2
            if s=='N':o=[sash(X(u),*q_) for q_ in (A1,(4.6,6.0)) for u in (-9.6,-8.2,-2.6,-.4)]
            elif s=='W':o=[sash(X(v),4.75,6.15) for v in (4.4,6.7,9.0)] if L>5 else [sash(L/2,4.9,6.2)] if L>2 else []
            elif s=='S':o=[sash(X(u),4.75,6.0) for u in (-9.2,-7.3)]
            elif s=='E':o=[sash(L/2,*A1),sash(L/2,*A2)] if L<2 and p0[0]>0 else []
        elif n=='north':
            base=(F-.35,'brick',BRK);z0=F-.2
            if s=='N':o=[sash(x,*A1,.85) for x in bays(L,2,.2)]+[sash(x,4.25,5.45,.85) for x in bays(L,2,.2)]
            elif s=='E':o=[W(L*.55,.95,.12,2.25,door=True,frame=PAINT,leaf=DR,case=PAINT,depth=.12)]
        elif n=='flat':
            base=(.32,'brick',BRK);z0=.5
            if s=='W':
                o=[W(X(v),1.0,.36,2.5,door=True,frame=PAINT,leaf=DR,case=PAINT,depth=.14) for v in (-1.9,5.1)]+[W(X(v),1.5,1.2,2.9,bars=(2,1),frame=PAINT,case=PAINT,depth=.1,sill=False) for v in (-3.8,.4,2.6,7.4)]
            elif s=='S':o=[W(X(u),1.5,1.2,2.9,bars=(2,1),frame=PAINT,case=PAINT,depth=.1,sill=False) for u in (-10.3,-8.0,-5.7,-3.4)]
            elif s=='N':o=[]
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,PAINT,z0)
            if front and nb is not None:                     # the entrance and the window crests
                c=X(CV)
                if 0<c<L:
                    for x in (c-1.13,c+1.13):bx(f,x-.09,x+.09,0,.08,F+.02,F+2.4,PAINT,'wood','bd')
                    for x in (c-.605,c+.605):bx(f,x-.075,x+.075,0,.05,F+.02,F+2.38,PAINT,'wood','bd')
                    bx(f,c-1.3,c+1.3,0,.12,F+2.4,F+2.52,PAINT,'wood','b');crest(f,c,F+2.53,1.0);lamp(f,c+1.42,F+1.75)
                for v in o:
                    if .8<v['x1']-v['x0']<1.2 and not v.get('door'):crest(f,(v['x0']+v['x1'])/2,v['z1']+.152,.6)
            if sh:shutters(f,[v for v in sh if v in o],SHT)
            if n=='main' and s in 'NS' and L>5:bx(f,.7 if s=='N' else 0,L if s=='N' else L-.7,0,.12,6.98,7.14,PAINT,'wood','b')
            if n in('flat','north'):
                for v in o:
                    if v.get('door'):
                        lamp(f,v['x1']+.42,v['z0']+1.75);bx(f,v['x0']-.35,v['x1']+.35,0,1.0,v['z1']+.24,v['z1']+.36,PAINT,'wood','b')
                        bx(f,v['x0']-.3,v['x1']+.3,0,1.2,-.8,v['z0']-.03,'#a29f96','concrete','bd')
        return dict(color=color,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,Z,lod,-1.4,look,cope=PAINT,g=g)
    # porch: floor, six columns, entablature with triglyphs and dentils, steps
    x=10.72;floor(m,[(UE-.1,VP),(11.05,VP),(11.05,VN),(UE-.1,VN)],F,-.5,'#8b8983','wood','#cfccc2')
    PV=[VP+.3+(VN-VP-.6)*i/5 for i in range(6)]
    if lod:
        for v in PV:m.box(x-.17,x+.17,v-.17,v+.17,F,3.38,'wood',PAINT,'du')
    else:
        for v in PV:fluted(m,x,v,F,3.38,.2)
        for v in (PV[0],PV[-1]):m.box(UE+.002,UE+.14,v-.2,v+.2,F,3.38,'wood',PAINT,'du')
    m.box(x-.19,x+.19,PV[0]-.19,PV[-1]+.19,3.38,3.84,'wood',PAINT,'')
    for v in (PV[0],PV[-1]):m.box(UE,x-.19,v-.17,v+.17,3.38,3.8,'wood',PAINT,'')
    if not lod:
        f0,f1=PV[0]-.19,PV[-1]+.19;n=25
        m.box(x+.19,x+.215,f0,f1,3.5,3.53,'wood',PAINT,'')
        for i in range(n):                                     # triglyphs: three thin bars; the metopes are the plain field between
            v=f0+.12+(f1-f0-.24)*i/(n-1)
            for t in (-.065,0,.065):m.box(x+.19,x+.212,v+t-.022,v+t+.022,3.53,3.74,'wood',PAINT,'du')
        d=int((f1-f0)/.17)
        for i in range(d):v=f0+.05+(f1-f0-.1)*i/(d-1);m.box(x+.19,x+.265,v-.04,v+.04,3.755,3.835,'wood',PAINT,'')
        flight(m,(11.055,CV-1.3),(11.055,CV+1.3),F,.6,color='#a3a097',rail=None)
    for u,v,z0,z1,w,d in ((2.35,5.7,9.2,11.85,.8,.95),(2.55,-1.75,9.4,11.9,.75,.75),(3.4,-10.95,9.4,12.0,2.3,.62),(-3.85,2.4,7.6,10.75,.8,.6),(-3.5,5.3,6.8,9.6,.75,.6)):stack(m,u,v,z0,z1,w,d,lod,pots=3 if w>2 else 1)
    if not lod:vents(m,B,((-8,6),(5.4,-6)))
draw.angle=A
build=turned(draw)
