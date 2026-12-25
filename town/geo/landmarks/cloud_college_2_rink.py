"""Orr Rink, Amherst College (toa-16816): an ice rink under one curved roof, with a low entrance wing at the east end.

READ (college athletics pages, text only): built in 1954 as an open rink with a roof, walls were added in 1965; renovated in 1997; seats for
 over 1,000 people.
MEASURED (2015 public laser scan): the roof is one smooth curve across the short side, 12.6 m high in the middle and 6.9 m at the long sides,
 even over the full length and 1.4 m past the west wall; the entrance wing is flat and 3.2 m high. The ground climbs 3.5 m from the south-east
 corner to the north-west one.
MEASURED (record): the outline.
INFERRED: arches every 5 m, seen as piers on the long sides; the main doors in the low wing; closed ends above the wing.
INVENTED: brick, metal and all colours, the high windows, the doors, the canopy, fans, pipes and lamps.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_college_2_common import *

NAME='cloud_college_2_rink';IDS=['toa-16816'];A=-12.98
SEAT={'toa-16816':.37}
BRK='#9a5f4a';BRK2='#8b5442';MTL='#b4b8b2';MTL2='#8f9792';TRM='#5b3a44';CON='#aaa598';ALU='#c9cbc5';RF='#8d928f'
G0={0:[.42,.27,.21,.17,.16,.15,.14,.16,.12,-.01,-.39,-.7,-1.21,-1.39,-1.35],1:[-1.35,-.38],2:[-.38,-.12],3:[-.12,.19,.18,.19,.23,.28],4:[.28,.37],
 5:[.37,.38],6:[.38,.37,.29,.41,.59,.85,1.38,1.68,1.72,1.68,1.9,2.32,2.3,2.23,2.49],7:[2.49,1.9,1.33,.98,.71,.5,.36,.42]}
CURVE=[(-18.95,6.75),(-17.5,7.7),(-15.5,8.8),(-13.5,9.76),(-11.5,10.56),(-9.0,11.36),(-6.5,11.94),(-4.0,12.36),(-1.4,12.6),(1.4,12.6),(4.0,12.36),(6.5,11.94),(9.0,11.36),(11.5,10.56),
 (13.5,9.76),(15.5,8.8),(17.5,7.7),(18.95,6.75)]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,.37)
    top=vault(-41.75,34.75,CURVE,slot='roof_membrane',color=RF,trim=TRM,thick=.42)
    Z=tile(R,[('wing',(34.21,45,-14.92,14.83),2.95,dict(par=.3,copeslot='metal'))],('hall',0,dict(bodies=[top])))
    w=dict(frame=ALU,depth=.16);N=15
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None;gx=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        slot,col='brick',BRK
        if n=='hall' and s in 'NS' and L>20:
            B_=bays(L,N);o=[W(x,3.5,4.75,5.95,bars=(3,0),glass=GLASS2,**w) for x in B_]
            if s=='S':
                for i in (2,12):x=B_[i];z0=round(gx(x)+.12,2);o=[W(x,1.9,z0,z0+2.2,door=True,solid=True,frame=TRM,leaf=TRM,depth=.2)]+o
                x=B_[9];o=[roll(x,3.2,round(gx(x+1.7),2)+.12,round(gx(x+1.7),2)+3.5,light=1,leaf='#c4c6c0')]+o
        elif n=='hall' and s=='W':
            c=L/2;o=[W(c+t*4.2,3.2,8.2,9.9,bars=(2,1),glass=GLASS2,**w) for t in (-1.5,-.5,.5,1.5)]
            for t in (-15.2,15.2):x=c+t;z0=round(max(gx(x-1),gx(x+1))+.12,2);o.append(W(x,1.9,z0,z0+2.2,door=True,solid=True,frame=TRM,leaf=TRM,depth=.2))
        elif n=='hall' and s=='E' and L>10:c=L/2;o=[W(c+t*4.2,3.2,8.2,9.9,bars=(2,1),glass=GLASS2,**w) for t in (-1.5,-.5,.5,1.5)]
        elif n=='wing' and out:
            if s=='E':
                c=X(0.);o=shopfront(c-4.6,c+4.6,.02,2.5,6,ALU,(2,3))+[W(x,2.2,.95,2.45,bars=(1,0),**w) for x in (2.4,5.6,8.4,L-8.4,L-5.6,L-2.4) if abs(x-c)>5.9]
            else:o=[W(x,1.5,1.1,2.4,bars=(1,0),**w) for x in bays(L,2,.6)]
        def dress(f,L,o):
            a,e=f.ends
            if n=='hall' and s in 'NS' and L>20:
                for i in range(N+1):                                       # the feet of the arches
                    x=L*i/N;x0,x1=max(a,x-.35),min(e,x+.35)
                    bx(f,x0,x1,0,.55,-2.6,5.4,CON,'concrete','bd');f.poly([(x0,-.55,5.4),(x1,-.55,5.4),(x1,0,6.35),(x0,0,6.35)],'concrete',CON)
                    for t,r in ((x0,1),(x1,0)):P=[(t,-.55,5.4),(t,0,6.35),(t,0,5.4)];f.poly(P if r else P[::-1],'concrete',CON)
                if not lod:
                    for x0,x1 in zip([L*i/N+.36 for i in range(N)],[L*(i+1)/N-.36 for i in range(N)]):belt(f,o,x0,x1,4.36,4.58,.08,CON,'concrete')
            if n=='hall' and s in 'EW' and L>1:
                bx(f,a+.004,e-.004,0,.1,6.55,6.78,CON,'concrete')
                if not lod:
                    x=1.2
                    while x<L-1:                                            # ribs of the metal end wall
                        zt=at(f.top,x)-.1
                        zs=[(6.78,zt)]
                        for q_ in o:
                            if q_['x0']-.12<x<q_['x1']+.12 and q_['z0']>6:zs=[(6.78,q_['z0']-.1),(q_['z1']+.1,zt)]
                        for za,zb in zs:
                            if zb-za>.15:bx(f,x-.03,x+.03,0,.05,za,zb,MTL2,'metal_panel')
                        x+=1.2
                    if L>20:
                        for t in (-12.4,12.4):louvre(f,L/2+t,1.8,7.2,8.2)
                    if s=='W':                                              # brick piers and blind panels
                        for i in range(7):x=.4+(L-.8)*i/6;bx(f,x-.4+(.01 if i==0 else 0),x+.4-(.01 if i==6 else 0),0,.2,-1.2,6.54,BRK2,'brick','bd')
                        for x in bays(L,6,.4)[1:-1]:panel(f,x-1.9,x+1.9,2.7,5.7,BRK2)
            if lod or not out:return
            for d in o:
                if d.get('door') and not d.get('roll') and n=='hall':lamp(f,d['x1']+.5,d['z0']+1.9);bx(f,d['x0']-.3,d['x1']+.3,0,1.0,d['z1']+.18,d['z1']+.3,TRM,'metal','b')
            if n=='wing' and s=='E':
                c=X(0.);bx(f,c-5.4,c+5.4,0,2.6,2.62,2.9,TRM,'metal','b')
                for t in (-5.1,5.1):f.tube((c+t,-2.35,-1),(c+t,-2.35,2.62),.08,n=8,slot='metal',color=METAL)
                for x in (.5,L-.5):spout(f,x,2.7,'#6d7470')
            if n=='hall' and s=='N' and L>20:
                for i in (3,8,13):condenser(f,L*(i+.5)/N)
            if n=='hall' and s=='S' and L>20:meter(f,L*5/N+1.0,n=2);louvre(f,L*6.5/N,2.0,1.6,2.8)
        k=dict(color=BRK,slot='brick',ops=o,base=(round(max(gx(0),gx(L))+.25,2) if abs(gx(0)-gx(L))<1 else .4,'concrete','#98948b'),extra=dress)
        return k
    def split(z,nb,L,s,p0,p1):                                             # brick below, metal in the curved ends
        k=look(z,nb,L,s,p0,p1)
        if z['name']=='hall' and s in 'EW' and L>1:
            k['base']=(6.6,'brick',BRK);k['slot']='metal_panel';k['color']=MTL
        return k
    B=stand(m,Z,lod,-2.8,split,cope=TRM,g=g)
    if lod:return
    for u in (-30,-10,10,26):
        m.tube((u,0,12.4),(u,0,13.15),.55,n=12,slot='metal',color=METAL);m.tube((u,0,13.15),(u,0,13.35),.75,.2,n=12,slot='metal',color=METAL)
    for u,v,w_,d,h in ((37.5,-9,1.8,1.4,1.0),(38.5,8.5,1.6,1.3,.9)):plant(m,u,v,2.95,w_,d,h)
    for u,v in ((36,3),(39.8,-4),(36,-12)):m.tube((u,v,2.9),(u,v,3.45),.08,n=7,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
