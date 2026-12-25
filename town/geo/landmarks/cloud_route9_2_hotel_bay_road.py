"""Three-storey hotel near Bay Road and Route 9, Hadley (ma-113042_901026): a long hipped wing with three cross gables, a lift tower,
a low lobby and pool building at the east end and a square drive-in canopy set at 45 degrees.

READ (hotel listings, text only): one building with 72 rooms on three floors and an indoor pool; still a hotel in 2026.
MEASURED (2015 public laser scan): ridge 12.45 m, eaves 9.0 m, slope one in two on all sides; three cross gables 11.0 m high, 18.5 m apart;
 the tower, 13.6 m at its eaves and 14.6 m at the point; the canopy, 4.7 m at the edge and 6.4 m at the point; the lobby
 gable 5.8 m; the flat-topped pool building 4.1 m; the flat strip beside the lobby 4.0 m.
MEASURED (record): the outline, built 2003, three storeys.
INFERRED: room bays of 3.7 m, from the spacing of the gables; guest entrance under the canopy; the pool is in the wide low part on
 the east; the walls stand up to a metre inside the roof edges.
INVENTED: plaster, brick and all colours, every window and door, air conditioner grilles, canopy piers, lamps, meters, vents.
 There is no sign or brand on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_hotel_bay_road';IDS=['ma-113042_901026'];A=33.52
SEAT={'ma-113042_901026':-.31}   # the model keeps the heights of the scan; the game ground here is that much lower
STU='#cbbd9f';ST2='#b39c78';BRK='#93614b';TR='#e2ddcf';RF='#5e5c5a';FR='#6a655c';LF='#5b4a3f'
FL=(.32,3.12,5.92);GAB=(-29.4,-10.9,7.6)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.31);H=dict(slot='roof_asphalt',color=RF,trim=TR)
    hipb=Body((-39.6,19.85,-8.15,6.45),[S_(-1.0,12.47,.5),N_(-1.0,12.47,.505),W_(-39.0,9.05,.51),E_(19.3,9.4,.51)],thick=.26,**H)
    gs=[Body((u-3.5,u+3.5,*v),[W_(u,11.02,.6),E_(u,11.02,.6)],thick=.22,**H) for u in GAB for v in ((-8.15,-4.05),(1.85,6.45))]
    se=Body((19.0,23.2,-8.15,-3.1),[S_(-1.0,12.47,.5),N_(-3.6,9.2,.5),E_(22.8,9.2,.5)],thick=.26,**H)
    tw=pyramid(18.8,-2.75,2.4,0,13.5,.45,thick=.24,**H)
    lob=Body([(19.0,-2.6),(25.85,-2.6),(25.85,6.55),(22.75,9.2),(22.2,9.2),(22.2,5.95),(19.0,5.95)],[S_(2.4,5.8,.33),N_(2.4,5.8,.33)],thick=.22,**H)
    pol=Body((19.04,37.05,-10.73,-.48),[W_(19.04,3.55,.5),E_(37.05,3.55,.5),S_(-10.73,3.55,.5),N_(-.48,3.55,.5),(0,0,4.06)],thick=.22,**H)
    can=pyramid(27.45,10.55,3.9,44.2,4.65,.43,thick=.42,**H)
    Z=tile(R,[('tower',(17.0,20.6,-4.55,-.95),0,dict(bodies=[tw])),('main',(-39.0,19.3,-6.96,5.95),0,dict(bodies=[hipb,*gs])),('se',(19.3,22.8,-6.96,-3.6),0,dict(bodies=[se])),
              ('strip',(10.93,22.4,5.95,9.34),3.9,dict(par=.12)),('lobby',[(19.3,-.9),(19.3,-2.3),(25.4,-2.3),(25.4,6.4),(22.4,9.0),(22.4,5.95),(19.3,5.95)],0,dict(bodies=[lob])),
              ('pool',(19.35,36.7,-10.4,-.8),0,dict(bodies=[pol]))],('eave',0,dict(open=True,bodies=[hipb,*gs,se,pol,lob,can])))
    K=[7.6+3.7*k for k in range(-12,4)]
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave');lo=0
        room=lambda x,f:shop(x,1.75,f+.78,f+2.28,1,0,FR,ac=True)
        big=lambda x,w=2.2,v=2,h=1:shop(x,w,FL[0]+.35,3.0,v,h,FR)
        dr=lambda x,w=1.0,glass=False,**k:door(x,FL[0],w,2.15,LF,FR,glass,**k)
        diag=abs(p1[0]-p0[0])>.5 and abs(p1[1]-p0[1])>.5
        if n=='tower':
            if nn in('main','se') and s in 'EWSN':o=[shop(L/2,1.0,11.9,13.0,0,1,FR)] if s in 'EN' else [shop(L/2,1.0,12.1,13.1,0,0,FR)]
            elif nn=='lobby':o=[shop(L/2,1.0,a,a+1.5,0,1,FR) for a in (6.7,9.4,11.9) if L>2]
            return dict(color=ST2,slot='stucco',ops=o,extra=lambda f,L,o:None if lod else cased(f,o,TR))
        if nn=='tower':return dict(color=STU,slot='stucco')
        if n=='main':
            if s in 'NS' and L>3:
                for u in K+([17.7] if s=='S' else []):
                    x=X(u)
                    if not .9<x<L-1.0:continue
                    for j,f in enumerate(FL):
                        if j==0 and nn in('strip',):continue
                        if j==0 and out and ((s=='S' and u in(K[4],)) or (s=='N' and u in(K[7],))):o.append(dr(x,1.1));continue
                        o.append(room(x,f))
            elif s=='W':
                o=[dr(X(-.5),1.1)]+[shop(X(-.5),1.5,f+.5,f+2.2,1,1,FR) for f in FL[1:]]+[room(X(v),f) for v in (-4.6,3.6) for f in FL]
            elif s=='E' and L>1.5:o=[shop(L/2,1.3,f+.7,f+2.25,1,0,FR) for f in FL[1:] if L>2]
        elif n=='se':
            if s in 'SE':o=[shop(L/2,1.6,f+.78,f+2.28,1,0,FR) for f in FL[1:]]
            elif s=='N' and L>1.8:o=[shop(L/2,1.2,f+.78,f+2.1,1,0,FR) for f in FL[1:]]
        elif n=='strip':
            if s=='N':k=4;o=[big(x) for x in bays(L,k,.2)]
            elif s=='W':o=[dr(L/2)]
            elif s=='E' and L>.9:o=[]
        elif n=='lobby':
            if diag:o=[W(L/2,2.0,FL[0],3.05,door=True,frame=FR,leaf='#4c4a47',depth=.25,sill=False,head=None)]+[shop(L/2+t,.7,FL[0]+.05,3.05,0,1,FR) for t in (-1.5,1.5)]
            elif s=='E' and out:o=[big(x,1.9,1) for x in bays(L,max(1,round(L/2.6)),.2)]
        elif n=='pool' and out:
            if s=='S':o=[shop(x,2.3,.95,2.95,2,1,FR) if i!=5 else dr(x,1.8) for i,x in enumerate(bays(L,6,.3))]
            elif s=='E':o=[shop(x,2.3,.95,2.95,2,1,FR) for x in bays(L,3,.3)]
            elif s=='N':o=[shop(x,2.3,.95,2.95,2,1,FR) if i else dr(x,1.0) for i,x in enumerate(bays(L,3,.3))]
            elif s=='W' and L>2.5:o=[dr(L/2)]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod:return
            if out:
                for v in o:
                    if v.get('door'):pack(f,v['x1']+.42,2.35)
                    if v.get('door') and nn=='eave':stoop(f,v)
            ptac(f,o,'#a79d88');cased(f,[v for v in o if v['z0']>2.9 or n!='main'],TR)
            if n=='main':
                low_=max(at(f.low,.1),at(f.low,L/2))
                band(f,o,2.86,3.02,TR,.06) if low_<2.5 else None
                if s in 'NS' and L>3:
                    for u in GAB:                                       # the bays under the gables are a shade darker, with a vent on top
                        x=X(u)
                        if 1.5<x<L-1.5:
                            louvre(f,x,.8,9.35,10.2)
                            for t in (-1.72,1.72):bx(f,x+t-.12,x+t+.12,0,.07,3.03,8.7,ST2,'stucco','bd')
                    for i,u in enumerate(K):
                        x=X(u)+1.85
                        if i%5==1 and .5<x<L-.5 and out:spout(f,x,8.75,TR)
            if n=='main' and s=='S' and L>30:meter(f,X(K[4])+1.7,n=3)
            if n=='main' and s=='N' and out and L>30:gas(f,X(K[7])+1.75)
            if n=='pool':
                band(f,o,3.05,3.18,TR,.05)
                if s=='S':louvre(f,L-.9,.8,1.2,2.2);bollard(f,bays(L,6,.3)[5]-1.4,1.3);bollard(f,bays(L,6,.3)[5]+1.4,1.3)
            if n=='strip' and s=='N':band(f,o,3.25,3.45,TR,.06)
            if diag:lamp(f,.35,2.2);lamp(f,L-.35,2.2)
        up=n in('main','se','tower')
        return dict(color=STU if up or n!='pool' else ST2,slot='stucco',ops=o,base=(2.86 if n=='main' else .95,'brick',BRK),extra=dress)
    B=stand(m,Z,lod,-1.5,look,cope=TR,g=g)
    c,t0=(27.45,10.55),math.radians(44.2)
    P=[(c[0]+3.2*math.sqrt(2)*math.cos(t0+math.pi/4+i*math.pi/2),c[1]+3.2*math.sqrt(2)*math.sin(t0+math.pi/4+i*math.pi/2)) for i in range(4)]
    for u,v in P:
        f=Mesh();z=g(u,v);f.box(-.32,.32,-.32,.32,z-.6,1.25,'brick',BRK,'du');f.box(-.36,.36,-.36,.36,1.25,1.36,'concrete',TR,'')
        f.box(-.22,.22,-.22,.22,1.36,4.24,'stucco',STU,'du');m.add(f,at=(u,v,0),yaw=t0)
    if lod:return
    for u,v in ((-24,-3.0),(-15.6,1.2),(-3.2,-3.2),(2.4,1.0),(12.0,-3.4),(-34,1.2)):vents(m,B,((u,v),),.4,.07)
    for u,v in ((-20.5,1.4),(-6.0,1.4),(11.3,1.4)):fan(m,u,v,height(B,u,v)-.12,.75,.3)
    for u,v in ((30.2,-6.8),(34.0,-3.6)):unit(m,u,v,4.06,2.0,1.4,1.1)
    fan(m,26.0,-8.2,4.06);pipes(m,((24.5,-5.5),(32.6,-8.8)),4.06);m.tube((18.8,-2.75,14.4),(18.8,-2.75,16.2),.03,n=5,slot='metal',color=ALU)
draw.angle=A
build=turned(draw)
