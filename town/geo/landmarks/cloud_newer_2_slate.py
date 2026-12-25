"""Fieldstone Slate, student housing at Lincoln and Massachusetts Avenues, University of Massachusetts Amherst, opened in autumn 2023.
Read: about 320,000 square feet, 623 beds, five storeys (OpenStreetMap), courtyard; ground floor along Massachusetts Avenue with shop-like glass
 fronts, cafe and climbing wall (UMass, RFS Engineering); face brick Endicott Dark Ironspot Velour, a nearly black brown (Spaulding Brick);
 brick on the side towards the campus, lap siding of two widths elsewhere, a raised link over the way into the courtyard (DiMella Shaffer).
Measured in the public laser scan of 14 May 2024: flat roof 19.05 m above z=0 all over, a parapet, rows of roof units 1.5 to 2.7 m high along
 the middle of every wing, bent eastern wing, narrow link to it with ground returns under it (so it is open below), ground that rises 2.5 to 3 m towards the south and in the courtyard.
The outline of the record lies 4.3 m east and 0.9 m south of the building in the scan and in OpenStreetMap; the model stands at the place in the
 scan (MOVE), because the paths of the game run round that place and would cross the building at the outline.
Inferred: the brick covers the outer walls of the north wing and the north end of the eastern one; ground floor 4.9 m, four upper floors of 3.45 m; the glass fronts are on the north side, which faces Massachusetts Avenue.
Invented: colours of the siding, columns under the link, width and rhythm of the windows, metal panels beside them, glass ends of the wings, entrances, canopies, lamps."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
NAME,IDS='cloud_newer_2_slate',['ma-115540_904285']
ORIGIN=(-915.28,614.63);ZERO=-24.7;A=17.6;SHIFT=(0.,0.);MOVE=(-4.3,.9)
from json import load as _load
_c=[p[2] for p in _load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','scan','ground-newer-2.json')))[IDS[0]]['corners_x_y_ground']]
SEAT={IDS[0]:seat_of(_c,ZERO)}
BR='#5b4c48';BR2='#4c3f3c';ZN=['#b8b2a6','#aea89c','#c1bbb0'];DK='#2c3033';GLS=['#3d5158','#465c64','#354850'];GLZ=('#3d5158','#465c64','#364950','#4e656d');CU='#9a6b45'
SD='#7f878b';SD2='#5d6468';SD3='#b4b8b6';LINK=[(18.56,45.93),(28.26,45.93),(31.39,50.22),(20.09,50.34)]
TOP=18.95;G1=4.9;H=3.45

def draw0(m,b,lod,pieces):
    WALLS.clear();r=[(round(x,2),round(y,2)) for x,y in uv(b['ring'],A)];g_=turned_ground(b['ring'],[z-ZERO for z in _c],A);g=lambda u,v:g_(u+MOVE[0],v+MOVE[1])
    Z=tile(r,[('link',LINK,TOP,dict(par=.35,open=True,decks=('roof_membrane','#c9cbc7')))],('all',TOP,dict(par=.35,decks=('roof_membrane','#c9cbc7'))))
    def look(z,nb,L,s,p0,p1):
        t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4);seed=int(abs(p0[0]*3+p0[1]*7));mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
        hi=max(gz(0),gz(L/2),gz(L));lo=min(gz(0),gz(L));front=s=='N' and mid[1]>50 and L>14;end=8<L<23 and not front;link=False;brick=(s=='N' and mid[1]>50) or (mid[1]>38.5 and mid[0]<21) or (mid[1]>48 and mid[0]>40);hall=mid[1]>45 and 18<mid[0]<33 and 4<L<6
        def fn(f,L,o):
            def rows(x0,x1,first):
                k=max(1,round((x1-x0)/4.0));w=(x1-x0)/k
                for i in range(k):
                    for j in range(first,5):
                        z0=G1+H*(j-1)+.62 if j else max(gz(x0+i*w),gz(x0+(i+1)*w),0)+.75;z1=G1+H*(j-1)+2.75 if j else G1-.45
                        if z1-z0<.75:continue
                        e=(i+j)%2;a=x0+i*w+(.42 if e else w-.42-1.75);flat_window(f,a,a+1.75,z0,z1,DK,GLS[(i*5+j*3+seed)%3],2 if (i+j)%3 else 1,None,.13 if j else 0,1 if e else -1,ZN[1])
                        if j and w>2.95:q(f,a+1.8 if e else a-.75,a+2.5 if e else a-.05,z0,z1,.02,ZN[(i+j*2)%3],'metal_panel')
            def far(x0,x1,first):
                for j in range(first,5):q(f,x0+.5,x1-.5,G1+H*(j-1)+.7 if j else max(hi,0)+1,G1+H*(j-1)+2.7 if j else G1-1,.03,GLS[0],'glass')
            draw_=far if lod else rows
            if hall:                                                          # the walls under and behind the link: doors on both sides of the way
                curtain(f,.3,L-.3,max(hi,0)+.1,G1-.6,3,(max(hi,0)+2.6,),DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.12)
            elif link:
                curtain(f,.15,L-.15,hi+.35,TOP-.5,max(2,round(L/1.4)),[v for j in range(4) for v in (G1+H*j-.4,G1+H*j+.1)],DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.14)
            elif front:                                                       # glass fronts under a row of brick piers
                n=max(2,round(L/6.4));w=L/n;draw_(.3,L-.3,1)
                for i in range(n):
                    a,c=i*w+.55,(i+1)*w-.55;z0=max(gz(a),gz(c))+.12;curtain(f,a,c,z0,G1-.75,4,(z0+2.5,),DK,GLZ,y=-.05,lod=lod,seed=i,depth=.12)
                    if lod:continue
                    if i%2==1:
                        x=(a+c)/2;f.box(x-.98,x+.98,-.22,-.05,z0,z0+2.45,'metal',DK,'bd')
                        for e in (-.93,.03):f.poly([(x+e+.07,-.23,z0+.1),(x+e+.83,-.23,z0+.1),(x+e+.83,-.23,z0+2.35),(x+e+.07,-.23,z0+2.35)],'glass',GLZ[3])
                    f.box(a-.1,c+.1,-1.5,0,G1-.72,G1-.52,'metal_panel',CU if i%2 else DK,'b')
                    f.box(i*w+.02 if i else .02,i*w+.2,-.22,0,G1-1.6,G1-1.2,'metal','#d9cfae','b')
                if not lod:bx(f,0,L,0,.08,G1-.12,G1+.1,BR2,'brick')
            elif end:                                                         # wing ends: lounges behind glass, bedrooms beside them
                c=L/2;w=min(4.2,L*.3);z0=max(gz(c-w/2),gz(c+w/2))+.3;curtain(f,c-w/2,c+w/2,z0,TOP-.45,3,[v for j in range(4) for v in (G1+H*j-.4,G1+H*j+.1)],DK,GLZ,y=-.05,lod=lod,seed=seed,depth=.2)
                draw_(.4,c-w/2-.35,1);draw_(c+w/2+.35,L-.4,1)
                if not lod:
                    for x in (c-w/2-.14,c+w/2+.04):bx(f,x,x+.1,0,.36,z0,TOP-.3,CU,'metal_panel','bdu')
            elif L>4:
                d=L*.5 if L>30 else None                                     # a door to the courtyard or the street in the middle of long walls
                if d is None or lod:draw_(.3,L-.3,0)
                else:
                    a,c=d-1.9,d+1.9;draw_(.3,a-.3,0);draw_(c+.3,L-.3,0);z0=max(gz(a),gz(c))+.12
                    curtain(f,a,c,z0,TOP-.45,3,[z0+2.5,G1-.35]+[v for j in range(4) for v in (G1+H*j-.4,G1+H*j+.1) if v>G1],DK,GLZ,y=-.05,seed=seed,depth=.2)
                    f.box(d-.98,d+.98,-.25,-.05,z0,z0+2.45,'metal',DK,'bd')
                    for e in (-.93,.03):f.poly([(d+e+.07,-.26,z0+.1),(d+e+.83,-.26,z0+.1),(d+e+.83,-.26,z0+2.35),(d+e+.07,-.26,z0+2.35)],'glass',GLZ[3])
                    f.box(a-.2,c+.2,-1.8,0,z0+2.62,z0+2.82,'metal_panel',CU,'b');f.box(d-1.6,d+1.6,-2.,0,z0-.9,z0-.02,'concrete','#aaa79e','bd')
            if not lod and L>4:
                bx(f,-.02,L+.02,0,.12,TOP+.08,TOP+.37,DK,'metal_panel')
                if not brick:                                                # siding: a darker ground floor, some bays lighter
                    k=max(1,round((L-.6)/4.0));w=(L-.6)/k;bx(f,0,L,0,.05,G1+.1,G1+.24,ZN[1],'metal_panel')
                    q(f,0,L,max(lo,0)+.45,G1+.1,.005,SD2,'clapboard')
                    for i in range(2,k-1,5):q(f,.3+i*w,.3+(i+2)*w,G1+.24,TOP+.08,.006,SD3,'clapboard')
                elif not front and not hall:bx(f,0,L,0,.04,G1+.12,G1+.26,BR2,'brick')
        return dict(color=BR if brick or hall else SD,slot='brick' if brick or hall else 'clapboard',ops=(),base=(max(lo+.45,.2),'concrete','#8d8a83') if not front else None,extra=fn)
    stand(m,Z,lod,-1.4,look,cope=DK,g=g)
    # ---- the link over the way into the courtyard: glass on both sides, a soffit, round columns
    zl=G1-.35
    for a,b_ in ((LINK[0],LINK[1]),(LINK[2],LINK[3])):
        face(m,a,b_,lambda f,L:(curtain(f,.02,L-.02,zl+.45,TOP+.1,round(L/1.4),[v for j in range(1,4) for v in (G1+H*j-.4,G1+H*j+.1)],DK,GLZ,y=0,lod=lod,depth=.1),bx(f,0,L,-.0,.14,zl,zl+.45,CU,'metal_panel',''),bx(f,0,L,-.0,.14,TOP+.1,TOP+.37,DK,'metal_panel','')))
    flat(m,Polygon(LINK),zl+.02,'metal_panel','#a37a55',up=False)
    if not lod:
        for u,v in ((21.6,46.7),(25.2,46.7),(22.6,49.6),(26.4,49.6)):m.tube((u,v,-.4),(u,v,zl+.03),.24,n=10,slot='concrete',color='#b3b1a9',caps=False)
    # ---- roof units, in the places of the scan (moved onto the outline)
    f=lambda u0,u1,v0,v1,h,n:unit(m,u0,u1,v0,v1,TOP,TOP+h,lod=lod,fans=0 if lod else n,louvre=h>2.2)
    for u0,u1,v0,v1,h,n in ((-32.4,-28.2,39.3,45.3,2.7,0),(-32.5,-24.7,47.3,48.7,1.4,2),(-23.5,-17.5,47.3,48.7,1.4,2),(-16.5,-10.5,47.3,48.7,1.4,2),(-9.5,-1.5,47.3,48.7,1.4,2),(-16,-11.6,45,46.8,1.6,1),(2,8.5,45,49.5,1.7,1),
        (-35,-33.6,17,31,1.4,0),(-35,-33.6,3,7,1.5,1),(-35,-33.6,-10,1,1.5,0),(-33,-30.8,8.6,13.2,2,1),(-33,-30.8,-19,-14.5,2,1),
        (-31,-23,-52.4,-51,1.4,2),(-22,-13.5,-52.4,-51,1.4,2),(-13,-8,-51.6,-49,2.5,1),(-3,2.5,-52.4,-51,1.4,1),(3.5,9.8,-52.4,-51,1.4,2)):f(u0,u1,v0,v1,h,n)
    for v,u,l,w,h,n in ((40.5,36.6,3,3.4,2.6,1),(35.1,40.8,6.5,3.6,3,0),(28,32,4.5,2,2,1),(20.5,31.5,8,1.4,1.4,0),(14,27.6,2.6,5.4,1.9,1),(6,31.2,6,1.4,1.4,0),(0,31.8,6,1.4,1.4,0),(-24.5,35.2,4.6,2.2,2,1),(-35,39,5,1.4,1.4,0),(-45,40.5,9,1.4,1.4,2)):
        k=Mesh();unit(k,-w/2,w/2,-l/2,l/2,TOP,TOP+h,lod=lod,fans=0,louvre=h>2.2);m.add(k,at=(u,v,0),yaw=math.radians(10 if v<12 else -13))
def draw(M_,b,lod,pieces):
    m=Mesh();draw0(m,b,lod,pieces);M_.add(m,at=(*MOVE,0))
draw.angle=A
build=turned(draw)
