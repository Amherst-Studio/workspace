"""John Francis Kennedy Champions Center, UMass Amherst (ma-114966_904720). The record has no name.

READ (UMass, architect and builder pages, text only): basketball practice building by JCJ Architecture, opened 2015,
 about 55,000 square feet; "combines Portuguese limestone, brick and curtain wall glazing"; set into the slope with
 entrances at the upper and lower campus levels; two identical practice courts, team rooms and offices; an entry foyer
 with a lounge and balcony looks over the courts; an enclosed walkway joins it to the Mullins Center. The size, the two
 levels and the place beside the Mullins Center fit this footprint.
MEASURED (2015 public laser scan): the court roof, 61 x 37 m, falling evenly from 13.5 m on the south to 12.8 m on the
 north behind a level 13.9 m parapet; a 10.2 m front bar on the south; a 9.85 m strip on the east; north rooms at 10.1 m
 and 9.45 m with a 7.5 m slot between; a walled yard in the north-west corner (floor 5.2 m, walls 10.35 m) with a 10.1 m
 machine in it; a level terrace at 5.0 m in the south-east; a 5.3 m high walkway leaving to the north.
MEASURED (record): the outline, about 1.5 m north and east of the scan; the outline was kept.
INFERRED: lower floor at 0, upper floor at 5 m; main door on the terrace, lower door on the south front; limestone on the
 front bar, brick on the courts and back; high windows for the courts.
INVENTED: the division of glass and stone, all window places, colours, canopies, doors, dock, louvres, roof units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_champions';IDS=['ma-114966_904720'];A=17
SEAT={IDS[0]:-.96}
BR='#8f5342';BR2='#7a4538';LS='#cdc3ab';LS2='#bfb49b';MP='#8c9294'
U=5.05

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=site(IDS[0],R,SEAT[IDS[0]]);cp=(ALU,.08,.28)
    Z=zones(R,[('ter',(32.25,60,-60,-21.4),5.0,dict(top=0,cope=(LS2,.05,.25),roofc='#a9a599',roofslot='concrete')),
        ('gym',[(-32.3,-17.6),(29.0,-17.6),(29.0,19.4),(-60,19.4),(-60,-11),(-32.3,-11)],lambda u,v:13.14-.0209*v,dict(topz=13.9,cope=cp,roofc='#8d9090')),
        ('front',(-60,60,-60,-10.9),10.15,dict(top=.25,cope=cp)),('east',(29.0,60,-20,19.4),9.85,dict(top=.4,cope=cp)),
        ('yard',(-60,-23.4,19.4,60),5.2,dict(topz=10.35,cope=cp,roofslot='concrete',roofc='#8a8880')),
        ('slot',(5.4,8.2,24,60),7.5,dict(top=.1)),('ne',(8.2,60,19.4,60),9.45,dict(top=.8,cope=cp))],('north',10.12,dict(top=.28,cope=cp)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;o=[];ex=[];top=min(ztop(z,p0),ztop(z,p1));X=lambda u:abs(u-p0[0]) if s in'NS' else abs(u-p0[1])
        stone=[(99,LS,'stone')];brick=[(.75,BR2,'brick'),(99,BR,'brick')]
        r=lambda f,L:[e(f,L) for e in ex]
        if n=='ter':
            if L>4 and not lod:                              # rail round the terrace
                def rail(f,L):
                    for h in (1.05,.7,.35):f.tube((.1,.12,5+h),(L-.1,.12,5+h),.025,n=5,slot='metal',color=ALU,caps=False)
                    for x in bays(L,max(2,round(L/1.8))):f.tube((x,.12,4.95),(x,.12,6.05),.03,n=5,slot='metal',color=ALU,caps=False)
                ex.append(rail)
            return dict(layers=[(99,LS2,'stone')],extra=r)
        if n=='gym':
            if out:                                          # west wall of the courts: brick, stone band, high windows
                k=6;w=(L-1.6)/k
                for i,x in enumerate(bays(L,k,.8)):
                    o.append(O(x,w-1.5,8.2,11.4,'cw',mul=1.35,zs=(9.8,)))
                    if i in(1,4):o.append(O(x,1.9,ga(x)+.1,ga(x)+2.45,'door'));ex.append(lambda f,L,x=x:entry(f,x,1.9,ga(x)+.1,ga(x),lod,1.8,2.7,ALU,False))
                if not lod:
                    ex.append(lambda f,L:[bx(f,.8+w*i-.3 if i else .02,.8+w*i+.3 if i<k else L-.02,0,.16,-2.2,12.9,BR2,'brick','bd') for i in range(k+1)])
                    ex.append(lambda f,L:[q(f,.8+w*i+.3,.8+w*(i+1)-.3,6.9,7.3,.03,LS,'stone') for i in range(k)])
                return dict(layers=brick,ops=o,extra=r)
            if L>20:
                k=round(L/6.1);w=(L-1)/k
                if s in 'SE':o=[O(x,w-.5,11.0,12.75,'cw',mul=1.4) for x in bays(L,k,.5)]
            return dict(layers=[(99,MP,'metal_panel')],ops=o)
        if n=='front':
            if out and s=='S' and L>30:
                k=14;w=(L-2.4)/k;d=8
                for i,x in enumerate(bays(L,k,1.2)):
                    gz=ga(x)
                    if i>=9 and i<13 or i==0:                 # solid stone with a slot window
                        o.append(O(x,.9,U+.6,9.3,'cw',mul=.9,zs=(7.8,)));o.append(O(x,.9,max(gz+.7,.7),3.3,'cw',mul=.9));continue
                    if i==d:
                        o.append(O(x,2.1,gz+.1,gz+2.5,'door'));ex.append(lambda f,L,x=x,gz=gz:entry(f,x,2.1,gz+.1,gz,lod,3.2,2.9,ALU));o.append(O(x,w-.5,gz+3.5,9.45,'cw',mul=1.3,zs=(7.6,),span=[(4.35,4.95)]));continue
                    o.append(O(x,w-.5,max(gz+.45,.4),9.45,'cw',mul=1.4,zs=(2.6,7.6),span=[(4.35,4.95)]))
                if not lod:
                    ex.append(lambda f,L:fins(f,[1.2+w*i for i in range(1,9)],.2,9.75,.38,.24,LS2,'stone'))
                    ex.append(lambda f,L:bx(f,1.2,1.2+w*9,.0,.95,9.55,9.72,ALU,'metal_panel'))
            elif out and s=='W':
                k=max(1,round(L/4.4));w=L/k
                o=[O(x,w-1.6,U+.5,9.3,'cw',mul=1.4,zs=(7.6,)) for x in bays(L,k)]+[O(x,w-1.6,max(ga(x)+.7,.6),3.4,'cw',mul=1.4) for x in bays(L,k)]
            elif out and s=='E':                             # above the slope north of the terrace
                k=round(L/3.4);o=clear([O(x,L/k-.6,U+.6,9.4,'cw',mul=1.35,zs=(8.0,)) for x in bays(L,k,.2)],p0,p1,g,.2)
            if s=='E' and L>5 and not out:                   # main entrance, glazed corner on the terrace
                e0=U;o=[O(L/2,L-1.4,e0+3.0,9.5,'cw',mul=1.3,zs=(8.75,)),O(L/2,2.9,e0,e0+2.6,'door')]+[O(L/2+t*(L/4+.55),L/2-2.5,e0+.12,e0+2.75,'cw',mul=1.3) for t in (-1,1)]
                ex.append(lambda f,L:bx(f,1.2,L-1.2,0,3.4,e0+2.78,e0+3.0,ALU,'metal_panel','b'))
                if not lod:ex.append(lambda f,L:[f.tube((x,-3.1,5.0),(x,-3.1,e0+2.78),.09,n=8,slot='metal',color=ALU,caps=False) for x in (2,L-2)]+[bench(f,1.6,1.2,5.0),bin_(f,L-1.5,1.2,5.0)])
            return dict(layers=stone,ops=o,extra=r)
        if n=='east':
            if out and L>20:
                k=round(L/4.5);w=(L-1.2)/k
                for i,x in enumerate(bays(L,k,.6)):
                    if i<4:o.append(O(x,w-.5,max(hi(ga,x-w/2,x+w/2)+.55,U+.4),9.2,'cw',mul=1.35,zs=(8.0,)))
                    else:o.append(O(x,1.5,7.2,9.1,'win',nv=1))
                if not lod:ex.append(lambda f,L:fins(f,[.6+w*i for i in range(0,5)],5.0,9.5,.3,.2,LS2,'stone'))
                return dict(layers=stone,ops=clear(o,p0,p1,g,.2),extra=r)
            return dict(layers=stone,ops=[])
        if n=='yard':
            if out and s=='N' and L>5:
                gz=ga(L/2);o=[O(L*.68,3.6,gz+.05,gz+4.0,'dock'),O(L*.25,1.1,gz+.05,gz+2.3,'door')];ex.append(lambda f,L:bx(f,L*.68-2.2,L*.68+2.2,0,1.5,gz+4.2,gz+4.4,ALU,'metal_panel','b'))
                if not lod:ex.append(lambda f,L:(lamp(f,L*.25+1,gz+2),dumpster(f,L*.45,1.4) if gz>-.5 else None))
            if out:o+=[O(x,2.4,6.0,9.4,'louv') for x in bays(L,max(1,round(L/3.4)),.4)]
            return dict(layers=brick,ops=o,extra=r)
        if n=='slot':return dict(layers=brick,ops=[O(L/2,L-1,3,6.5,'louv')] if out else [])
        if out and L>4:                                      # north rooms
            k=max(1,round(L/3.9));w=(L-1)/k
            if s=='E':o=grid(L,[(7.1,9.0)],3.9,1.8,zs=())
            else:
                for i,x in enumerate(bays(L,k,.5)):
                    if s=='N' and abs(p0[0]+(p1[0]-p0[0])*x/L+10.2)<2.2:continue
                    o+=[O(x,w-1.5,U+.8,8.4,'win',nv=1,zs=(7.7,)),O(x,w-1.5,1.0,3.3,'win',nv=1,zs=(2.6,))]
                    if not lod:ex.append(lambda f,L,x=x:q(f,x-w/2+.35,x+w/2-.35,4.35,4.8,.03,LS,'stone'))
            o=clear(o,p0,p1,g,.4)
        return dict(layers=brick,ops=o,extra=r)
    shell(m,Z,lod,-2.6,look,cope=ALU,gap=1.0)
    # start of the walkway to the arena, machine in the yard, roof
    m.box(-11.5,-8.9,33.3,37.8,-2.6,5.05,'glass' if lod else 'metal_panel',GLASS if lod else MP,'df');m.box(-11.7,-8.7,33.3,38.0,5.05,5.3,'metal_panel',ALU,'f')
    if not lod:
        for x,s in ((-8.88,1),(-11.52,-1)):
            P=[(x,33.6,.6),(x,37.5,.6),(x,37.5,4.5),(x,33.6,4.5)];m.poly(P if s>0 else P[::-1],'glass',GLS[1])
            for v in (34.9,36.2):m.box(min(x,x+s*.05),max(x,x+s*.05),v-.04,v+.04,.6,4.5,'metal',ALU,'du')
    m.box(-30.6,-27.6,22.8,29.6,5.2,10.1,'metal_panel','#8e9796','d')
    if not lod:
        for v in (24.6,27.8):m.tube((-29.1,v,10.1),(-29.1,v,10.45),1.1,1.0,n=14,slot='metal',color=METAL)
        for u,v,z in ((-18,28,10.12),(-13,29,10.12),(-5,25.5,10.12),(-1.5,25.5,10.12),(1,28,10.12)):rtu(m,u,v,z,1.7,1.6,1.0)
        for u in range(-25,28,10):
            for v in (-9,8):vent(m,u,v,13.14-.0209*v,.25,.4)
        for u in (3.5,-12,-24,20):vent(m,u,-21,10.15)
        hatch(m,25,-22,10.15);hatch(m,15,26,9.45)
draw.angle=A
build=turned(draw)
