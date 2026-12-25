"""Seymour Building, workshops and stores of Amherst College (toa-9008).

READ (OpenStreetMap): the name. The college archive lists a "Service Building"; no page describes this one.
MEASURED (2015 public laser scan): the south hall 23 x 30 m with one very flat roof, 8.6 m on the west and 7.6 m on the east;
 the north wing 40 m long with a very low ridge, 4.5 m at the walls and 4.9 m in the middle; a loading canopy 3.4 m high on
 the west side of the hall; five small things on the roof; two units on the ground on the east side.
MEASURED (record): the outline.
INFERRED: the west side, where the yard and the parked cars are, has the big doors; one tall floor in the hall.
INVENTED: brick below and ribbed metal above, colours, all windows and doors, lamps, bollards.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_seymour';IDS=['toa-9008'];A=.53
SEAT={'toa-9008':-.05}
BRK='#8f5642';MTL='#a9aba2';TRM='#4e5a57';ALU='#8f9695';RF='#a3a29b';LEAF='#5b6a66'
G0={0:[-.85,-.85,-.89,-.92,-.94,-.9,-.97],1:[-.97,-.87],2:[-.87,-.88,-.8,-.69,-.68,-.69,-.59,-.41],3:[-.41,-.06,.13,.22,.18],4:[.18,.08],
 5:[.08,.08],6:[.08,.07,.09,.12,.02],7:[.02,.06],8:[.06,-.71],9:[-.71,-.5],10:[-.5,-.02,.18,.14,.16,.17,.1],11:[.1,.14,.1,-.21,-.85]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.05);k=dict(slot='roof_membrane',color=RF,trim=TRM,thick=.32)
    hall=Body((-11.33-.2,11.84+.2,-33.46-.2,-2.93+.2),[(-.0435,0,8.13)],**k)
    wing=Body((-11.17-.2,8.84+.2,-3.2,36.8+.2),[W_(-11.17,4.47,.04),E_(8.84,4.48,.04)],**k)
    Z=tile(R,[('hall',(-12,13,-34,-2.97),0,dict(bodies=[hall]))],('wing',0,dict(bodies=[wing])))
    w=dict(frame=ALU,depth=.14);dr=dict(door=True,solid=True,frame=TRM,leaf=LEAF,depth=.16)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None
        if n=='hall':
            hi=[W(x,3.1,5.75,6.95,bars=(3,0),**w) for x in bays(L,max(1,round(L/5.0)),.4)] if L>5 else []
            if s=='W':
                V=[-6.0,-10.6,-15.6,-20.4,-25.2,-30.0];o=hi
                o+=[dict(roll(X(v),3.5,.2,3.0 if v>-12 else 4.0,light=1,leaf='#c4c4ba'),nostep=v>-8) for v in V]+[W(X(-13.15),1.0,.2,2.3,**dr)]
            elif s=='E':
                o=hi+[W(x,1.7,.7,2.3,bars=(1,1),**w) for x in bays(L,6,.4)];x=X(-27.9);o=free(o,(x-1.2,x+1.2,-1,4))+[W(x,1.1,.1,2.25,**dr)]
            elif s=='S':
                o=hi+[W(x,1.7,1.0,2.6,bars=(1,1),**w) for x in bays(L,5,.4)];x=X(7.0);o=free(o,(x-1.6,x+1.6,-2,4))+[roll(x,2.9,-.05,3.1,light=1,leaf='#c4c4ba')]
            else:o=[W(x,2.6,5.85,6.95,bars=(2,0),**w) for x in bays(L,max(1,round(L/4.6)),.4)] if L>5 else []
        elif L>2:
            k_=max(1,round(L/3.35));B_=bays(L,k_,.3);o=[W(x,1.9 if L>5 else 1.2,1.2,2.95,bars=(2,1),**w) for x in B_]
            if s=='W' and L>12:
                for v,q_ in ((25.8,roll(0,2.8,.13,3.0,light=1,leaf='#c4c4ba')),(12.4,None)):
                    x=X(v);o=free(o,(x-1.9,x+1.9,0,4))+([dict(q_,x0=x-1.4,x1=x+1.4)] if q_ else [W(x,1.9,.16,2.35,frame=ALU,leaf='#48555a',door=True,depth=.2)])
            elif s=='W' and L>5 and out:x=X(1.6);o=free(o,(x-1.3,x+1.3,0,4))+[W(x,1.0,.14,2.25,**dr)]
            elif s=='N':x=X(-1.0);o=free(o,(x-1.4,x+1.4,0,4))+[W(x,1.8,.2,2.35,**dr)]
            elif s=='E':
                for v in (3.6,31.5):x=X(v);o=free(o,(x-1.3,x+1.3,-1,4))+[W(x,1.0,.1,2.25,**dr)]
        def dress(f,L,o):
            a,e=f.ends
            if n=='hall':
                bx(f,a+.004,e-.004,0,.06,4.32,4.5,TRM,'metal')
                if lod or not out:return
                for x in between(L,max(1,round(L/5.0)),.4):spout(f,x,at(f.top,x)-.3,TRM)
                if s=='W':
                    c0,c1=X(-2.95),X(-11.0);bx(f,c0+.05,c1,0,1.55,3.2,3.42,TRM,'metal','b')
                    for x in (c0+.4,(c0+c1)/2,c1-.2):f.tube((x,-1.4,-.2),(x,-1.4,3.2),.07,n=8,slot='metal',color=TRM,caps=False)
                    x=X(-6.0);q(f,x-1.75,x+1.75,-.5,.18,.02,'#8f8b80','concrete')
                    for t in (-1.4,1.4):bx(f,x+t-.12,x+t+.12,0,.14,-.12,.16,'#2b2c2c','wood','b')   # dock bumpers
                    for d in o:
                        if d.get('roll'):
                            for x in (d['x0']-.3,d['x1']+.3):f.tube((x,-.5 if d['z1']>3.5 else -.4,-.2),(x,-.5 if d['z1']>3.5 else -.4,1.05),.08,n=8,slot='metal',color='#c2a43f')
            elif not lod and out:
                bx(f,a+.004,e-.004,0,.05,4.02,4.2,'#b8b3a4','concrete')
                if L>5:
                    for x in between(L,max(1,round(L/3.35)),.3,3):spout(f,x,at(f.top,x)-.3,TRM)
            if lod:return
            for d in o:
                if d.get('door') and not d.get('roll'):lamp(f,d['x1']+.4,d['z0']+1.9);bx(f,d['x0']-.3,d['x1']+.3,0,.95,d['z1']+.12,d['z1']+.22,TRM,'metal','b')
            if n=='hall' and s=='E':meter(f,X(-31.4),n=3,z=.9);louvre(f,X(-5.2),1.8,2.9,3.9)
            if n=='wing' and s=='E' and L>20:louvre(f,X(16.0),1.6,3.15,3.9)
        if n=='hall':return dict(color=MTL,slot='metal_panel',ops=o,base=(4.35,'brick',BRK),extra=dress)
        return dict(color=BRK,slot='brick',ops=o,base=(max(g(*p0),g(*p1))+.12,'concrete','#98948b'),extra=dress)
    B=stand(m,Z,lod,-2.2,look,cope=TRM,g=g)
    if lod:return
    for u,v,w_,d,h in ((-6.5,-12.2,1.7,1.4,1.0),(-3.4,-14.1,2.4,1.2,.8),(1.7,-10.2,1.4,1.2,.5),(6.5,-7.7,1.2,1.0,.6),(0,-25.2,1.3,1.2,.7)):plant(m,u,v,height(B,u,v)-.03,w_,d,h)
    vents(m,B,((-6,30),(-3,20),(3,12),(4,28),(-7,14),(2,2)))
    for u,v,w_,d,h in ((10.4,27.6,1.6,4.0,2.8),(10.4,17.4,1.7,5.2,2.2)):
        z=g(9.2,v);m.box(u-w_/2-.2,u+w_/2+.2,v-d/2-.2,v+d/2+.2,z-.6,z+.1,'concrete','#9d9a92','d');m.box(u-w_/2,u+w_/2,v-d/2,v+d/2,z+.1,z+h,'metal_panel','#7f8a80','d')
        for i in range(3):y=v-d/2+(i+.5)*d/3;m.box(u+w_/2,u+w_/2+.03,y-d/9,y+d/9,z+.5,z+h-.4,'metal','#5b6360','w')
draw.angle=A
build=turned(draw)
