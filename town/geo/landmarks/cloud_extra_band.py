"""George N. Parks Minuteman Marching Band Building, University of Massachusetts, 2011.
Read: dedicated 5 November 2011, 15,000 square feet, two storeys, a 5,500 square foot rehearsal and performance hall, two smaller rehearsal
 rooms, instrument store, offices, "super-insulation and aggressive glazing", LEED Gold (UMass and Kuhn Riddle pages, Wikipedia).
Measured in the public laser scan of 14 May 2024: a roof that rises from the west, south and north walls (7.4 m above the lower floor, slope 1 in 3,
 the north side 3 in 4) to 10.3 m and drops behind that to a flat deck at 8.35 m with the machines; a flat wing on the uphill east side with
 a parapet at 9.0 m; a flat hood 2 m deep round that wing at 7.45 m; a low block on the north, 3.95 m; ducts and units on the deck.
 The ground rises 3 m from west to east: two storeys on Grinnell Way, one on the Hicks Way side.
Inferred: lower floor on the level of the west ground, upper floor on the level of the east ground (3.2 m higher), the hall in the tall west part,
 main door under the hood on the east, instrument doors on the low west side, beside the passage to Grinnell Arena (which is its own building).
Invented: brick below and pale metal panels above, window sizes, colours, lamps. No page describes the outside."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_band',[]
ORIGIN=(-1289.2,38.5);ZERO=-32.3;A=16.0;SHIFT=(.15,1.05)
RING=[(-13.0,-18.6),(13.5,-11.0),(12.1,-5.9),(21.9,-3.1),(17.4,12.5),(15.7,12.0),(13.8,18.7),(3.2,15.7),(2.5,18.2),(-7.7,15.3),(-7.9,16.2),(-21.9,12.2)]
GROUND=[z-ZERO for z in (-32.37,-29.3,-28.97,-29.1,-29.28,-29.41,-30.35,-30.84,-31.07,-31.55,-31.6,-32.31)]
BR='#8a4b3c';BR2='#7a4236';MET=['#b9bcb8','#b2b6b2','#bfc2be'];DK='#3a4144';SEAM='#6d757a';UP=3.25;TRIM='#c9c8bf'
g=turned_ground(RING,GROUND,A)

def draw(m,b,lod,pieces):
    WALLS.clear();R=square(uv(b['ring'],A));W0,E0,E1=-17.7,9.95,18.38;S0,N0=-14.39,17.65;RU,RS,RN=-8.9,-5.,13.45
    U=[(W0-1,S0-1),(E0,S0-1),(E0,RS),(RU,RS),(RU,RN),(-3.18,RN),(-3.18,N0+1),(W0-1,N0+1)]
    Uo=[(W0-.45,S0-.75),(E0+.25,S0-.75),(E0+.25,RS+.12),(RU+.12,RS+.12),(RU+.12,RN-.12),(-2.95,RN-.12),(-2.95,N0+.3),(W0-.45,N0+.3)]
    big=Body(Uo,[W_(W0,7.42,.33),S_(S0,7.53,.303),N_(N0,7.62,.75)],'roof_seam',SEAM,trim=DK,thick=.28);big.cheek=('metal_panel',MET[1])
    hood=Body([(E0,-9.4),(E1+2.,-9.4),(E1+2.,7.15),(E1,7.15),(E1,-6.7),(E0,-6.7)],[(0,0,7.45)],'roof_membrane','#8d8f8a',trim=DK,thick=.34)
    Z=tile(R,[('tall',U,9,dict(bodies=[big])),('low',(-3.4,7.7,14.0,18),3.7,dict(par=.25)),('hood',(E1,30,-20,20),7,dict(bodies=[hood],open=True)),('hood',(E0,30,-20,-6.7),7,dict(bodies=[hood],open=True))],('flat',8.35,dict(par=.65)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);gz=lambda x:g(p0[0]+(p1[0]-p0[0])*x/L+(p1[1]-p0[1])/L*.4,p0[1]+(p1[1]-p0[1])*x/L-(p1[0]-p0[0])/L*.4)
        out=nb is None or nb['o'].get('open');ops=[];tr=dict(frame='#d8d7cf')
        if not out and n=='flat' and s=='N':
            for u in (-1.6,2.1,5.8):ops.append(W(X(u),2.4,5.1,7.4,bars=(2,1),**tr))
            return dict(color=MET[1],slot='metal_panel',ops=ops,extra=lambda f,L,o:None if lod else panels(f,o,.05,L-.05,3.8,8.75,MET,.62,joints=(7.6,)))
        if not out:return dict(color=MET[1],slot='metal_panel',ops=(),extra=(lambda f,L,o:None if lod else panels(f,o,.05,L-.05,lambda x:at(f.low,min(max(x,.01),L-.01))+.08,lambda x:at(f.top,min(max(x,.01),L-.01))-.25,MET,1.2)))
        if n=='tall' and s=='W':
            for v in (-11.2,-7.4,-3.6,.2,9.6,13.4):ops.append(W(X(v),2.5,4.0,6.6,bars=(2,1),**tr))
            ops+=[W(X(4.7),4.6,3.75,6.9,bars=(4,2),**tr),W(X(4.7),1.9,.08,2.35,door=True,frame=DK),dict(roll(X(-9.3),3.2,.06,2.95,'#8d9396'),nostep=True),dict(roll(X(-4.9),3.2,.06,2.95,'#8d9396'),nostep=True)]
            for v in (-.9,.9,9.,11.4,13.8):ops.append(W(X(v),1.3,1.1,2.5,bars=(1,0),**tr))
        elif n=='tall' and s=='S':
            for u in (-14.6,-10.6,-6.6,-2.6,1.4,5.4):ops.append(W(X(u),2.7,3.95,6.65,bars=(2,1),**tr))
            for u in (-14.6,-10.6):ops.append(W(X(u),1.8,1.2 if u<-12 else 1.55,2.7,bars=(1,0),**tr))
            ops.append(W(X(8.3),1.05,3.05,5.2,door=True,solid=True,leaf=DK))
        elif n=='tall' and s=='N':
            for u in (-15.2,-11.6,-8,-4.9):ops+=[W(X(u),1.7,4.1,6.4,bars=(1,1),**tr)]+([W(X(u),1.7,1.25,2.6,bars=(1,0),**tr)] if u<-5 else [])
        elif n=='tall' and s=='E' and p0[1]<0:
            for v in (-12.1,-9.):ops.append(W(X(v),1.9,4.05,6.6,bars=(1,1),**tr))
        elif n=='flat' and s=='E':
            zd=UP+.05
            for v in (-4.2,3.8):ops.append(W(X(v),3.6,3.75,6.5,bars=(3,1),**tr))
            ops+=[W(X(-.2),1.9,zd,zd+2.3,door=True,frame=DK)] if abs(p0[1]+.2)<L+9 else []
            if max(p0[1],p1[1])>9:ops.append(W(X(10.6),3.2,3.9,6.5,bars=(3,1),**tr))
            for v in (-4.2,-.2,3.8,10.6):ops.append(W(X(v),3.0,7.6,8.4,bars=(3,0),**tr))
        elif n=='flat' and s=='S':
            for u in (12.2,16.0):ops+=[W(X(u),2.6,3.9,6.5,bars=(2,1),**tr),W(X(u),2.6,7.6,8.4,bars=(2,0),**tr)]
        elif n=='flat' and s=='N':
            for u in (9.6,12.9,16.2):ops.append(W(X(u),2.0,4.1,6.4,bars=(1,1),**tr))
        elif n=='low' and s=='N':
            for u in (-1.2,1.3):ops.append(W(X(u),1.5,2.1,3.2,bars=(1,0),**tr))
            zd=round(gz(X(5.2))+.1,2);ops.append(W(X(5.2),1.9,zd,zd+2.2,door=True,solid=True,leaf='#7f8689',nostep=True))
        ops=[o for o in ops if o]
        def fn(f,L,o):
            if lod:return
            split=UP+.3 if n!='low' else 9;hi=lambda x:min(at(f.top,min(max(x,.01),L-.01)),99)-(.3 if n=='tall' else .24);lo=lambda x:max(split,gz(x)+.35)
            if n!='low':
                panels(f,o,.05,L-.05,lo,hi,MET,.62,joints=(7.2,) if n=='flat' else ())
                bx(f,.02,L-.02,0,.09,split-.16,split-.02,TRIM,'stone') if max(gz(0),gz(L))<split-.3 else None
            for d in o:
                if d.get('door') and not d.get('roll') and n=='tall':bx(f,d['x0']-.5,d['x1']+.5,0,1.2,d['z1']+.3,d['z1']+.46,DK,'metal');lamp(f,d['x1']+.45,d['z1']-.1)
                elif d.get('roll'):lamp(f,d['x1']+.4,d['z1']-.2)
            if n=='tall' and s=='W':
                for x in (.5,L*.33,L*.68,L-.5):
                    if all(not d['x0']-.15<x<d['x1']+.15 for d in o):spout(f,x,z1=7.1,color='#8d9396')
            if n=='low':meter(f,X(3.2),n=2)
        return dict(color=BR if s in'WE' else BR2,slot='brick',ops=ops,base=(.35,'concrete','#99978f') if s=='W' else None,extra=fn)
    for z in Z:z['o'].setdefault('decks',('roof_membrane','#b9bab5'))
    stand(m,Z,lod,-1.2,look,cope=DK,g=g)
    # hood: slim posts, soffit light is left to the game
    P=[(E1+1.75,v) for v in (-9.1,-4.6,-.1,4.4,6.85)]+[(E0+4.2,-9.1)]
    for u,v in P:m.tube((u,v,g(u,v)-.6),(u,v,7.12),.11,n=6 if lod else 10,slot='metal',color=DK,caps=False)
    # paving under the hood
    if not lod:
        for a in ((E1+.02,E1+2.0,-9.2,7.0),(E0+.5,E1+.02,-9.2,-6.75)):m.box(a[0],a[1],a[2],a[3],2.2,UP+.03,'concrete','#a9a69d','d')
    # ---- machines on the deck (measured places and heights)
    D=8.37
    for a in ((-3.6,-1.2,2.3,12.),(3.2,5.1,1.2,12.),(-3.6,5.1,.2,1.3),(6.6,10.4,-1.,8.5)) if not lod else ():m.box(a[0],a[1],a[2],a[3],D+.35,9.58,'metal_panel','#a7abab','');m.box(a[0]+.2,a[1]-.2,a[2]+.2,a[3]-.2,D,D+.35,'metal','#6f7374','du')
    for a,h in (((-.1,2.6,5.1,9.4),10.25),((-1.6,3.,2.5,4.),10.4),((0.2,3.,-2.8,-.6),9.7),((10.9,13.4,5.6,10.1),10.05),((9.,13.7,2.6,4.),10.0)):unit(m,*a,D,h,lod=lod,fans=2)
    if not lod:
        m.box(-5.4,9.6,-4.6,-3.5,D+.3,9.55,'metal_panel','#a7abab','')
        for u,v in ((-6.5,2),(-6.5,8),(15,-3),(15.5,9),(9,12.5)):m.tube((u,v,D-.05),(u,v,D+.7),.09,n=7,slot='metal',color='#777d7f')
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 1147'))
