"""Medical office building on Route 9, Hadley (ma-112826_901022). OpenStreetMap marks a veterinary hospital here, which fits.

READ (OpenStreetMap; a local newspaper listing, text only): an animal hospital, enlarged in 1996, about 6,000 square feet.
MEASURED (2015 public laser scan): one large gable roof with its ridge east-west at 8.4 m, half a metre of rise a metre,
 eaves near 4 m on the south; the north slope flattens below 4.4 m and comes down to 2.6 m; an entrance gable to 6.85 m in
 the middle of the south side and two gablets at the eaves; a separate low shed on the north (3.4 to 2.6 m) and a low
 covered link along the east; one deep hole in the north slope, read as a skylight.
MEASURED (record): the outline, one storey, built 1996.
INFERRED: the main door is under the south gable facing the car park; the yard between the shed and the house is open.
INVENTED: siding, stone base, colours, all windows and doors, the porch posts, lamps, fences and vents. Tall trees hide the
 north-east corner of the roof in the scan, so the roof there is a continuation of what is seen beside it.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_route9_common import *

NAME='cloud_downtown_route9_vet';IDS=['ma-112826_901022'];A=28.35
SEAT={'ma-112826_901022':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
SID='#b3ad9c';SID2='#a39c89';ST='#8c877c';RF='#64625e';DG='#3f5048';BR='#7d756a'
G0={0:[-.19,-.21],1:[-.21,-.32,-.45],2:[-.45,-.18],3:[-.18,-.16,-.09],4:[-.09,.02],5:[.02,-.01,-.01,-.02,-.07,-.11],6:[-.11,.09,.03,.14,-.08],
 7:[-.08,-.09,-.09,-.1,-.02,.06],8:[.06,-.03,.03],9:[.03,0],10:[0,.01],11:[.01,-.03],12:[-.03,-.11],13:[-.11,-.19]}
RIDGE=-5.02;EC=.3;F=.32          # F: floor, just above the ground beside the walls

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.22);k=dict(color=RF);U0,U1,V0,V1=-15.97,12.47,-14.06,9.53
    main=Body((U0-.35,U1+.3,V0-.4,V1),[(0,.49,10.97),(0,-.5,6.0)],**k);low=Body((U0-.35,U1+.3,1,V1+.4),[(0,-.267,5.24)],**k)
    ent=gable(EC-3.35,EC+3.35,V0,-7,4.35,6.85,'v',over=.3,end=(.45,0),**k)
    ga=[gable(u-1.25,u+1.25,V0,-10.5,4.15,5.0,'v',over=.15,end=(.42,0),**k) for u in (-11.7,7.2)]
    east=Body((U1-.5,14.76+.3,-.25,7.92),[(-.24,0,6.35)],**k);link=Body((9.93,16.09+.25,7.6,17.11+.2),[(0,-.03,3.38)],**k)
    shed_=Body((-.51-.25,10.3,13.19-.25,18.03+.3),[(0,-.17,5.68)],**k)
    Z=tile(R,[('main',(U0,U1,V0,V1),0,dict(bodies=[main,low,ent,*ga])),('east',(U1,14.76,0,7.92),0,dict(bodies=[east])),('shed',(-.6,9.93,13,18.2),0,dict(bodies=[shed_]))],('link',0,dict(bodies=[link])))
    pair=lambda x,z0=1.2,z1=2.75,w=1.7:W(x,w,z0,z1,bars=(1,1),frame=WHITE,case=WHITE,depth=.1,head=None)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];ex=[]
        if n=='main' and s=='S':
            c=EC-U0;o=[pair(x) for x in (1.9,4.3,6.7,9.3,12.1)]+[pair(x) for x in (20.6,23.2,26.2)]+[W(c-2.3,1.1,1.0,2.6,bars=(0,1),frame=WHITE,case=WHITE,depth=.1),W(c+2.3,1.1,1.0,2.6,bars=(0,1),frame=WHITE,case=WHITE,depth=.1),
              W(c,1.9,F,2.5,door=True,frame=WHITE,leaf=DG,case=WHITE,depth=.16),W(c,1.5,4.55,5.65,bars=(2,1),frame=WHITE,case=WHITE,depth=.1)]
            def front(f,L,o):
                for t in (-1,1):bx(f,c+t*3.0-.16,c+t*3.0+.16,1.15,1.47,0,2.86,WHITE,'wood','bd');bx(f,c+t*3.0-.24,c+t*3.0+.24,1.07,1.55,-.2,.95,ST,'stone','bd')
                bx(f,c-3.3,c+3.3,0,1.6,2.87,3.14,WHITE,'wood','b');bx(f,c-3.4,c+3.4,0,1.72,3.145,3.24,RF,'roof_asphalt','b')
                if lod:return
                bx(f,c-3.2,c+3.2,0,1.9,-.35,F-.02,'#aaa69b','concrete','bd')
                for t in (-1,1):lamp(f,c+t*1.42,2.2)
                bench(f,20.2,.35,.15)
            ex.append(front)
        elif n=='main' and s=='W':                                # x runs from north (V1) to south
            y=V1-RIDGE;o=[pair(x) for x in (2.6,5.6,8.6)]+[pair(17.3),pair(20.3),W(12.6,1.05,F,2.4,door=True,leaf=DG,frame=WHITE,case=WHITE,depth=.12),pair(y-1.1,4.9,6.2,1.4),pair(y+1.1,4.9,6.2,1.4)]
            ex.append(lambda f,L,o:None if lod else (lamp(f,13.5,2.2),bx(f,11.8,13.4,0,1.3,-.4,F-.02,'#aaa69b','concrete','bd')))
        elif n=='main' and s=='E':                                # x runs from south to north
            y=RIDGE-V0;o=[pair(x) for x in (2.2,5.4,8.6,11.8)] if L>12 else [];o+=[pair(y-1.1,4.9,6.2,1.4),pair(y+1.1,4.9,6.2,1.4)] if L>12 else []
        elif n=='main' and s=='N':
            o=[pair(x,1.15,2.2,1.4) for x in (14.6,17.4,20.2,23.4,26.2)]+[W(9.4,1.0,F,2.32,door=True,leaf='#5a5f5c',frame=WHITE,case=WHITE,depth=.1),pair(11.8,1.15,2.2,1.2)]
            def back(f,L,o):
                if lod:return
                lamp(f,8.5,1.9);bx(f,8.3,10.5,0,1.4,-.4,F-.02,'#aaa69b','concrete','bd')
                for x in (16.0,18.9):bx(f,x-.45,x+.45,.25,1.05,0,.8,'#8d918f','metal','d')
            ex.append(back)
        elif n=='east':
            o=[pair(x,1.15,2.35,1.4) for x in (2.0,5.6)] if s=='E' else []
        elif n=='link':
            if L>5 and s=='E':o=[W(x,1.6,1.25,2.3,bars=(1,0),frame=WHITE,case=WHITE,depth=.1) for x in (1.7,4.6,7.4)]
            if s=='W' and L>2:o=[W(L/2,1.0,F,2.35,door=True,leaf='#5a5f5c',frame=WHITE,case=WHITE,depth=.1)]
        elif n=='shed':
            if s=='S':o=[W(x,1.0,F,2.35,door=True,leaf='#6a6f69',frame=WHITE,case=WHITE,depth=.1) for x in (1.3,4.3,7.6)]+[pair(2.8,1.3,2.3,.9),pair(5.95,1.3,2.3,.9)]
            elif s=='N':o=[pair(x,1.2,2.0,1.0) for x in (2,5,8)]
        def trims(f,L,o):
            if not lod:trimmed(f,L,o,WHITE,.8)
            if n=='main' and s in'EW' and L>12:                   # band where the gable starts, shingled above
                a=6.3 if s=='W' else .3;bx(f,a,a+16.6 if s=='W' else L-.15,0,.05,4.0,4.2,WHITE,'wood')
        ex.append(trims)
        return dict(color=SID,slot=CLAP,ops=o,base=(.75,'stone',ST),extra=lambda f,L,o:[e(f,L,o) for e in ex])
    B=stand(m,Z,lod,-1.0,look,g=g)
    # a skylight where the scan sees a hole
    u,v=-5.5,6.6;z=height(B,u,v)
    m.box(u-.95,u+.95,v-.95,v+.95,z-.1,z+.34,'glass','#34444d','d')
    if not lod:m.box(u-1.03,u+1.03,v-1.03,v+1.03,z-.35,z+.26,'metal','#54575a','d')
    if lod:return
    vents(m,B,((-10,-1),(-3,-8.5),(6,-1.5),(3,1),(9,-9)));m.box(-15.2,9.0+3.2,RIDGE-.12,RIDGE+.12,8.44,8.56,'roof_asphalt',shade(RF,.85),'d')
    plant(m,3.2,16.0,height(B,3.2,16.0)-.1,1.4,1.0,.6)
    # wire runs in the yard between house and shed
    for u in (1.2,4.2,7.2,9.6):
        for v in (11.0,13.0):m.tube((u,v,-.5),(u,v,1.7),.03,n=5,slot='metal',color='#8b908e',caps=False)
        for h in (.1,.9,1.68):m.tube((u,11.0,h),(u,13.0,h),.02,n=4,slot='metal',color='#8b908e',caps=False)
draw.angle=A
build=turned(draw)
