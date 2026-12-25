"""Worcester Commons, dining hall on North Pleasant Street, University of Massachusetts Amherst, opened in October 2020.
Read: 87,000 square feet on three storeys; ground floor with cafe, market, lounges and bakery, dining hall on the second, restaurant on the third;
 plaza on the west side, wood-framed glass (UMass planning book); two large bays with floor-to-ceiling wooden curtain walls (Perry Dean Rogers);
 "pulled brick with slate block base" (name of a rendering in the planning book). OpenStreetMap has the parts: brick block of three storeys, black
 brick ground floor set back on the west, glass second storey over it that goes round the south-west corner, thin concrete roof 3.6 m further out,
 metal roof along the east side, main entrance in the north-west corner of the black ground floor. All of them agree with the scan.
Measured in the public laser scan of 14 May 2024: roof 14.45 m, parapet 15.6 m, thin roof 8.9 m, second glass bay round the north-west corner with
 its roof at 9.4 m, metal roof 4.3 m, sunken yard for machines (10.2 m) open to the east, all machines, fans and hatches on the roof.
The outline of the record lies 3.2 m east and 2.8 m south of the building in the scan and in OpenStreetMap; the model stands at the place in the scan,
 because the paths of the game run round that place and would cross the ground floor at the outline.
Inferred: floors at 4.3 m and 8.95 m; loading doors under the metal roof, beside the road for lorries.
Invented: colour of the brick, windows of the north, east and south side and of the third storey, doors on the north and south side, lamps."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_common import *
NAME,IDS='cloud_newer_2_worcester',['ma-115601_905255']
ORIGIN=(-830.22,-359.63);ZERO=-23.2;A=25.0;SHIFT=(0.,0.)
_r,_z=outline(IDS[0],ORIGIN);SEAT={IDS[0]:seat_of(_z,ZERO)};_g=turned_ground(_r,[z-ZERO for z in _z],A)
g=lambda u,v:_g(u+SHIFT[0],v+SHIFT[1])
BR,BR2='#8c5c49','#7a4e3e';SL,SL2='#4b5054','#3e4347';BK='#2f2e30';DK='#2b2e30';WO='#a9774a';CO='#a5a29a';GLS='#3f545c';GLZ=('#3d5158','#465c64','#364950','#4e656d')
TOP,F2,F3=14.45,4.3,8.95
P=[(-21.2,-28.4),(15.6,-28.4),(15.6,39.3),(-16.2,39.3),(-16.2,4.8),(-21.2,4.8)]

def glassbay(m,poly,z0,z1,sides,plate,zp,lod,seed=0):
    """Hanging glass room: wooden curtain walls on the edges of poly named in sides, soffit, thin concrete roof plate at zp."""
    for i in sides:
        a,b=poly[i],poly[(i+1)%len(poly)]
        def fn(f,L):
            n=max(1,round(L/1.55));curtain(f,.02,L-.02,z0+.3,z1,n,(z0+1.25,z1-1.0),WO,GLZ,y=0,lod=lod,seed=seed+i,depth=.2,w=.09,slot='wood')
            bx(f,0,L,-.0,.1,z0,z0+.3,DK,'metal_panel','')
        face(m,a,b,fn)
    flat(m,Polygon(poly),z0+.01,'metal_panel','#8f6a48',up=False)
    X=shp.geometry.polygon.orient(Polygon(plate));flat(m,X,zp,'roof_membrane','#b9b8b2');flat(m,X,zp-.28,'concrete',CO,up=False)
    C=list(X.exterior.coords)
    for a,b in zip(C,C[1:]):m.poly([(*a,zp-.28),(*b,zp-.28),(*b,zp),(*a,zp)],'concrete',CO)

def draw(M_,b,lod,pieces):
    m=Mesh();WALLS.clear();dk=('roof_membrane','#c9cbc7')
    Z=tile(P,[('base',(-21.2,-16.2,-28.4,4.8),4.0,dict(par=0.,decks=dk)),('well',(4.6,15.6,-4.2,29.3),10.2,dict(par=.45,decks=('roof_membrane','#a9aca8')))],('main',TOP,dict(par=1.15,decks=dk,inner=BR2,copeslot='metal')))
    def look(z,nb,L,s,p0,p1):
        n=z['name'];X=along(s,p0);t=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;gz=lambda x:g(p0[0]+t[0]*x+t[1]*.4,p0[1]+t[1]*x-t[0]*.4);out=nb is None
        fr=dict(frame=DK,sill=False,head=None,depth=.25);ops=[]
        if n=='base':                                                       # black ground floor under the glass room, facing the plaza
            if not out:return None
            def fn(f,L,o):
                z0=round(max(gz(.3),gz(L-.3),0)+.1,2)
                if s=='W':
                    e=X(.6)
                    for a,c in ((X(.6)-1.6,X(.6)+1.6),(X(-3),X(-8.4)),(X(-10),X(-15.4)),(X(-17),X(-22.4)),(X(-24),X(-27.6))):
                        a,c=min(a,c),max(a,c);curtain(f,a,c,z0+(0 if abs(a+1.6-e)<.1 else .35),3.65,max(2,round((c-a)/1.4)),(z0+2.6,),WO,GLZ,y=-.04,lod=lod,seed=int(a),depth=.12,slot='wood')
                    if not lod:doors(f,e,z0,2.1);doors(f,X(-12.7),z0+.02,1.9)
                elif L>4:
                    curtain(f,.7,L-.7,z0+(.35 if s=='S' else 0),3.65,3,(z0+2.6,),WO,GLZ,y=-.04,lod=lod,seed=4,depth=.12,slot='wood')
                    if not lod and s=='N':doors(f,L/2,z0)
            return dict(color=BK,slot='brick',ops=(),base=(.3,'stone',SL2),extra=fn)
        if not out:                                                         # walls round the machine yard, and the wall over the glass room
            if nb['name']=='base' and L>10:
                k=round(L/4.1);w=L/k;ops=[W((i+.5)*w,2.5 if i%3 else 1.4,F3+1.05,F3+3.95,bars=(1 if i%3 else 0,1),glass=GLS,**fr) for i in range(k)]
                return dict(color=BR,slot='brick',ops=ops,extra=lambda f,L,o:None if lod else [bx(f,d['x1']+.02,d['x1']+.55,0,.05,d['z0'],d['z1'],WO,'wood') for d in o[::2]])
            return dict(color='#8f9597',slot='metal_panel',ops=())
        top=TOP+1.15 if n=='main' else 10.65;cov=lambda x:(s=='W' and p0[0]+t[0]*x<-15 and p0[1]+t[1]*x>30.4) or (s=='N' and p0[0]+t[0]*x<6.4) or (s=='S' and p0[0]+t[0]*x<1.6)
        k=max(1,round(L/4.1));w=L/k;xs=[(i+.5)*w for i in range(k)];dock=[X(v) for v in (-19.5,-14.2,-8.9)] if s=='E' and p0[1]<-20 else []
        for i,x in enumerate(xs):
            a=2.5 if i%3 else 1.4
            if not cov(x-a/2) and not cov(x+a/2):ops.append(W(x,a,F2+.75,F3-.75,bars=(1 if i%3 else 0,1),glass=GLS,**fr))
            if n=='main':ops.append(W(x,a,F3+1.05,F3+3.95,bars=(1 if i%3 else 0,1),glass=GLS,**fr))
            if not dock and s!='N' and i%2==0:ops.append(W(x,2.5,1.1,3.3,bars=(1,0),glass=GLS,**fr))
        if s=='E' and n=='well':ops=[o for o in ops if o['z0']>4 or (o['x0']+o['x1'])/2>9]
        for x in dock:z0=round(gz(x)+.85,2);ops.append(W(x,3.3,z0,z0+2.85,door=False,bars=(0,5),glass='#8d9294',frame='#a5aaab',sill=False,head=None,depth=.18))
        if dock:x=X(-24.8);z0=round(gz(x)+.08,2);ops.append(W(x,1.1,z0,z0+2.3,door=True,leaf='#4a5054',**{**fr,'depth':.18}))
        def fn(f,L,o):
            z0=round(max(gz(.4),gz(L-.4),0)+.1,2)
            holes=sorted((d['x0']-.02,d['x1']+.02,d['z0'],d['z1']) for d in o if d['z0']<F2-.1)
            if s=='N' and n=='main':                                        # way in from the north under the second glass room
                a,c=sorted((X(-13.5),X(3.4)));curtain(f,a,c,z0,3.65,10,(z0+2.6,),WO,GLZ,y=-.1,lod=lod,seed=6,depth=.14,slot='wood');holes.append((a,c,-9,9))
                if not lod:doors(f,(a+c)/2,z0,2.1,d=.1);doors(f,(a+c)/2+2.3,z0,2.1,d=.1)
            if lod:return
            for x in dock:bx(f,x-1.7,x+1.7,.05,.3,round(gz(x)+.45,2),round(gz(x)+.8,2),'#232526','metal')
            c=0;holes=sorted(holes)
            for h in holes+[(L,L,0,0)]:                                      # slate block over the ground floor between the openings
                q(f,c,h[0],-1.3,F2-.12,.05,SL,'stone')
                if h[2]>.3 and h[1]>h[0]:q(f,h[0],h[1],-1.3,h[2]-.02,.05,SL,'stone');q(f,h[0],h[1],h[3]+.02,F2-.12,.05,SL,'stone')
                elif h[1]>h[0] and h[3]<F2-.2:q(f,h[0],h[1],h[3]+.02,F2-.12,.05,SL,'stone')
                c=max(c,h[1])
            bx(f,0,L,0,.09,F2-.12,F2+.12,'#8d8a83','stone');bx(f,0,L,0,.04,F3-.06,F3+.1,BR2,'brick')
            if n=='main':bx(f,-.02,L+.02,0,.1,top-.22,top+.03,DK,'metal_panel')
            for i,d in enumerate(o):
                if d['z0']>F2 and i%2 and d['x1']-d['x0']>2:bx(f,d['x1']+.02,d['x1']+.55,0,.05,d['z0'],d['z1'],WO,'wood')
        return dict(color=BR,slot='brick',ops=ops,extra=fn)
    stand(m,Z,lod,-1.4,look,cope=DK,g=g)
    # ---- the two glass rooms with their thin roofs
    glassbay(m,[(-22.4,-30.0),(.9,-30.0),(.9,-28.41),(-16.21,-28.41),(-16.21,6.7),(-22.4,6.7)],4.0,F3-.28,(0,1,4,5),[(-26.0,-30.4),(1.3,-30.4),(1.3,-28.41),(-16.21,-28.41),(-16.21,6.9),(-26.0,6.9)],F3,lod,1)
    glassbay(m,[(-17.6,31.0),(-16.21,31.0),(-16.21,39.31),(5.9,39.31),(5.9,40.4),(-17.6,40.4)],4.0,9.1,(0,3,4,5),[(-17.9,30.7),(-16.21,30.7),(-16.21,39.31),(6.2,39.31),(6.2,40.7),(-17.9,40.7)],9.4,lod,5)
    # ---- metal roof over the loading doors
    m.box(15.62,19.2,-22.7,4.6,4.12,4.4,'metal_panel','#7f8587','')
    for v in (-22.4,-15.7,-9.0,-2.3,4.3):m.box(18.8,19.0,v-.1,v+.1,g(19,v)-.4,4.12,'metal',DK,'du')
    # ---- machines
    U=[(5.0,12.4,-3.2,4.6,10.2,14.3,2),(5.0,12.4,5.2,13.4,10.2,14.3,3),(5.2,12.9,17.4,23.0,10.2,13.4,3),(-14.4,-11.3,-11.3,-6.8,TOP,15.35,0),(6.2,10.5,-21.0,-17.8,TOP,15.35,0)]
    for u0,u1,v0,v1,z0,z1,n in U:unit(m,u0,u1,v0,v1,z0-.02,z1,lod=lod,fans=0 if lod else n,louvre=z1-z0>1.2)
    if not lod:
        for v in (3.9,7.8,9.9,12.6,16.5,19.8,22.9,25.5):m.box(.3,1.6,v-.65,v+.65,TOP-.02,TOP+1.1,'metal_panel','#9aa0a1','d');m.tube((.95,v,TOP+1.1),(.95,v,TOP+1.5),.36,n=8,slot='metal',color='#7c8284')
        for u,v in ((3,-6.2),(7.3,-6.2),(11.6,-6.2),(-6,-6.9),(-1.8,4.6),(-1.2,12.2),(-1.8,24.5),(1.8,-22.4),(8.6,-24),(11.4,-24)):m.box(u-.55,u+.55,v-.55,v+.55,TOP-.02,TOP+.95,'metal_panel','#9aa0a1','d')
        for v in (25.0,26.6,28.0):m.box(5.2,13.0,v-.35,v+.35,11.0,11.9,'metal','#a4a8a6','')
        for v in (25.0,28.0):
            for u in (5.6,12.4):m.box(u-.05,u+.05,v-.05,v+.05,10.2,11.0,'metal',DK,'du')
    M_.add(m,at=(SHIFT[0],SHIFT[1],0),recolor={'#8a5244':BR2,STONE2:'#8d8a83'})
draw.angle=A
build=turned(draw)
