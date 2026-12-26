"""The former supermarket of 1979 on Sunderland Road in North Amherst (toa-5477): a tall gabled north block with its ridge
east-west, a lower wing to the south with a cross gable at its end, flat roofs in the south-east, two cupolas and solar
panels on every sunny slope. LOOKS UNPROVEN: no ground photograph of this building was found.

FOUND (text only): a map entry at this place for a school programme (OpenStreetMap). The neighbouring lumber and building
supply firm (photographed, another building) reports solar panels on its roofs; nothing ties a name to these walls, so the
sign boards are blank.
MEASURED (public laser scan): outline, north ridge 10.85 m with eaves 5.95 m, south wing ridge 7.15 m and cross gable
7.75 m with eaves 3.2 m, flat roofs at 3.82, 3.25-3.7 and 3.04 m, cupolas 2.3 m (top 15.0 m) and 1.5 m (top 10.1 m).
SEEN (state aerials 2019, 2021, 2023, 2025): brown shingle roofs, white membrane flat roof, dark flat roof in the south-east,
pale cream walls where the walls lean into view, the panel fields, walks to the west re-entrant and the south end, two
picnic tables, roof vents.
MADE UP: every window and door and their places, the siding, trim colour, door hoods, lamps, meters, pipes, service doors,
blank sign boards.
SEAT: -0.23, the scanned ground lies 0.23 m above the ground file.
"""
import os,sys,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from cloud_gateways import cupola,gutter,ridgecap,skylight

NAME='cloud_north_amherst_market';IDS=['toa-5477'];A=11.2;SEAT={'toa-5477':-0.23}
WAL='#cbc2aa';TR='#5b463a';RF='#635149';FR='#d9d5c8';BASE='#8d897f';DOOR_='#5b463a';PV='#2b3850'
GL=('#2b363b','#384448','#2f3a3d','#26313a','#4c545a')
WU,EU,VN=-18.62,18.95,23.71                 # north block
SW,SE,VS,VJ=-13.77,4.34,-29.55,-1.54        # south wing
ME=10.62;CU=(SW+SE)/2

def gfile(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-north-amherst.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    return slope(ring,{int(k):[float(x) for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},SEAT[IDS[0]])

TABLES=(('#8b7355','#6f5c45'))
def proud(m,d=.015):
    """Trim that lies in the plane of a wall (a roof edge without overhang) is moved out a little, so the two do not flicker."""
    import numpy as np
    def plane(i):
        P=np.array([m.v[k] for k in i],float);n=sum(np.cross(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1));l=np.linalg.norm(n);return P,n/l if l>1e-9 else None
    W={}
    for i,s,c,sm in m.f:
        if s in ('block','clapboard','board_batten'):
            P,n=plane(i)
            if n is not None and abs(n[2])<.01:W.setdefault(tuple(np.round(n[:2],2)),[]).append((n@P[0],P.min(0),P.max(0)))
    for j,(i,s,c,sm) in enumerate(m.f):
        if s!='paint':continue
        P,n=plane(i)
        if n is None or abs(n[2])>.01:continue
        for a,lo,hi in W.get(tuple(np.round(n[:2],2)),()):
            if abs(n@P[0]-a)<.004 and ((np.minimum(hi,P.max(0))-np.maximum(lo,P.min(0)))>-.002).all():
                k0=len(m.v);m.v.extend(tuple(p+n*d) for p in P);m.f[j]=(tuple(range(k0,k0+len(P))),s,c,sm);break
def painted(m):m.f=[(i,'paint' if s=='wood' and c not in TABLES else s,c,sm) for i,s,c,sm in m.f];proud(m)

def draw(m,b,lod,pieces):
    g=gfile(uv(b['ring'],A))
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22)
    kn=(10.85-5.95)/((VN-VJ)/2)
    nb=gable(WU,EU,VJ,VN,5.95,10.85,'u',over=.4,end=.3,**H)
    mid=gable(SW,SE,-22.7,2.6,3.2,7.15,'v',over=.35,end=0,**H)
    sb=gable(SW,SE,VS,-15.8,3.2,7.75,'u',over=.35,end=.3,**H)
    f1=level((2.0,EU+.06,-10.06,VJ),3.82,color='#c6c5be',trim='#d5d3cb',thick=.18)
    f2=Body((2.0,ME+.06,-18.0,-10.0),[(-.059,0,3.87)],slot='roof_membrane',color='#c6c5be',trim='#d5d3cb',thick=.18)
    f3=level((SE,ME+.06,-26.36,-17.94),3.04,color='#4c4b48',trim=TR,thick=.18)
    for body in (nb,mid,sb):body.cheek=('clapboard',WAL)
    Z=[('north',(-30,30,VJ,30),0,dict(bodies=[nb,mid])),
       ('south',(SW-.01,SE,VS-.01,-15.8),0,dict(bodies=[sb,mid])),
       ('mid',(SW-.01,SE,-15.8,VJ),0,dict(bodies=[mid,nb,f1,f2])),
       ('f3',(SE,ME,-26.31,-18.0),0,dict(bodies=[f3])),
       ('f2',(SE,ME,-18.0,-10.0),0,dict(bodies=[f2,mid]))]
    ring=[(WU,VJ),(SW,VJ),(SW,VS),(SE,VS),(SE,-26.3),(ME,-26.3),(ME,-10.0),(EU,-10.0),(EU,VN),(WU,VN)]

    def look(z,nb_,L,s,p0,p1):
        X=along(s,p0);o=[];n=z['name']
        gz=lambda t:g(t,p0[1]) if s in 'NS' else g(p0[0],t)
        def win(t,w,z0,z1,v=2,h=1):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,v,h,FR,glass=GL[int(abs(t*3+z0))%5],sill=False,depth=.14,case=TR))
        def dr(t,glass=False,leaf=DOOR_,w=1.05,h=2.15):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(door(x,gz(t)+.06,w,h,leaf,FR,glass))
        def gar(t,w,h):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(dict(roll(x,w,gz(t)+.04,gz(t)+.04+h,'#b9b6aa',6),nostep=True))
        extra=[]
        if n=='north' and s=='W':
            for t in (1.3,4.6,13.2,16.5,19.8):win(t,2.3,.95,2.75,3,1)
            win(9.0,2.3,.95,2.75,3,1);dr(21.9,False,w=1.0) if False else None
            for t in (2.9,7.0,11.1,15.2,19.3):win(t,1.15,3.7,4.85,2,1)
        elif n=='north' and s=='S' and p0[0]<SW:
            win(-16.2,2.0,.95,2.75,2,1);win(-16.2,1.15,3.7,4.85)
        elif n=='north' and s=='S':
            for t in (8.0,13.5):win(t,1.2,4.3,5.2)
        elif n=='north' and s=='N':
            for t in (-15.4,-11.9,-8.4):win(t,1.5,1.2,2.5)
            dr(-4.6);gar(.2,3.0,3.1);dr(12.4)
            for t in (5.6,9.0,15.8):win(t,1.2,1.35,2.45)
            for t in (-14.0,-6.0,2.0,10.0,16.0):win(t,1.1,3.8,4.75)
        elif n=='north' and s=='E':
            for t in (2.0,7.0,16.0,20.5):win(t,1.3,3.7,4.8)
            for t in (4.5,18.2):win(t,1.4,1.2,2.5)
            dr(11.2);gar(-6.0,2.8,2.7);dr(-2.9)
        elif n in('mid','south') and s=='W':
            if n=='mid':
                dr(-8.3,True,w=1.9,h=2.3)
                for t in (-13.2,-4.4):win(t,2.1,.75,2.55,3,1)
                win(-11.0,1.4,.95,2.45)
            else:
                win(-19.2,1.7,.85,2.45);win(-26.1,1.7,.85,2.45);win(-22.65,1.3,3.75,5.0)
        elif n=='south' and s=='S':
            dr(CU,True,w=1.8,h=2.25)
            for t in (-11.6,-8.5,-1.0,2.1):win(t,1.7,.85,2.45,2,1)
        elif s=='E' and n in('f2','f3'):
            if n=='f3':win(-22.3,1.3,1.1,2.2)
            else:dr(-16.3);win(-12.8,1.3,1.1,2.3)
        elif s=='S' and n=='f3':dr(7.4)
        elif s=='S' and n=='north':win(16.0,1.2,1.1,2.3)

        def ex(f,L,ops):
            if lod:return
            a,e=f.ends
            for x0,x1,free_ in ((a+.002,a+.16,not f.seam[0]),(e-.16,e-.002,not f.seam[1])):
                lo=max(0,at(f.low,x0),at(f.low,x1));hi=min(at(f.top,x0),at(f.top,x1))-.04
                if free_ and hi>lo+.6:bx(f,x0,x1,0,.035,lo,hi,TR,'paint','bdu')
            if nb_ is not None:return
            if min(at(f.top,x) for x in (0,L/2,L))>5:band(f,ops,3.15,3.33,TR,.045,'paint',a+.17,e-.17)
            def hood(o,out,w):
                c=(o['x0']+o['x1'])/2;x0,x1=c-w/2,c+w/2;z=o['z1']+.22;top=z+.55
                for p,q_,za,zb in ((x0,c,z,top),(c,x1,top,z)):
                    f.poly([(p,-out,za),(q_,-out,zb),(q_,-.01,zb),(p,-.01,za)],'roof_asphalt',RF)
                    f.poly([(p,-.01,za-.1),(q_,-.01,zb-.1),(q_,-out,zb-.1),(p,-out,za-.1)],'paint',FR)
                    f.poly([(p,-out,za-.1),(q_,-out,zb-.1),(q_,-out,zb),(p,-out,za)],'paint',TR)
                f.poly([(x0,-out+.06,z-.04),(x1,-out+.06,z-.04),(c,-out+.06,top-.12)],'paint',FR)
                f.poly([(x0,-.01,z-.1),(x0,-out,z-.1),(x0,-out,z),(x0,-.01,z)],'paint',TR);f.poly([(x1,-out,z-.1),(x1,-.01,z-.1),(x1,-.01,z),(x1,-out,z)],'paint',TR)
                for x in (x0+.12,x1-.12):f.tube((x,-.04,z-.75),(x,-out+.25,z-.08),.045,n=6,slot='paint',color=TR)
            for o_ in ops:
                if not o_.get('door'):continue
                c=(o_['x0']+o_['x1'])/2;w=o_['x1']-o_['x0']
                if o_.get('roll'):
                    for x in (o_['x0']-.22,o_['x1']+.22):bollard(f,x,.45)
                    continue
                if w>1.5:
                    hood(o_,1.35,w+1.1)
                    bx(f,c-.025,c+.025,-.14,-.08,o_['z0'],o_['z1'],FR,'paint','b')
                    for x in (o_['x0']-.42,o_['x1']+.42):bx(f,x-.09,x+.09,0,.16,o_['z0']+1.75,o_['z0']+2.08,'#3d3a36','metal','b');q(f,x-.06,x+.06,o_['z0']+1.8,o_['z0']+1.98,.165,'#e8dcae','lit_glass')
                    sx=o_['x1']+1.5 if s=='W' else o_['x0']-1.5
                    if not any(q_['x0']<sx+.55 and q_['x1']>sx-.55 and q_['z0']<2.3 and q_['z1']>1.5 for q_ in ops):sign(f,sx,1.55,.9,.6,d=.08)
                else:
                    pack(f,c,o_['z1']+.28)
            if s in 'NE' and L>6:
                for x in (a+.5,e-.5):
                    z1=at(f.top,x)-.3
                    if not any(o_['x0']<x+.15 and o_['x1']>x-.15 for o_ in ops):spout(f,x,z1,TR)
            if s=='N' and L>30:
                meter(f,X(15.0) if 0<X(15.0)<L else 3,None,2);gas(f,X(17.6))
                for t in (-1.9,7.4):hood_x=X(t);bx(f,hood_x-.22,hood_x+.22,0,.22,2.7,3.05,'#b9bbb6','metal','b')
            if s=='E' and n=='f2':
                for t in (-14.7,-13.3):condenser(f,X(t))
        base=(.3,'concrete',BASE) if nb_ is None else None
        return dict(color=WAL,slot='clapboard',ops=o,base=base,extra=ex)
    stand(m,tile(ring,Z,('f1',0,dict(bodies=[f1,mid,nb]))),lod,-.55,look,g=g)

    # gable trim boards and vents in the two high gables
    for u,sg in ((WU,-1),(EU,1)):
        x=u+sg*.01
        if lod:continue
        c=(VJ+VN)/2
        P=[(x+sg*.02,c-.7,8.7),(x+sg*.02,c+.7,8.7),(x+sg*.02,c+.7,9.5),(x+sg*.02,c,9.85),(x+sg*.02,c-.7,9.5)];m.poly(P if sg>0 else P[::-1],'paint',TR)
        for k in range(5):
            zz=8.8+k*.15;Q=[(x+sg*.035,c-.6,zz),(x+sg*.035,c+.6,zz),(x+sg*.035,c+.6,zz+.07),(x+sg*.035,c-.6,zz+.07)];m.poly(Q if sg>0 else Q[::-1],'paint',FR)

    # solar panels: (u0,u1,v0,v1, height of the roof under them)
    north=lambda u,v:5.95+kn*(v-VJ)
    west=lambda u,v:3.2+(7.15-3.2)*(u-SW)/(CU-SW);east=lambda u,v:3.2+(7.15-3.2)*(SE-u)/(SE-CU)
    south=lambda u,v:3.2+(7.75-3.2)*(v-VS)/(-22.65-VS)
    def panels(u0,u1,v0,v1,z,nu,nv,skip=()):
        du,dv=(u1-u0)/nu,(v1-v0)/nv
        if lod:m.poly([(u,v,z(u,v)+.1) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))],'glass',PV);return
        for i in range(nu):
            for j in range(nv):
                if (i,j) in skip:continue
                a,b_,c,d=u0+i*du+.03,u0+(i+1)*du-.03,v0+j*dv+.03,v0+(j+1)*dv-.03
                m.poly([(u,v,z(u,v)+.1) for u,v in ((a,c),(b_,c),(b_,d),(a,d))],'glass',PV)
    panels(-16.9,-.2,2.2,10.4,north,16,5,skip=((14,0),(15,0),(15,1)))
    panels(2.0,17.4,1.0,10.4,north,15,6,skip=((0,3),(0,4),(0,5)))
    panels(-10.7,-5.6,-15.6,-1.0,west,3,9)
    panels(-4.0,.6,-15.8,-1.0,east,3,9)
    panels(-12.4,2.4,-27.3,-23.4,south,13,3,skip=((5,2),(6,2),(7,2)))
    ridgecap(m,WU-.27,EU+.27,(VJ+VN)/2,10.85,kn,'#54443d') if not lod else None
    cupola(m,0.0,11.1,10.3,14.05,2.3,'#d6d1c0','#5b4a42',lod,.95)
    if not lod:
        for zz,e in ((11.55,.11),(12.45,.07),(13.88,.09)):m.box(-1.15-e,1.15+e,11.1-1.15-e,11.1+1.15+e,zz,zz+.14,'paint',TR,'')
    cupola(m,CU,-22.65,7.2,9.4,1.5,'#d6d1c0','#5f8477',lod,.7)
    if lod:return
    for u in (-3.4,-1.2,3.6,5.8):m.box(u-.35,u+.35,18.2,18.9,north(u,0)*0+10.85-kn*(18.2-11.08)-.5,10.85-kn*(18.2-11.08)+.25,'metal','#8e908d','d')
    for u in (-13.0,-11.6):skylight(m,u,.3,.75,1.3,north)
    unit(m,7.4,-4.6,3.82,1.3,1.9,.8,lod,'#8f928f')
    for i in range(7):m.box(10.4+i*.55,10.75+i*.55,-5.0,-3.9,3.82,3.9,'metal','#b4b6b2','d')
    pipes(m,[(13.5,-7.0),(5.5,-13.0)],3.4,.6)
    hatch(m,8.0,-23.0,3.04)
    # picnic tables on the paved corner by the west door
    for u,v in ((-16.2,-4.6),(-16.0,-11.8)):
        z=g(SW,v)
        m.box(u-.9,u+.9,v-.38,v+.38,z+.72,z+.78,'wood','#8b7355','')
        for s_ in (-.68,.68):m.box(u-.9,u+.9,v+s_-.13,v+s_+.13,z+.42,z+.47,'wood','#8b7355','')
        for x in (u-.65,u+.65):
            m.box(x-.04,x+.04,v-.8,v+.8,z+.34,z+.41,'wood','#6f5c45','')
            for s_ in (-.55,.55):m.box(x-.05,x+.05,v+s_-.05,v+s_+.05,z-.2,z+.72,'wood','#6f5c45','d')

draw.angle=A
def finished(m,b,lod,pieces):draw(m,b,lod,pieces);painted(m)
finished.angle=draw.angle
build=turned(finished)
