"""Charter school on Route 9, Hadley (ma-112817_900802): a 1990s sports hall with a tall classroom block behind it.

READ (OpenStreetMap; newspaper reports, text only): the school took over a children's sports hall in 2008; a four-storey
 addition of about 38,000 square feet was put up behind it in 2014-15. No report describes materials or colours.
MEASURED (2015 public laser scan): the flat-roofed addition at 15.4 m with a low edge, stair and plant rooms to 18.6 m, one
 to 18.1 m and a large unit to 16.3-17.8 m; the old hall as two nearly flat halves, 4.8 to 5.1 m on the west and south and
 7.9 to 7.6 m on the north-east; a 5.2 m entrance block on the north; small units on both; a 3.5 m canopy on the west side
 of the addition.
MEASURED (record): the outline, built 1994. The strip 5.4 m wide along the west side of the addition is part of the outline
 but only 0.3 m high in the scan, so it is a paved terrace here and the wall stands behind it.
INFERRED: four storeys of 3.85 m; the door under the west canopy; the old hall is a light steel building with metal walls.
INVENTED: brick, panel and metal colours, all windows and doors, bands, bollards, bike racks, lamps and small vents.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_school';IDS=['ma-112817_900802'];A=7.42
SEAT={'ma-112817_900802':-.23}   # the model keeps the heights of the scan; the game ground here is that much lower
BRK='#955846';PAN='#b9b8b0';PAN2='#7f9199';ALU='#a9aeae';SEAM='#7f8784';MTL='#c2bfb2';BLK='#93897b';TRM='#3f5a63';COP='#8d9191'
G0={0:[-.01,-.03],1:[-.03,-.04,-.07,-.19],2:[-.19,-.19,-.2,-.19,-.19,-.2,-.17,-.16,-.17,-.2,-.19,-.2,-.19],3:[-.19,-.18,-.05,-.06,-.39],4:[-.39,-.37,-.35,-.29,-.23],
 5:[-.23,-.1,-.05,-.02,.01,.01,.01,.03,-.04],6:[-.04,.03,.05],7:[.05,-.05,-.05,-.08],8:[-.08,-.07,-.07,-.07,-.04,0,.02,.05,-.01,-.01,-.03,-.05,-.09,-.02,0],9:[0,-.03,.02,-.01],10:[-.01,-.03],11:[-.03,-.01]}
W0,E0,S0,N0=-31.8,5.28,-39.92,-15.0;FL=(.25,4.1,7.95,11.8);DW=-27.9       # tall block, its floors, its west door
HU,HV=4.45,-8.4                                                          # where the higher hall begins

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.23);k=dict(slot='roof_seam',color=SEAM,trim=TRM,thick=.26)
    lo=Body((-13.61-.25,24.48+.25,-27.85-.25,44.27+.25),[(.0165,0,5.05),(-.019,0,5.27)],**k)
    hi=Body((HU-.2,24.48+.25,HV-.2,44.27+.25),[(-.0165,0,8.04)],**k)
    U=lambda n,a,d,h:(n,a,d,dict(par=h,copeslot='metal'))
    Z=tile(R,[('terrace',(-38,W0,-41,-16),0,dict(void=True)),U('pent',(-14.4,-7.0,-21.9,-18.9),18.5,.1),U('pent',(-20,-9.7,-34.6,-31.0),18.55,.1),U('pent',(-18.1,-13,-31.0,-29),18.0,.1),
        U('tall',(W0,E0,S0-.1,N0),15.38,.24),U('porch',(2,8.6,44.0,48),5.0,.2),('high',(HU,25,HV,45),0,dict(bodies=[hi]))],('low',0,dict(bodies=[lo])))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];ex=[];out=nb is None
        if n=='pent':
            def lv(f,L,o):
                if not lod and L>2.5:
                    for x in bays(L,max(1,round(L/3.6)),.2):louvre(f,x,1.7,16.4,17.6)
            return dict(color='#989b99',slot='metal_panel',extra=lv)
        if n=='tall':
            k=max(1,round((L-1.6)/4.05));w=(L-1.6)/k;X=bays(L,k,.8);ent=None
            if s=='W' and L>15:ent=p0[1]-DW
            gl=[]
            for i,x in enumerate(X):
                mid=ent is not None and abs(x-ent)<w*.55;stair_=not mid and ent is None and i in((0,) if s!='N' else (k-1,))
                for j,z0 in enumerate(FL):
                    if j==0 and mid:o.append(W(x,2.1,FL[0],FL[0]+2.75,door=True,frame=ALU,leaf='#46565c',depth=.3));continue
                    if mid:o.append(W(x,w-.7,z0+.25,z0+3.1,bars=(3,1),frame=ALU,glass=GLASS2,depth=.14,sill=False));continue
                    if stair_:o.append(W(x,1.3,z0+(1.1 if j else 1.0),z0+3.0,bars=(0,2),frame=ALU,depth=.18,sill=False));continue
                    o.append(W(x,w-1.25,z0+.95,z0+2.95,bars=(2,1),frame=ALU,depth=.22,glass=GLASS if (i+j)%3 else GLASS2,sill=False))
            def dress(f,L,o):
                a,e=f.ends;low=at(f.low,L/2)
                for zb in (3.72,7.57,11.42):                        # bands between storeys
                    if zb>low+.2:bx(f,a+.01,e-.01,0,.07,zb,zb+.24,'#c5c0b2' if zb<4 else ALU,'concrete' if zb<4 else 'metal')
                for i,x in enumerate(X):                            # panels under the upper windows
                    for j in (1,2,3):
                        q_=[v for v in o if abs((v['x0']+v['x1'])/2-x)<.1 and FL[j]<v['z0']<FL[j]+3]
                        if q_ and q_[0]['x1']-q_[0]['x0']>2 and FL[j]>low:q(f,q_[0]['x0'],q_[0]['x1'],FL[j]+.12,q_[0]['z0']-.02,.025,PAN2,'metal_panel')
                if lod:return
                for i in range(k+1):                                # slim ribs between the bays
                    x=.8+w*i
                    if .4<x<L-.4 and low<4.2 and not(ent is not None and abs(x-ent)<w*.6):
                        bx(f,x-.2,x+.2,0,.12,4.0,15.1,'#aaa99f','metal_panel','bdu')
                if ent is not None:
                    bx(f,ent-2.2,ent+2.2,0,1.55,3.3,3.5,'#5d676a','metal','b')
                    for t in (-1,1):f.tube((ent+t*1.9,-1.35,.2),(ent+t*1.9,-1.35,3.3),.06,n=8,slot='metal',color='#5d676a',caps=False);lamp(f,ent+t*1.6,2.4)
                if out and s=='S':
                    x=X[-2];bx(f,x-1.6,x+1.6,0,1.2,3.0,3.15,'#5d676a','metal','b')
                if out:downpipe(f,.3,14.9)
            ex.append(dress)
            if s=='S':
                x=X[-2];o=[v for v in o if not(abs((v['x0']+v['x1'])/2-x)<.1 and v['z0']<3)]+[W(x,1.9,FL[0],2.55,door=True,frame=ALU,leaf='#4d5557',depth=.25)]
            def wall2(f,L,o):[e_(f,L,o) for e_ in ex]
            # brick ground floor, panels above: the lower strip is the 'base' of the wall
            return dict(color=PAN,slot='metal_panel',ops=o,base=(3.72,'brick',BRK),extra=wall2)
        if n=='porch':
            if s=='N':o=[W(L/2,3.6,.2,2.6,door=True,frame=ALU,leaf='#46565c',depth=.25),W(L/2,3.6,2.75,4.0,bars=(3,0),frame=ALU,depth=.2)]
            else:o=[W(L/2,1.7,.9,3.0,bars=(1,1),frame=ALU,depth=.2)]
            def pr(f,L,o):
                bx(f,f.ends[0],f.ends[1],0,.1,4.3,4.9,TRM,'metal_panel')
                if s=='N' and not lod:
                    bx(f,-.3,L+.3,0,2.0,4.32,4.5,TRM,'metal','b')
                    for x in (0,L):f.tube((x,-1.8,-.3),(x,-1.8,4.32),.09,n=8,slot='metal',color=TRM,caps=False)
                    for x in (.45,L-.45):lamp(f,x,2.2)
            return dict(color=BRK,slot='brick',ops=o,extra=pr)
        hall=n=='high';top=7.6 if hall else 4.75
        if out and L>5:
            k=max(1,round(L/5.0));X=bays(L,k,.3)
            for i,x in enumerate(X):
                if hall:
                    o.append(W(x,3.0,5.4,6.5,bars=(3,0),frame=ALU,depth=.12))
                    if s=='E' and i%4==1:o.append(W(x,1.9,.2,2.4,door=True,solid=True,frame=TRM,leaf='#55656a',depth=.12))
                    elif s=='E' or s=='N':o.append(W(x,2.2,1.35,2.8,bars=(1,0),frame=ALU,depth=.12))
                elif s=='W' and i in(3,9):o.append(W(x,1.9,.2,2.4,door=True,frame=TRM,leaf='#55656a',depth=.12))
                elif i%6!=5:o.append(W(x,2.4,1.35,2.95,bars=(2,0),frame=ALU,depth=.12))
        def metal(f,L,o):
            if not out:return
            x=f.ends[0]
            for g0,g1 in sorted((v['x0']-.05,v['x1']+.05) for v in o if v['z0']<1.1)+[(f.ends[1],L)]:
                if g0-x>.05:bx(f,x,g0,0,.06,1.1,1.22,'#aaa79c','concrete')
                x=max(x,g1)
            if hall:bx(f,f.ends[0]+.01,f.ends[1]-.01,0,.05,4.55,4.85,TRM,'metal_panel')
            if lod:return
            for v in o:
                if v.get('door'):bx(f,v['x0']-.4,v['x1']+.4,0,1.1,2.75,2.88,TRM,'metal','b');lamp(f,v['x1']+.35,2.0)
            if L>5 and s in'EW':
                for x in bays(L,max(1,round(L/15)),0):downpipe(f,x+2.3,top-.3)
        return dict(color=MTL if not hall else '#cbc8bc',slot='metal_panel',ops=o,base=(1.1,'block',BLK),extra=metal)
    B=stand(m,Z,lod,-.9,look,cope=COP,g=g)
    # paved terrace on the west side of the addition
    m.box(-37.18,W0,S0+.02,-16.58,-.9,.24,'concrete','#a9a498','dr')
    if lod:m.box(-8,-4,-26,-23,15.38,16.6,'metal_panel','#8f9593','d');return
    for v0,v1 in ((-39.6,-30.4),(-25.4,-16.9)):m.box(-37.1,-36.75,v0,v1,.24,.72,'concrete','#b7b2a6','d')
    for v in (-20,-23.4,-33,-36.4):f=Mesh();bench(f,0,.4,.24);m.add(f,at=(-32.2,v,0),yaw=-math.pi/2)
    f=Mesh();bikes(f,0,7,.3,.24);m.add(f,at=(-32.6,-38.9,0),yaw=-math.pi/2+math.pi)
    # plant on the roofs, where the scan has it
    m.box(-8,-4,-26,-23,15.38,16.35,'metal_panel','#8f9593','d');m.box(-5.9,-4.6,-25,-23.2,16.35,17.75,'metal_panel','#9da19f','d');m.tube((-7.1,-24.5,16.35),(-7.1,-24.5,16.75),.62,n=12,slot='metal',color=METAL)
    for u,v,z,w,d,h in ((1.4,-23.9,15.38,1.6,1.4,.55),(1.4,-26.6,15.38,1.3,1.1,.6),(.6,22.8,5.02,1.8,1.6,1.35),(1.0,6.5,5.02,2.0,2.4,1.9),(-1.9,-12.2,5.0,1.8,1.6,.95),(10.6,30.3,7.86,2.2,1.6,1.7),(9.6,7.8,7.86,3.0,1.7,1.5),(10.7,-4.8,7.86,2.4,1.5,1.45),(16.0,-14.8,4.95,1.8,1.5,.9),(15.9,-22.3,4.95,1.8,1.5,.95)):plant(m,u,v,z,w,d,h)
    vents(m,B,((-9,30),(-7,15),(-6,2),(-10,-6),(15,20),(19,36),(20,3)))
    for u,v in ((-27,-20),(-25,-34),(-2,-36),(-22,-27)):m.tube((u,v,15.3),(u,v,15.9),.2,n=8,slot='metal',color=METAL)
    for u in (3.0,5.5,8.0):m.tube((u,50.0,-.4),(u,50.0,.8),.09,n=8,slot='metal',color='#b59b45')
draw.angle=A
build=turned(draw)
