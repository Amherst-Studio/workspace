"""Commonwealth Honors College Residential Community, west hall (ma-115108_904624). The record has no name.

READ (UMass and architect pages, text only): seven residence buildings by William Rawn Associates, opened 2013, set round
 courtyards and stepping down the hillside; large windows and curtain walls; light-coloured roofs. No page gives the
 wall material or the storeys. The position fits this complex; which of its halls this is was not found.
MEASURED (2015 public laser scan): two long wings with lopsided roofs, a long gentle side (0.375 m per metre) outward and
 a steep side (about 1.1 m per metre) to the court, level at the top: west wing 18.4 m, east wing 22.05 m; a flat 14.4 m
 link between them; the ground stands 3.6 m higher along the east wing than in the court.
MEASURED (record): the outline. The scan stands about 1.5 m south and 1.5 m east of it; the outline was kept.
INFERRED: storeys of 3.3 m: four in the west wing and link, five in the east wing; doors on the court and at both levels.
INVENTED: brick, zinc and trim colours, all windows and their panels, stair glazing, doors, canopies and roof vents.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_honors_west';IDS=['ma-115108_904624'];A=17
SEAT={IDS[0]:-1.0}           # the scan's zero lies 1.0 m under the game's ground here
BR='#9b5a47';BR2='#83493a';STO='#b9b3a4';ROOF='#b4b8b6'
FL=[.2+3.3*i for i in range(6)]

def draw(m,b,lod,pieces):
    r=uv(b['ring'],A);R=square(r);g=site(IDS[0],R,SEAT[IDS[0]])
    ev=dict(top=0,roofslot='roof_seam',roofc=ROOF,cope=(ZINC,.32,.3))
    Z=zones(R,[('w1',(-40,-17.62,-30,40),lambda u,v:15.07+.375*(u+26.5),ev),('w2',(-17.62,-15,-30,40),18.4,ev),
        ('w3',(-15,-11.55,-30,40),lambda u,v:18.4-1.05*(u+15),ev),
        ('e1',[(10.05,-30),(15.26,-30),(15.26,40),(9.5,40)],lambda u,v:22.05+1.12*(u-15.26),ev),('e2',(15.26,17.85,-30,40),22.05,ev),
        ('e3',(17.85,40,-30,40),lambda u,v:22.05-.375*(u-17.85),ev)],('link',14.35,dict(top=.35)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);ex=[];o=[];top=min(ztop(z,p0),ztop(z,p1));out=nb is None
        lay_=[(3.45,BR2,'brick'),(99,BR,'brick')];fl=[f for f in FL if f+2.9<top and f>low-.1]
        rows=[(f+.75,f+2.6) for f in fl];X=lambda u=None,v=None:abs((u-p0[0]) if u is not None else (v-p0[1]))
        win=dict(w=1.55,unit=3.35,nv=1,zs=(),blind=True)
        if n in('w2','e2') and out:                          # glazed stair in the end wall, up to the ridge
            o.append(O(L/2,1.7,max(.3,ga(L/2)+.4),top-1.1,'cw',mul=.85,zs=[f for f in FL[1:]],span=[(f-.35,f+.1) for f in FL[1:]]))
            return dict(layers=[(99,ZINC,'metal_panel')],ops=o)
        if n=='link':
            skip=[];mid=L/2;dz=.12
            if out and L>8:
                w=4.6;skip=[(mid-w/2-.3,mid+w/2+.3,-9,99)]
                o+=[O(mid,2.1,dz,2.75,'door'),O(mid,w,3.55,13.4,'cw',mul=1.15,zs=[f+2.6 for f in FL[1:4]],span=[(f-.4,f+.15) for f in FL[2:4]])]
                ex.append(lambda f,L:entry(f,mid,2.1,dz,ga(mid),lod,2.8,2.75,ZINC))
            o+=grid(L,rows,skip=skip,**win)
            for w in list(o):
                if w['kind']=='win' and not lod:o.append(dict(x0=w['x1']+.02,x1=w['x1']+.62,z0=w['z0'],z1=w['z1'],kind='panel',color=ZINC))
        else:
            dd=[]
            if out and L>20 and n=='w1':dd=[(L*.5,.05)]
            if out and L>20 and n=='e3':dd=[(L*.55,3.75)]
            if out and s=='W' and n=='e1' and L>8:dd=[(L*.3,.1)]
            skip=[(x-1.75,x+1.75,-9,z+3.0) for x,z in dd]
            for x,z0 in dd:
                o.append(O(x,1.9,z0,z0+2.4,'door'));ex.append(lambda f,L,x=x,z0=z0:entry(f,x,1.9,z0,ga(x),lod,2.2,2.7,ZINC,False))
            o+=grid(L,rows,skip=skip,**win)
            for w in list(o):                                # narrow zinc panel beside each window, side changes by floor
                if w['kind']=='win' and L>10 and not lod:
                    e=round(w['z0']/3.3)%2;x=w['x1']+.02 if e else w['x0']-.62;o.append(dict(x0=x,x1=x+.6,z0=w['z0'],z1=w['z1'],kind='panel',color=ZINC))
        if out:o=clear(o,p0,p1,g,.35)
        dr=[w for w in o if w.get('door')]
        if out and L>1 and not lod:ex.append(lambda f,L:band(f,3.38,3.56,.05,STO,'concrete',[w for w in o if w['z0']<3.6 and w['z1']>3.3]))
        if out and not lod and L>20:ex.append(lambda f,L:[downpipe(f,x,top-.6) for x in (.35,L-.35)])
        return dict(layers=lay_,ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-2.6,look,cope=ZINC,gap=1.0)
    rtu(m,-1,-5.5,14.35,4,2.4,.7,lod)
    if not lod:
        for u,v in ((-7,-13),(-4,-3),(4,-12),(7,-4),(6,-9)):vent(m,u,v,14.35)
        hatch(m,2,-13.5,14.35)
        for k in range(5):
            v=-15+k*8;vent(m,-19.5,v,17.6,.14,.7);vent(m,20.5,v+4,21.0,.14,.7)
draw.angle=A
build=turned(draw)
