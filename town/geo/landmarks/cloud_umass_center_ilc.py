"""Integrative Learning Center, UMass Amherst (ma-115524_904999). The record has no name.

READ (state and campus pages, text only): opened 2014, about 173,000 square feet; classrooms, auditoriums, film studios
 and the departments of Communication, Journalism, Linguistics and Film; beside the Campus Center and Student Union,
 with a quad to the south. The size, the place and the L plan fit this footprint. No page gives the wall materials.
MEASURED (2015 public laser scan): a west wing at 15.2 m; an upper storey at 20.45 m over the crossing and the east bar
 with a parapet at 20.9 m; lower strips at 15.0 m along the south and north of the east bar; an 18.9 m room in the
 south-west; a thin roof at 10.5 to 11 m that runs outside the south, east and courtyard walls; roof plant to 22.2 m;
 ground 3.5 m below the floor on the pond side and 1 to 3 m above it on the south and east.
MEASURED (record): the outline; the scan stands about 4 m east and 3 m south of it, and the outline was kept.
INFERRED: storeys at -3.55, 1.1, 5.8, 10.5 and 15.2 m, from the roof levels and the ground; the thin roof is a canopy.
INVENTED: brick, stone and metal with their colours, the division of glass and wall, windows, doors, canopy posts,
 fins and louvres. The canopy is drawn 2 m deep; the scan shows 2 to 4 m.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_ilc';IDS=['ma-115524_904999'];A=5
SEAT={IDS[0]:2.33}
BR='#99604a';STO='#c3bba8';MP='#7c868a';MP2='#a7adac'
FL=[-3.55,1.1,5.8,10.5]

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A),1.0);g=site(IDS[0],R,SEAT[IDS[0]]);cp=(ALU,.08,.25)
    Z=zones(R,[('up',[(-10.3,-20.6),(60,-18.8),(60,1.7),(4.9,.3),(4.9,7.5),(3,23.6),(0,23.2),(-14.6,19.9),(-11.9,5),(-10.3,-12)],20.45,dict(top=.45,cope=cp)),
        ('room',(-10.3,-3.6,-29.1,-19),18.9,dict(top=.5,cope=cp)),('strip',(-10.3,60,-60,-18),15.0,dict(top=.45,cope=cp)),
        ('strip2',(4.9,60,.3,20),15.0,dict(top=.45,cope=cp))],('wing',15.2,dict(top=.25,cope=cp)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));o=[];ex=[]
        r=lambda f,L:[e(f,L) for e in ex]
        if n=='room':return dict(layers=[(99,MP2,'metal_panel')],ops=[O(x,2.2,16.3,18.3,'louv') for x in bays(L,max(1,round(L/3.6)),.4)] if s in'SE' else [])
        layers=[(1.0,STO,'stone'),(5.7,STO if s!='W' else BR,'stone' if s!='W' else 'brick'),(15.35,BR,'brick'),(99,MP,'metal_panel')]
        court=out and n in('wing','up') and s=='E' and p0[0]<5          # the wall on the inner court
        if L<3.2 and not (n=='up' and L>2):return dict(layers=layers)
        k=max(1,round((L-.6)/4.3));w=(L-.6)/k;B=bays(L,k,.3);dr=[]
        def level(x):return hi(ga,max(0,x-w/2),min(L,x+w/2)) if out else -9
        # doors: south front, courtyard, pond side, east end
        if out and n=='strip' and s=='S' and L>30:dr=[int(k*.3),int(k*.3)+1,int(k*.8)]
        if out and n=='strip2' and s=='N' and L>20:dr=[k-2]
        if court and L>12:dr=[k//2]
        if out and n=='wing' and s=='W' and L>20:dr=[int(k*.35)]
        if out and s=='E' and n=='up' and p0[0]>30 and L>8:dr=[k//2]
        for i,x in enumerate(B):
            gz=level(x);glass=(s=='S' and n=='strip' and i%7 not in(2,)) or court or (n=='strip2' and i%5 in(1,2,3))
            if i in dr:
                a=ga(x)+.08;o.append(O(x,2.9,a,a+2.75,'door'))
                if s=='W':ex.append(lambda f,L,x=x,a=a:entry(f,x,2.9,a,ga(x),lod,2.2,2.9,ALU))
                else:ex.append(lambda f,L,x=x,a=a:bx(f,x-2,x+2,0,1.5,a+2.9,a+3.1,ALU,'metal_panel','b'))
                if 5.3-(a+3.3)>.8:o.append(O(x,w-.7,a+3.3,5.3,'cw',mul=1.4))
            for j,f0 in enumerate(FL):
                if f0+4.2>top or f0+4.4<low:continue
                z0,z1=f0+.95,f0+3.75
                if f0<5 and out:
                    if i in dr and f0+4.4>ga(x):continue
                    if f0>0:                                  # ground storey: tall glass on the public sides
                        if s!='W':
                            z0=max(gz+.35,1.45)
                            if 5.25-z0>1.2:o.append(O(x,w-.7 if glass else 2.3,z0,5.25,'cw',mul=1.35,zs=(4.2,)))
                            continue
                    elif gz>z0-.35:
                        if z1-gz>1.6:z0=gz+.35
                        else:continue
                if not out and z0<low+.3:continue
                if glass and f0>5:o.append(O(x,w-.7,f0+.35,f0+4.1,'cw',mul=1.35,zs=(f0+1.1,f0+3.2)))
                elif s=='W' and i%6==3 and f0>0:o.append(O(x,w-1.0,f0+.4,f0+4.1,'cw',mul=1.2,zs=(f0+1.1,f0+3.2),glass=GLS[1]))
                else:
                    sh=.35 if (i+j)%2 else -.35;o.append(O(x+sh,2.2,z0,z1,'win',nv=1,zs=(z0+.75,),blind=True))
                    if not lod:ex.append(lambda f,L,x=x-sh*3.9,z0=z0,z1=z1:q(f,x-.25,x+.25,z0,z1,.015,MP,'metal_panel'))
            if n=='up' and L>3:                              # top storey: long windows in metal
                if s in'SEN' or i%2==0:o.append(O(x,w-.75,16.2 if s!='S' else 16.5,19.5,'cw',mul=1.35,zs=(18.6,)))
        if L>5 and not lod:
            if out:
                for h in (5.62,10.3):
                    if h<top-1 and not(court and h>9):ex.append(lambda f,L,h=h:band(f,h,h+.18,.05,STO,'stone',o))
                if n=='strip' and s=='S':ex.append(lambda f,L:fins(f,[x+w/2 for i,x in enumerate(B[:-1])],5.85,10.2,.35,.12,MP2))
            if n=='up' and not court:ex.append(lambda f,L:fins(f,[.3+w*i for i in range(1,k)],15.7 if not out else 15.5,20.2,.18,.1,MP2))
        # the thin roof at 10.5 m along the public walls
        if out and L>5 and ((s=='S' and n=='strip') or court or (s=='E' and p0[0]>30)):
            d=2.0
            ex.append(lambda f,L:bx(f,.0,L,0,d,10.42,10.72,MP2,'metal_panel','b'))
            if not lod:
                ex.append(lambda f,L:[f.tube((x,-d+.3,ga(x)-.5),(x,-d+.3,10.42),.13,n=8,slot='metal',color=MP2,caps=False) for x in [.3+w*i for i in range(1,k,2)]])
        return dict(layers=layers,ops=clear(o,p0,p1,g,.05) if out else o,extra=r)
    shell(m,Z,lod,-4.6,look,cope=ALU,gap=1.0)
    T=lambda x0,x1,y0,y1,z0,z1,c=MP2:m.box(x0,x1,y0,y1,z0,z1,'metal_panel',c,'d')
    T(-10.1,-5.4,-11.9,-4.9,20.45,22.05);T(-24,-17.8,13.1,17.4,15.2,17.1);T(-20,-17.8,20.4,23,15.2,16.2);T(4.8,6.2,-12,-9.6,20.45,21.8)
    if not lod:
        for v in (-10,-7):m.tube((-7.7,v,22.05),(-7.7,v,22.4),1.0,.9,n=12,slot='metal',color=METAL)
        for v in (-10.6,-8.4,-6.2):m.box(-10.14,-10.1,v-.8,v+.8,20.75,21.7,'metal','#5d6263','bdu')
        rtu(m,-16.5,10,15.2,2.6,2,1.1);rtu(m,20,-25.5,15.0,3,2,1.1);rtu(m,32,3.2,15.0,2.4,1.6,1.0);rtu(m,25,-10,20.45,3,2,1.0)
        for u,v,z in ((-25,30,15.2),(-20,34,15.2),(-15,30,15.2),(-24,-2,15.2),(-18,-15,15.2),(-15,-26,15.2),(8,-16,20.45),(16,-6,20.45),(30,-14,20.45),(38,-8,20.45),(-4,14,20.45),(40,-26,15.0)):vent(m,u,v,z)
        hatch(m,12,-12,20.45);hatch(m,-28,22,15.2)
draw.angle=A
build=turned(draw)
