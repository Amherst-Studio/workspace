"""Engineering Shops Building, UMass Amherst, toa-3545.

READ (text only, the engineering school's history pages): an engineering laboratory of 1964 with makerspaces and shops, three floors, next to
 Marcus Hall (1966, brick). INFERRED: that this record is that building; no page gives its materials or names its architect.
MEASURED (2015 public laser scan): flat roofs at 12.55 m (main block) and 11.2 m (west wing), the lift and fan house at 14.7 m, the low north-west
 room at 2.65 m, the roof units, the west canopy at 3.4 m; the ground is 3.4 m higher on the south than on the north.
MEASURED (record): the outline, the north platform.
INFERRED: storeys of 3.3 m, so that floors meet the ground on both sides; tall shops in the west wing.
INVENTED: concrete frame, brick panels, windows, stair glass, roller doors, canopies, louvres, downpipes, benches, colours.
SEAT: the model keeps the heights of the scan; the ground file (raised 1.36) reads .32 m lower, so the seat is -.32.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_shops';IDS=['toa-3545'];A=23.9;SEAT={'toa-3545':-.32}
G={0:[0.07,0.41,0.3],1:[0.3,-0.02,0.09,0.96,0.97,1.04,1.09,1.14,1.14],2:[1.14,1.23,0.88,0.32,-0.1],3:[-0.1,-0.49,-1.16,-1.67,-1.73,-1.58,-1.69,-2.14,-2.3,-2.47],4:[-2.47,-2.24],5:[-2.24,-2.56,-2.71],
   6:[-2.71,-2.48,-2.24,-1.75,-1.59,-1.69,-1.74],7:[-1.74,-0.99,0.07]}
BR='#94543f';BR2='#7a4334';CON='#bdb8ab';FR='#c9ccc9';DOOR='#5b6b66';FM=(-.7,2.6,5.9,9.2);FW=(-.7,3.45,7.35)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(uv(b['ring'],A),G,-.32-1.36);E=-15.1
    xw,vs=[p for p in R if abs(p[0]+11.15)<.3 and abs(p[1]+7.35)<.3][0]
    fl=dict(cope=(CON,.08,.24),top=.12);ph=dict(top=.08,cope=(ZINC,.06,.18))
    Z=zones(R,[('pent',(.9,14.4,-.3,5.95),14.62,ph),('low',(-30,E,7.75,10.7),2.6,dict(fl,top=.1)),
        ('west',[(-40,-40),(xw,-40),(xw,vs),(E,vs),(E,7.75),(-40,7.75)],11.17,fl)],('main',12.5,fl))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];out=nb is None;ga=along(g,p0,p1);top=min(ztop(z,p0),ztop(z,p1));o=[];ex=[]
        at=lambda x,w=1.2:hi(ga,max(0,x-w),min(L,x+w))
        if n=='pent':
            o=[O(x,1.7,low+.5,top-.45,'louv') for i,x in enumerate(bays(L,max(1,round(L/3)))) if i%2==0]
            if s=='S':o[-1]=O(o[-1]['x0']+.85,1.0,low+.1,low+1.95,'door')
            return dict(layers=[(99,'#8d9593','metal_panel')],ops=o,extra=lambda f,L:[bx(f,x-.03,x+.03,0,.05,low+.05,top-.2,'#7b8381','metal','bd') for x in [.05+(L-.1)*i/int(L/.9) for i in range(int(L/.9)+1)] if not any(w['x0']-.05<x<w['x1']+.05 for w in o)] if not lod else None)
        if n=='low':                                            # store room with roller doors
            if L>8:
                for x in (L*.3,L*.66):
                    zz=at(x)+.08;o.append(O(x,2.6,zz,min(zz+2.45,top-.5),'dock'))
                x=L*.9;zz=at(x)+.1;o.append(O(x,1.0,zz,zz+2.1,'door'))
                ex.append(lambda f,L:[lamp(f,L*t,1.9) for t in (.48,.82)] if not lod else None)
            elif L>1.5 and out:o=[O(L/2,1.5,at(L/2)+1.5,at(L/2)+2.5,'win',nv=1,frame=FR,sill=False)]
            ex.append(lambda f,L:fascia(f,L,top-.4,top-.05,.1,CON) if not lod else None)
            return dict(layers=[(99,BR,'brick')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        FL=[f for f in (FM if n=='main' else FW) if f+2.9<top and f+2.5>low];unit=4.25 if n=='main' else 4.6;k=max(1,round((L-.5)/unit)) if L>3 else 0;X=bays(L,k,.25) if k else [];bw=(L-.5)/k if k else 0
        D=[(x,w,t) for x,w,t in doors_on(DOORS,p0,p1,L)] if out else []
        solid=set()
        if out and n=='main' and s=='E':solid={0,k-1}
        if out and n=='main' and s=='N' and k>5:solid={0}
        if out and n=='west' and s=='S':solid={1}
        lit=[]                                                  # stair strips
        if n=='main' and out and s=='S':lit=[k-1]
        if n=='main' and out and s=='N':lit=[k-2]
        for i,x in enumerate(X):
            for j,f in enumerate(FL):
                if i in lit:continue
                if out and f+1.0<at(x,1.6)+.25:continue
                if any(abs(x-d)<bw/2+.05 and f+.9<at(d)+(4.6 if t=='roll' else 3.3) and f+2.9>at(d) for d,w,t in D):continue
                if not out and f+1.0<low+.3:continue
                h=(1.0,2.8) if n=='main' else (.95,3.25)
                if i in solid:
                    o.append(O(x,.9,f+1.0,f+h[1],'win',nv=0,zs=(.75,),frame=FR,sill=False));continue
                w=bw-.75;o.append(O(x,w,f+h[0],min(f+h[1],top-.75),'win',nv=3 if n=='main' else 4,zs=((.62,) if n=='main' else (.75,1.5)),frame=FR,blind=n=='main',sill=True))
            if i in lit:
                z0=max(at(x,1.5)+.3,.2);d=out and s=='S'
                if d:z1=at(x)+.1;o+=[O(x,1.9,z1,z1+2.35,'door')];z0=z1+3.15
                o.append(O(x,2.3,z0,top-1.0,'cw',mul=1.15,zs=[t+2.4 for t in FM],span=[(t-.3,t+.1) for t in FM if t>z0+.4]))
                if d:ex.append(lambda f,L,x=x,z1=z1:entry(f,x,1.9,z1,ga(x),lod,2.0,2.55,CON,False,'concrete'))
        for d,w,t in D:
            zd=at(d)+.1
            if t=='roll':
                o.append(O(d,w,zd,zd+3.6,'dock'));ex.append(lambda f,L,d=d,zd=zd,w=w:(bx(f,d-w/2-.3,d+w/2+.3,0,.9,zd+3.8,zd+3.95,CON,'concrete','b'),None if lod else lamp(f,d+w/2+.55,zd+2.9)))
            elif t=='main':
                zd=max(zd,.2);o+=[O(d+e*1.6,1.9,zd,zd+2.4,'door') for e in (-1,1)]+[O(d,.8,zd+.1,zd+2.4,'win',nv=0,frame=FR,sill=False)]
                ex.append(lambda f,L,d=d,zd=zd:bx(f,d-3.6,d+3.6,0,2.05,zd+2.62,zd+2.95,CON,'concrete','b'))
            else:o.append(O(d,w,zd,zd+2.3,'door'));ex.append(lambda f,L,d=d,zd=zd,w=w:entry(f,d,w,zd,ga(d),lod,1.7,2.5,CON,False,'concrete'))
        if out:o=clear(o,p0,p1,g,.1)
        def frame(f,L):
            if lod:
                bx(f,0,L,0,.12,top-.62,top-.1,CON,'concrete','b') if out else None;return
            b0=max(low,-3.2);cut=lambda x0,x1,z0,z1:[(w['x0'],w['x1']) for w in o if w['z0']<z1 and w['z1']>z0 and w['x0']<x1 and w['x1']>x0]
            for i in range(k+1):                                # columns and floor beams
                x=min(max(.25+bw*i,.22),L-.22)
                if not cut(x-.2,x+.2,b0,top):bx(f,x-.2,x+.2,0,.16,b0,top-.62,CON,'concrete','bdu')
            for fz in FL:
                if fz<b0+.3 or (out and fz<min(ga(0),ga(L))-.2):continue
                belt(f,L,o,fz-.36,fz-.02,.1,CON,'concrete')
            fascia(f,L,top-.62,top-.1,.19,CON)
            for i in range(k):                                  # brick courses in the closed bays
                if i in solid:
                    for z_ in [b0+.4+t*.55 for t in range(int((top-1.1-b0)/.55))]:
                        if not cut(X[i]-bw/2+.3,X[i]+bw/2-.3,z_-.1,z_+.15):q(f,X[i]-bw/2+.22,X[i]+bw/2-.22,z_,z_+.05,.02,BR2,'brick')
            if out and L>9:
                for i in (1,k-1):
                    x=.25+bw*i;f.tube((x+.32,-.1,max(ga(x)-.1,-3)),(x+.32,-.1,top-.62),.055,n=5,slot='metal',color='#6f7673',caps=False) if not cut(x+.2,x+.45,-9,99) else None
            if out and s=='W' and n=='west':                    # exhaust duct on the shop wall
                x=.25+bw*3;f.tube((x,-.42,5.2),(x,-.42,top+.9),.26,n=9,slot='metal',color=METAL);bx(f,x-.32,x+.32,0,.5,4.6,5.2,METAL,'metal','b')
        ex.append(frame)
        return dict(layers=[(.2 if n=='main' and s=='N' else -9,BR2,'brick'),(99,BR,'brick')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-3.4,look,cope=CON,copeslot='concrete',gap=1.2)
    # ---- platform and benches on the north, canopy on the west
    m.box(1.1,7.6,12.7,15.0,-2.2,.18,'concrete',CONC,'d')
    face(m,(7.6,15.0),(1.1,15.0),lambda f,L:stair(f,L/2,3.4,.18,g(4.3,13)-.05,0,not lod,CONC))
    xf=min(x for x,_ in R)
    m.box(xf-2.15,xf,-12.9,-7.1,3.15,3.42,'concrete',CON,'')
    m.box(xf-2.1,xf+.1,-12.85,-7.15,-1.6,.42,'concrete',CONC,'d')
    for v in (-12.6,-7.4):m.tube((xf-1.85,v,-1.5),(xf-1.85,v,3.15),.09,n=6,slot='metal',color=DK,caps=False)
    face(m,(xf-2.1,-8.3),(xf-2.1,-11.7),lambda f,L:stair(f,L/2,2.6,.42,g(xf,-10)-.05,0,not lod,CONC))
    # ---- roof units, as in the scan
    U=((-12.6,-.4,3.2,6.2,12.5,1.35),(-12.4,7,2.0,2.0,12.5,1.0),(8.0,10,2.1,1.6,12.5,.8),(8.7,7.8,1.4,2.2,12.5,.7),(28.1,3.8,2.2,1.5,12.5,1.0),(28.1,.6,2.2,1.8,12.5,.95),(-20.5,-12.2,2.2,1.8,11.17,.85))
    for x,y,w,d,z,h in U:rtu(m,x,y,z,w,d,h,lod)
    if not lod:
        m.box(-11,.9,3.0,3.7,12.75,13.25,'metal_panel','#a4a9a8','d');m.box(-11,-10.3,1.5,3.7,12.75,13.25,'metal_panel','#a4a9a8','d')
        for u,v in ((-3,9.5),(4,-4.5),(11,9.5),(18,-3),(18,8),(22,3),(24,9.5),(-6,-4),(-18,3),(-23,-3),(-14,-18),(-22,-18.5)):vent(m,u,v,11.17 if u<E or v<-8 else 12.5)
        hatch(m,-17.5,-8,11.17);hatch(m,20.5,-5,12.5)
        for u in (-8,-1):face(m,(u-1.2,-8.1),(u+1.2,-8.1),lambda f,L:bench(f,L/2,1.8,g(u,-8)))
        face(m,(-2.0,13.6),(-7.5,13.6),lambda f,L:bikes(f,.3,5,.4,g(-4,13)))
DOORS=[((4.3,12.9),6.6,'main'),((-20.5,-21.7),3.2,'roll'),((-25.35,-10.0),1.9,'door'),((-25.35,1.6),3.2,'roll'),((-11.15,-12),1.9,'door'),((23,12.95),1.0,'door'),((31,4),1.9,'door'),((4.0,-7.35),1.9,'door')]
draw.angle=A
build=turned(draw)
