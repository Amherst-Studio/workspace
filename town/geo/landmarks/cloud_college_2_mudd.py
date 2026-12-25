"""Seeley G. Mudd Building, Amherst College (toa-16955): a tall block with a steep roof and a long low wing on a steep bank.

READ (a site about the college, text only, through a search page): begun in 1982 to a design of Edward Larrabee Barnes Associates; it holds
 the computer centre, classrooms, offices and the mathematics library.
MEASURED (2015 public laser scan): the west block has a ridge of 20.4 m that runs north-south with slopes of 43 degrees, a gable to the
 south and a hip to the north, eaves at 14.6 m; the wing has a ridge of 7.2 m that runs east-west with slopes of 20 degrees, a hip at the
 east end and one steep cross gable to the north, eaves at 3.85 m. The ground falls 8.7 m from the north-west to the south-east corner, so
 the wing shows one floor to the north and three to the south.
MEASURED (record): the outline and a small landing at the south-east corner.
INFERRED: storeys of 3.6 m; the main door under the cross gable, where the ground is level with a floor; a lower door at the landing.
INVENTED: brick, slate and all colours, every window, the tall glazed bay in the south gable, bands, canopy, steps, lamps and pipes.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_mudd';IDS=['toa-16955'];A=.61
SEAT={'toa-16955':6.07}
BRK='#a4634a';BRK2='#945641';LIM='#cbc3b0';FRM='#4a4f50';TRM='#6a6f6d';RF='#666b6e';LEAF='#3f4749';CON='#a39e93'
G0={0:[-1.35,-.94,1.64,4.55],1:[4.55,5.42,5.9,6.01,6.12,6.18,6.31,6.69,7.32],2:[7.32,6.92,6.38,5.84],3:[5.84,4.58,3.39,2.54,1.98,1.4,.71,-.22,-1.35]}
FL=(-6.9,-3.3,.3,3.9,7.5,11.1)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,6.07);k_=dict(slot='roof_slate',color=RF,trim=TRM,thick=.24)
    UE=-9.75
    big=Body((-22.41-.25,UE+.2,-9.21-.2,9.21+.25),[W_(-22.41,14.6,.94),E_(UE,14.6,.94),N_(9.21,14.65,.745)],**k_)
    long_=Body((UE,22.41+.25,-9.21-.25,9.21+.25),[S_(-9.21,3.87,.366),N_(9.21,3.86,.366),E_(22.41,3.8,.76)],**k_)
    cross=Body((-9.68,-.35,-.5,9.21+.25),[W_(-9.3,4.0,.76),E_(-.6,4.0,.76)],**k_)
    Z=tile(R,[('block',(-23,UE,-10,10),0,dict(bodies=[big]))],('wing',0,dict(bodies=[long_,cross])))
    w=dict(frame=FRM,depth=.2,sill=True);dr=dict(door=True,frame=FRM,leaf=LEAF,depth=.3)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        F=FL if n=='block' else FL[:3];P=bays(L,max(1,round(L/3.1)),.55)
        if n=='block':
            if s in 'WN':o=rows(P,F,1.7,1.75,.95,bars=(1,1),**w)
            elif s=='E':o=rows(P,(3.9+3.6,11.1),1.7,1.75,.95,bars=(1,1),**w)
            else:
                c=L/2;o=[q_ for q_ in rows(P,F,1.7,1.75,.95,bars=(1,1),**w) if abs((q_['x0']+q_['x1'])/2-c)>2.4]
                zb=round(max(gx(c-1.6),gx(c+1.6))+.5,2);o+=[W(c,2.9,a,min(a+3.3,h),bars=(2,3),glass=GLASS2,frame=FRM,depth=.22,sill=False) for a,h in ((.5,3.6),(4.0,7.2),(7.6,10.8),(11.2,14.4),(14.75,17.3))]
        elif s=='N':
            o=rows(P,F,1.7,1.75,.95,bars=(1,1),**w);x=X(-4.95);o=free(o,(x-3.25,x+3.25,-2,9))+[W(x,3.0,.3,2.75,**dr),W(x,3.0,3.1,5.0,bars=(2,1),glass=GLASS2,frame=FRM,depth=.2,sill=False)]
        elif s=='S':
            o=rows(P,F,1.7,1.75,.95,bars=(1,1),**w);x=X(19.75);z0=round(max(gx(x-1),gx(x+1))+.12,2);o=free(o,(x-1.7,x+1.7,-8,-3.4))+[W(x,1.9,z0,z0+2.25,**dict(dr,nostep=True))]
        elif s=='E':o=rows(P,F,1.7,1.75,.95,bars=(1,1),**w)
        if out and s in 'SE' and n=='wing':                                   # low windows where the bank covers half a floor
            for x in P:
                h=max(gx(x-.85),gx(x+.85))
                for a in F[:2]:
                    if a+.75<h<a+1.55 and not any(q_['x0']<x+1.2 and q_['x1']>x-1.2 and q_['z0']<a+2.7 and q_['z1']>a and q_.get('door') for q_ in o):o.append(W(x,1.7,round(h+.3,2),a+2.7,bars=(1,0),**w))
        def dress(f,L,o):
            a,e=f.ends;lo=gx(L/2)
            for z0 in [t-.32 for t in F[1:]]:                                 # pale bands at the floors
                if not out and z0<6.9:continue
                if out and z0<max(gx(0),gx(L))+.15:
                    xs=[x for x in [i*L/40 for i in range(41)] if gx(x)<z0-.15]
                    if not xs:continue
                    if gx(0)<gx(L):x0,x1=a+.004,min(e-.004,max(xs))
                    else:x0,x1=max(a+.004,min(xs)),e-.004
                else:x0,x1=a+.004,e-.004
                if not (lod and n=='wing'):belt(f,o,x0,x1,z0,z0+.22,.05,LIM)
            if lod or not out:return
            for d in o:
                if d.get('door'):lamp(f,d['x1']+.55,d['z0']+1.9)
            if n=='wing' and s=='N':
                x=X(-4.95)
                bx(f,x-2.3,x+2.3,0,2.1,2.8,3.02,TRM,'metal','b')
                for t in (-2.1,2.1):f.tube((x+t,-1.9,gx(x+t)-.4),(x+t,-1.9,2.8),.09,n=8,slot='metal',color=TRM)
                for t in (-2.9,2.9):bx(f,x+t-.22,x+t+.22,0,.12,.9,4.4,LIM,'stone')
                for u in (UE+.55+3.11*4,UE+.55+3.11*9):spout(f,X(u),3.4,TRM)
                hood(f,X(UE+.55+3.11*7),.6,.35)
            if n=='wing' and s=='S':
                x=X(19.75);d=next((q_ for q_ in o if q_.get('door')),None)
                if d:
                    zt=d['z0']-.015;bx(f,X(17.4),X(22.1),0,1.2,-9.2,zt,CON,'concrete','bd')
                    bx(f,x-1.5,x+1.5,0,1.15,d['z1']+.2,d['z1']+.34,TRM,'metal','b')
                    zg=gx(X(22.1))
                    x0=X(22.1);k=max(1,math.ceil((zt-zg)/.17))
                    for i in range(1,k):bx(f,x0+(i-1)*.28,x0+i*.28,0,1.2,-9.2,zt-i*.17,CON,'concrete','bd') if x0+i*.28<L else None
                for u in (UE+.3,UE+.55+3.11*5):spout(f,X(u),3.4,TRM)
            if n=='block' and s=='W':
                for x in (.35,L-.35):spout(f,x,14.1,TRM)
        return dict(color=BRK,slot='brick',ops=o,base=(round(max(min(gx(0),gx(L)),-9)+.35,2),'concrete','#98948b'),extra=dress)
    B=stand(m,Z,lod,-9.4,look,cope=TRM,g=g)
    if lod:return
    vents(m,B,((-19.5,-4),(-12.5,3),(4,-3),(9,4),(15,-4)),.5)
    for u in (4.5,9.5):                                                       # a pair of roof windows
        z0=3.87+.366*4.2;z1=3.87+.366*6.2;v0,v1=-5.0,-3.0
        m.poly([(u-.7,v0,z0+.09),(u+.7,v0,z0+.09),(u+.7,v1,z1+.09),(u-.7,v1,z1+.09)],'glass','#8ea1a6')
draw.angle=A
build=turned(draw)
