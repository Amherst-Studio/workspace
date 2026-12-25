"""House on South Prospect Street, Amherst (toa-9209): a front-gabled Italianate house with a long back part on a slope.

READ (National Register form for the Prospect-Gaylord district, text only): built about 1850-65, front gable, three bays
 with the hall on one side, a round-headed window in the gable, plain moulded crowns over two-over-two windows, wide eaves,
 later siding; a half front porch with a small gable over the entrance that runs round the south side, paired square posts
 and a cut railing; behind it a story-and-a-half part with two shed dormers on the north and a sun porch on the south, then a
 low part with upright boards and a garage, with a cellar storey showing as the ground falls.
MEASURED (2015 public laser scan): main ridge 11.25 m, eaves 8.4 m; the back part's ridge 9.45 m and its dormers; the porch
 roof 5.1 to 5.5 m; the lean-to 4.6 to 5.2 m; the garage gable 2.3 m; one chimney at 12.3 m; the ground falls 3.3 m.
MEASURED (record): the outline and the place of the front steps.
INFERRED: which door and window goes where from the form's words; the garage doors face west, where the ground is lowest.
INVENTED: all colours, exact window sizes, the balusters, the cellar door, lamps and vents. Trees hide the porch's corner.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_south_prospect';IDS=['toa-9209'];A=7
SEAT={'toa-9209':.93}   # the model keeps the heights of the scan; the game ground here is that much higher
SID='#cdc8b9';SHED='#8b8272';RF='#5a5856';DR='#5e2f2a';DECK='#8a8780';BRK='#8f8a80'
G0={0:[2.06,1.9],1:[1.9,1.74],2:[1.74,1.35,.84,.33,-.22],3:[-.22,-.23],4:[-.23,-.9],5:[-.9,-1.35],6:[-1.35,-.96],7:[-.96,-1.05],8:[-1.05,-.96],9:[-.96,-.89],10:[-.89,-.74],11:[-.74,-.12,.67,1.93],12:[1.93,2.06]}
U0,U1,S0,N0,C=.45,10.79,-3.15,5.95,1.42      # main house and its ridge
UE=-6.6;F=1.5                                # west end of the middle part; first floor

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,.93);k=dict(color=RF)
    main=gable(U0,U1,S0,N0,8.38,11.25,'u',over=.55,end=(.3,.5),**k)
    ell=gable(UE,U0,S0,N0,6.6,9.45,'u',over=(.35,.4),end=(.35,0),**k)
    dm=[Body((a-.08,c+.08,C+.6,N0+.35),[(0,-.215,8.1+.215*N0)],color=RF,thick=.18) for a,c in ((-5.35,-3.0),(-2.55,-.2))]
    po=Body([(-8.6,-5.6),(-6.85,-6.95),(13.2,-6.95),(13.2,.6),(U1-.1,.6),(U1-.1,S0+.1),(UE,S0+.1),(UE,-2.8),(-10.3,-2.8)],[(0,.1,5.82),(-.11,0,6.72),(.14,0,6.35)],color=RF)
    pg=gable(U1-.1,12.97,-2.62,-.2,5.36,5.95,'u',over=.22,end=(0,.32),**k)
    lk=Body((-10.11-.3,UE,-2.93-.1,N0+.35),[(.165,0,6.27)],color=RF)
    ga=gable(-14.35,-9.63,.43,6.8,.45,2.3,'u',over=.3,end=(.3,.12),c=3.45,**k)
    Z=tile(R,[*[('dm',(a,c,2.34,6.2),0,dict(bodies=[d_,ell])) for d_,(a,c) in zip(dm,((-5.35,-3.0),(-2.55,-.2)))],('main',(U0,U1,S0,6.2),0,dict(bodies=[main])),('ell',(UE,U0,S0,6.2),0,dict(bodies=[ell])),('link',(-10.11,UE,-2.93,5.97),0,dict(bodies=[lk])),
        ('garage',(-15,-9.6,.3,7),0,dict(bodies=[ga])),('porch',(U0,14,-7,.6),0,dict(open=True,bodies=[po,pg]))],('sun',0,dict(bodies=[po])))
    sash=lambda x,z0,z1,w=.95:W(x,w,z0,z1,bars=(1,1),frame=WHITE,case=WHITE,depth=.1,sill=False,head=None)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];color=SID;slot=CLAP;base=(.95,'stone',BRK);z0=1.2;crn=True
        if n=='main':
            if s=='E':                                            # the porch ends part of the way along this wall
                X=lambda v:v-p0[1];o=[W(X(-1.42),1.15,F+.02,F+2.75,door=True,frame=WHITE,leaf=DR,case=WHITE,depth=.16)]+[sash(X(v),F+.65,F+2.6,1.0) for v in (1.42,4.26)]+[sash(X(v),5.8,7.55,1.0) for v in (-1.42,1.42,4.26)]
                o=[v for v in o if 0<v['x0'] and v['x1']<L]+([W(X(C),.85,8.75,10.05,arch=True,stonearch=True,bars=(1,1),frame=WHITE,depth=.1,sill=False)] if 0<X(C)<L else [])
            elif s=='S':o=[sash(x,F+.65,F+2.6) for x in (1.8,4.6,8.2)]+[sash(x,5.9,7.55) for x in (1.8,5.0,8.2)]
            elif s=='N':o=[sash(x,F+.65,F+2.6) for x in (1.9,5.2,8.6)]+[sash(x,5.75,7.55) for x in (1.9,5.2,8.6)]+[W(x,.8,.2,.62,bars=(1,0),frame=WHITE,depth=.08,sill=False) for x in (3.5,6.9)]
        elif n=='ell':
            if s=='W':o=[sash(L/2-1.1,6.5,7.7,.8),sash(L/2+1.1,6.5,7.7,.8)]
        elif n=='dm':
            if s!='N':return dict(color=SID,slot=CLAP)
            f_=lambda u:p0[0]-u;c=f_(p0[0]-L/2)
            o=[sash(c-.5,6.75,7.75,.66),sash(c+.5,6.75,7.75,.66)]+([sash(f_(-.95),F+.65,F+2.45),W(f_(-2.0),.95,F-.3,F+1.85,door=True,frame=WHITE,leaf=DR,case=WHITE,depth=.14)] if p0[0]>-1 else [sash(f_(-4.2),F+.65,F+2.45)])
        elif n=='link':
            color=SHED;slot='metal_panel';base=(-.75,'stone',BRK);crn=False
            if s=='N':o=[sash(L*.5,1.4,2.9,1.3)]
            elif s=='W' and L>5:o=[sash(1.6,2.9,4.05,1.0),sash(3.6,2.9,4.05,1.0)]
            elif s=='W':o=[sash(L*.5,2.4,3.9,1.1)]
        elif n=='garage':
            color=SHED;slot='metal_panel';base=None;crn=False
            if s=='W':o=[W(x,2.45,-1.85,.15,door=True,solid=True,frame=WHITE,leaf='#b9b4a4',case=WHITE,depth=.12) for x in (1.75,4.6)]
        elif n=='sun':
            base=(F-.35,'stone',BRK);z0=F-.1
            if s=='S':o=[sash(x,F+.85,F+2.7,1.05) for x in bays(L,max(1,round(L/1.45)),.15)]
            elif s=='W' and L>1.5:o=[sash(x,F+.85,F+2.7,.82) for x in bays(L,max(1,round(L/1.4)),.15)]
            if s in 'SW' and 1.9<L<2.4:o.append(W(L/2,.95,-1.62,.4,door=True,solid=True,frame=WHITE,leaf='#57614f',depth=.12))
        def dress(f,L,o):
            if lod:return
            if n=='dm' or n=='ell' and s=='N':
                trimmed(f,L,o,WHITE,z0,corner=False)
                if n=='dm':bx(f,.002,.1,0,.03,6.7,7.95,WHITE,'wood','bdu');bx(f,L-.1,L-.002,0,.03,6.7,7.95,WHITE,'wood','bdu')
                elif p1[0]<UE+.1:bx(f,L-.13,L-.002,0,.03,z0,6.45,WHITE,'wood','bdu')
            elif crn:trimmed(f,L,o,WHITE,z0)
            elif n=='link':trimmed(f,L,o,WHITE,-.6)
            if n=='main' and s=='E' and p0[1]<-3:lamp(f,2.75,F+1.95)
            if n=='main' and s=='N':f.tube((.3,-.1,.3),(.3,-.1,8.2),.05,n=6,slot='metal',color=WHITE,caps=False)
            if n=='garage' and s=='W':
                lamp(f,3.18,.62)
                for v in o:
                    a,c=v['x0'],v['x1'];q(f,a,c,v['z0'],v['z1'],-.05,'#c4bfae','wood')
                    for i in (1,2,3):q(f,a+.02,c-.02,v['z0']+.5*i-.015,v['z0']+.5*i+.015,-.04,'#8e8a7c','wood')
                    for i in range(4):q(f,a+.16+i*.56,a+.6+i*.56,v['z1']-.4,v['z1']-.12,-.035,GLASS,'glass')
            if n=='dm' and p0[0]>-1:x=p0[0]+2.0;bx(f,x-.8,x+.8,0,.9,F+2.12,F+2.24,WHITE,'wood','b');bx(f,x-.62,x+.62,0,1.0,-1.2,F-.32,'#9a978e','concrete','bd')
        return dict(color=color,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,Z,lod,-3.1,look,g=g)
    stack(m,4.95,2.55,9.8,12.3,.85,.6,lod)
    m.poly([(12.95,-2.6,5.2),(12.95,-.22,5.2),(12.95,-1.41,5.86)],CLAP,SID)
    P=[(12.97,.41),(U1-.1,.41),(U1-.1,S0+.1),(U0-.1,S0+.1),(U0-.1,-6.62),(12.95,-6.66)]   # reaches into the walls
    floor(m,P[::-1] if Polygon(P).exterior.is_ccw is False else P,F,-1.4,DECK,'wood','#a5a79c')
    e=12.72;d=-6.45
    if lod:
        for u,v in ((e,.2),(e,-2.6),(e,d),(9.0,d),(5.0,d),(1.0,d)):m.box(u-.12,u+.12,v-.12,v+.12,F,5.0,'wood',WHITE,'du')
        return
    pr=[(e,.32),(e,.0),(e,-2.48),(e,-2.8),(e,d+.32),(e,d),(e-.32,d)]
    for u in (9.0,5.0,1.0):pr+=[(u-.16,d),(u+.16,d)]
    posts(m,pr,F,4.86,.075)
    m.box(e-.1,e+.1,d-.1,.41,4.86,5.12,'wood',WHITE,'');m.box(U0,e-.101,d-.1,d+.1,4.86,5.1,'wood',WHITE,'')
    for a,c in (((e,-2.9),(e,d+.4)),((e-.4,d),(9.25,d)),((8.75,d),(5.25,d)),((4.75,d),(1.25,d)),((e-.05,.33),(U1+.05,.33))):balustrade(m,a,c,F,.82)
    flight(m,(12.98,-2.42),(12.98,-.42),F,1.02,rail=None,color='#9b998f')
    m.box(-15.6,-14.4,.7,6.6,-3.0,-1.87,'concrete','#a5a29a','d')
    flight(m,(-1.5,N0+1.0),(-2.5,N0+1.0),F-.32,-.38)
    vents(m,B,((8,3.4),(-2,-.6)))
draw.angle=A
build=turned(draw)
