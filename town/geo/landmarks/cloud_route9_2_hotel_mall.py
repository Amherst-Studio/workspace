"""Three-storey hotel by Hampshire Mall, Route 9, Hadley (ma-114338_901842): a long flat-topped building with a sloped roof edge all
round, two wings to the south, raised blocks at both ends and in the middle, two corner towers and a drive-in canopy.

READ (hotel listings, text only): 96 rooms on three floors, an indoor pool and a restaurant; still a hotel in 2026.
MEASURED (2015 public laser scan): roof 11.0 m with sloped edges down to 9.8 m; end blocks 13.05 m; middle block 14.5 m with five
 small gables 4.2 m apart; corner towers with a point at 15.5 m over a lower skirt at 11.4 to 12.7 m; the low front 3.2 m, the low
 back 3.65 m; the canopy, 4.8 m at the edge and 6.0 m at the ridge.
MEASURED (record): the outline, built 2007, three storeys. The outline sits about a metre east of the scan at the east end; walls
 follow the scan there and stay inside the outline.
INFERRED: lobby behind the canopy, pool and restaurant in the low back part, kitchen and laundry doors next to them; rooms
 everywhere else, about 3.9 m wide.
INVENTED: plaster, stone base and all colours, every window and door, air conditioner grilles, canopy columns, roof units, lamps,
 meters, vents, bollards. There is no sign or brand on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_route9_2_hotel_mall';IDS=['ma-114338_901842'];A=13.37
SEAT={'ma-114338_901842':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
STU='#d3c7ab';ST2='#b9a583';BLK='#c4b08c';STN='#8d8577';TR='#e6e1d3';RF='#6b6259';FR='#55524c';LF='#5a4c40'
FL=(.18,3.42,6.46);MG=(-13.2,-9.0,-4.9,-.9,3.1);EG=(-8.9,-4.7,-.5)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.22);H=dict(slot='roof_asphalt',color=RF,trim=TR)
    F=dict(cap=11.02,over=.4,thick=.3,**H)
    roof=[hipped(-40.9,35.05,-7.55,11.05,10.15,.75,sides='WSN',**F),hipped(-22.9,35.05,0,12.05,10.15,.75,sides='WN',**F),hipped(30,38.5,-7.55,5.45,10.15,.75,sides='ESN',**F),
          hipped(-40.0,-22.95,-18.1,-5,10.15,.75,sides='WES',**F),hipped(-29.95,-22.95,-19.35,-5,10.15,.75,sides='WES',**F),
          hipped(20.1,37.4,-18.15,-5,10.15,.75,sides='WES',**F),hipped(20.1,29.2,-19.5,-5,10.15,.75,sides='WES',**F)]
    k=dict(cap=13.05,over=.4,thick=.3,**H)
    wb=[hipped(-41.7,-33.7,-11.0,1.5,12.05,1.2,**k)]+[Body((-42.14,-39.9,v-1.15,v+1.15),[S_(v,13.1,.95),N_(v,13.1,.95)],thick=.2,**H) for v in EG]
    eb=[hipped(29.8,39.1,-11.0,1.5,12.05,1.2,**k)]+[Body((37.2,39.54,v-1.15,v+1.15),[S_(v,13.1,.95),N_(v,13.1,.95)],thick=.2,**H) for v in EG]
    mid=[hipped(-15.2,5.0,3.4,13.0,12.25,1.5,cap=14.5,over=.33,thick=.3,**H)]+[Body((u-1.2,u+1.2,11.0,13.36),[W_(u,13.75,1.),E_(u,13.75,1.)],thick=.2,**H) for u in MG]
    sk=dict(cap=12.75,over=.5,thick=.3,**H)
    nws=hipped(-38.55,-31.95,5.6,11.95,11.9,.95,**sk);nes=hipped(28.45,35.05,5.3,11.55,11.9,.95,**sk)
    nw=pyramid(-35.35,8.7,2.4,0,14.3,.5,thick=.25,**H);ne=pyramid(31.75,8.4,2.4,0,14.45,.5,thick=.25,**H)
    can=[Body((-3.6,6.4,15.95,26.5),[(0,0,4.82)],thick=.55,**H),Body((-1.42,4.42,15.95,26.5),[W_(1.5,6.03,.42),E_(1.5,6.03,.42)],thick=.3,**H)]
    main=[(-40.0,-18.1),(-29.95,-18.1),(-29.95,-19.35),(-22.95,-19.35),(-22.95,-7.55),(20.1,-7.55),(20.1,-19.5),(29.2,-19.5),(29.2,-18.15),(37.4,-18.15),(37.4,-11.0),(38.5,-11.0),
          (38.5,5.45),(35.05,5.45),(35.05,11.5),(30.4,11.5),(30.4,12.05),(-22.9,12.05),(-22.9,11.05),(-40.9,11.05),(-40.9,-11.0),(-40.0,-11.0)]
    Z=tile(R,[('nw',(-37.35,-33.35,6.7,10.7),0,dict(bodies=[nw])),('ne',(29.75,33.75,6.4,10.4),0,dict(bodies=[ne])),('nws',(-39,-31.95,5.6,11.95),0,dict(bodies=[nws])),('nes',(28.45,35.05,5.3,11.55),0,dict(bodies=[nes])),
              ('wb',(-41.7,-33.7,-11.0,1.5),0,dict(bodies=wb)),('eb',(29.8,39.1,-11.0,1.5),0,dict(bodies=eb)),('mid',(-15.2,5.0,3.4,13.0),0,dict(bodies=mid)),('main',main,0,dict(bodies=roof)),
              ('south',[(-13.05,-15.2),(18.5,-15.2),(18.5,-10.72),(20.12,-10.72),(20.12,-7.0),(-13.05,-7.0)],3.6,dict(par=.2)),('north',(-22.95,30.6,11.0,15.75),3.18,dict(par=.2))],('eave',0,dict(open=True,bodies=roof+can)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];nn=nb['name'] if nb else None;X=along(s,p0);o=[];out=nn in(None,'eave');strip=nn in('south','north')
        room=lambda x,f:shop(x,1.7,f+.8,f+2.4,1,0,FR,ac=True)
        big=lambda x,w=2.3,v=2,h=1:shop(x,w,FL[0]+.45,2.75,v,h,FR)
        dr=lambda x,w=1.0,glass=False,**k:door(x,FL[0],w,2.15,LF,FR,glass,**k)
        if n in('nw','ne'):
            return dict(color=ST2,slot='stucco',ops=[shop(L/2+t,.9,13.05,13.85,0,0,FR) for t in (-.7,.7)] if L>2.5 else [])
        if n in('main','wb','eb','nws','nes','mid') and (out or strip) and L>1.9:
            k=max(1,round(L/3.9));B=bays(L,k,.3) if L>3 else [L/2]
            for i,x in enumerate(B):
                for j,f in enumerate(FL):
                    if j==0 and strip:continue
                    if j==0 and out and n=='main' and L>10 and i==k//2:o.append(dr(x,1.1));continue
                    o.append(room(x,f) if L>2.6 else shop(x,1.1,f+.8,f+2.4,0,0,FR))
        elif n=='north' and out:
            if s=='N':
                c=X(1.6);o=[W(c,2.2,FL[0],2.75,door=True,frame=FR,leaf='#4c4a47',depth=.25,sill=False,head=None)]+[shop(c+t,1.1,FL[0]+.06,2.75,0,1,FR) for t in (-1.85,1.85)] if .5<c<L-.5 else []
                o+=[big(x) for x in (X(u) for u in [-20.9+3.45*i for i in range(6)]+[6.6+3.6*i for i in range(7)]) if 1.4<x<L-1.4]
            elif L>1.6:o=[dr(L/2)]
        elif n=='south' and out:
            if s=='S':
                if L>10:o=[big(x,2.4) for x in bays(L,4,.3)]
                elif L>7:o=[dr(1.6),roll(L-2.0,2.2,FL[0],2.6,'#b9b6aa',4),shop(L/2,1.0,1.7,2.6,0,0,FR)]
                else:o=[big(x,1.5,1) for x in bays(L,max(1,round(L/2.8)),.15)] if L>2.4 else []
            elif L>2.4:o=[big(x,1.7,1) for x in bays(L,max(1,round(L/2.8)),.15)]
        o=[v for v in o if v['x0']>.15 and v['x1']<L-.15]
        def dress(f,L,o):
            if lod:return
            if out:
                for v in o:
                    if v.get('door') and v['x1']-v['x0']<2:
                        pack(f,v['x1']+.42,2.4)
                        if nn=='eave':stoop(f,v)
            ptac(f,o,'#a89f8c');cased(f,[v for v in o if v['z0']>3.2 and L>2.6 or n in('north','south')],TR)
            if n in('main','wb','eb','nws','nes','mid') and L>.5:
                if out:band(f,o,3.12,3.3,TR,.06)
                if out or strip:band(f,o,6.16,6.3,TR,.05)
            if n=='main' and out and L>12:
                for x in (.6,L-.6):spout(f,x,9.75,TR)
            if n in('wb','eb') and out and L>9:
                for v in EG:louvre(f,X(v),.6,11.75,12.45)
            if n=='mid' and s=='N':
                for u in MG:louvre(f,X(u),.7,12.05,12.95)
            if n in('nws','nes') and out and L>3:louvre(f,L/2,1.0,10.1,11.0)
            if n in('north','south') and out:band(f,o,3.0,3.14,TR,.05)
            if n=='north' and s=='N':
                for t in (-3.0,3.0):
                    if .3<X(1.6)+t<L-.3:lamp(f,X(1.6)+t,2.2)
            if n=='south' and s=='S' and 7<L<10:
                meter(f,3.2,n=3);gas(f,3.95)
                for t in (-1.4,1.4):bollard(f,L-2.0+t,.8)
        up=n in('wb','eb','nws','nes','mid')
        return dict(color=BLK if up else STU,slot='stucco',ops=o,base=(3.12 if up else .9,'stone',STN),extra=dress)
    B=stand(m,Z,lod,-1.3,look,cope=TR,g=g)
    for u in (-2.85,5.65):
        for v in (17.0,21.3,25.7):
            z=g(u,v);f=Mesh();f.box(-.36,.36,-.36,.36,z-.6,1.15,'stone',STN,'du');f.box(-.4,.4,-.4,.4,1.15,1.26,'concrete',TR,'');f.box(-.24,.24,-.24,.24,1.26,4.28,'stucco',STU,'du');m.add(f,at=(u,v,0))
    if lod:return
    for u,v,w,d in ((-27,4,2.6,1.8),(-19.5,6,2.6,1.8),(11,2,3.0,2.0),(17,6,2.4,1.6),(24.5,-3,2.6,1.8),(-28,-8,2.4,1.6)):unit(m,u,v,11.02,w,d,1.25)
    for u,v in ((-32,-14),(-36,-14),(27,-13),(33,-14),(-10,-2),(-2,-2),(6,-3),(-24,-12),(22,8),(12,8)):fan(m,u,v,11.02,.7,.32)
    pipes(m,((-30,8),(-21,-1),(-6,0),(3,0),(14,-4),(28,-7),(24,-16),(-26,-16)),11.02)
    unit(m,-6,-10.6,3.6,2.4,1.6,1.2);unit(m,10.5,-9.6,3.6,2.0,1.4,1.1);fan(m,14.2,-9.8,3.6);fan(m,-.5,-13.2,3.6);pipes(m,((4,-9),(-9,-12.8)),3.6);hatch(m,-5,8.5,14.5);unit(m,-9.5,8.2,14.5,2.2,1.6,1.1)
draw.angle=A
build=turned(draw)
