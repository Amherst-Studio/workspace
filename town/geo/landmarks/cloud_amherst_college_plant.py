"""Central Energy Plant of Amherst College (toa-9009): the boiler house with its tall chimney.

READ (OpenStreetMap; pages about the old Powerhouse, text only): a gas and oil fired plant of the 1960s that replaced the
 steam plant of 1925; engines for heat and power were added in 2006.
MEASURED (2015 public laser scan): the boiler hall 8.2 m high; the south block 6.7 m; a wing on the east that slopes from
 8.1 to 5.2 m with a 10.3 m housing at its north side; a north block 4.8 m and a small one 2.9 m; three boxes and one tank
 (12.1 m) on the hall roof; the round chimney 46 m high beside the hall, about 4.6 m wide below, with a flue at 8.9 m.
MEASURED (record): the outline. The chimney stands just outside it, in the yard between two wings; it is part of the plant.
INFERRED: high windows for the boiler hall; big doors to the yard on the west, where the ground is level.
INVENTED: red-brown brick, grey metal, all windows, doors, louvres and pipes; the chimney's bands and ladder.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_amherst_college_common import *

NAME='cloud_amherst_college_plant';IDS=['toa-9009'];A=.17
SEAT={'toa-9009':-.06}
BRK='#a5684d';BRK2='#97604a';MTL='#9aa3a3';TRM='#55605f';ALU='#8c9494';RF='#6f6d68';LEAF='#4f5f63';CON='#a8a499'
G0={0:[-.31,-.01,.13],1:[.13,.04,-.29,-1.35],2:[-1.35,-.43],3:[-.43,-.04,.19],4:[.19,.21,.24],5:[.24,-.03],6:[-.03,-.05,-.08],7:[-.08,-.01],
 8:[-.01,-.12],9:[-.12,.0],10:[.0,.06],11:[.06,.06],12:[.06,.11],13:[.11,.16],14:[.16,.04],15:[.04,.07,.08,.05],16:[.05,.09,.0],17:[.0,.17],
 18:[.17,.12,.04,.0],19:[.0,-.05],20:[-.05,-.05,-.07,-.1,-.13],21:[-.13,-.16,-.31]}
CU,CV=11.9,2.6                                                    # the chimney

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.06)
    east=Body((5.7,15.48+.2,5.22-.2,18.51+.2),[(-.31,0,9.95)],slot='roof_seam',color='#7d8584',trim=TRM,thick=.26)
    P=lambda n,s_,d,h=.16:(n,s_,d-h+.04,dict(par=h,copeslot='metal'))
    Z=tile(R,[P('tower',(11.2,13.7,14.6,19),10.28),('east',(5.7,16,5,18.6),0,dict(bodies=[east])),P('boiler',(-9,5.8,-6.25,15.48),8.17),P('north',(-14,3.6,10,24),4.75),P('annex',(9,14,18.5,25),2.86,.1)],
        ('south',6.55,dict(par=.16,copeslot='metal')))
    w=dict(frame=ALU,depth=.18);dr=dict(door=True,solid=True,frame=TRM,leaf=LEAF,depth=.2)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None
        if n=='boiler' and L>4:
            k_=max(1,round(L/3.5));B_=bays(L,k_,.5)
            if out:o=[W(x,1.9,1.5,7.1,bars=(2,5),glass=GLASS2,**w) for x in B_]
            elif s=='N':o=[W(x,1.9,5.6,7.2,bars=(2,1),**w) for x in B_]
            if s=='W':x=min(B_,key=lambda t:abs(t-X(4.0)));o=free(o,(x-.6,x+.6,0,4.4))+[roll(x,2.5,.25,3.7,light=1,leaf='#b9beb8'),W(x,1.9,5.0,7.1,bars=(2,1),**w)]
        elif n=='south' and out and L>4:
            k_=max(1,round(L/3.7));o=[W(x,2.0,3.3,5.4,bars=(2,2),**w) for x in bays(L,k_,.4)]
            if s=='W':
                for v,k2 in ((-9.6,1),(-15.8,1),(-22.6,0)):x=X(v);o=free(o,(x-2.0,x+2.0,0,3.9 if k2 else 3.0))+([roll(x,3.2,.0,3.6,light=1,leaf='#b9beb8')] if k2 else [W(x,1.9,.0,2.3,**dr)])
            if s=='S' and L>10 and p0[1]<-20:o+=[W(x,1.4,.9,2.4,bars=(1,1),**w) for x in bays(L,3,1.5)]
            if s=='E' and L>10:x=L/2;o+=[W(x,1.1,.2,2.35,**dr)]
            if s=='S' and p0[1]>-20:x=X(5.2);o+=[W(x,1.9,.2,2.4,**dr)]
        elif n=='north' and out and L>3:
            o=[W(x,1.7,1.1,2.9,bars=(1,1),**w) for x in bays(L,max(1,round(L/3.4)),.4)]
            if s=='W':x=L/2;o=free(o,(x-1.4,x+1.4,0,4))+[W(x,1.9,.12,2.4,**dr)]
        elif n=='east' and L>4:
            if out and s=='E':o=[W(x,1.7,1.4,3.2,bars=(1,1),**w) for x in bays(L,4,.4)]
            elif out and s=='S':o=[W(x,1.7,1.4,3.2,bars=(1,1),**w) for x in bays(L,3,.4)]
        elif n=='annex' and s=='N':o=[W(L/2,1.9,.1,2.3,**dr)]
        elif n=='annex' and s=='E':o=[W(L/2,1.4,1.0,2.1,bars=(1,0),**w)]
        def dress(f,L,o):
            a,e=f.ends;top=at(f.top,L/2);low=at(f.low,L/2)
            if n=='boiler' and out and L>4:
                for i in range(k_+1):                                 # brick piers between the tall windows
                    x=.5+(L-1)*i/k_
                    if a+.3<x<e-.3:bx(f,x-.3,x+.3,0,.16,-1.0,7.5,BRK2,'brick','bd')
                bx(f,a+.004,e-.004,0,.12,7.5,7.72,CON,'concrete')
            elif n=='south' and out:bx(f,a+.004,e-.004,0,.08,5.75,5.95,CON,'concrete')
            elif n=='tower':
                if not lod:louvre(f,L/2,min(1.6,L-.7),8.7,9.8)
            if lod or not out:return
            for d in o:
                if d.get('door') and not d.get('roll'):lamp(f,d['x1']+.45,d['z0']+1.95);bx(f,d['x0']-.3,d['x1']+.3,0,1.0,d['z1']+.15,d['z1']+.26,TRM,'metal','b')
            if n=='south' and s=='N' and L>4:
                for x in bays(L,max(1,round(L/4)),.4):louvre(f,x,1.8,1.4,2.7)
            if n=='south' and s=='E' and L<10 or n=='tower' and s=='N':louvre(f,L/2,1.7,1.6,3.4)
            if n=='south' and s=='E' and L>10:meter(f,1.4,n=3)
            if n=='east' and s=='N' and L>3:louvre(f,L/2,1.8,2.4,3.8)
            if n in('south','north') and L>8:spout(f,L-.3,top-.3,TRM)
            if n=='annex' and s=='W':hood(f,L/2,1.8,w=.4)
        k=dict(east=('metal_panel',MTL),tower=('metal_panel','#7f8888'),north=('brick',BRK2),annex=('block','#a79f92')).get(n,('brick',BRK))
        return dict(color=k[1],slot=k[0],ops=o,base=(max(g(*p0),g(*p1))+.18,'concrete','#98948b'),extra=dress)
    B=stand(m,Z,lod,-2.6,look,cope=TRM,g=g)
    # chimney, 46 m, with its flue
    n=12 if lod else 24;zg=-.5
    m.box(CU-2.6,CU+2.6,CV-2.45,CV+2.55,-1.5,.35,'concrete',CON,'d') if not lod else None
    m.tube((CU,CV,zg),(CU,CV,43.2),2.25,1.5,n=n,slot='brick',color='#b0785c',caps=False);m.tube((CU,CV,43.2),(CU,CV,45.6),1.62,1.6,n=n,slot='brick',color='#8d5a45')
    m.box(5.76,CU-.65,-2.0,-.75,7.3,8.75,'metal_panel','#8d9696','we');m.box(CU-.65,CU+.65,-2.0,CV-1.9,7.3,8.75,'metal_panel','#8d9696','n')
    for u,v,d in ((.7,7.7,2.7),(.7,2.2,2.7),(.7,-3.1,2.9)):m.box(u-1.5,u+1.5,v-d/2,v+d/2,8.0,8.72,'metal_panel','#8a9291','d')
    m.tube((-2.8,8.0,8.0),(-2.8,8.0,12.0),1.35,n=10 if lod else 18,slot='metal',color='#a8adab')
    if lod:return
    for z in (12,20,28,36):r=2.25-.75*(z-zg)/(43.2-zg);m.tube((CU,CV,z),(CU,CV,z+.14),r+.06,r+.06,n=24,slot='metal',color='#5d605e')
    for t in (-.22,.22):m.tube((CU+t,CV-2.35,2.5),(CU+t,CV-1.62,44.6),.03,n=5,slot='metal',color=IRON,caps=False)
    for i in range(60):z=2.8+i*.69;y=CV-2.35+.73*(z-2.5)/42.1;m.box(CU-.22,CU+.22,y-.015,y+.015,z,z+.03,'metal',IRON,'')
    for v in (1.6,3.2):m.box(5.76,8.3,v-.35,v+.35,6.2,6.95,'metal_panel','#8d9696','w');m.box(8.0,8.5,v-.3,v+.3,-.4,6.94,'metal_panel','#8d9696','d')
    for u,v,w_,d,h in ((2.4,-8.4,2.2,2.2,1.6),(-10.6,-9.5,1.4,1.2,.9),(-7.9,-9.6,1.1,1.0,.7),(-5,-9.6,1.1,1.0,.6),(13.6,-9.6,1.4,1.4,.8),(-3.1,-22.3,1.6,1.5,1.1),(-9.8,-24.2,1.8,1.8,1.2)):plant(m,u,v,6.55,w_,d,h)
    for u,v in ((-1.6,12.2),(-.3,11.1),(1.4,10.3)):m.tube((u,v,8.0),(u,v,9.5),.3,n=10,slot='metal',color=METAL)
    for u,v,z in ((-6,-4,8.0),(-6,13,8.0),(-9,20,4.6),(-2,18,4.6),(8,-12,6.5)):m.tube((u,v,z),(u,v,z+.5),.08,n=7,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
