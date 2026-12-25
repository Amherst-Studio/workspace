"""Aliki Perroti and Seth Frank Lyceum, Amherst College, opened in 2023.
Read: a restored brick Greek Revival house with a new building wrapped round it, 21,340 square feet, 3 storeys, glued timber frame, solar panels
 on the flat roof, an open common space, ground floor event space, terrace, offices that look west (Buro Happold, WoodWorks); two-storey part beside
 the house along South Pleasant Street in grey stonework with vertical lines, an all-glass part between it and the house, a three-storey office
 wing clad in timber behind the house (Amherst Student, Building Enclosure).
Measured in the public laser scan of 14 May 2024: the whole footprint (the office wing is turned 4.8 degrees against the house), roofs at
 11.1 m (wing) and 10.65 m (stone and glass part), machine room 12.45 m, house eaves 11.2 m and ridge 14.5 m, four chimneys to 15.8 m, a row of
 fins before the street front whose top is open; ground from the south side (0) up to 3.8 m at the street door of the house.
The outline in the map lies 2 to 4 m north-east of the building in the scan; the model stands where the scan and the old record of the house have it.
Record toa-8962 is the house itself. It was kept, so it is part of this model and not on the list of buildings that are gone.
Inferred: storey heights (three of 3.7 m), window rows, the doors in the glass part. Invented: window and board sizes, stone pattern, trim, steps."""
from cloud_newer_common import *
NAME,IDS='cloud_extra_lyceum',[]
ORIGIN=(-423.5,2080.5);ZERO=-0.6;A=-4.9;SHIFT=(0,0);INSIDE=['toa-8962']
RING=[(-12.5,14.9),(-14.8,-11.7),(-6.1,-12.5),(-5.9,-10.6),(2.1,-11.3),(1.9,-13.9),(12.4,-14.9),(13.2,-5.5),(10.7,-5.3),(10.9,-2.7),(13.7,-2.9),(14.8,9.5),(-.1,10.8),(.2,13.8)]
GROUND=[z-ZERO for z in (.79,-.51,-.42,-.3,-.1,-.48,-.4,.85,.88,1.97,1.55,2.92,1.24,1.8)]
UV=[(-17.4,-16.1),(-6.74,-17.),(-6.62,-15.7),(9.55,-15.7),(9.55,-7.),(6.4,-7.),(6.4,-3.58),(9.75,-3.58),(9.75,7.2),(-2.7,7.2),(-2.7,5.2),(-4.87,5.2),(-4.46,10.1),(-15.12,11.)]
_c,_s=math.cos(math.radians(A)),math.sin(math.radians(A));FOOT=[(u*_c-v*_s,u*_s+v*_c) for u,v in UV]
FGROUND=[z-ZERO for z in (-.7,-.58,-.55,-.56,.5,.95,1.0,1.9,3.15,1.2,.61,.61,.5,-.1)]
g=turned_ground(FOOT,FGROUND,A)
ST=['#8f9190','#888a89','#969897','#84878a'];TIM=['#a47b54','#9c7450','#aa825b','#96704c'];DK='#30363a';BR='#94513f';WHT='#dfdcd1';GLZ=('#3a4e55','#435961','#33464d','#4b626a')
WING,NEW=10.95,10.5

def draw(m,b,lod,pieces):
    WALLS.clear();WP=[UV[0],UV[1],UV[12],UV[13]]
    house=gable(-2.7,9.75,-3.58,7.2,11.2,14.5,over=.45,end=.45,c=1.81,slot='roof_slate',color='#5d6166',trim=WHT,thick=.34)
    new=[(-8,-15.7),(7.9,-15.7),(7.9,-7.),(6.4,-7.),(6.4,-3.58),(-2.7,-3.58),(-2.7,5.2),(-8,5.2)]
    Z=tile(UV,[('wing',WP,WING,dict(par=.15)),('house',(-2.7,9.75,-3.58,7.2),11,dict(bodies=[house])),('new',new,NEW,dict(par=.2)),('fins',(7.9,9.6,-15.8,-6.9),0,dict(void=True))],('new',NEW,dict(par=.2)))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);ops=[];out=nb is None or nb['name']=='fins';t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4)
        fr=dict(frame=DK,depth=.16)
        if n=='wing':
            if not out:return dict(color=TIM[0],slot='wood',ops=())
            if s=='W':
                k=11;w=L/k
                for i in range(k):
                    for j,z0 in enumerate((.95,4.65,8.3)):
                        if j==0 and i in(3,):continue
                        ops.append(W_o((i+.5+(.12 if (i+j)%3==0 else -.1))*w,1.35,z0,z0+1.85,1,**fr))
                ops.append(dict(W_o(3.5*w,1.05,round(gz(3.5*w)+.1,2),round(gz(3.5*w)+2.35,2),0,**fr),door=True))
            elif s in'NS':
                k=5;w=L/k
                for i in range(k):
                    for z0 in (.95,4.65,8.3):
                        if (i==2 and z0<1):continue
                        if z0>gz(0)+.3:ops.append(W_o((i+.5)*w,1.25,z0,z0+1.85,1,**fr))
                if s=='N':ops.append(dict(W_o(2.5*w,1.05,round(gz(2.5*w)+.1,2),round(gz(2.5*w)+2.35,2),0,**fr),door=True))
            else:
                for z0 in (1.6,4.65,8.3):ops+=[W_o(L*q_,1.25,z0,z0+1.85,1,**fr) for q_ in ((.28,.72) if L>3 else (.5,))]
            def fn(f,L,o):
                if lod:return
                lo=lambda x:max(gz(x)+.25,.1);panels(f,o,.02,L-.02,lo,WING-.12,TIM,.3,slot='wood',d=.035,gap=.008,joints=(3.75,7.45))
                for zz in (3.7,7.4):q(f,.02,L-.02,zz-.05,zz+.05,.045,DK,'metal')
                for d in o:
                    if d.get('door'):canopy(f,d['x0']-.5,d['x1']+.5,1.2,d['z1']+.25,DK,.14)
            return dict(color='#7c5d41',slot='wood',ops=ops,base=(max(.35,min(gz(0),gz(L))+.2),'concrete','#a09c93'),extra=fn)
        if n=='house':
            tr=dict(frame=WHT,bars=(2,2),head='flat')
            if s=='N':
                for u in (-.6,2.3,5.2,8.1):ops+=[W(X(u),1.05,4.95,6.95,**tr),W(X(u),1.05,8.15,10.05,**tr)]+([W(X(u),.9,2.6,3.3,frame=WHT,bars=(1,0))] if u<3 else [])
            elif s=='E':
                ops+=[W(X(v),1.05,4.95,6.95,**tr) for v in (1.81,4.9)]+[W(X(v),1.05,8.15,10.05,**tr) for v in (-1.3,1.81,4.9)]+[W(X(1.81),1.1,11.7,13.1,frame=WHT,bars=(2,1),arch=False)]
                ops.append(dict(W(X(-1.3),1.2,4.12,6.75,door=True,leaf='#2f4238')))
            elif s=='W' and out:ops+=[W(X(6.2),.95,8.15,10.05,**tr),W(X(6.2),.95,4.95,6.95,**tr)]
            elif s=='S':
                ops+=[W(X(8.1),1.05,4.95,6.95,**tr),W(X(8.1),1.05,8.15,10.05,**tr),W(X(8.1),.9,2.65,3.35,frame=WHT,bars=(1,0))] if out else []
            def fn(f,L,o):
                if lod:return
                for d in o:
                    if d['z0']<3.5 and not d.get('door'):bx(f,d['x0'],d['x1'],0,.05,1.0,d['z0']-.13,'#8f8b83','stone')
                if s in'NS' or out:
                    a,c=0,L;zt=11.2-.36
                    if s in'NS':
                        if out:bx(f,a,c,0,.06,zt-.62,zt-.12,WHT,'wood');bx(f,a,c,0,.14,zt-.12,zt+.02,WHT,'wood')
                    if out:
                        for x in (0,L-.42):
                            bx(f,x,x+.42,0,.07,4.0,zt-.62,WHT,'wood','bdu');bx(f,x-.04 if x else 0,x+.46 if not x else L,0,.11,zt-.86,zt-.62,WHT,'wood')
                if s=='E':
                    zt=11.2-.36;bx(f,0,L,0,.06,zt-.62,zt,WHT,'wood');bx(f,-.3,L+.3,0,.36,zt+.02,zt+.2,WHT,'wood')
                    for v in (.26,3.36):x=X(v);bx(f,x-.2,x+.2,0,.07,4.0,zt-.62,WHT,'wood','bdu')
                    x=X(-1.3)
                    for e in (-1.05,.78):bx(f,x+e,x+e+.27,0,.2,4.1,7.0,WHT,'wood','bd')
                    bx(f,x-1.15,x+1.15,0,.3,7.0,7.45,WHT,'wood');bx(f,x-1.25,x+1.25,0,.4,7.45,7.55,WHT,'wood')
            return dict(color=BR,slot='brick',ops=ops,base=(4.0 if out else 0,'stone','#8f8b83') if out else None,extra=fn)
        # ---- the stone part and the glass between it and the house
        if not out:
            return dict(color=ST[0],slot='stone',ops=(),extra=None)
        glass=(s=='E' and p0[0]<7) or (s=='N')
        if s=='N' and p0[1]<0:glass=True
        def fn(f,L,o):
            z0=max(gz(0),gz(L))+.12;top=NEW-.35
            if glass:
                curtain(f,.08,L-.08,z0,top,max(1,round(L/1.15)),(z0+2.4,5.3,7.6),DK,GLZ,y=-.05,lod=lod,seed=2)
                if not lod:
                    q(f,.08,L-.08,4.8,5.1,.19,'#a47b54','wood')        # edge of the timber floor behind the glass
                    if L>2:
                        c=L/2;f.box(c-1.05,c+1.05,-.24,-.05,z0,z0+2.4,'metal',DK,'bd')
                        for x in (c-1.0,c+.03):f.poly([(x+.08,-.25,z0+.12),(x+.9,-.25,z0+.12),(x+.9,-.25,z0+2.3),(x+.08,-.25,z0+2.3)],'glass','#4b626a')
                        canopy(f,c-1.5,c+1.5,1.4,z0+2.55,DK,.16);f.box(c-1.6,c+1.6,-1.7,0,z0-1.2,z0-.02,'concrete','#aaa79e','bd')
                return
            k=max(1,round(L/2.3));w=L/k
            for i in range(k):                                           # tall glass between stone piers with upright ribs
                a,c=i*w+.42,(i+1)*w-.42
                if (s=='S' and i in(0,k-1)) or c-a<.5:continue
                for a0,a1 in ((.65,4.55),(5.45,9.75)):
                    curtain(f,a,c,max(a0,z0+.3),a1,2 if not lod else 1,(a0+2.7,),DK,GLZ,y=-.03,lod=lod,seed=i,depth=.07)
            if lod:return
            for i in range(k+1):
                for e in (-.3,-.1,.1,.3):
                    x=i*w+e
                    if .05<x<L-.05 and not (s=='S' and (x<w or x>L-w)):bx(f,x-.045,x+.045,0,.16,.2,NEW-.25,ST[(i*3+int(e*10))%4],'stone','bdu')
            for x0,x1 in ((0,w),(L-w,L)) if s=='S' else ():
                n_=max(2,int(w/.2))
                for j in range(n_):x=x0+w*(j+.5)/n_;bx(f,x-.045,x+.045,0,.16,.2,NEW-.25,ST[(j*3)%4],'stone','bdu')
            bx(f,0,L,0,.17,4.85,5.15,ST[1],'stone');bx(f,0,L,0,.2,NEW-.25,NEW+.02,ST[2],'stone')
        return dict(color=ST[0],slot='stone',ops=(),extra=fn,base=(.2,'stone','#77797a') if not glass else None)
    def W_o(x,w,z0,z1,bars,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,bars=(bars,0),**k)
    for z in Z:z['o'].setdefault('decks',('roof_membrane','#c4c5c0'))
    stand(m,Z,lod,-1.2,look,cope='#8b8f8f',g=g)
    # ---- fins before the street front, open above
    n=6 if lod else 13
    for i in range(n):
        v=-15.55+8.4*i/(n-1);m.box(7.98 if not lod else 7.95,9.5,v-.11,v+.11,-.8,10.62,'stone',ST[i%4],'d')
    for u0,u1,z0,z1 in ((9.3,9.56,10.25,10.66),(8.3,8.5,10.3,10.6)):m.box(u0,u1,-15.7,-7.02,z0,z1,'stone',ST[2],'')
    if not lod:m.box(7.92,9.55,-15.62,-7.09,-.9,.06,'concrete','#aaa79e','d')
    # terrace in the corner by the glass
    m.poly([(6.4,-6.98,1.62),(9.6,-6.98,1.62),(9.6,-3.6,1.62),(6.4,-3.6,1.62)],'concrete','#b0ada4');m.poly([(9.6,-6.98,-.4),(9.6,-3.6,-.4),(9.6,-3.6,1.62),(9.6,-6.98,1.62)],'stone',ST[1]);m.poly([(6.4,-6.98,0),(9.6,-6.98,0),(9.6,-6.98,1.62),(6.4,-6.98,1.62)],'stone',ST[1])
    if not lod:
        for i in range(3):m.box(9.6+i*.32,9.6+(i+1)*.32,-6.2,-4.4,.2,1.62-(i+1)*.17,'concrete','#a9a69d' if i%2 else '#b3b0a7','ld')
    # ---- roof: machine room, solar panels, chimneys
    f=Mesh();a=math.radians(-4.8)
    f.box(-8.35,-4.6,-8.75,.35,WING-.3,12.45,'metal_panel','#8a8e8d','d')
    if not lod:
        for i in range(30):
            v=-8.6+i*.3
            for u,s in ((-8.35,-1),(-4.6,1)):f.box(min(u,u+s*.05),max(u,u+s*.05),v,v+.12,WING+.25,12.35,'metal','#737877','')
        for u,v in ((-7.4,-6.3),(-5.5,-6.3),(-6.5,-3.6)):f.tube((u,v,12.45),(u,v,12.75),.5,n=12,slot='metal',color='#6a6f70')
        for i in range(4):
            for j in range(9):
                u,v=-15.4+i*1.75,-15.2+j*2.9
                f.poly([(u,v,WING+.12),(u+1.6,v,WING+.12),(u+1.6,v+1.0,WING+.32),(u,v+1.0,WING+.32)],'glass','#26313d');f.poly([(u+1.6,v+1.0,WING+.02),(u,v+1.0,WING+.02),(u,v+1.0,WING+.32),(u+1.6,v+1.0,WING+.32)],'metal','#8d9294')
    m.add(f,yaw=a)
    for u,v in ((.15,-2.75),(6.55,-2.7),(1.25,6.2),(6.7,6.2)):stack(m,u,v,10.9,15.8,1.2,.75,lod,'#8a4c3c')
    if not lod:vents(m,[house],[(4,4.6)],.5)
draw.angle=A
build=turned(draw)
if __name__=='__main__':raise SystemExit(finish(globals(),'newer','src/map.json, buildings, index 26498'))
