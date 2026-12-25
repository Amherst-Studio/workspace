"""Power equipment store and repair shop, South Whitney Street, Amherst (toa-9264): a low shop and a tall plain workshop.

READ (town record; map and business listings, text only): built in 1956, one storey, a family shop that sells and repairs garden machines; still open.
MEASURED (2015 public laser scan): the workshop on the west has a single slope from 6.2 m on the west to 6.85 m on the east; the shop on the east has
 a low gable with an east-west ridge of 5.35 m, 4.4 m at the north side and, flatter below the middle, 3.0 m at the south side; a strip one
 metre deep with a roof of 2.9 m along the southern half of the east front; two fans on the roof.
MEASURED (record): the outline; the east side faces the street.
INFERRED: show windows in the strip on the street, repair bays on the yard side of the workshop.
INVENTED: painted block, metal siding and all colours, every window and door, the plain sign board, lamps, meters, posts. No name or brand is shown.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_repair';IDS=['toa-9264'];A=-7.18
SEAT={'toa-9264':-.67}
BLK='#c9c4b4';BLK2='#b3ad9c';MTL='#a9b2b0';MT2='#8d9896';TRM='#4a5a66';WHT='#dedbd0';RF='#85857f';ROL='#d6d4ca';CON='#a29d92'
G0={0:[-.6,-.6,-.57,-.58,-.53],1:[-.53,-.65,-.7,-.75,-.9],2:[-.9,-.79,-.73,-.63,-.63],3:[-.63,-.35,-.16,-.03],4:[-.03,-.07],5:[-.07,.03],
 6:[.03,.04],7:[.04,.11,.17,.19],8:[.19,.11,.1,.06,-.14,-.28,-.37,-.4,-.38],9:[-.38,-.45,-.56,-.6]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.67);k_=dict(slot='roof_membrane',color=RF,trim=TRM,thick=.24)
    big=Body((-15.62-.2,-.06+.25,-27.27-.2,15.59+.2),[W_(-15.62,6.2,.0418)],slot='roof_seam',color='#9aa19e',trim=TRM,thick=.28)
    flat_=Body((-.06,21.08+.2,-3.1-.3,3.0),[S_(-3.1,3.0,.07)],**k_)
    hi=Body([(-.06,3.0),(21.28,3.0),(21.28,21.04),(4.4,21.04),(4.4,14.34),(-.06,14.34)],[S_(3.0,3.427,.176),N_(20.74,4.42,.14)],**k_)
    show=Body((20.02,21.08+.35,-3.1-.3,8.6+.2),[E_(21.08,2.82,.16)],**k_)
    Z=tile(R,[('work',(-16,-.06,-28,16),0,dict(bodies=[big])),('show',(20.02,22,-4,8.6),0,dict(bodies=[show])),('shop',(-.06,22,-4,3.0),0,dict(bodies=[flat_]))],('back',0,dict(bodies=[hi])))
    w=dict(frame=WHT,depth=.14);dr=dict(door=True,frame=TRM,leaf=TRM,depth=.18)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        P=bays(L,max(1,round(L/4.8)),.4)
        yd=lambda x,w_=3.6,h=3.7,**k:roll(x,w_,round(max(gx(x-w_/2),gx(x+w_/2))+.05,2),h,leaf=ROL,**k)|dict(nostep=True)
        dz=lambda x,w_=1.0,h=2.15,**k:W(x,w_,round(max(gx(x-w_/2),gx(x+w_/2))+.12,2),round(max(gx(x-w_/2),gx(x+w_/2))+.12+h,2),**dict(dr,**k))
        if n=='work':
            if s=='E' and out and L>10:o=[yd(P[i],3.7,3.9,light=1) for i in (0,1,2,3)]+[dz(P[4],solid=True)]+[W(x,2.6,4.75,5.75,bars=(2,0),**w) for x in P]
            elif s=='E' and out:o=[]
            elif s=='W':P=bays(L,9,.4);o=[W(x,2.6,4.2,5.2,bars=(2,0),**w) for x in P]+[dz(P[2]+0,solid=True),yd(P[6],3.4,3.95,light=1)]
            elif s=='S':o=[yd(L/2,4.2,4.3,light=1),dz(L-2.2,solid=True)]+[W(x,2.2,4.8,5.7,bars=(1,0),**w) for x in (2.6,L/2,L-2.6)]
            elif s=='N' and L>8:P=bays(L,3,.6);o=[W(x,2.6,4.2,5.2,bars=(2,0),**w) for x in P]+[dz(P[0],solid=True)]
        elif n=='show':
            if s=='E':c=X(3.2);o=shopfront(.5,L-.5,round(max(gx(0),gx(L))+.08,2),2.45,6,WHT,(3,),TRM)
            elif s=='S':o=[]
        elif n=='shop' and s=='S':P=bays(L,4,.6);o=[W(P[0],2.4,1.0,2.4,bars=(1,1),**w),yd(P[1],3.0,2.65,light=0),dz(P[2]-.6,solid=False),W(P[2]+1.6,1.6,1.0,2.4,bars=(1,0),**w),W(P[3],2.4,1.0,2.4,bars=(1,1),**w)]
        elif n=='back' and out:
            if s=='E' and L>6:P=bays(L,3,.6);o=[W(x,2.4,1.1,2.7,bars=(1,1),**w) for x in P[:2]]+[dz(P[2],solid=True)]
            elif s=='N' and L>6:P=bays(L,4,.6);o=[W(x,1.9,1.6,2.8,bars=(1,1),**w) for x in P[:3]]+[dz(P[3],1.9,2.2,solid=True)]
            elif s=='W' and L>3:o=[W(L/2,1.6,1.6,2.8,bars=(1,1),**w)]
            elif s=='N':o=[]
        def dress(f,L,o):
            a,e=f.ends
            if lod or L<1:return
            if n=='work':
                lo=(lambda x:at(f.low,x)) if not out else (lambda x:1.35)
                x=.6
                while x<L-.3:                                                 # ribs of the metal siding
                    zt=min(at(f.top,x),at(f.top,x))-.3;S_z=[(max(lo(x)+.05,1.35),zt)]
                    for q_ in o:
                        if q_['x0']-.1<x<q_['x1']+.1:S_z=[t for a_,b_ in S_z for t in ((a_,min(b_,q_['z0']-.12)),(max(a_,q_['z1']+.12),b_)) if t[1]-t[0]>.2]
                    for a_,b_ in S_z:bx(f,x-.035,x+.035,0,.04,a_,b_,MT2,'metal_panel')
                    x+=1.2
            for d in o:
                if d.get('roll') and out:
                    for t in (d['x0']-.28,d['x1']+.28):f.tube((t,-.35,gx(t)-.6),(t,-.35,gx(t)+1.0),.09,n=8,slot='metal',color='#c9a93e')
                    if n=='work':bx(f,(d['x0']+d['x1'])/2-.2,(d['x0']+d['x1'])/2+.2,.05,.35,d['z1']+.25,d['z1']+.45,IRON,'metal','b')
                elif d.get('door') and out and n!='show':lamp(f,d['x1']+.4,d['z0']+1.8)
            if not out:return
            if n=='work' and s=='W':
                for x in (.4,L/3+.05,L*2/3-.05,L-.4):spout(f,x,5.8,WHT)
                condenser(f,bays(L,9,.4)[4])
                for i in (3,5,8):louvre(f,bays(L,9,.4)[i]-.02,1.5,1.9,2.9)
            if n=='back' and s=='E' and L>6:bx(f,.4,L-3.6,0,.1,3.05,3.75,TRM,'metal_panel','b');bx(f,.5,L-3.7,.1,.12,3.15,3.65,WHT,'metal_panel','b')   # plain sign board
            if n=='work' and s=='N' and L>8:meter(f,L-1.0,n=2);louvre(f,bays(L,3,.6)[1],1.6,1.6,2.6)
            if n=='shop' and s=='S':
                for x in (.35,L-.35):spout(f,x,2.65,WHT)
            if n=='back' and s=='N' and L>6:
                for x in (.4,L-.4):spout(f,x,4.0,WHT)
                condenser(f,bays(L,4,.6)[1]+2.3)
        if n=='work':return dict(color=MTL,slot='metal_panel',ops=o,base=(1.3 if out else -9,'block',BLK2),extra=dress)
        return dict(color=BLK,slot='block',ops=o,base=(round(max(gx(0),gx(L))+.28,2) if out else -9,'concrete',CON),extra=dress)
    B=stand(m,Z,lod,-2.0,look,cope=TRM,g=g)
    for u,v,z in ((3,0,3.1),(12,4.4,3.6)):m.box(u-.6,u+.6,v-.6,v+.6,z,z+1.15,'metal_panel','#8b918d','d')
    if lod:return
    for u,v,z in ((3,0,4.25),(12,4.4,4.75)):m.tube((u,v,z),(u,v,z+.2),.42,n=10,slot='metal',color=METAL)
    vents(m,B,((-13,-3.5),(-3.3,-4),(9,20),(17.3,19),(12.8,13.8)),.45,.09)
draw.angle=A
build=turned(draw)
