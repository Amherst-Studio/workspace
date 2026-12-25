"""Morrill Science Center, north building, UMass Amherst, toa-10771. The record has no name.

INFERRED name: the building stands between Skinner Hall and the rest of Morrill (toa-10761), across a passage 12.6 m wide. (It is not
 Goessmann Laboratory: that one is toa-3542.)
READ (text only): Morrill is four linked buildings of four floors, finished in 1959, 1960, 1963 and 1966; Ritchie Associates made the west
 entrance, Desmond & Lord the south wing and Morris W. Maloney the wings on both sides of the east-west passage; the design mixes
 the brick of the older campus with the post-war modern style. No page read describes its walls or windows.
MEASURED (2015 public laser scan): the flat roof at 12.05 m, the 13.05 m stair block and the 9.5 m corner at the east end, all roof rooms
 (15.2, 17.2, 16.2, 17.5, 15.5 and 14.6 m), the long ducts and their heights. The ground lies 3.5 m under the zero on the west and north-west
 and 5.8 m over it at the east end. MEASURED (record): the outline.
INFERRED: four storeys of 3.75 m, the lowest buried towards the east; laboratories with many roof fans; the main door on the west.
INVENTED: window strips with coloured panels and stone frames, the stone doorway and its tall window, side doors, canopies, louvres,
 bands, downspouts, area wells, benches, racks, lamps, colours.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 2.23 m higher, so the seat is 2.23.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *
from cloud_umass_north import ribs,frame_panel,spout,fascia,rollup

NAME='cloud_umass_north_morrill';IDS=['toa-10771'];A=17;SEAT={'toa-10771':2.23}
G={0:[3.57,3.42,3.41,3.55,3.25,2.11],1:[2.11,1.37,0.58,0.15],2:[0.15,-0.02,0.12,0.1,0.03,0.2],3:[0.2,-0.43,-0.66,-0.56],4:[-0.56,-0.59,-0.57,-0.47,-0.22,-0.09,-0.38,-0.66],5:[-0.66,-1.09],
   6:[-1.09,-1.18],7:[-1.18,-1.31],8:[-1.31,-1.18],9:[-1.18,-1.35],10:[-1.35,-1.31,-1.29,-1.37,-1.86,-1.93,-0.85,-0.57,-0.42,-0.12,0.22,0.48],11:[0.48,0.91,1.73],12:[1.73,1.64],13:[1.64,0.9,0.69,1.75,2.07,2.85,3.47,4.17,4.35,4.56,5.04,4.66,4.35,5.57,7.23],
   14:[7.23,7.54],15:[7.54,7.94],16:[7.94,7.95],17:[7.95,7.46],18:[7.46,7.48,7.4,6.62,6.11],19:[6.11,5.98],20:[5.98,5.31],21:[5.31,5.38],22:[5.38,3.92],23:[3.92,3.98,3.97,3.82,4.04],
   24:[4.04,3.77,3.78,3.79,3.57]}
BR='#95523f';BR2='#7d4435';LIME='#cdc7b8';PAN=('#8fa3a0','#87999a');FR='#c6cac8';FL=(-2.95,.8,4.55,8.3)

def draw(m,b,lod,pieces):
    r0=uv(b['ring'],A);R=square(r0);g=slope(r0,G,2.23);fl=dict(cope=(LIME,.1,.26));ph=dict(top=.1,cope=(ZINC,.06,.2))
    Z=zones(R,[('pa2',(5.4,10.3,-11,-5.3),17.15,ph),('pa',[(-.3,-12.5),(12.4,-12.5),(12.4,-8.7),(16.4,-8.7),(16.4,-2.95),(-.3,-2.95)],15.15,ph),
        ('pb2',(-18.7,-15.7,-14.05,-12.1),17.4,ph),('pb',(-24.3,-15.7,-14.05,-7.9),16.15,ph),('pc',(25.4,36,-14.2,-7.7),15.45,ph),('pd',(38.6,41.7,2.3,13.0),14.55,ph),
        ('stair',(41.5,60,-13.49,-3.75),13.0,dict(fl,top=.13)),('low',(41.5,60,-30,-13.49),9.45,dict(fl,top=.13))],('main',12.05,dict(fl,top=.14)))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];ga=along(g,p0,p1);out=nb is None;top=min(ztop(z,p0),ztop(z,p1));o=[];ex=[]
        if n[0]=='p':                                           # roof rooms: ribbed metal, louvres, a door
            if L>1.6 and top-low>1.7:o=[O(x,min(1.5,L-.5),low+.75,top-.45,'louv') for i,x in enumerate(bays(L,max(1,round(L/2.7)))) if i%2==0]
            ex.append(lambda f,L:[bx(f,x-.03,x+.03,0,.05,low+.05,top-.2,'#838a8b','metal','bd') for x in [.05+(L-.1)*i/max(1,int(L/.9)) for i in range(max(1,int(L/.9))+1)] if not any(w['x0']-.05<x<w['x1']+.05 for w in o)] if not lod else None)
            return dict(layers=[(99,'#959b9a','metal_panel')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        if n=='stair':                                          # stairs behind tall glass
            if L>2.4:
                z0=max(hi(ga,L/2-1.2,L/2+1.2)+.35 if out else low+.5,low+.4)
                if out and s=='E':
                    d=L*.3;zd=hi(ga,d-1.2,d+1.2)+.1;o=[O(d,1.9,zd,zd+2.4,'door'),O(L*.72,2.4,z0,top-1,'cw',mul=1.2,zs=[8.0,10.3],span=[(8.15,8.6)])]
                    ex.append(lambda f,L:entry(f,d,1.9,zd,ga(d),lod,1.9,2.75,LIME,False,'concrete'))
                elif top-1-z0>1.2:o=[O(x,1.5,max(z0,9.3),top-1.2,'win',nv=1) for x in bays(L,max(1,round(L/3.2)))]
            ex.append(lambda f,L:fascia(f,L,top-.85,top-.3,.14,LIME) if not lod else None)
            return dict(layers=[(99,BR,'brick')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
        # ---- window strips: glass, coloured panel, glass, in stone frames
        fs=[f for f in FL if f+3.2<top+.2 and f+.9>low];k_=max(1,round((L-.6)/3.35)) if L>3 else 0;X=bays(L,k_,.3) if k_ else [];w=2.05 if L>5 else min(1.7,L-1.3)
        main=out and s=='W' and L>40;doors=[];cols=[]
        if main:doors=[(L*.52,5.6)]
        elif out and s=='S' and L>50:doors=[(X[4],0),(X[len(X)//2],0)]
        elif out and s=='S' and L>12:doors=[(X[1],0)]
        elif out and s=='N' and 14<L<18:doors=[(X[-2],0)]
        elif out and s in 'EW' and L>18:doors=[(X[int(k_*.6)],0)]
        elif out and s=='N' and L>4 and L<10:doors=[(X[len(X)//2],0)]
        at=lambda x:hi(ga,max(0,x-1.2),min(L,x+1.2))
        for k,x in enumerate(X):
            if any(abs(x-d)<(h/2+1.2 if h else .3) for d,h in doors):
                if main:continue
            zz=[]
            for f in fs:
                if out and f+.95<at(x)+.2:continue
                if any(abs(x-d)<.3 for d,h in doors) and f+.9<at(x)+3.2:continue
                zz.append(f);o.append(O(x,w,f+.95,f+2.85,'win',nv=2 if w>1.8 else 1,zs=(1.35,),frame=FR,blind=True,sill=False))
            if zz and not lod:cols.append((x,zz[0]+.95,zz[-1]+2.85,zz))
        def strips(f,L):
            for x,a,c,zz in cols:
                for t in (x-w/2-.09,x+w/2+.09):bx(f,t-.07,t+.07,0,.09,a-.16,c+.14,LIME,'concrete','bd')
                bx(f,x-w/2-.02,x+w/2+.02,0,.12,a-.16,a,LIME,'concrete','b');bx(f,x-w/2-.02,x+w/2+.02,0,.09,c,c+.14,LIME,'concrete','b')
                for j,(p,q_) in enumerate(zip(zz,zz[1:])):
                    q(f,x-w/2,x+w/2,p+2.85,q_+.95,.03,PAN[j%2],'metal_panel');q(f,x-.03,x+.03,p+2.85,q_+.95,.045,FR,'metal')
            for i in range(1,k_):                               # brick piers between the strips
                xx=.3+(L-.6)*i/k_
                if any(abs(xx-d)<h/2+.5 for d,h in doors):continue
                bx(f,xx-.2,xx+.2,0,.07,max(low,-4.6),top-.95,BR2,'brick','bd')
            fascia(f,L,top-.95,top-.62,.12,LIME)
            if out and L>8:
                for i in ([2,k_-2] if k_>8 else [1]):
                    xx=.3+(L-.6)*i/k_
                    if not any(abs(xx-d)<h/2+.6 for d,h in doors):f.tube((xx,-.15,max(ga(xx)-.1,-4)),(xx,-.15,top-.95),.055,n=5,slot='metal',color='#7a7f80',caps=False)
        for d,h in doors:
            zd=at(d)+.1
            if main:
                zd=max(zd,FL[0]);o+=[O(d,2.9,zd,zd+2.5,'door'),O(d,2.9,1.2,top-1.75,'cw',mul=.97,zs=[2.6,4.0,6.3,7.9],span=[(4.2,4.9),(8.0,8.7)])]
                o+=[O(d+e*2.15,.6,zd+.4,zd+2.5,'win',nv=0,frame=FR) for e in (-1,1)]
                def portal(f,L):
                    for e in (-1,1):
                        bx(f,d+e*2.0-.35 if e<0 else d+1.65,d+e*1.65 if e<0 else d+2.35,0,.35,1.0,top-1.35,LIME,'stone','b')
                    bx(f,d-2.35,d+2.35,0,.38,top-1.35,top-.95,LIME,'stone','b');bx(f,d-3.1,d+3.1,0,1.9,zd+2.75,zd+3.1,LIME,'concrete','')
                    for e in (-1,1):bx(f,d+e*2.85-.22,d+e*2.85+.22,0,.45,ga(d)-.6,zd+2.75,LIME,'stone','bdu')
                    if lod:return
                    bx(f,d-3.0,d+3.0,0,2.1,ga(d)-1.0,zd-.015,CONC,'concrete','bd')
                    if zd-ga(d)>.2:stair(f,d,4.0,zd-.015,ga(d)-.05,2.1,True,CONC)
                    for e in (-1,1):lamp(f,d+e*1.75,zd+2.0);bx(f,d+e*4.4-.9,d+e*4.4+.9,.5,1.1,ga(d)-.5,ga(d)+.5,BR2,'brick','d')
                ex.append(portal)
            else:
                o+=[O(d,1.9,zd,zd+2.4,'door')];ex.append(lambda f,L,d=d,zd=zd:entry(f,d,1.9,zd,ga(d),lod,1.9,2.75,LIME,False,'concrete'))
        if out:o=clear(o,p0,p1,g,.1)
        if not lod and X:ex.append(strips)
        if not X and L>1.5:o+=[O(L/2,.7,f+.95,f+2.85,'win',nv=0,frame=FR) for f in fs if not out or f+.95>at(L/2)+.2]
        if n=='main' and out and s=='S' and L>50 and not lod:     # area wells with gratings where the lowest windows sink
            ex.append(lambda f,L:[louvre(f,X[k],1.5,at(X[k])+.12,at(X[k])+.5) for k in (7,8,14) if k<k_ and at(X[k])<.9 and at(X[k])+.5<1.55])
        return dict(layers=[(.35 if not out or ga(L/2)<-1 else -9,BR2,'brick'),(99,BR,'brick')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-4.7,look,cope=LIME,copeslot='concrete',gap=1.3)
    # ---- ducts and fans, as in the scan
    D='#a4a9a8'
    def duct(x0,x1,y0,y1,z0,z1):
        m.box(x0,x1,y0,y1,z0 if not lod else 12.05,z1,'metal_panel',D,'d')
        if lod:return
        long=x1-x0>y1-y0;n=max(2,int(max(x1-x0,y1-y0)/3.2))
        for i in range(n):
            t=(i+.5)/n
            if long:x=x0+(x1-x0)*t;m.box(x-.05,x+.05,y0,y1,12.05,z0,'metal',DK,'du');m.box(x-.04,x+.04,y0-.05,y1+.05,z0,z1+.05,'metal','#8b9190','d')
            else:y=y0+(y1-y0)*t;m.box(x0,x1,y-.05,y+.05,12.05,z0,'metal',DK,'du');m.box(x0-.05,x1+.05,y-.04,y+.04,z0,z1+.05,'metal','#8b9190','d')
    duct(-37.6,-35.85,-10.4,19.0,12.55,13.45);duct(-33.1,-32.3,-18.7,29.2,13.5,14.2);duct(-37.0,-24.4,-11.25,-10.55,14.6,15.25);duct(-36.0,-24.4,-13.35,-12.65,14.6,15.4)
    duct(43.6,45.0,-3.0,12.6,12.6,13.45);duct(-28.4,-9.0,-8.35,-7.75,12.4,12.95);duct(-28.4,-11.8,-18.35,-17.65,12.6,13.3);duct(-26.2,-25.6,-17.6,-13.8,12.6,13.3);duct(-25.4,-24.8,-7.7,-3.4,12.8,13.5)
    duct(-30.9,-28.2,-15.4,-13.8,13.0,14.1);duct(-28.3,-27.7,-4.0,-1.4,12.7,13.45);duct(5.2,8.0,17.4,18.2,13.2,13.95);duct(-8.2,-6.7,-5.6,-3.9,12.5,13.2)
    for v,u0,z in ((23.4,-37.6,13.5),(19.55,-35.8,13.4),(9.5,-35.8,13.6),(6.6,-35.8,13.95),(-1.6,-35.8,13.2)):duct(u0,-33.15,v-.35,v+.35,z-.6,z)
    m.box(38.5,43.3,-12.3,-4.4,12.05,13.68,'metal_panel','#999f9e','d');m.box(43.8,47.2,-8.9,-3.85,13.0,15.1,'metal_panel','#999f9e','d');m.box(46.9,49.0,-12.6,-9.4,13.0,15.6,'metal_panel','#999f9e','d')
    if not lod:
        for a,c in (((38.5,-12.3),(43.3,-12.3)),((43.8,-8.9),(47.2,-8.9))):face(m,a,c,lambda f,L:louvre(f,L/2,2.2,13.2 if a[0]>43 else 12.4,14.6 if a[0]>43 else 13.4))
    F=[(-31.6,v,z) for v,z in ((31.4,13.9),(28,13.9),(26,13.8),(18.2,14),(14.2,13.8),(5.2,13.4),(-.4,13.7),(-5.3,13.4),(-16.6,13.8))]+[(-29.8,31.1,15.4),(-29.6,28.6,15.4),(-30.3,26,13.8),(-28.9,26.1,13.8)]
    F+=[(5.6,16.4,13.95),(7.8,12.1,13),(.2,20.5,12.8),(24.6,-6.8,13.2),(33.4,-7,13.5),(36.6,-5.4,13.2),(38.8,-3,14.1),(-15,-16,13.4),(-12.2,-15.4,13.2),(-6.6,-17.4,13.2),(-8,-17.4,13.3)]
    for u,v,z in F:
        m.tube((u,v,12.0),(u,v,z-.25),.3,n=6 if not lod else 4,slot='metal',color=METAL,caps=lod>0)
        if not lod:m.tube((u,v,z-.25),(u,v,z),.46,n=8,slot='metal',color='#b3b8b7')
    if not lod:
        for u,v in ((3,3),(20,-16),(-10,-6),(38,10)):hatch(m,u,v,12.05)
        for k,v in enumerate((14,-2,-14)):face(m,(-39.3,v+2),(-39.3,v-2),lambda f,L:bench(f,2,1.6,g(-39.3,v)) if k!=1 else bikes(f,.5,5,1.6,g(-39.3,v)))
draw.angle=A
build=turned(draw)
