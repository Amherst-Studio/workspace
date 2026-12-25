"""Joined buildings west of Stockbridge Hall, UMass Amherst (toa-10799), "Cold Storage Building" in the record.

The name can fit only the low storage part at most: the outline joins a low hall, a two-storey block, a workshop part
 and a bent four-storey building. I found no public page that names or describes them, so nothing here is READ.
MEASURED (2015 public laser scan): a low hall of 31 x 52 m at 3.5 m; a north-west block at 7.6 and 7.95 m with an annex
 at 8.9 and 10.2 m; a south-middle part at 6.3 m, its corner at 9.25 m and 10.75 m; a ramp at 2.3 m; a south-east block
 at 9.1 m; a bent building at 16.55 m with a raised edge at 17.65 m and roof plant to 20.5 m; its end part at 12.85 m
 with a stair house at 16.2 m; ground 5 m lower in the north-west than in the north-east.
MEASURED (record): the outline, which agrees with the scan.
INFERRED: storeys of 3.7 m in the bent building, because its three roof levels are 3.7 m apart.
INVENTED: brick, block and trim and their colours, all windows, doors, docks, canopies, louvres and roof units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_cold_storage';IDS=['toa-10799'];A=13.5
SEAT={IDS[0]:2.29}
BR='#8d5442';BR2='#a0705a';BUFF='#b9ad95';STO='#c2bba9';MP='#7f898c';GR='#8f8d86'
FB=[-2.1,1.65,5.4,9.1,12.85];FN=[-3.3,.35,4.0];FM=[-1.2,2.6,6.3]
BENT=('tall','edge','end','stair','plant','plant2','se')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A),1.0);g=site(IDS[0],R,SEAT[IDS[0]]);cp=(STO,.06,.25);al=(ALU,.06,.2);d=lambda t,c=cp,**k:dict(top=t,cope=c,**k)
    Z=zones(R,[('plant',[(29.6,21.8),(33.2,26.8),(44.3,18.4),(41,14.8)],20.4,d(.1,al)),('plant2',[(33.2,26.8),(44.3,18.4),(46.2,20.5),(43.6,27.4),(36.4,33.2),(30.6,33.4)],17.85,d(.1,al)),
        ('edge',[(60,20),(60,60),(28,60),(33.0,46.5),(31.6,44.9),(40.2,38),(46.4,33),(46.4,28),(43.6,27.4),(46.2,20.5)],17.65,d(.1)),
        ('stair',[(20.2,38.7),(23,36.2),(27.7,40.8),(25.2,44)],16.2,d(.1)),
        ('tall',[(17,-6.6),(60,-6.6),(60,60),(33.2,60),(33,48),(27.2,39.2),(24.6,35.6),(22.6,32.6),(10,20)],16.55,d(.2)),
        ('end',(5,60,24,70),12.85,d(.15)),('se',(17.45,60,-60,-6.6),9.1,d(.15)),
        ('box',(-4.3,-1.5,-36.7,-32.8),10.75,d(.05,al)),('mid2',(-4.3,3.8,-60,-28.6),9.25,d(.1)),
        ('ramp',(-12,-7.38,-60,-34.38),2.3,d(0,(CONC,.05,0),roofslot='concrete',roofc='#a29e94')),('ramp',(-7.38,-4.22,-60,-22),2.3,d(0,(CONC,.05,0),roofslot='concrete',roofc='#a29e94')),
        ('mid',(-4.3,60,-60,-10),6.3,d(.15)),('anx2',(-22.95,-19,26.6,29.8),10.15,d(.1,al)),('anx',(-22.95,-19,29.8,33.4),8.9,d(.05,al)),
        ('nw2',(-37.4,-10,16.86,26.6),7.95,d(.1)),('nw',(-60,-10,16.86,60),7.6,d(.2))],('hall',3.48,d(.12,al)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));o=[];ex=[];r=lambda f,L:[e(f,L) for e in ex]
        c=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);met=[(99,MP,'metal_panel')]
        if n in('plant','plant2','box'):return dict(layers=met,ops=[O(x,2.6,max(low+.4,top-2.2),top-.35,'louv') for x in bays(L,max(1,round(L/3.8)),.3)] if L>3.4 and top-low>1.9 else [])
        if n=='edge' and not out:return dict(layers=met)
        if n=='ramp':
            if out and not lod and L>2 and s in'WS':          # rail
                def rail(f,L):
                    for h in (1.05,.55):f.tube((.05,.12,2.3+h),(L-.05,.12,2.3+h),.028,n=5,slot='metal',color=DK,caps=False)
                    for x in bays(L,max(2,round(L/1.9))):f.tube((x,.12,2.2),(x,.12,3.35),.03,n=5,slot='metal',color=DK,caps=False)
                ex.append(rail)
            return dict(layers=[(99,CONC,'concrete')],ops=[],extra=r)
        bent=n in BENT
        if bent:layers=[(1.55 if c[0]>15 else 1.2,STO,'concrete'),(99,BR,'brick')];FL,U,w,wh=FB,3.5,1.9,(1.0,3.0)
        elif n=='hall':layers=[(-.9,GR,'concrete'),(99,BUFF,'paint')];FL,U,w,wh=[-1.6],4.4,2.4,(1.9,3.9)
        elif n in('nw','nw2','anx','anx2'):layers=[(-2.2,GR,'concrete'),(99,BR2,'brick')];FL,U,w,wh=FN,3.6,1.5,(.95,2.85)
        else:layers=[(.2,GR,'concrete'),(99,BR2,'brick')];FL,U,w,wh=FM,3.9,1.8,(1.0,2.9)
        if n in('anx','anx2'):layers=met
        if L<2.2:return dict(layers=layers)
        doors=[]                                              # (x, width, height, kind, canopy)
        if out:
            if n=='hall' and s=='W' and L>30:doors=[(L*.2,3.4,3.6,'dock',0),(L*.31,3.4,3.6,'dock',0),(L*.42,3.4,3.6,'dock',0),(L*.52,1.1,2.2,'door',0),(L*.86,3.4,3.6,'dock',0)]
            if n=='hall' and s=='S' and L>15:doors=[(L*.3,3.2,3.4,'dock',0),(L*.55,2.0,2.4,'door',1)]
            if n=='hall' and s=='E' and L>15:doors=[(L*.35,2.0,2.4,'door',1),(L*.75,3.0,3.2,'dock',0)]
            if n=='nw' and s=='N' and L>15:doors=[(L*.4,2.0,2.4,'door',1)]
            if n=='nw' and s=='W' and L>15:doors=[(L*.7,1.9,2.4,'door',1)]
            if n=='mid' and s=='N' and L>10:doors=[(L*.3,1.9,2.4,'door',1),(L*.72,3.0,3.2,'dock',0)]
            if n=='mid' and s=='S' and L>8:doors=[(L*.5,3.2,3.4,'dock',0)]
            if n=='se' and s=='E' and L>20:doors=[(L*.35,2.0,2.45,'door',1)]
            if n=='se' and s=='S' and L>10:doors=[(L*.3,3.2,3.4,'dock',0),(L*.7,1.1,2.3,'door',0)]
            if n in('tall','edge') and s=='E' and L>12:doors=[(L*.5,2.9,2.6,'door',1)]
            if n=='edge' and s in'NE' and c[1]>36 and L>15:doors=[(L*.5,2.9,2.6,'door',1)]
            if n=='tall' and s=='W' and L>15:doors=[(L*.45,2.0,2.4,'door',1)]
            if n=='end' and s in'WN' and L>12 and c[0]<16:doors=[(L*.5,2.0,2.4,'door',1)]
        skip=[]
        for x,a,h,k,cn in doors:
            z0=ga(x)+.08;h=min(h,top-.45-z0);o.append(O(x,a,z0,z0+h,k));skip.append((x-a/2-.6,x+a/2+.6,-9,z0+h+.6))
            if k=='dock':
                ex.append(lambda f,L,x=x,a=a,z=z0+h:bx(f,x-a/2-.4,x+a/2+.4,0,1.3,z+.15,z+.32,MP,'metal_panel','b') if z+.4<top else None)
                if not lod:ex.append(lambda f,L,x=x,a=a,z=z0:[bx(f,x+t*(a/2+.22)-.08,x+t*(a/2+.22)+.08,.25,.41,z-.5,z+1.0,'#c9a83a','metal','d') for t in (-1,1)])
            elif cn:ex.append(lambda f,L,x=x,a=a,z0=z0:entry(f,x,a,z0,ga(x),lod,2.0,2.75,MP if not bent else STO,a>1.95))
        fl=[(f+wh[0],f+wh[1]) for f in FL if f+wh[1]+.35<top and f+wh[0]>low+.2]
        if bent and out:                                      # ground storey where the slope is higher than the sill
            z=hi(ga,0,L)+.4;fl=[(max(a,z),q1) if a<4 else (a,q1) for a,q1 in fl if q1-max(a,z)>.85 or a>4]
        if n=='stair':
            if L>3:o.append(O(L/2,1.6,low+.8,top-.6,'cw',mul=.8,zs=(13.5,15)))
        elif bent and n!='se' and L>4:
            k=max(1,round((L-.8)/U));stairx=None
            if out and L>20:stairx=.4+(L-.8)/k*(int(k*.78)+.5);z0=hi(ga,stairx-1.2,stairx+1.2)+.5;o.append(O(stairx,2.2,z0,top-1.0,'cw',mul=1.1,zs=[f for f in FB if f>z0+.5],span=[(f-.4,f+.1) for f in FB if f>z0+1]));skip.append((stairx-1.4,stairx+1.4,-9,99))
            o+=grid(L,fl,U,w,.4,skip,nv=1,zs=(),blind=True)
        else:
            if n=='hall' and s in 'WS':fl=[(1.0,2.5)] if out else []
            o+=grid(L,fl,U,w,.5,skip,nv=2 if n=='hall' else 1,blind=n!='hall')
        if out:o=clear(o,p0,p1,g,.35)
        if not lod and out and L>3:
            if bent:
                for f0 in FB[1:]:
                    if f0<top-1.5 and f0>1.7:ex.append(lambda f,L,h=f0:(setattr(f,'ends',(.12,L-.12)),band(f,h-.12,h+.1,.05,STO,'concrete',o)))
                if n!='se' and L>12:
                    k=round((L-.8)/U);u=(L-.8)/k;ex.append(lambda f,L:[bx(f,.4+u*i-.2,.4+u*i+.2,0,.12,5.5,top-.5,BR,'brick','bd') for i in range(0,k+1,2) if not any(a0-.2<.4+u*i<a1+.2 for a0,a1,_,q1 in skip if q1>50)])
            elif n!='hall' and L>5:ex.append(lambda f,L:band(f,FL[1]+3.45 if n[:2]=='nw' else 2.35,FL[1]+3.65 if n[:2]=='nw' else 2.55,.05,STO,'concrete',o))
            if n=='hall' and L>10:ex.append(lambda f,L:[bx(f,x-.2,x+.2,0,.15,min(ga(x),-1)-1,3.1,BUFF,'paint','bd') for x in [L*i/round(L/8.8) for i in range(1,round(L/8.8))] if not any(a0-.1<x<a1+.1 for a0,a1,_,_ in skip) and not any(q['x0']-.25<x<q['x1']+.25 for q in o)])
            if L>14:ex.append(lambda f,L:[downpipe(f,x,top-.5) for x in (.3,L-.3)])
        return dict(layers=layers,ops=o,extra=r)
    shell(m,Z,lod,-5.6,look,cope=STO,gap=1.0)
    m.box(-28.3,-24.8,-11.7,-8.2,3.48,6.1,'metal_panel',MP,'d');m.box(-16.1,-12.8,-27,-25,3.48,5.15,'metal_panel','#9aa09e','d')
    rtu(m,31,-1,16.55,2.6,1.8,.7,lod);rtu(m,27,-25,9.1,3,2,.7,lod);rtu(m,9,-36.5,6.3,3,1.6,.6,lod)
    if not lod:
        for u,v in ((-26.5,-10),(-14.5,-26)):vent(m,u,v,6.1 if u<-20 else 5.15,.5,.35)
        for u,v,z in ((-30,-25,3.48),(-20,-20,3.48),(-32,5,3.48),(-14,6,3.48),(-22,0,3.48),(-42,24,7.6),(-30,33,7.6),(-30,22,7.95),(8,-20,6.3),(2,-22,6.3),(24,-14,9.1),(22,-34,9.1),(30,8,16.55),(27,14,16.55),(36,40,16.55),(31,38,16.55),(18,48,12.85),(22,51,12.85)):vent(m,u,v,z)
        hatch(m,-12,-10,3.48);hatch(m,26,2,16.55);hatch(m,10,-28,6.3)
        for u,v in ((34,23.4),(37.3,20.8),(40.6,18.3)):m.tube((u,v,20.4),(u,v,20.75),.9,.85,n=12,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
