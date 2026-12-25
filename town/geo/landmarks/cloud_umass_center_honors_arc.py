"""Commonwealth Honors College Residential Community, curved hall with a low round-lit building (ma-115134_904712).

READ (UMass and architect pages, text only): seven residence buildings by William Rawn Associates, opened 2013, on a
 hillside; the complex also holds nine classrooms, offices, lounges and a cafe that is open day and night. No page gives
 the wall material or the storeys. The position fits this complex; the use of this part was not found.
MEASURED (2015 public laser scan): a long gently curved bar whose roof climbs steadily from 17.2 m in the west to 25.9 m
 in the east (0.1675 m per metre), then a flat 24.35 m roof behind a 25.9 m parapet on a pointed east end; a low 8.43 m
 building to the south-west with a solid oval drum to 12.05 m (19.4 x 12.2 m) and an open oval ring to 11.9 m
 (10.6 x 7.6 m) round a skylight; a row of slats at roof height along its east side, 3 m deep.
MEASURED (record): the outline. The curve is drawn there with straight pieces, 1 to 3 m outside the scan on the north.
INFERRED: level storeys of 3.3 m that end one by one under the climbing roof; the low part is the cafe or a hall, with
 tall glass; the slats are a sunshade on posts; doors at the low building and on the uphill side.
INVENTED: brick, zinc and stone colours, all windows and panels, glazing pattern, doors, canopies, roof vents.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_honors_arc';IDS=['ma-115134_904712'];A=33
SEAT={IDS[0]:1.47}
BR='#94614c';BR2='#7b4a3c';STO='#bdb6a6'
FL=[-1.75+3.3*i for i in range(8)]

def oval(cu,cv,a,b,deg,n=28):
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    return [(cu+a*math.cos(t)*c-b*math.sin(t)*s,cv+a*math.cos(t)*s+b*math.sin(t)*c) for t in (2*math.pi*i/n for i in range(n))]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=site(IDS[0],R,SEAT[IDS[0]])
    D=oval(-14.95,-8.98,9.75,6.15,14.8,14 if lod else 28);K=oval(-6.95,-21.01,5.3,3.8,-5.9,12 if lod else 26)
    Z=zones(R,[('head',(26.6,60,-10,40),24.35,dict(topz=25.9,cope=(ZINC,.1,.3))),
        ('bar',[(-40,1.75),(-7.05,1.75),(-7.0,-.4),(26.6,-.4),(26.6,40),(-40,40)],lambda u,v:21.5+.1675*u,dict(top=0,roofslot='roof_seam',roofc='#b2b6b4',cope=(ZINC,.25,.3),chunk=6.8)),
        ('drum',D,12.05,dict(top=.0,roofc='#8d9190',cope=(ZINC,.08,.25)))],('low',8.43,dict(top=.1)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;X=lambda u:abs(u-p0[0])
        if n=='drum':
            return dict(layers=[(8.75,ZINC,'metal_panel'),(99,'#8b9498','metal_panel')],ops=[O(L/2,L-.3,9.4,11.45,'win',nv=0,sill=False,frame=ZINC,depth=.1)])
        if n=='low':
            o=[];ex=[];zf=round(max(ga(L*.2),ga(L*.5),ga(L*.8)),1)+.12
            if L<1.5:return dict(layers=[(99,STO,'stone')])
            k=max(1,round((L-.8)/4.2));w=(L-.8)/k;dr=k//2 if 11.6<L<13 or L>25 else -1
            for i,x in enumerate(bays(L,k,.4)):
                gz=ga(x);z0=max(gz+.5,ga(max(0,x-w/2))+.35,ga(min(L,x+w/2))+.35)
                if gz<-.6:                                    # the hill drops here: a lower storey shows
                    if z0+1.9<1.2:o.append(O(x,w-.9,max(z0,-1.7),1.0,'cw',mul=1.1))
                    z0=max(z0,2.2)
                if i==dr:
                    zd=gz+.1;o.append(O(x,2.1,zd,zd+2.4,'door'));ex.append(lambda f,L,x=x,zd=zd,gz=gz:entry(f,x,2.1,zd,gz,lod,2.4,2.75,ZINC))
                    if zd+3.3<6.4:o.append(O(x,w-.7,zd+3.3,7.5,'cw',mul=1.2))
                    continue
                if z0<6:o.append(O(x,w-.7,z0,7.5,'cw',mul=1.2,zs=(z0+2.4,),span=[(1.35,1.75)] if z0<1 else ()))
            if not lod:ex.append(lambda f,L:band(f,7.75,7.95,.08,ZINC,'metal_panel'))
            return dict(layers=[(99,STO,'stone')],ops=o,extra=lambda f,L:[e(f,L) for e in ex],cope=(ZINC,.12,.3))
        doors=[];st=[];top=min(ztop(z,p0),ztop(z,p1))
        if out and n=='bar' and s=='S' and abs((p0[0]+p1[0])/2-9)<3.5 and L>5:doors=[(L/2,ga(L/2)+.1,2.0)]
        if out and n=='bar' and s=='N' and abs((p0[0]+p1[0])/2+9.5)<3.4 and L>5:doors=[(L*.5,ga(L*.5)+.1,2.0)]
        if out and s in'EW' and L>6:st=[(L/2,2.6,max(hi(ga,L/2-1.4,L/2+1.4)+.5,-1.2),top-1.5)]
        if out and s=='N' and abs((p0[0]+p1[0])/2-24)<2.6 and L>4:st=[(L/2,2.4,hi(ga,L/2-1.3,L/2+1.3)+.6,top-1.5)]
        return dorm(z,nb,L,p0,p1,low,g,FL,lod,BR,BR2,1.5,STO,doors=doors,strips=st)
    shell(m,Z,lod,-4.2,look,cope=ZINC,gap=1.0)
    # open ring round the skylight, and the glass under it
    P=K
    for a,c in zip(P,P[1:]+P[:1]):
        m.poly([(*a,8.4),(*c,8.4),(*c,11.9),(*a,11.9)],'metal_panel',ZINC)
        ia,ic=[(-6.95+(x+6.95)*.94,-21.01+(y+21.01)*.91) for x,y in (a,c)]
        m.poly([(*ic,8.4),(*ia,8.4),(*ia,11.9),(*ic,11.9)],'metal_panel','#8f989b');m.poly([(*a,11.9),(*c,11.9),(*ic,11.9),(*ia,11.9)],'metal_panel',ZINC)
    if lod:m.box(2.6,6.0,-28.0,-1.6,8.2,8.5,'metal_panel',ZINC,'')
    else:
        for u in (-9.0,-6.9,-4.8):
            m.box(u-.85,u+.85,-22.6,-19.5,8.4,8.85,'metal_panel',DK,'du');m.poly([(u-.85,-22.6,8.85),(u+.85,-22.6,8.85),(u+.85,-19.5,9.25),(u-.85,-19.5,9.25)],'glass','#54707a')
            m.poly([(u+.85,-19.5,8.85),(u-.85,-19.5,8.85),(u-.85,-19.5,9.25),(u+.85,-19.5,9.25)],'metal_panel',DK)
        for v in range(24):m.box(2.72,6.1,-27.3+v*1.1,-27.12+v*1.1,8.15,8.42,'metal_panel',ALU,'')
        for u in (4.2,6.0):m.box(u-.09,u+.09,-28,-1.7,7.9,8.14,'metal_panel',ZINC,'')
        for i in range(6):
            v=-27.6+i*5.1;m.tube((6.0,v,g(2.7,v)-1),(6.0,v,7.9),.09,n=7,slot='metal',color=DK,caps=False)
        for u,v,s in ((-25,-14,1),(-20,-20,1),(-2,-8,1),(-22,-1,1)):vent(m,u,v,8.43)
        for u,v in ((34,5),(41,7),(46,5),(38,1)):vent(m,u,v,24.35)
        for u in range(-24,24,8):vent(m,u,10.5,21.45+.1675*u,.14,.7)
        hatch(m,33,9,24.35)
    rtu(m,-19,-24,8.43,3.2,2,.7,lod);rtu(m,44,3.5,24.35,3,2,.7,lod)
draw.angle=A
build=turned(draw)
