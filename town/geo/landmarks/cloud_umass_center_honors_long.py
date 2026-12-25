"""Commonwealth Honors College Residential Community, long stepped hall (ma-115183_904681). The record has no name.

READ (UMass and architect pages, text only): seven residence buildings by William Rawn Associates, opened 2013, "step
 down the hillside" round courtyards; large windows and curtain walls. No page gives the wall material or the storeys.
MEASURED (2015 public laser scan): four parts in one line: a south bar at 18.45 m with a 20.8 m plant room; a low
 middle at 12.35 m; an angled bar at 18.62 m; a north tower turned 9.5 degrees with a lopsided roof, level at 33.75 m,
 falling 0.37 m per metre to the east and 1.15 m per metre to the west; a porch roof at 2.55 m along the south bar;
 the ground is 7 m higher at the tower than at the south bar.
MEASURED (record): the outline; the scan stands about 1.5 m east of it, and the outline was kept.
INFERRED: storeys of 3.3 m (six in the south bar, four in the middle, nine in the tower on its low side); the porch is a
 walk under a roof, open on the courtyard side.
INVENTED: brick, zinc and trim colours, all windows and panels, stair glazing, doors, canopies, plant room louvres.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_honors_long';IDS=['ma-115183_904681'];A=7
SEAT={IDS[0]:1.25}
BR='#a06650';BR2='#84503f';STO='#bcb5a5'
FL=[-2.05+3.3*i for i in range(12)]
C,S9=math.cos(math.radians(9.5)),math.sin(math.radians(9.5))
T=lambda a,b:(a*C-b*S9,a*S9+b*C)                     # the tower's own frame
UP=lambda u,v:u*C+v*S9

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A),1.0);g=site(IDS[0],R,SEAT[IDS[0]]);ev=dict(top=0,roofslot='roof_seam',roofc='#b4b8b6',cope=(ZINC,.3,.3))
    t0=23.7;t1=80;fl=dict(top=.35,cope=(ZINC,.08,.25))
    Z=zones(R,[('t1',[T(25.85,t0),T(30.58,t0),T(30.58,t1),T(25.2,t1)],lambda u,v:33.75+1.15*(UP(u,v)-30.58),ev),
        ('t2',[T(30.58,t0),T(33.15,t0),T(33.15,t1),T(30.58,t1)],33.75,ev),
        ('t3',[T(33.15,t0),T(60,t0),T(60,t1),T(33.15,t1)],lambda u,v:33.75-.37*(UP(u,v)-33.15),ev),
        ('porch2',(34,60,20,40),8.9,dict(top=.15)),('mid',[(-10.5,22.6),(-2.2,6),(40,-10),(40,60),(-10.5,60)],18.62,fl),
        ('plant',(-16.4,-10.9,-30.6,-22.4),20.8,dict(top=.1)),('low',(-40,40,-19.75,60),12.35,fl),('low2',(-7.3,40,-28.4,-19.75),12.35,fl),
        ('south',[(-40,-90),(-9.0,-90),(-9.0,-38),(-7.3,-38),(-7.3,-19.75),(-40,-19.75)],18.45,fl)],('porch',2.55,dict(top=.12,cope=(ZINC,.25,.3))))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));X=lambda v:abs(v-p0[1]);doors=[];st=[]
        if n=='plant':return dict(layers=[(99,'#8d9598','metal_panel')],ops=[O(x,2.2,18.95,20.4,'louv') for x in bays(L,max(1,round(L/3)),.3)])
        if n in('porch','porch2'):
            if not out or L<1:return dict(layers=[(99,STO,'stone')])
            if n=='porch':
                k=max(1,round(L/3.6));o=[]
                for i,x in enumerate(bays(L,k,.3)):
                    gz=max(ga(max(0,x-1.5)),ga(min(L,x+1.5)));w=(L-.6)/k-.55
                    if w<.7:continue
                    if L>10 and i==k//2 and 2.2-gz>2.2:o.append(O(x,2.0,gz+.05,min(2.1,gz+2.35),'door'))
                    elif 2.1-gz>1.3:o.append(O(x,w,gz+.3,2.1,'cw',mul=1.05))
                return dict(layers=[(99,STO,'stone')],ops=o)
            f0=ga(L/2);return dict(layers=[(99,STO,'stone')],ops=clear([O(x,L/max(1,round(L/3.5))-.6,f0+.5,f0+2.9,'cw') for x in bays(L,max(1,round(L/3.5)),.1)],p0,p1,g,.2))
        if n=='t2' and out:
            z0=max(hi(ga,L/2-1,L/2+1)+.5,.5);return dict(layers=[(99,ZINC,'metal_panel')],ops=[O(L/2,1.8,z0,top-1.2,'cw',mul=.9,zs=[f for f in FL],span=[(f-.35,f+.1) for f in FL if f>z0+.5])])
        if out and n=='south' and s=='W' and L>20:doors=[(L*.25,ga(L*.25)+.12,2.0)];st=[(L*.62,2.4,-1.2,top-1.4)]
        if out and n=='low' and s=='E' and L>12:doors=[(L*.4,ga(L*.4)+.1,2.2)];st=[(L*.4,4.4,ga(L*.4)+3.7,top-1.3)]
        if out and n=='low' and s=='W' and L>12:doors=[(L*.35,ga(L*.35)+.1,1.9)]
        if out and n=='mid' and s=='N' and L>12:doors=[(L*.5,ga(L*.5)+.1,2.0)];st=[(L*.5,3.4,ga(L*.5)+3.8,top-1.3)]
        if out and n=='t3' and s=='E' and L>12:doors=[(L*.4,ga(L*.4)+.1,2.0)]
        if out and n=='south' and s=='S' and L>8:st=[(L/2,2.6,-.3,top-1.3)]
        return dorm(z,nb,L,p0,p1,low,g,FL,lod,BR,BR2,1.2 if n[0]!='t' else 7.85,STO,unit=3.6,doors=doors,strips=st)
    shell(m,Z,lod,-4.2,look,cope=ZINC,gap=1.0)
    rtu(m,12,22,18.62,3.6,2.2,1.0,lod);rtu(m,-15,-45,18.45,3.4,2.2,.7,lod);rtu(m,-14,2,12.35,3,2,.65,lod)
    if not lod:
        for u,v,z in ((-20,-36,18.45),(-14,-52,18.45),(-19,-60,18.45),(-15,-68,18.45),(-10,12,12.35),(-17,-8,12.35),(-9,-12,12.35),(3,14,18.62),(0,20,18.62),(20,24,18.62)):vent(m,u,v,z)
        hatch(m,-19,-50,18.45);hatch(m,6,20,18.62)
        for k in range(4):
            u,v=T(38,30+k*8);vent(m,u,v,33.75-.37*(38-33.15)-.05,.15,.7)
draw.angle=A
build=turned(draw)
