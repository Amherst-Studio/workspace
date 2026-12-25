"""Duplex on North Prospect Street, Amherst (toa-9923): a big side-gabled Queen Anne double house on ground that falls east.

READ (National Register form for the Prospect-Gaylord district, text only): built about 1890-1905 as a two-family house, two
 storeys, symmetrical; a porch with a hipped roof across the front over two doors in the middle, with a low pediment filled
 with cut shingles; turned posts with two-lobed brackets; three front dormers, two hipped and one gabled, each with two
 windows; single windows in the middle of the front with paired ones on both sides, up and down; deep eaves, and a cornice
 that runs across the gable ends above two-storey polygonal bays with hipped roofs; later shingles in the gables.
MEASURED (2015 public laser scan): main and rear ridges at 11.4 m, front eave 7.5 m, the porch roof 4.6 to 5.2 m, dormers
 to 10.9 and 11.3 m, two rear wings from 4.2 and 4.4 m rising to 5.5 and 5.9 m; the ground falls 4 m to the east.
MEASURED (record): the outline (it follows the edge of the roof, so the walls stand half a metre inside it) and both stairs.
INFERRED: a cellar storey open to the east; the south steps lead to a door of the south-east wing.
INVENTED: colours, window sizes, rear and side windows and doors, balusters. The scan shows a bay on the north that stands
 1.6 m outside the recorded outline; the model keeps to the outline, so that bay is shallower here than it should be.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_north_prospect';IDS=['toa-9923'];A=10.95
SEAT={'toa-9923':1.70}   # the model keeps the heights of the scan; the game ground here is that much higher
SID='#a9b3b6';SHG='#87949a';RF='#565452';DR='#3d4a45';DECK='#8a8780';BRK='#8b6a5c'
G0={0:[2.86,2.94],1:[2.94,2.87],2:[2.87,2.9],3:[2.9,2.07],4:[2.07,1.93],5:[1.93,1.24],6:[1.24,1.55],7:[1.55,-.59],8:[-.59,-.99],9:[-.99,-.62],10:[-.62,-.95],11:[-.95,-1.13],12:[-1.13,-1.35],
 13:[-1.35,.55],14:[.55,.69],15:[.69,2.49],16:[2.49,2.56],17:[2.56,2.48],18:[2.48,2.88],19:[2.88,2.86]}
W0,E0,S0,N0=-6.45,2.2,-6.2,6.9      # walls of the front block
XE,XS,XN=6.6,-3.65,4.5              # the block behind it
F=1.62;C=.42;RU=-2.1                # first floor; middle of the front; front ridge

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,1.70);k=dict(color=RF,thick=.24)
    main=Body((W0-.6,E0+.65,S0-.6,N0+.58),[slope_('u',RU,11.4,.8),slope_('u',RU,11.4,-.79)],**k)
    back=Body((RU,XE+.5,XS-.85,XN+1.0),[slope_('v',.45,11.4,.79),slope_('v',.45,11.4,-.79)],**k)
    dh=[hipped(-6.05,RU+.4,c-1.25,c+1.25,10.1,.6,10.9,over=.28,sides='WSN',color=RF,thick=.18) for c in (-3.8,4.8)]
    dg=gable(-6.05,RU+.4,C-1.25,C+1.25,10.2,11.3,'u',over=.28,end=(.3,0),color=RF,thick=.18)
    po=hipped(-9.45,W0,S0+.15,N0-.1,4.6,.18,None,over=.17,sides='WSN',color=RF,thick=.2)
    pd=gable(-9.45,W0,C-2.1,C+2.1,4.74,5.3,'u',over=.2,end=(.24,0),color=RF,thick=.18)
    bs=Body([(-1.95,S0),(-1.0,-7.5),(1.2,-7.4),(1.95,S0)],[(0,.5,7.5+.5*7.15),(.5,0,8.3),(-.5,0,8.4)],color=RF,thick=.2)
    bn=Body([(2.2,N0),(1.5,7.62),(-1.0,7.62),(-1.75,N0)],[(0,-.5,7.5+.5*7.4),(.5,0,8.4),(-.5,0,8.6)],color=RF,thick=.2)
    se=Body((1.95-.22,8.92+.25,-9.25-.25,XS+.12),[(0,.27,4.42+.27*9.5)],**k);ne=Body((E0,8.45+.24,XN-.12,9.2+.24),[(0,-.27,4.16+.27*9.44)],**k)
    house=dict(bodies=[main,back])
    Z=tile(R,[*[('dormer',(-6.05,RU-.6,c-1.25,c+1.25),0,dict(bodies=[d,main])) for c,d in ((-3.8,dh[0]),(C,dg),(4.8,dh[1]))],
        ('main',[(W0,S0),(E0,S0),(E0,XS),(XE,XS),(XE,XN),(E0,XN),(E0,N0),(W0,N0)],0,house),
        ('bay',[(-1.55,S0),(-.8,-7.15),(1.0,-7.15),(1.6,S0)],0,dict(bodies=[bs])),('bay',[(1.8,N0),(1.3,7.4),(-.8,7.4),(-1.35,N0)],0,dict(bodies=[bn])),
        ('se',(1.95,8.92,-9.25,XS),0,dict(bodies=[se])),('ne',(E0,8.45,XN,9.2),0,dict(bodies=[ne])),('porch',(-12,W0,-7,7.1),0,dict(open=True,bodies=[po,pd]))],('eaves',0,dict(void=True)))
    def sash(x,z0,z1,w=.92,**q_):return W(x,w,z0,z1,bars=(0,1),frame=WHITE,case=WHITE,depth=.1,sill=False,head=None,**q_)
    pair=lambda x,z0,z1,w=.86:[sash(x-.56,z0,z1,w),sash(x+.56,z0,z1,w)]
    A1,A2=(F+.65,F+2.5),(5.45,7.05);CL=(-1.25,.35)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];color,slot,base=SID,CLAP,None;z0=1.35
        X=(lambda t:p0[1]-t) if s=='W' else (lambda t:t-p0[1]) if s=='E' else (lambda t:t-p0[0]) if s=='S' else (lambda t:p0[0]-t)
        if n=='main' and nb is not None and nb['name']=='dormer':return None
        if n=='dormer':
            if s=='W':o=pair(L/2,8.55,9.8,.8)
            return dict(color=SHG,slot='wall_shingle',ops=o,extra=lambda f,L,o:None)
        if n=='main':
            if s=='W':o=[W(X(v),1.0,F+.02,F+2.6,door=True,frame=WHITE,leaf=DR,case=WHITE,depth=.15) for v in (C-.72,C+.72)]+pair(X(-4.1),*A1)+pair(X(4.95),*A1)+pair(X(-4.1),*A2)+pair(X(4.95),*A2)+[sash(X(C+t),*A2) for t in (-1.0,1.0)]
            elif s in 'SN' and L>1 and p0[0]<-1+8*(s=='N') and min(p0[0],p1[0])<-2:      # beside the bays, and the gable above
                o=[sash(X(-4.0),*A1),sash(X(-4.0),*A2)]
            elif s=='E' and p0[1]<0 and L>6:o=[sash(X(v),*A2) for v in (-2.2,.42,3.1)]+[sash(X(v),*A1) for v in (-2.2,.42,3.1)]+[sash(X(v),*CL) for v in (-2.2,3.1)]+[W(X(.42),1.0,-2.32,-.05,door=True,frame=WHITE,leaf=DR,case=WHITE,depth=.14)]+pair(X(.42),8.5,9.9,.8)
            elif s in 'SN':o=[sash(X(u),*A2) for u in (3.6,5.5)] if L>3 else []
            color,slot,base=(SHG,'wall_shingle',(7.42,CLAP,SID)) if s!='W' else (SID,CLAP,(z0-.1,'brick',BRK))
        elif n=='bay':
            o=[sash(L/2,*A1,min(.95,L-.35)),sash(L/2,*A2,min(.95,L-.35))] if L>.8 else [];base=(z0-.1,'brick',BRK)
        elif n=='se':
            base=(.55,'brick',BRK);z0=.65
            if s=='S':o=[sash(x,*A1) for x in bays(L,4,.2)]+[W(x,1.1,-1.15,.2,bars=(1,1),frame=WHITE,depth=.12,sill=True) for x in bays(L,4,.2)[2:]]
            elif s=='E':o=[sash(x,*A1) for x in bays(L,3,.2)]+[W(L*.25,1.0,-2.3,-.1,door=True,frame=WHITE,leaf=DR,depth=.14)]+[W(x,1.1,-1.2,.2,bars=(1,1),frame=WHITE,depth=.12) for x in bays(L,3,.2)[1:]]
            elif s=='W' and p1[1]<-9:o=[W(X(-7.85),.92,F,F+2.15,door=True,frame=WHITE,leaf=DR,case=WHITE,depth=.12)]
        elif n=='ne':
            base=(.55,'brick',BRK);z0=.65
            if s=='N':o=[sash(x,F+.6,F+2.2) for x in bays(L,3,.2)]+[W(x,1.1,-1.15,.2,bars=(1,1),frame=WHITE,depth=.12) for x in bays(L,3,.2)[:2]]
            elif s=='E':o=[sash(x,F+.6,F+2.2) for x in bays(L,2,.3)]+[W(L*.7,1.0,-2.6,-.45,door=True,frame=WHITE,leaf=DR,depth=.14)]
        def dress(f,L,o):
            a,e=f.ends
            if n=='main' and s in 'SNE' and min(at(f.low,x) for x in (.05,L/2,L-.05))<z0-1:      # brick cellar wall in front of the boards, open at the cellar windows
                x=a
                for v in sorted((v for v in o if v['z0']<z0-.1),key=lambda v:v['x0'])+[None]:
                    x1=v['x0']-.12 if v else e
                    if x1-x>.02:bx(f,x,x1,0,.05,-3.9,z0-.15,BRK,'brick','bd')
                    if v:bx(f,v['x0']-.12,v['x1']+.12,0,.05,v['z1']+.16,z0-.15,BRK,'brick','b');bx(f,v['x0']-.12,v['x1']+.12,0,.05,-3.9,v['z0']-.09,BRK,'brick','bd');x=v['x1']+.12
            if lod:return
            trimmed(f,L,[] if n=='main' and s!='W' else o,WHITE,z0)
            if n=='main' and s in 'SN' and at(f.top,L/2)>8.8 or n=='main' and s=='E' and L>6:       # the cornice across the gable
                bx(f,a+.01,e-.01,0,.42,7.42,7.6,WHITE,'wood','b')
            elif n=='bay':bx(f,0,L,0,.05,7.0+.2,7.42,WHITE,'wood','b');bx(f,.02,L-.02,0,.04,4.55,4.85,WHITE,'wood','b')
            if n=='main' and s=='W':lamp(f,X(C),F+2.1)
            if n in('se','ne'):
                for v in o:
                    if v.get('door') and v['z0']<0:lamp(f,v['x1']+.35,v['z0']+1.9)
        return dict(color=color,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,Z,lod,-3.9,look,g=g)
    # the shingled front of the pediment
    m.poly([(-9.5,C+2.1,4.62),(-9.5,C-2.1,4.62),(-9.5,C,5.2)],'wall_shingle',SHG)
    fl=[(-9.62,-2.83),(-9.15,-2.83),(-9.15,-6.17),(W0+.1,-6.17),(W0+.1,6.85),(-9.62,6.85)]
    floor(m,fl,F,-.2,DECK,'wood','#9aa0a0')
    PV=(-5.95,-4.0,C-2.25,C+2.25,4.75,6.65);x=-8.98
    for v in PV:
        if lod:m.box(x-.08,x+.08,v-.08,v+.08,F,4.3,'wood',WHITE,'du');continue
        m.box(x-.085,x+.085,v-.085,v+.085,F,F+.95,'wood',WHITE,'d');m.box(x-.085,x+.085,v-.085,v+.085,3.85,4.24,'wood',WHITE,'')
        for z0,z1,r0,r1 in ((F+.95,F+1.2,.05,.085),(F+1.2,3.73,.085,.055),(3.73,3.85,.085,.085)):m.tube((x,v,z0),(x,v,z1),r0,r1,8,'wood',WHITE,False)
        for t in (-1,1):                                         # two-lobed brackets
            if v==PV[0] and t<0 or v==PV[-1] and t>0:continue
            m.box(x-.03,x+.03,min(v+t*.085,v+t*.34),max(v+t*.085,v+t*.34),4.02,4.24,'wood',WHITE,'');m.box(x-.03,x+.03,min(v+t*.34,v+t*.55),max(v+t*.34,v+t*.55),4.13,4.24,'wood',WHITE,'')
    if lod:return
    m.box(x-.1,x+.1,PV[0]-.1,PV[-1]+.1,4.24,4.4,'wood',WHITE,'')
    for v in (PV[0],PV[-1]):m.box(x+.1,W0,v-.09,v+.09,4.24,4.39,'wood',WHITE,'');balustrade(m,(x+.1,v),(W0-.03,v),F,.82)
    for a,c in ((0,1),(1,2),(3,4),(4,5)):balustrade(m,(x,PV[a]+.1),(x,PV[c]-.1),F,.82)
    flight(m,(-9.63,C+2.1),(-9.63,C-2.1),F,1.16,color='#9b9d98',slot='wood',rail=None)
    m.box(.85,1.93,-8.35,-7.35,-1.2,F-.02,'concrete','#a19e95','d');flight(m,(.84,-7.36),(.84,-8.34),F-.02,.0,n=8,color='#a19e95')
    vents(m,B,((4.5,-1.6),(-.2,4)))
draw.angle=A
build=turned(draw)
