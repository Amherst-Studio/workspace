"""Fieldstone Artisan, graduate housing south of Fieldstone Slate, University of Massachusetts Amherst, opened in autumn 2023.
Read: 120,000 square feet, 200 beds (RFS Engineering); lap siding of two widths in varied colours, set back from the street (DiMella Shaffer).
Measured in the public laser scan of 14 May 2024: roof 14.0 m above the ground, the western ends of both wings one storey lower at 10.5 m,
 stair tower of 16.9 m in the north-east, rows of small roof units along the middle of every wing, ground.
Inferred: four storeys, not the five of a rental listing: four floors on this outline, less the two lower ends, are exactly 120,000 square feet.
Invented: colours of the siding, rhythm of the windows, entrances in the middle of the east side and of the courtyard, canopies, lamps."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_artisan',[]
ORIGIN=(-897.1,730.7);ZERO=-20.3;A=12.0;SHIFT=(.4,0)
RING,_z=outline('map 26464',ORIGIN);GROUND=[z-ZERO for z in _z]
g=turned_ground(RING,GROUND,A)
INSIDE=['toa-12683']                                                       # an 11 m2 hut of the old survey, all of it inside this outline
SD='#b7ab95';SD2='#6d675f';SD3='#8f5f42';DK='#2f3234';ZN='#8b8376';GLS=['#3d5158','#465c64','#354850'];GLZ=('#3d5158','#465c64','#364950','#4e656d')
G1,H=3.8,3.4;TOP,LOW=13.85,10.35

def draw(m,b,lod,pieces):
    WALLS.clear();r=square([(round(x,2),round(y,2)) for x,y in uv(b['ring'],A)])
    low=[[(-40,40),(-40,14),(-15.9,14),(-15.9,21),(-18.4,21),(-18.4,40)],[(-40,-40),(-17.8,-40),(-17.8,-19.7),(-15.8,-19.7),(-15.8,-13),(-40,-13)]]
    dk=('roof_membrane','#c9cbc7');Z=tile(r,[('low',Polygon(p).exterior.coords[:-1],LOW,dict(par=.3,decks=dk)) for p in low],('tall',TOP,dict(par=.3,decks=dk)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];top=z['deck']+.3;t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4);mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);fl=4 if n=='tall' else 3;seed=int(abs(mid[0]*3+mid[1]*5))
        if nb is not None:                                                    # the top storey above a lower end: a door to the roof and two windows
            def fn(f,L,o):
                if L<4:return
                for x in (L*.25,L*.75):flat_window(f,x-.85,x+.85,LOW+1.,LOW+2.75,DK,GLS[1],2,None,.12 if not lod else 0,0,lod=lod)
            return dict(color=SD3,slot='clapboard',ops=(),extra=fn)
        lo=min(gz(0),gz(L/2),gz(L));main=(s=='E' and L>40) or (s=='W' and 20<L and 0<mid[0]<20);end=s=='W' and mid[0]<-25 and L>9
        def fn(f,L,o):
            def rows(x0,x1,first=0):
                k=max(1,round((x1-x0)/3.4));w=(x1-x0)/k
                if lod:
                    for j in range(first,fl):q(f,x0+.4,x1-.4,G1+H*(j-1)+.8 if j else gz((x0+x1)/2)+1,G1+H*(j-1)+2.7 if j else G1-.7,.03,GLS[0],'glass')
                    return
                for i in range(k):
                    c=x0+(i+.5)*w;wide=(i+seed)%4==1;a=1.15 if wide else .8;q(f,c-a-.14,c+a+.14,G1+.25,top-.32,.008,SD2 if (i//2)%3 else SD3,'clapboard')
                    for j in range(first,fl):
                        z0=G1+H*(j-1)+.72 if j else max(gz(c-1),gz(c+1))+.95;z1=G1+H*(j-1)+2.75 if j else G1-.6
                        if z1-z0>.8:flat_window(f,c-a,c+a,z0,z1,DK,GLS[(i*5+j*3+seed)%3],2,None,.12 if j else 0,1 if (i+j)%2 else -1,ZN)
            if main:                                                          # entrance hall with glass over all floors
                c=L*.5;zz=max(gz(c-3),gz(c+3))+.12;a,e=c-3.2,c+3.2;rows(.4,a-.4);rows(e+.4,L-.4)
                curtain(f,a,e,zz,top-.55,5,[zz+2.6]+[v for j in range(fl-1) for v in (G1+H*j-.35,G1+H*j+.1)],DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.2)
                if not lod:
                    doors(f,c,zz);f.box(a-.6,e+.6,-2.4,0,zz+2.75,zz+2.98,'metal_panel',SD3,'b')
                    for x in (a-.3,e+.3):f.box(x-.09,x+.09,-2.25,-2.07,zz-.6,zz+2.75,'metal',DK,'du')
                    f.box(a-.6,e+.6,-2.6,0,zz-1.,zz-.02,'concrete','#aaa79e','bd')
                    for x in (a-.16,e+.06):bx(f,x,x+.1,0,.4,zz,top-.3,SD3,'metal_panel','bdu')
            elif end:
                c=L/2;rows(.4,c-2.1);rows(c+2.1,L-.4);zz=max(gz(c-2),gz(c+2))+.15
                curtain(f,c-1.8,c+1.8,zz,top-.6,3,[zz+2.6]+[v for j in range(fl-1) for v in (G1+H*j-.35,G1+H*j+.1)],DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.18)
                if not lod:doors(f,c,zz);f.box(c-2,c+2,-1.6,0,zz+2.7,zz+2.88,'metal_panel',DK,'b');f.box(c-1.8,c+1.8,-1.9,0,zz-.9,zz-.02,'concrete','#aaa79e','bd')
            elif L>3:rows(.4,L-.4)
            if not lod:
                q(f,0,L,max(lo,0)+.42,G1+.1,.004,'#a0947d','clapboard');bx(f,0,L,0,.05,G1+.1,G1+.24,ZN,'metal_panel');bx(f,-.02,L+.02,0,.12,top-.3,top+.02,DK,'metal_panel')
        return dict(color=SD,slot='clapboard',ops=(),base=(max(lo,0)+.42,'concrete','#8d8a83'),extra=fn)
    stand(m,Z,lod,-1.2,look,cope=DK,g=g)
    # ---- roofs
    m.box(15.1,21.4,15.2,22.7,TOP,16.75,'clapboard',SD2,'d');m.box(14.9,21.6,15.0,22.9,16.75,16.95,'metal_panel',DK,'')
    U=[(.2,4.6,24.3,26.4,1.7,2),(-1.4,3.1,-25.6,-23.5,1.7,2),(22.8,25.7,.2,5,1.8,1)]
    for u in (-14.4,-11.8,-9.4,-6,6,8.6,12,14.4):U.append((u-.9 if u<0 else u-.8,u+.9 if u<0 else u+.8,23.1,24.2,1.05,1))
    for u in (-12.6,-10,-7.4,-2.8,7.2,9.6,12,15.8):U.append((u-.9,u+.9,-23.5,-22.4,1.05,1))
    for v in (21,18.4,13,-5.2,-7.6,-11.8,-14.2):U.append((22.4,23.5,v-1,v+1,1.05,1))
    for u0,u1,v0,v1,h,n in U:unit(m,u0,u1,v0,v1,TOP,TOP+h,lod=lod,fans=n if h>1.5 or (u0+v0)%2<1 else 0,louvre=h>1.5)
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer-2','src/map.json, buildings, index 26464'))
