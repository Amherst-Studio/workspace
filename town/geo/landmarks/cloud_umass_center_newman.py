"""Former Newman Catholic Center, UMass Amherst (toa-10595).

READ (UMass and newspaper pages, text only): built 1963 as the Newman Center with a chapel, sold to the university in
 2020; the parish has since moved to a new chapel across the street. The record calls it NEWMAN'S CENTER, year 1974.
 No page describes the outside. The name fits the position and the size.
MEASURED (2015 public laser scan): flat roofs at 10.2 m (west block, 17 x 36 m), 11.15 m (north and east block), 10.8 m
 (north bay), 7.82 m (south middle, with a raised strip to 8.3 m along its north side), 12.0 m (south-east stair), and a
 12.5 m chimney; the ground is 4.5 m higher on the street side in the east than in the west.
MEASURED (record): the outline, a raised walk along the south wall with stairs at both ends, a porch on the east wall.
INFERRED: three storeys of 3.7 m, the lowest open only to the west and south; the main door is under the east porch; the
 west block, with no roof lights and one level roof, is drawn as the chapel hall.
INVENTED: brick, concrete and window colours, the tall coloured slits, all windows, doors, rails, roof units.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *

NAME='cloud_umass_center_newman';IDS=['toa-10595'];A=17
SEAT={IDS[0]:-.6}
BR='#a3694f';BR2='#8c5742';CN='#c3bdae';PAN='#8a9a98';FR='#c9c7bf'
F1,F2=3.75,7.45
STAIN=('#3d3748','#2f4052','#4a3438','#42452f')

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=site(IDS[0],R,SEAT[IDS[0]]);cp=(CN,.1,.45)
    Z=zones(R,[('chim',(-12.2,-9.0,-14.1,-10.9),12.5,dict(top=0,cope=(CN,.08,.25))),('stair',(16.4,21.9,-40,-17.6),11.95,dict(top=.15,cope=(CN,.08,.3))),
        ('low',(-21.0,-12.6,-40,-16.6),4.2,dict(top=.1,cope=cp)),('bay',(-13.0,-5.3,15.7,40),10.75,dict(top=.1,cope=cp)),('west',(-40,-8.9,-40,40),10.18,dict(top=.1,cope=cp)),
        ('mid',[(-8.9,-40),(12.78,-40),(12.78,-3.7),(9.2,-3.7),(9.2,1.4),(-8.9,1.4)],7.8,dict(top=.1,cope=cp))],('main',11.12,dict(top=.1,cope=cp)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;o=[];ex=[];top=ztop(z,p0);r=lambda f,L:[e(f,L) for e in ex]
        brick=[(.0,BR2,'brick'),(99,BR,'brick')]
        if n=='chim':return dict(layers=[(99,BR2,'brick')])
        if n=='stair':
            if out and s in'SE' and L>4:o=[O(L/2,1.5,max(hi(ga,0,L)+.5,F1+.3),11.0,'cw',mul=.8,zs=(5.6,7.3,9.2))]
            if out and s=='W' and L>4:zd=ga(L*.4)+.1;o=[O(L*.4,1.1,zd,zd+2.3,'door')];ex.append(lambda f,L:entry(f,L*.4,1.1,zd,zd-.1,lod,1.3,2.5,CN,False,'concrete'))
            return dict(layers=brick,ops=o,extra=r)
        if n=='low':
            if s=='S' and L>5:
                zd=ga(L*.75)+.1;o=[O(L*.75,1.9,zd,zd+2.35,'door'),O(L*.3,2.6,zd+1.0,zd+2.6,'win',nv=2)];ex.append(lambda f,L:entry(f,L*.75,1.9,zd,zd-.1,lod,1.6,2.6,CN,False,'concrete'))
            return dict(layers=brick,ops=o,extra=r)
        if L<2.2:return dict(layers=brick)
        if n=='west':                                        # hall: brick piers, tall slits of coloured glass over a low storey
            k=max(1,round((L-1)/3.0));w=(L-1)/k
            for i,x in enumerate(bays(L,k,.5)):
                if out or low<5:
                    o.append(O(x,.95,max(F1+.55,low+.5),9.35,'cw',mul=.95,zs=(5.6,6.9,8.2),glass=STAIN[int(hsh(i,L)*4)],frame='#5b5550'))
                if out:o.append(O(x,1.7,.55,2.5,'win',nv=1))
            if not lod:
                z0=-1.6 if out else low;ex.append(lambda f,L:[bx(f,max(.02,.5+w*i-.28),min(L-.02,.5+w*i+.28),0,.3,z0,9.7,BR2,'brick','bd') for i in range(k+1)])
            if out:o=clear(o,p0,p1,g,.4)
            return dict(layers=brick,ops=o,extra=r)
        door=None
        fl=[(F1+.85,F1+2.75),(F2+.75,F2+2.6)] if n!='mid' else [(F1+.85,F1+2.75)];fl=[(.35,2.45)]+fl
        if out and s=='E' and L>20:door=(L*.5,F1+.05,3.2)
        if out and s=='N' and n=='main' and L>10:door=(L*.8,hi(ga,L*.8-1,L*.8+1)+.1,1.9)
        if out and n=='mid' and s=='S':door=(L*.62,2.85,2.0)
        k=max(1,round((L-.8)/3.9));w=(L-.8)/k
        for x in bays(L,k,.4):
            for a,b_ in fl:
                if a<low+.3 or b_>top-.5:continue
                if door and abs(x-door[0])<w/2+door[2]/2+.1 and a<door[1]+3.1 and b_>door[1]-.2:continue
                o.append(O(x,w-.9,a,b_,'win',nv=2,zs=(b_-.55,),frame=FR))
        if out:o=clear(o,p0,p1,g,.4)
        wn=[(i['x0'],i['x1'],i['z0']) for i in o]
        if not lod:
            ex.append(lambda f,L:[q(f,a,b_,z0-.75,z0-.12,.03,PAN,'metal_panel') for a,b_,z0 in wn if z0>3 and z0-.8>low])
            for h in (F1-.02,F2-.05):
                if low+.4<h<top-1.5:ex.append(lambda f,L,h=h:band(f,h-.22,h,.09,CN,'concrete',o+([dict(x0=door[0]-door[2]/2,x1=door[0]+door[2]/2,z0=door[1],z1=door[1]+2.6)] if door else [])))
        if door:
            x,zd,wd=door;o.append(O(x,wd,zd,zd+2.45,'door'))
            if s=='E':                                       # porch on the record's outline: 5.4 m wide, 2.4 m deep
                def porch(f,L):
                    bx(f,x-2.75,x+2.75,0,2.45,zd+2.85,zd+3.2,CN,'concrete','b')
                    if lod:return
                    for t in (-2.5,2.5):bx(f,x+t-.16,x+t+.16,2.1,2.42,zd-1.5,zd+2.85,CN,'concrete','du')
                    bx(f,x-2.75,x+2.75,0,2.45,zd-2.2,zd-.015,CONC,'concrete','bd');gz=min(ga(x),zd)
                    if zd-gz>.2:stair(f,x,3.6,zd-.02,gz-.05,2.45,True,CONC)
                    lamp(f,x+2.1,zd+1.9);lamp(f,x-2.1,zd+1.9)
                ex.append(porch)
            elif n=='mid':ex.append(lambda f,L:bx(f,x-1.6,x+1.6,0,1.5,zd+2.6,zd+2.78,CN,'concrete','b'))
            else:ex.append(lambda f,L:entry(f,x,wd,zd,zd-.1,lod,1.9,2.6,CN,False,'concrete'))
        if n=='mid' and s=='S' and out:                      # raised walk along the wall, a stair at each end
            def walk(f,L):
                bx(f,.1,L-3.0,0,2.35,2.55,2.83,CN,'concrete','b')
                if lod:return
                for x_ in bays(L-3,6):bx(f,x_-.12,x_+.12,2.0,2.25,-2,2.55,CN,'concrete','du')
                for h in (.95,.5):f.tube((.15,-2.25,2.83+h),(L-3.0,-2.25,2.83+h),.025,n=5,slot='metal',color=IRON,caps=False)
                for x_ in bays(L-3,12):f.tube((x_,-2.25,2.8),(x_,-2.25,3.8),.022,n=5,slot='metal',color=IRON,caps=False)
                gz=ga(L-1);k=max(2,round((2.8-gz)/.17))
                for i in range(min(k,10)):bx(f,L-3.0+i*.29,L-3.0+(i+1)*.29,.1,2.2,gz-.6,2.8-(i+1)*(2.8-gz)/min(k,10)+.02,CN if i%2 else shade(CN,.93),'concrete','bd')
            ex.append(walk)
        if out and L>16 and not lod:ex.append(lambda f,L:downpipe(f,L-.3,top-.7))
        return dict(layers=brick,ops=o,extra=r)
    shell(m,Z,lod,-2.4,look,cope=CN,copeslot='concrete',gap=1.2)
    if not lod:
        for i in range(5):                                   # roof lights in the raised strip
            u=-6.9+i*3.5;m.box(u-1.2,u+1.2,-2.4,.6,7.8,8.12,'metal',ALU,'du');m.poly([(u-1.2,-2.4,8.12),(u+1.2,-2.4,8.12),(u+1.2,.6,8.42),(u-1.2,.6,8.42)],'glass','#5a7078')
            m.poly([(u+1.2,.6,8.12),(u-1.2,.6,8.12),(u-1.2,.6,8.42),(u+1.2,.6,8.42)],'metal',ALU);m.poly([(u+1.2,-2.4,8.12),(u+1.2,.6,8.12),(u+1.2,.6,8.42)],'metal',ALU);m.poly([(u-1.2,.6,8.12),(u-1.2,-2.4,8.12),(u-1.2,.6,8.42)],'metal',ALU)
        for u,v in ((10.5,6.4),(16.2,5.2),(20.3,3.0),(1,7)):rtu(m,u,v,11.12,1.6,1.4,.9)
        for u,v,z in ((-17,17,10.18),(-17,-8,10.18),(22,-3.5,11.12),(16,-4.5,11.12),(-2,12,11.12),(20,12,11.12),(7,-13,7.8)):vent(m,u,v,z)
        hatch(m,3,-10,7.8);m.tube((-10.6,-12.5,12.5),(-10.6,-12.5,13.0),.35,n=9,slot='metal',color=DK)
draw.angle=A
build=turned(draw)
