"""Salem Place, the north row (toa-9681), condominiums off Main Street, East Amherst. Research: out/research/toa-9681.md.

MEASURED  (laser scan) every roof plane: the long ridge in three levels stepping down to the east (10.85, 10.23, 9.62 m) at a pitch of 0.72, six
          cross gables of the same height in pairs, three low roofs over the stair bays, the lower east wing (ridge 8.86 m, hipped east end).
          (record) outline. (ground file) ground along the walls, falling 3 m from west to east.
FOUND     name of the complex, 1988, shingle roof, rain gutters, decks with pergolas and sliders, condominium flats and townhouses: real estate
          listing pages of units of Salem Place, and the listing service's pictures, media.mlspin.com (their page addresses hold unit numbers
          and agents' names, so they are left out). Pictures looked at, not kept, that agree with this outline: pale grey clapboard, white
          trim, brown-grey shingles, per cross gable a three-panel slider under a wooden pergola with a small deck, triple windows above it on
          two floors, a round vent in the gable, paired windows on the walls between, window wells, skylights, a glazed door with a side light in
          the narrow stair bay under a paired window, and the lower end's gabled window bays and recessed pairs of front doors.
          State aerial photos, MassGIS orthos 2021 and 2023, https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services : walks,
          decks and parking south, skylights, this roof outline.
INFERRED  that the pictures of the long three-storey block show this building; which pictured bay is which; all three gable pairs alike; the east wing's second bay; floor levels from the ground and eave heights.
MADE UP   the north side and both ends (no picture): windows, back doors, small decks and screens; which unit has a vine, chairs, an air
          conditioner, curtains; meters, lamps, downspout places, exact colours of doors.
Frame: u along the row (east), v across it (north), z up. The front is south.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_salem_place';IDS=['toa-9681']
ANG=-6.426
WALL='#e7e4df';TRIM='#f0eee8';ROOF='#a68c74';WOOD='#8a7762';DECK='#8d7358';PITCH=.715
P=dict(seed=23.7,trim=TRIM,shingle=ROOF,wall=WALL,gable=WALL)
GROUND={0:[1.27, 1.56],1:[1.56, 1.58],2:[1.58, 1.64],3:[1.64, 1.54],4:[1.54, 1.19, 0.8, 0.84],5:[0.84, 0.85],6:[0.85, 0.83],7:[0.83, 0.84],8:[0.84, 0.61],9:[0.61, 0.6],10:[0.6, 0.07, 0.25],11:[0.25, 0.3],12:[0.3, 0.27],13:[0.27, 0.27],14:[0.27, 0.02],15:[0.02, -0.03],16:[-0.03, -0.06],17:[-0.06, -0.14, -0.37, -0.79],18:[-0.79, -0.9],19:[-0.9, -1.21, -1.35],20:[-1.35, -0.6, -0.18, -0.12],21:[-0.12, -0.21],22:[-0.21, -0.09],23:[-0.09, -0.18],24:[-0.18, -0.14],25:[-0.14, -0.09],26:[-0.09, -0.01],27:[-0.01, -0.02],28:[-0.02, 0.46, 0.66],29:[0.66, 0.63],30:[0.63, 0.54],31:[0.54, 0.56],32:[0.56, 0.65, 1.1, 1.25],33:[1.25, 1.23],34:[1.23, 1.25],35:[1.25, 1.29],36:[1.29, 1.23],37:[1.23, 1.26, 1.27]}

# ------------------------------------------------------------ roof
RIDGE=((-30.9,-.61),(-18.,.75),(-9.6,.74),(3.,2.12),(11.8,2.05),(20.7,.49))     # up to u, ridge line v
def level(u):return 10.85 if u<-18 else 10.23 if u<3 else 9.62
def floor0(u):return 1.75 if u<-18 else 1.1 if u<3 else .38 if u<20.7 else -.1
GABLES=(-34.15,-27.7,-12.85,-6.3,8.5,15.1);HW=2.3
ENTRIES=((-32.1,-29.7,6.95,(-5.8,-4.3),(4.4,5.7)),(-10.9,-8.3,6.55,(-4.3,-2.8),(5.7,7.2)),(10.5,13.1,5.8,(-3.1,-4.7),(7.0,5.5)))
# stair bays: u0, u1 (record), top of the bay, the walls of the west and east neighbours on the south and on the north
BAYS=tuple((u0+.15,u1-.15) for u0,u1,*_ in ENTRIES)                                            # their wall planes
def span(g):
    lo,hi=g-HW,g+HW
    for a,c in BAYS:                                                                            # a cross gable ends on the stair bay's wall
        if g<a<g+HW+.3:hi=a
        if g-HW-.3<c<g:lo=c
    return lo,hi
TBAYS=(23.3,35.9);TW=1.3
EAST=[[('s',(0.,.75,11.07)),('n',(0.,-.757,6.63)),('e',(-.703,0.,32.09))],[('s',(0.,.75,11.07)),('l',(0.,-.605,6.47)),('e',(-.703,0.,32.09))]]
def make_zones():
    B=99;Z=[]
    cuts=sorted({-B,20.7,B,*[u for u,_ in RIDGE if not any(a-.1<u<c+.1 for a,c in BAYS)],*[x for g in GABLES for x in span(g)],
                 *[x for q_ in BAYS for x in q_],*[t+s*TW for t in TBAYS for s in (-1,1)]})
    for a,c in zip(cuts,cuts[1:]):
        m=(a+c)/2
        if m>20.7:
            X_=[across(t,5.75,.75) for t in TBAYS if abs(m-t)<TW]
            Z.append((a,c,-B,1.05,[EAST[0]]+X_));Z.append((a,c,1.05,B,[EAST[1]]+X_));continue
        else:
            z=level(m);bay=next((k for k,(p,q_) in enumerate(BAYS) if p<m<q_),None)
            if bay is None:v0=next(v for u,v in RIDGE if m<u)
            else:v0=(next(v for u,v in RIDGE if BAYS[bay][0]-.2<u)+next(v for u,v in RIDGE if BAYS[bay][1]+.2<u))/2
            G=[along_u(v0,z,PITCH,PITCH)]
            if bay is not None:G.append([('f',(0.,0.,ENTRIES[bay][2]))])                        # the stair bay's low roof
            for g in GABLES:
                lo,hi=span(g)
                if lo<m<hi:G.append(across(g,z+.04,PITCH))
        Z.append((a,c,-B,B,G))
    return Z
Z=make_zones()
def zone(u,v):
    for u0,u1,v0,v1,G in Z:
        if u0<=u<u1 and v0<=v<v1:return G
    return Z[-1][4]
def roof_z(u,v):return height(zone(u,v),u,v)

def roofs(m,lod,W_,E_):
    left=E_;tiles=[]
    for u0,u1,v0,v1,G in Z:
        p=left.intersection(box(max(u0,-60),max(v0,-60),min(u1,60),min(v1,60)));left=left.difference(box(max(u0,-60),max(v0,-60),min(u1,60),min(v1,60)))
        for a in parts(p):tiles.append((S.geometry.polygon.orient(a.simplify(.02)),G))
    rimline=E_.exterior
    for t,G in tiles:
        F=crown(t,G);d=t.difference(S.union_all([g_ for *_,g_ in F]).buffer(.002))
        for h in getattr(d,'geoms',[d]):
            if h.area<=.002:continue
            p=min((f[1] for f in F),key=lambda p:max(abs(p[0]*u+p[1]*v+p[2]-height(G,u,v)) for u,v in h.exterior.coords))
            m.poly([(u,v,p[0]*u+p[1]*v+p[2]) for u,v in list(S.geometry.polygon.orient(h).exterior.coords)[:-1]],'roof_asphalt',ROOF)
        for _,p,g_ in F:m.poly([(u,v,p[0]*u+p[1]*v+p[2]) for u,v in list(S.geometry.polygon.orient(g_).exterior.coords)[:-1]],'roof_asphalt',ROOF)
        zf=lambda u,v,G=G:height(G,u,v);E=list(t.exterior.coords)[:-1]
        for p0,p1 in zip(E,E[1:]+E[:1]):
            L=math.dist(p0,p1)
            if L<.03:continue
            mid=Point((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
            if rimline.distance(mid)<.05 or not E_.contains(Point(mid.x+uy*.07,mid.y-ux*.07)):
                T=line(zf,p0,p1)
                def fn(f,L):
                    for (a,za),(c,zc) in zip(T,T[1:]):
                        f.poly([(a,0,za-.2),(c,0,zc-.2),(c,0,zc),(a,0,za)],'paint',TRIM)
                        if lod:continue
                        f.poly([(a,.37,za-.2),(c,.37,zc-.2),(c,0,zc-.2),(a,0,za-.2)],'paint',shade(TRIM,.93))
                        if abs(za-zc)<.02 and c-a>.4:bx(f,a,c,0,.1,min(za,zc)-.13,min(za,zc)-.02,'#dddbd5','metal','blr')     # gutter
                face(m,p0,p1,fn)
                continue
            n=max(1,int(L/(.8 if lod else .25)));seg=[]
            for i in range(n+1):
                s=L*i/n;u,v=p0[0]+ux*s,p0[1]+uy*s;H=zone(u+uy*.04,v-ux*.04);seg.append((u,v,zf(u,v),height(H,u,v)))
            run=[]
            for (u0_,v0_,a0,b0),(u1_,v1_,a1,b1) in zip(seg,seg[1:]):
                if a0-b0<.03 and a1-b1<.03:continue
                l0,l1=min(a0,b0),min(a1,b1)
                Q=[(u0_,v0_,l0),(u1_,v1_,l1),(u1_,v1_,a1),(u0_,v0_,a0)]
                if a0-l0<.01:Q=Q[:3]
                elif a1-l1<.01:Q=[Q[0],Q[1],Q[3]]
                if W_.buffer(.16).contains(Point((u0_+u1_)/2,(v0_+v1_)/2)):m.poly(Q,'clapboard',WALL)
                if not lod:
                    nx,ny=uy*.012,-ux*.012
                    m.poly([(u0_+nx,v0_+ny,max(a0-.2,l0)),(u1_+nx,v1_+ny,max(a1-.2,l1)),(u1_+nx,v1_+ny,a1),(u0_+nx,v0_+ny,a0)],'paint',TRIM)

# ------------------------------------------------------------ small things
def rvent(f,x,z,r=.3):
    for k,(rr,c,d) in enumerate(((r+.08,TRIM,.015),(r,'#8c9093',.024))):
        f.poly([(x+rr*math.cos(t*math.pi/6),-d,z+rr*math.sin(t*math.pi/6)) for t in range(12)],'paint',c)
    for i in (-.14,0,.14):q(f,x-r*.8,x+r*.8,z+i-.022,z+i+.022,.03,'#d5d4ce','paint')
def well(f,x,gz):
    bx(f,x-.55,x+.55,0,.5,gz-.3,gz+.12,'#6f7376','metal','bd')
    f.poly([(x-.5,-.48,gz+.13),(x+.5,-.48,gz+.13),(x+.5,-.02,gz+.32),(x-.5,-.02,gz+.32)],'glass','#56646d')
def lamp(f,x,z):bx(f,x-.08,x+.08,0,.13,z,z+.24,'#34373a','metal','b');q(f,x-.05,x+.05,z+.04,z+.19,.135,'#e8dcae','lit_glass')
def acunit(f,x,z):
    bx(f,x-.3,x+.3,0,.36,z,z+.38,'#d7d5cd','metal_panel','b');q(f,x-.24,x+.24,z+.06,z+.32,.365,'#7c7e7d','metal')
    for s in (-.24,.24):f.tube((x+s,-.3,z),(x+s,0,z-.28),.018,n=3,slot='metal',color='#55585a',caps=False)

def beam(m,x0,x1,y0,y1,z0,z1,c,skip=''):m.box(x0,x1,y0,y1,z0,z1,'wood',c,skip)
def pergola(m,u,wv,sg,F,gz,lod,k):
    """Small wooden deck with steps in front of a slider; on the south a pergola over it. sg: -1 south, 1 north."""
    Y=lambda d:wv+sg*d;d=2.1;u0,u1=u-1.55,u+1.55;z=max(F-.04,gz+.2)
    beam(m,u0,u1,*sorted((Y(0),Y(d))),max(gz-1.2,min(gz-.4,0.)),z,DECK,'d')
    if lod:
        if sg<0:beam(m,u0,u1,*sorted((Y(0),Y(2.0))),F+2.55,F+2.65,WOOD)
        return
    n=max(1,math.ceil((z-gz)/.18))
    for i in range(1,n):beam(m,u-1.0,u+1.0,*sorted((Y(d+(i-1)*.3),Y(d+i*.3))),gz-.3,z-i*(z-gz)/n,shade(DECK,.9),'d')
    for i in range(1,11):beam(m,u0,u1,*sorted((Y(i*.19-.006),Y(i*.19+.006))),z,z+.004,shade(DECK,.7),'d')
    if sg>0:
        x=u0 if k%2 else u1;fence(m,(x,Y(.06)),(x,Y(2.0)),gz,gz+1.7,WOOD,lod)
        return
    for x in (u0+.1,u1-.1):beam(m,x-.07,x+.07,*sorted((Y(d-.14),Y(d))),gz-.3,F+2.45,WOOD,'d')
    beam(m,u0-.2,u1+.2,*sorted((Y(d-.14),Y(d))),F+2.45,F+2.62,WOOD)
    beam(m,u0-.2,u1+.2,*sorted((Y(.02),Y(.12))),F+2.45,F+2.62,WOOD)
    for i in range(9):
        x=u0-.1+i*(u1-u0+.2)/8;beam(m,x-.035,x+.035,*sorted((Y(.02),Y(d+.3))),F+2.62,F+2.74,shade(WOOD,1.06 if i%3 else .93))
    for dd in (.5,1.0,1.5,2.05):beam(m,u0-.2,u1+.2,*sorted((Y(dd-.025),Y(dd+.025))),F+2.74,F+2.79,shade(WOOD,1.1))
    side_=u0+.1 if k%2 else u1-.1
    if k in(0,1,3,4):                                          # lattice screen
        a,c=sorted((Y(.2),Y(d-.2)));h0,h1=gz+.15,F+1.95
        for i in range(8):
            yy=a+(c-a)*i/7;m.box(side_-.012,side_+.012,yy-.022,yy+.022,h0,h1,'wood',shade(WOOD,.92),'du')
        for i in range(8):
            zz=h0+(h1-h0)*i/7;m.box(side_-.018,side_+.018,a,c,zz-.022,zz+.022,'wood',shade(WOOD,1.04),'')
    if k in(1,2,5):                                            # climbing vine on one post
        x=u1-.1 if k%2 else u0+.1
        for i in range(7):
            r=.16+.1*hsh(i,k,3.);zz=gz+.3+i*.34
            m.lathe([(0,zz-r),(r,zz),(0,zz+r*1.3)],n=5,center=(x+.08*math.sin(i*2.1+k),Y(d-.07)),slot='wood',color=shade('#55683a',.85+.3*hsh(i,k)))
    if k in(0,2,5):chair(m,u-.75,Y(1.3),z,(0 if sg<0 else math.pi)+.4,STUFF[k%len(STUFF)])
    if k in(1,4):pot(m,u+1.1,Y(1.65),z,k);grill(m,u-1.0,Y(1.2),z) if k==4 else pot(m,u-1.15,Y(1.7),z,k+1)

def shrub(m,u,v,z,r,c):m.lathe([(r*.6,z-.1),(r,z+r*.6),(r*.75,z+r*1.2),(0,z+r*1.5)],n=7,center=(u,v),slot='wood',color=c)

# ------------------------------------------------------------ the building
def build(m,b,lod,pieces):
    R0=uv(b['ring'],ANG);g=slope(R0,GROUND);sd=P['seed']
    snap=lambda u:next((e for q_ in ENTRIES for e in q_[:2] if abs(u-e)<.25),u)                    # the bays' sides are 0 to 20 cm off in the record
    W_=S.geometry.polygon.orient(max(parts(Polygon([(snap(u),v) for u,v in square(R0)]).buffer(0)),key=lambda p:p.area).buffer(-.15,join_style=2).simplify(.05));C=list(W_.exterior.coords)[:-1]
    E_=W_.buffer(.36,join_style=2)
    for (a0,a1),(_,_,_,(sw,se),(nw,ne)) in zip(BAYS,ENTRIES):      # no eave corner of a stair bay beside its neighbours' eaves
        for u0,u1,v0,v1 in ((a0-.6,a0+.012,-60,sw-.21),(a1-.012,a1+.6,-60,se-.21),(a0-.6,a0+.012,nw+.21,60),(a1-.012,a1+.6,ne+.21,60)):
            E_=E_.difference(box(u0,v0,u1,v1))
    E_=E_.difference(box(20.69,2.47,21.6,60))                                                  # the long roof's end does not follow the wing down
    E_=S.geometry.polygon.orient(max(parts(E_),key=lambda p:p.area))
    roofs(m,lod,W_,E_)
    def near(p):return Point(p).buffer(.2).difference(W_).area/(.04*math.pi)>.6
    ucuts=sorted({x for u0,u1,*_ in Z for x in (u0,u1) if abs(x)<60});edges=[]
    for i in range(len(C)):
        p0,p1=C[i],C[(i+1)%len(C)];L=math.dist(p0,p1)
        if L<.04:continue
        cuts={0.,L}
        if abs(p1[0]-p0[0])>.3:
            vin=p0[1]+(p1[0]-p0[0])/L*.05
            for x in ucuts:
                s=(x-p0[0])/(p1[0]-p0[0])*L
                if .04<s<L-.04 and zone(x-.01,vin) is not zone(x+.01,vin):cuts.add(round(s,3))      # only where the roof really changes
        cuts=sorted(cuts)
        for a,c in zip(cuts,cuts[1:]):
            edges.append(tuple((p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (a,c))+(cuts[0],L,a,c,i))
    whole={}
    for p0,p1,_,L,a,c,i in edges:whole[i]=(C[i],C[(i+1)%len(C)],L)
    # openings are planned per whole wall of the outline, then cut to the pieces between roof zones
    plan={}
    for i,(p0,p1,L) in whole.items():
        s=side(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;O_=[]
        X=lambda u:(u-p0[0])*ux
        u_lo,u_hi=sorted((p0[0],p1[0]));vm=(p0[1]+p1[1])/2;um=(p0[0]+p1[0])/2
        def put(x,w,z0,h,kind='win',**k):
            if x-w/2<.12 or x+w/2>L-.12:return
            O_.append(O(x,w,z0,z0+h,kind,**k))
        if s in 'SN':
            north=s=='N'
            for k,gu in enumerate(GABLES):
                if not (u_lo<gu<u_hi):continue
                F=floor0(gu);x=X(gu)
                put(x,2.4 if not north else 1.8,F+.04,2.08,'slide',n=3 if not north else 2,id=k)
                put(x,1.95,F+3.55,1.35,n=3,id=k+10)
                put(x,1.9 if not north else 1.5,F+6.05,1.2,n=3 if not north else 2,id=k+20)
            for k,(a,c,*_) in enumerate(ENTRIES):
                um_=(a+c)/2
                if not (u_lo<um_<u_hi and abs(u_hi-u_lo-(c-a))<.8):continue
                F=floor0(um_);x=X(um_)
                if north:
                    put(x-.1,.95,F,2.12,'door',color='#e4e2dc',gl=(.55,.9));put(x,1.3,F+3.5,1.2,n=2,id=40+k)
                else:
                    put(x-.22,.95,F,2.12,'door',color='#e9e7e1',gl=(.12,.93));put(x+.62,.3,F+.1,2.0,'hall',n=1,id=k)
                    put(x,1.55,F+3.2,1.55,n=2,id=40+k)
            if u_lo>20.:                                        # townhouses
                F=floor0(30)
                for k,tu in enumerate(TBAYS):
                    if u_lo<tu<u_hi:
                        put(X(tu),1.5,F+.85,1.35,n=2,id=50+k);put(X(tu),1.5,F+3.15,1.2,n=2,id=52+k)
                if not north and u_lo<29.6<u_hi:
                    for k,du in enumerate((-.62,.62)):put(X(29.6+du),.92,F,2.1,'door',color=('#e8e6e0','#e8e6e0')[k],gl=(.5,.9))
                    for tu in (26.3,32.8):put(X(tu),1.25,F+3.15,1.2,n=2,id=int(tu))
                    put(X(26.4),.8,F+1.15,.95,n=1,id=61);put(X(32.8),.8,F+1.15,.95,n=1,id=62)
                elif north:
                    for k,tu in enumerate((27.0,31.9)):
                        if u_lo<tu<u_hi:put(X(tu),1.8,F+.04,2.05,'slide',n=2,id=70+k);put(X(tu),1.3,F+3.15,1.2,n=2,id=72+k)
            # walls between the bays
            for k,tu in enumerate((-37.9,-23.2,-20.4,-16.4,-2.2,1.1,4.3,18.9)):
                if north and k in(1,3):tu+=.5
                if not (u_lo+.75<tu<u_hi-.75):continue
                F=floor0(tu)
                for j,(dz,h) in enumerate(((.9,1.3),(3.55,1.3))):put(X(tu),1.45 if (k+j)%5!=2 else .95,F+dz,h,n=2 if (k+j)%5!=2 else 1,id=k*3+j+80)
        elif L>2.5:
            exposed=not W_.buffer(-.02).contains(Point(um+uy*.5,vm-ux*.5))
            if exposed:
                F=floor0(um if um<20.6 or um>20.95 else 21)
                if um>39:cols=((L*.27,1.3),(L*.73,1.3))
                elif um<-39:cols=((L*.2,1.3),(L*.55,.95),(L*.8,1.3))
                else:cols=((L*.5,.8),)
                for k,(x,w) in enumerate(cols):
                    for j,dz in enumerate((.9,3.55)):
                        if um>20 and dz>3:dz=3.15
                        put(x,w,F+dz,1.2,n=2 if w>1.1 else 1,id=i*7+k*2+j)
        plan[i]=O_
    for p0,p1,_,L0,a,c,i in edges:
        L=math.dist(p0,p1)
        if L<.04:continue
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;s=side(p0,p1);mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
        G=zone(mid[0]-uy*.05,mid[1]+ux*.05);zf=lambda u,v,G=G:height(G,u,v);ga=along(g,p0,p1)
        T=[(x,z-.03) for x,z in line(zf,p0,p1)];zmax=max(z for _,z in T)
        rh=lambda x:next((za+(zc-za)*(x-a_)/(c_-a_) for (a_,za),(c_,zc) in zip(T,T[1:]) if a_-1e-6<=x<=c_+1e-6),T[-1][1])
        under=lambda x0,x1:min([rh(x0),rh(x1)]+[z for x,z in T if x0<x<x1])
        gmin=min(ga(L*k/6) for k in range(7));F=floor0(mid[0]);foot=max(gmin-1.2,min(gmin-.45,0.))
        ops=[]
        for o in plan[i]:
            x0,x1=o['x0']-a,o['x1']-a
            if x1<0 or x0>L:continue
            if x0<.02 or x1>L-.02:continue                     # would be cut by a roof step
            if o['z1']>under(max(0,x0-.1),min(L,x1+.1))-.14:continue
            if o['kind']=='win' and o['z0']<max(ga(x0),ga(x1))+.15:continue
            ops.append(dict(o,x0=x0,x1=x1))
        full=sorted((o for o in plan[i]),key=lambda o:o['x0'])
        zr=min(z for _,z in T)
        high=[o for o in ops if o['z1']>zr-.02]                # reaches above the lowest eave of this piece: drawn on the gable
        ops=[o for o in ops if o not in high]
        foot_top=min(gmin+.35,F-.05)
        layers=[(foot_top,'#8f8c85','concrete'),(99,WALL,'clapboard')]
        def fn(f,L):
            boards(f,L,foot,T,layers,ops,lod,P,(WALL,'clapboard'))
            for o in high:
                if lod:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,GLZ[1],'glass');continue
                gwin(f,(o['x0']+o['x1'])/2,o['z0'],o['x1']-o['x0'],o['z1']-o['z0'],P,lod,o.get('n',2))
            if lod:return
            for x0,x1,on in ((0,.14,near(p0) and a<.01),(L-.14,L,near(p1) and abs(c-L0)<.01)):
                if on:q(f,x0,x1,foot_top,rh((x0+x1)/2)-.02,.018,TRIM,'paint')
            if s in 'SN':                                       # gable fronts: corner boards and the round vent
                for k,gu in enumerate(GABLES):
                    x=(gu-p0[0])*ux
                    if 0<x<L:rvent(f,x,level(gu)-.95,.27)
            for o in ops+high:
                x,w=(o['x0']+o['x1'])/2,o['x1']-o['x0'];idn=o.get('id',0)
                u=p0[0]+ux*x
                if o['kind']=='win':
                    bx(f,o['x0']-.11,o['x1']+.11,0,.07,o['z0']-.1,o['z0']-.035,TRIM,'paint','b')
                    if o.get('n',1)==3:
                        for t in (1/3,2/3):q(f,o['x0']+w*t-.06,o['x0']+w*t+.06,o['z0'],o['z1'],.048,TRIM,'paint')
                    if hsh(u,o['z0'],sd)<.13 and o['z0']>ga(x)+2:acunit(f,x+(w/4 if w>1.1 else 0),o['z0']+.03)
                if o['kind']=='slide':
                    wv=mid[1]
                if o['kind']=='door':
                    gz=ga(x);z=o['z0']
                    bx(f,o['x0']-.35,o['x1']+(.75 if s=='S' and u<20 else .35),0,1.15,max(gz-1.2,min(gz-.5,0.)),z-.012,CONC,'concrete','bd')
                    if z-gz>.2:stair(f,x+(.2 if u<20 and s=='S' else 0),1.5,z-.012,gz-.03,1.15,True,CONC)
                    if u<20:
                        xl=o['x0']-.42 if s=='S' else o['x1']+.3;lamp(f,xl,z+1.75)
                        if s=='S':
                            bx(f,xl-.09,xl+.09,0,.05,z+1.05,z+1.45,'#4a4d50','metal','b');q(f,xl-.05,xl+.05,z+1.28,z+1.4,.055,'#b9bcbb','metal')      # call panel
                            bx(f,xl-.42,xl-.26,0,.07,z+2.25,z+2.42,'#a8352c','metal','b')                                             # fire bell
                            bx(f,o['x0']-.14,o['x1']+.66,0,.2,z+2.3,z+2.45,TRIM,'paint','b')
            if s=='S' and abs(mid[1]+8.45)<.5 and p0[0]<29.6<p1[0]:          # the townhouses' recessed pair of doors
                x=29.6-p0[0];gz=ga(x);z=floor0(30)
                for dx in (-1.35,0,1.35):
                    wd=.11 if dx else .09;bx(f,x+dx-wd,x+dx+wd,0,.5,z-.1,z+2.35,TRIM,'paint','bd')
                bx(f,x-1.5,x+1.5,0,.55,z+2.35,z+2.68,TRIM,'paint','b');bx(f,x-1.58,x+1.58,0,.66,z+2.68,z+2.76,shade(TRIM,.92),'paint','b')
                for dx in (-1.62,1.62):lamp(f,x+dx,z+1.7)
            if s=='S':
                for tu in TBAYS:                              # white boards framing the townhouse window bays
                    if p0[0]<tu<p1[0]:
                        x=tu-p0[0]
                        for dx in (-1.12,1.12):
                            xx=x+dx;bx(f,xx-.09,xx+.09,0,.09,foot_top,rh(xx)-.2,TRIM,'paint','bd')
            for o in ops:
                if o['kind']=='win' and o['z0']-floor0(p0[0]+ux*(o['x0']+o['x1'])/2)<1.0 and (s in 'SN') and hsh(o['x0'],p0[0],sd+2)<.6:
                    x=(o['x0']+o['x1'])/2;well(f,x,ga(x))
            # downspouts at the ends of the plain walls, meters on the ends
            if L>1.5 and s in 'SN' and not any(abs(mid[0]-gu)<HW for gu in GABLES) and hsh(i,a,sd)<.75:
                x=L-.28 if s=='S' else .28
                if not any(o['x0']-.2<x<o['x1']+.2 for o in ops):
                    bx(f,x-.04,x+.04,.02,.1,ga(x)+.12,rh(x)-.2,'#dddbd5','metal','b');bx(f,x-.05,x+.05,.02,.45,ga(x)+.04,ga(x)+.13,'#d2d0ca','metal')
            if s in 'EW' and L>6:
                x=L*(.42 if mid[0]<0 else .5);meters(f,x-.6,ga(x)+.95,6 if mid[0]<0 else 2)
            if L>3:
                x=L*(.1+.8*hsh(i,a,sd+1))
                if not any(o['x0']-.2<x<o['x1']+.2 and o['z0']<ga(x)+1 for o in ops):bx(f,x,x+.12,0,.1,ga(x)+.45,ga(x)+.56,'#8b8e8c','metal','b')
        face(m,p0,p1,fn)
    # ---- decks in front of every slider
    for i,(p0,p1,L) in whole.items():
        s=side(p0,p1)
        if s not in 'SN':continue
        ux=(p1[0]-p0[0])/L
        for o in plan[i]:
            if o['kind']!='slide':continue
            u=p0[0]+ux*(o['x0']+o['x1'])/2;k=o['id'];sg=-1 if s=='S' else 1;wv=p0[1]
            if k<70:pergola(m,u,wv,sg,floor0(u),g(u,wv+sg*.3),lod,k)
            elif not lod:
                z=max(floor0(u)-.04,g(u,wv)+.15);m.box(u-1.2,u+1.2,*sorted((wv,wv+sg*1.8)),g(u,wv)-.4,z,'wood',DECK,'d')
    if lod:return
    # ---- shrubs, a transformer and bins
    for u,dv,r,c in ((-39.0,-1.0,.6,'#4f6138'),(-37.0,-.9,.5,'#5a6b3c'),(-23.9,-1.0,.55,'#46592f'),(-21.6,-.9,.45,'#5d6f40'),(-17.0,-1.0,.7,'#4a5c34'),(-2.9,-1.1,.6,'#52663a'),
                     (2.6,-1.0,.5,'#46592f'),(5.4,-1.2,.75,'#4f6138'),(19.2,-.9,.55,'#5a6b3c'),(22.0,-1.0,.6,'#4a5c34'),(37.6,-1.1,.7,'#52663a'),(25.0,-.8,.4,'#5d6f40')):
        v=C_at(W_,u,'S')+dv;shrub(m,u,v,g(u,v),r,c)
    v=C_at(W_,3.0,'S')-2.4;z=g(3.0,v);m.box(2.4,3.6,v-.5,v+.5,z-.3,z+.08,'concrete',CONC,'d');m.box(2.5,3.5,v-.42,v+.42,z+.08,z+.86,'metal_panel','#7d8b72','d')
    for k,u in enumerate((37.2,38.0)):
        v=C_at(W_,u,'N')+.6;bin_(m,u,v,g(u,v)-.02,('#3d5a45','#3b4a63')[k])
    # ---- skylights and vents
    for u,v in ((-38.0,2.2),(-23.0,3.0),(-20.0,3.2),(-16.6,3.1),(-2.0,4.6),(1.0,4.6),(4.4,4.5),(18.8,2.8),(-37.8,-3.0),(-17.2,-2.2),(4.6,-.6),(19.0,-2.2)):
        o=((u-.4,v-.5),(u+.4,v-.5),(u+.4,v+.5),(u-.4,v+.5))
        m.poly([(x,y,roof_z(x,y)+.09) for x,y in o],'paint','#4b4e52')
        m.poly([(u+(x-u)*.78,v+(y-v)*.8,roof_z(u+(x-u)*.78,v+(y-v)*.8)+.102) for x,y in o],'glass','#6f8796')
        for (ax,ay),(cx,cy) in zip(o,o[1:]+o[:1]):m.poly([(ax,ay,roof_z(ax,ay)-.01),(cx,cy,roof_z(cx,cy)-.01),(cx,cy,roof_z(cx,cy)+.09),(ax,ay,roof_z(ax,ay)+.09)],'paint','#55585c')
    for u,v,k in ((-35.6,1.6,1),(-25.0,-1.0,0),(-22.0,2.4,1),(-15.6,1.9,1),(-4.0,3.6,0),(2.6,3.9,1),(6.0,.6,1),(17.6,1.9,1),(26.0,-1.2,1),(28.4,-1.4,1),(32.0,-1.0,0)):
        z=roof_z(u,v)
        if k:m.tube((u,v,z-.08),(u,v,z+.42),.06,n=6,slot='metal',color='#4b4e50')
        else:m.box(u-.2,u+.2,v-.18,v+.18,z-.14,z+.14,'metal','#4f5254','d')

build.angle=ANG;build=turned(build)
