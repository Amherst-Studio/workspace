"""Large hipped house of Amherst College by College Street, Amherst (toa-9091), with a low hall and two roof lanterns behind it.

READ: nothing. The record names only the use (college); no page that describes this building was found.
MEASURED (2015 public laser scan): the hipped roofs of the house, 12.7 m with the eaves at 7.4 m, in a west block, a north block, and
 two lower cross blocks at 10.35 m; a shed dormer to the north and a small flat one to the south; three chimneys; the hall
 behind with its hipped roofs from 4.35 m to 7.6 m; two square lanterns on it, 9.7 m; flat roofs at 4.2 m and 3.9 m.
MEASURED (record): the outline; the street side is the north side.
INFERRED: two storeys under the eaves and rooms in the roof; one tall storey in the hall; the south-west corner of the
 hall and most of the west lantern, which trees hide in the scan, follow the parts that can be seen.
INVENTED: clapboard and all colours, every window and door, the entrance porch, steps and lamps. The terrace west of the house and
 the open decks stand outside the recorded outline and are left out.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_college_house';IDS=['toa-9091'];A=-1.29
SEAT={'toa-9091':-.72}   # the model keeps the heights of the scan; the game ground here is that much lower
SID='#cdbf94';RF='#4c4d4e';DR='#2f3f3a';BRK='#8a5848';TRM='#e6e2d6'
G0={0:[-.27,-.26],1:[-.26,.13],2:[.13,.23],3:[.23,.23],4:[.23,.16],5:[.16,-.01],6:[-.01,-.08],7:[-.08,-.08],8:[-.08,.01],9:[.01,.11],10:[.11,-.16,-.38,-.54],11:[-.54,-.62],12:[-.62,-1.07],13:[-1.07,-.83],
 14:[-.83,-1.01],15:[-1.01,-1.08],16:[-1.08,-.69,-.37],17:[-.37,-.32],18:[-.32,-.53],19:[-.53,-.53],20:[-.53,-.68],21:[-.68,-.68],22:[-.68,-.55],23:[-.55,-.58],24:[-.58,-.43,-.37],25:[-.37,-.27]}
HD=(-3.6,4.4)   # the terrace step along the garden doors
F=1.02;O=.24;CU=-3.7;BAYS=[CU+2.75*i for i in (-2,-1,0,1,2)]
W_,E_=(lambda u,z,s:(s,0,z-s*u)),(lambda u,z,s:(-s,0,z+s*u))      # a plane rising from height z at that edge
S_,N_=(lambda v,z,s:(0,s,z-s*v)),(lambda v,z,s:(0,-s,z+s*v))
LAN=((5.65,9.15),(-2.05,1.45));LV=(-9.55,-5.95)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.72);k=dict(color=RF,thick=.24,trim=TRM);top=(0,0,12.72);r=.93
    B=lambda u0,u1,v0,v1,*p:Body((u0,u1,v0,v1),list(p),**k)
    house=[B(-10.96-O,.6,.36-O,16.05+O,W_(-10.96,7.38,r),E_(.7,7.3,r),S_(.36,7.15,.82),N_(16.05,7.4,.88),top),                     # west block
        B(-8,3.57+O,4,16.05+O,E_(3.57,7.3,r),N_(16.05,7.4,.88),S_(4,7.0,.97),W_(-10.96,7.38,r),(0,0,12.70)),                               # north block
        B(-12.27-O,-6,1.45-O,7.52+O,W_(-12.27,7.35,r),S_(1.45,7.35,.85),N_(7.52,7.35,r),(0,0,10.2)),                                  # west cross roof
        B(-5.49-O,.65+O,-1.5-O,9,W_(-5.49,7.15,r),E_(.65,7.3,r),S_(-1.5,7.2,r),(0,0,10.35)),                                       # south cross roof
        B(-2.6,5.51+O,4.46-O,11.05+O,E_(5.51,7.3,r),S_(4.46,7.3,r),N_(11.05,7.3,r),(0,0,10.35))]                                   # east cross roof
    s=.74
    hall=[B(-5.49-O,12.84+O,-13.27-O,-2.32+O,N_(-2.32,4.35,s),S_(-13.27,4.38,s),W_(-5.49,4.4,.76),E_(12.84,4.5,.68),(0,0,7.58)),
        B(-7.98-O,4,-13.27-O,-7.41+O,W_(-7.98,4.4,.72),S_(-13.27,4.38,s),N_(-7.41,4.4,s)),
        B(5,15.09+O,-8.33-O,-2.32+O,N_(-2.32,4.35,s),E_(15.09,4.3,.73),S_(-8.33,4.35,s)),
        B(7.11-O,12.84+O,-15.76-O,-6,W_(7.11,4.38,s),E_(12.84,4.5,.68),S_(-15.76,4.25,s),(0,0,6.42)),
        B(-5.49-O,.65+O,-3.6,-1.4,W_(-5.49,4.3,.2),E_(.65,4.3,.2))]
    lan=[Body((a-.3,c+.3,LV[0]-.3,LV[1]+.3),[W_(a,8.95,.45),E_(c,8.95,.45),S_(LV[0],8.95,.45),N_(LV[1],8.95,.45)],color=RF,thick=.18,trim=TRM) for a,c in LAN]
    d1=Body((-7.95-.18,-4.55+.18,11.2,15.5+.25),[(0,-.58,9.05+.58*15.5)],color=RF,thick=.18,trim=TRM);d2=Body((-.45-.12,1.2+.12,4.95-.2,7.5),[(0,.02,10.05)],color=RF,thick=.16,trim=TRM)
    Z=tile(R,[('lantern',(LAN[0][0],LAN[0][1],*LV),0,dict(bodies=[lan[0]])),('lantern',(LAN[1][0],LAN[1][1],*LV),0,dict(bodies=[lan[1]])),
        ('dormer',(-7.95,-4.55,11.8,15.5),0,dict(bodies=[d1]+house)),('dormer',(-.45,1.2,4.95,7.3),0,dict(bodies=[d2]+house)),
        ('flat',(-6.95,-5.49,-3.8,.37),3.8,dict(par=.12,copeslot='wood')),('flat',(.65,3.25,.6,4.46),4.08,dict(par=.12,copeslot='wood')),
        ('hall',(-9,16,-16,-1.5),0,dict(bodies=hall))],('house',0,dict(bodies=house)))
    sash=lambda x,z0,z1,w=1.0,bars=(1,2),**q_:W(x,w,z0,z1,bars=bars,frame=TRM,case=TRM,depth=.1,sill=False,**q_)
    A1,A2=(F+.7,F+2.45),(4.95,6.55)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];w0,w1=(F-.12,'brick',BRK),F+.02
        X=(lambda t:p0[1]-t) if s=='W' else (lambda t:t-p0[1]) if s=='E' else (lambda t:t-p0[0]) if s=='S' else (lambda t:p0[0]-t)
        ground=nb is None
        if n in('lantern','dormer') and nb is not None and nb['name'] in('lantern','dormer'):return None
        if n in('house','hall') and nb is not None and nb['name'] in('dormer','lantern'):return None
        if n=='lantern':return dict(color=TRM,slot='wood',ops=[W(x,.78,7.86,8.62,bars=(1,1),frame=TRM,depth=.08,sill=False) for x in bays(L,3,.25)],extra=lambda f,L,o:None)
        if n=='dormer':
            o=[] if s in 'EW' else [sash(x,7.95,8.62,.8,(1,1)) for x in bays(L,3,.2)] if s=='N' else [sash(L/2,8.75,9.75,.95,(1,1))]
            return dict(color=SID,slot=CLAP,ops=o,extra=lambda f,L,o:None)
        door=lambda x,w=1.05,**q_:W(x,w,F+.02,F+2.25,door=True,frame=TRM,case=TRM,leaf=DR,depth=.13,**q_)
        front=n=='house' and s=='N' and ground and L>10
        if n=='house':
            if front:
                o=[sash(X(u),*q_) for u in BAYS for q_ in (A1,A2) if not(u==CU and q_ is A1)]+[W(X(CU),1.1,F+.02,F+2.3,door=True,solid=True,frame=TRM,leaf=DR,depth=.15)]
                o+=[W(X(CU)+t*.86,.34,F+.55,F+2.3,bars=(0,3),frame=TRM,depth=.12,sill=False) for t in (-1,1)]
            else:
                q=(A1,A2) if ground else (A2,);n_=0 if L<.9 else max(1,round((L-.4)/2.6))
                o=[sash(x,*t,min(1.0,L-.5)) for t in q for x in bays(L,n_,.45)] if n_ else []
                if s=='E' and ground and p0[0]<4 and L>4:o=[v for v in o if not(v['z0']<4 and v['x0']<L/2)]+[door(L*.25)]
                if s=='W' and ground and L>5 and p0[0]<-12:o=[sash(x,*A2) for x in bays(L,3,.4)]+[sash(x,F+.7,F+2.45,1.6,(2,1)) for x in bays(L,2,.5)]
        elif n=='hall':
            if ground and L>1:
                n_=max(1,round((L-.5)/2.5));o=[sash(x,F+.55,F+2.65,1.3,(2,3)) for x in bays(L,n_,.5)]
                if s=='S' and L>10:                          # three pairs of glazed doors in the middle of the garden side
                    i=len(o)//2;o=o[:i-1]+[W((v['x0']+v['x1'])/2,1.5,F+.04,F+2.65,bars=(3,3),frame=TRM,case=TRM,depth=.12,sill=False) for v in o[i-1:i+2]]+o[i+2:]
        elif n=='flat':
            if ground:o=[door(L/2)] if (s=='W' or s=='E') else [sash(L/2,*A1)] if L>1.6 else []
        doors=[v for v in o if v.get('door')]
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,TRM,w1)
            if n=='house' and ground:
                bx(f,0,L,0,.05,4.22,4.42,TRM,'wood','b')
            for v in o:
                if v.get('door') and not front:
                    if n=='hall':continue
                    lamp(f,v['x1']+.42,F+1.75);bx(f,v['x0']-.35,v['x1']+.35,0,1.0,F+2.52,F+2.64,TRM,'wood','b')
            if front:lamp(f,X(CU)+1.5,F+1.75)
        return dict(color=SID,slot=CLAP,ops=o,base=w0,extra=dress)
    BB=stand(m,Z,lod,-1.4,look,cope=TRM,g=g)
    # entrance porch on two pairs of posts
    a,c,v0,v1=CU-1.55,CU+1.55,16.05,17.75
    m.box(a,c,v0-.1,v1,-.4,F,'stone','#a5a196','d')
    pr=Body((a-.2,c+.2,v0-.1,v1+.2),[W_(a,F+2.95,.42),E_(c,F+2.95,.42)],color=RF,thick=.16,trim=TRM);roof(m,[pr],lod)
    for u in (a+.18,c-.18):
        m.box(u-.13,u+.13,v1-.36,v1-.1,F,F+2.62,'wood',TRM,'du')
    m.box(a+.02,c-.02,v1-.4,v1-.06,F+2.62,F+2.88,'wood',TRM,'');
    for u in (a+.18,c-.18):m.box(u-.15,u+.15,v0,v1-.4,F+2.62,F+2.86,'wood',TRM,'')
    if not lod:
        for u,v,d,e,w in ((3.57,12.3,1,.14,.8),(3.25,2.55,1,.17,.8),(-6.86,-1.7,-1,.75,.8)):      # landings and steps at the side doors
            a_,c_=sorted((u-.1*d,u+1.1*d));m.box(a_,c_,v-w,v+w,-.4,F-.02,'concrete','#a5a196','d');x_=u+1.105*d
            flight(m,(x_,v-w*d),(x_,v+w*d),F-.02,e,color='#a5a196')
        m.box(*HD,-14.6,-13.2,-.3,F-.02,'concrete','#a5a196','d');flight(m,(HD[0],-14.605),(HD[1],-14.605),F-.02,.3,color='#a5a196',rail=None)
        flight(m,(CU+1.2,v1+.005),(CU-1.2,v1+.005),F,.3,color='#a5a196')
        vents(m,BB,((-8.5,3.4),(2.2,8.4),(3.5,-4.5),(11.4,-12)))
    for u,v,z0,z1,w,d in ((-7.5,10.25,9.5,12.6,.95,1.05),(.25,10.25,9.2,12.6,.95,1.05),(0,3.5,7.2,10.5,.95,.85)):stack(m,u,v,z0,z1,w,d,lod)
draw.angle=A
build=turned(draw)
