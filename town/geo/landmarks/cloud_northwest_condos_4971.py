"""What stands of an old farm in Amherst (toa-4971): the house by the road and the long barn under a torn white membrane. Outside only.

LOOKS UNPROVEN: no picture of any wall was found (see out/research/toa-4971.md).
SEEN (state aerials of 2021 and 2025, from above only): grey house roofs with a flat white strip on the road side; the long barn, white, and by
 2025 torn open over its east part so that the dark old roof shows; the middle barn standing in 2021 and only its broken floor left in 2025.
MEASURED (public laser scan of spring 2024): every roof plane. Barn ridge 6.27 m, slopes .39, a small gable stub at its north-west corner where
 the link to the lost barn was; house: tall west block 7.75 m, two east wings 6.9 and 5.85 m, lean-tos, west porch roof, one chimney.
LEFT OUT: a few returns at 3-4 m west of the porch (under 3 per m2, climbing, running on past the porch, under a tree): branches, no entry roof.
INFERRED: the outline of the tear and the floor slab, traced from the 2025 aerial.
INVENTED: every wall, window, door and colour, vertical boards and their tones, porch posts and steps, membrane folds, lamps, meters, pipes, gutters.
SEAT: 0; the ground falls about 1 m from the barn to the road side of the house, the walls go down to -1.45 m.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_northwest_condos_4971';IDS=['toa-4971'];A=16.7;SEAT={'toa-4971':0.}
WHT='#d4d2c8';TR='#e6e3d8';RF='#6a6b6e';BRICK='#86503f';STN='#817a70';LEAF='#5a3f36';LEAF2='#42524a'
BRD='#908a7e';BTR='#857b6e';DBRD='#7f7265';JNT='#6f675b'
TONES=('#969086','#8a8378','#9d968b','#857b6c','#908475','#807b72','#938a7c')     # grey-brown, board by board
OLD='#413e3d';MEM='#dcddd8';CON='#a8a59c';RUST='#7c5a45'
GL=('#2a373e','#404d54','#303b3f','#262f35','#565f62')
# the hole in the membrane, traced from the 2025 aerial (u,v)
TEAR=[(14.1,-13.2),(16.5,-9.9),(19.7,-9.7),(23.3,-8.6),(26.1,-9.3),(29.0,-11.8),(32.6,-14.2),(32.6,-18.9),(27.5,-18.6),(24.0,-19.4),(17.6,-17.6),(15.6,-14.6)]
RIDGE=-13.1;K=.394;U0,U1=-8.35,32.15;VS,VN=-19.75,-6.35

def ground_(id_,ring,seat):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-northwest-condos.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

def bz(v):return 6.27-K*abs(v-RIDGE)

def bodies():
    B=Body((U0,U1,VS,VN),[(0,K,6.27-K*RIDGE),(0,-K,6.27+K*RIDGE)],slot='roof_asphalt',color=OLD,trim=BTR,thick=.18)
    stub=Body((-7.85,-3.15,-10.4,-6.3),[(.62,0,5.22+.62*5.5),(-.62,0,5.22-.62*5.5)],slot='roof_membrane',color=MEM,trim=BTR,thick=.12)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    wb=Body((-40.05,-31.2,8.25,18.75),[(.5,0,7.75+.5*36.75),(-.46,0,7.75-.46*36.75)],**H)
    w1=Body((-37.0,-24.75,14.35,20.25),[(0,.565,6.92-.565*17.3),(0,-.545,6.92+.545*17.3)],**H)
    w2=Body((-25.1,-20.05,13.8,20.45),[(0,.6,5.85-.6*17.0),(0,-.62,5.85+.62*17.0)],**H)
    le=Body((-31.6,-29.55,8.55,14.5),[(-.36,0,2.85-.36*29.6)],**H)
    ls=Body((-31.6,-24.95,13.05,14.5),[(0,.22,3.0-.22*13.1)],**H)
    ln=Body((-39.95,-34.2,18.6,22.35),[(0,-.17,3.03+.17*20.2)],**H)
    po=Body((-42.35,-39.8,8.75,18.7),[(.1,0,3.62+.1*41.0)],slot='roof_membrane',color='#c6c6bf',trim=TR,thick=.16)
    return B,stub,wb,w1,w2,le,ls,ln,po

def splash(f,o,z0,color,seed=0):
    r=random.Random(seed);a,b=f.ends
    for p,s in free(f,o,a+.02,b-.02,z0,z0+.4):
        x=p
        while x<s-.15:
            w=min(r.uniform(.4,1.1),s-x);h=r.uniform(.05,.2)
            f.poly([(x,-.018,z0),(x+w,-.018,z0),(x+w*.8,-.018,z0+h),(x+w*.25,-.018,z0+h*.7)],'paint',shade(color,r.uniform(.85,.94)));x+=w

def slider(f,x,w,h,color,rail=1):
    """Big plank door on a rail in front of the boards."""
    z0=max(f.g(x-w/2,.1),f.g(x+w/2,.1))+.05;a,b=x-w/2,x+w/2
    bx(f,a,b,.02,.09,z0,z0+h,color,'paint','b')
    n=int(w/.28)
    for i in range(1,n):q(f,a+w*i/n-.012,a+w*i/n+.012,z0+.02,z0+h-.02,.096,shade(color,.72),'paint')
    for c,d in ((z0+.1,z0+.26),(z0+h-.26,z0+h-.1)):bx(f,a+.02,b-.02,.09,.12,c,d,shade(color,1.14),'paint','b')
    f.poly([(a+.1,-.116,z0+.26),(a+.3,-.116,z0+.26),(b-.1,-.116,z0+h-.26),(b-.3,-.116,z0+h-.26)],'paint',shade(color,1.1))
    lo,hi=(a-.1,b+w*.8) if rail>0 else (a-w*.8,b+.1)
    bx(f,lo,hi,0,.14,z0+h+.03,z0+h+.14,'#48443f','metal','b')

def draw(m,b,lod,pieces):
    g=ground_(IDS[0],uv(b['ring'],A),0.)
    barn,stub,wb,w1,w2,le,ls,ln,po=bodies()
    def Z(name,u0,u1,v0,v1,bod,**k):return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=0,top=.4,roof=True,o=dict(bodies=bod,**k))
    zones=[Z('barn',-8.1,31.85,-19.55,-10.4,[barn]),Z('bnw',-8.1,-7.65,-10.4,-6.55,[barn,stub]),Z('stub',-7.65,-3.35,-10.4,-6.55,[barn,stub]),
           Z('bn',-3.35,31.85,-10.4,-6.55,[barn,stub]),
           Z('wb',-39.75,-31.5,8.5,18.6,[wb]),Z('w1',-31.5,-24.95,14.45,19.95,[w1]),Z('w2',-24.95,-20.35,14.1,20.15,[w2]),
           Z('le',-31.5,-29.85,8.85,14.45,[le,ls]),Z('ls',-29.85,-24.95,13.3,14.45,[ls]),Z('ln',-39.7,-34.4,18.6,22.1,[ln]),
           Z('porch',-42.1,-39.75,9.0,18.45,[po],open=True)]
    BARN=('barn','bnw','stub','bn')

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);out=nb is None or nb['o'].get('open')
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        fits=lambda t,w:lo+w/2+.14<t<hi-w/2-.14
        def win(t,w,z0,z1,bars=(1,1),fr=TR,**k):
            if fits(t,w):o.append(shop(X(t),w,z0,z1,*bars,fr,glass=GL[int(abs(t*3+z0*2))%5],depth=.13,case=fr,**k))
        def man(t,z0,leaf=LEAF,glass=False,w=.95,fr=TR,**k):
            if fits(t,w):o.append(door(X(t),z0,w,2.1,leaf,fr,glass,case=fr,**k))
        F1=(.95,2.4);F2=(3.7,5.05)
        if n in BARN:
            if s=='S':
                for t in (-4.5,1.0,6.5,12.0,17.5,23.0,28.0):win(t,.8,1.5,2.3,(1,0),BTR)
            elif s=='N' and out:
                for t in (7.5,12.6,24.0,28.6):win(t,.8,1.55,2.35,(1,0),BTR)
                if n=='stub':man(-5.5,.5,DBRD,fr=BTR)
                man(2.6,.45,DBRD,fr=BTR,nostep=True)
            elif s=='E' and L>4:
                for t in (-17.0,-9.2):win(t,.8,1.5,2.3,(1,0),BTR)
            elif s=='W' and L>4:
                win(-17.6,.8,1.5,2.3,(1,0),BTR);man(-9.4-.0,.5,DBRD,fr=BTR)
        elif n=='wb':
            if s=='W':
                if out:
                    for t,c in ((11.3,LEAF),(17.0,LEAF2)):man(t,.02,c,True,nostep=True)
                    for t in (9.6,13.4,15.1):win(t,.9,.8,2.3)
                for t in (10.4,13.5,16.6):win(t,.95,4.1,5.45)
                win(13.5,.6,6.45,7.1,(1,0))
            elif s=='S':
                for t in (-38.0,-35.3,-32.9):win(t,.95,*F1);win(t,.95,*F2)
                win(-36.75,.65,6.3,7.0,(1,0))
            elif s=='E':
                for t in (10.0,12.0):win(t,.95,3.45,4.75)
                win(10.3,.9,.8,2.0)
            elif s=='N':
                for t in (-38.0,-35.6):win(t,.95,*F2)
                win(-36.75,.65,6.3,7.0,(1,0))
        elif n=='w1':
            if s=='N':
                for t in (-29.8,-27.0):win(t,.95,*F1);win(t,.95,3.45,4.75)
            elif s=='S':
                for t in (-28.9,-26.6):win(t,.9,3.7,4.75)
        elif n=='w2':
            if s=='E':
                win(15.6,.9,.9,2.3);win(18.5,.9,.9,2.3);win(17.0,.8,3.6,4.7)
            elif s=='S':man(-23.4,.0,LEAF2,True);win(-21.4,.9,.95,2.3)
            elif s=='N':
                for t in (-23.6,-21.6):win(t,.9,.95,2.3)
        elif n=='ls' and s=='S':
            man(-28.3,-.2,LEAF,True);win(-26.4,.9,.8,2.1)
        elif n=='le' and s=='E':
            win(10.4,.9,.7,1.9);win(12.6,.9,.7,1.9)
        elif n=='ln':
            if s=='N':win(-38.3,.9,.8,2.0);man(-35.7,-.25,LEAF2)

        def dress(f,L,o):
            if lod or L<.3:return
            top=min(at(f.top,.05),at(f.top,L-.05,False));a,e=f.ends
            has=lambda t,r=.3:r<X(t)<L-r
            if n in BARN:
                r=random.Random(int(abs(p0[0]*13+p0[1]*7)))
                # vertical weathered boards, one tone each, cut at the openings and the roof (flat slot: no cross lines)
                x=a+.02;last=None
                while x<e-.2:
                    w=r.uniform(.18,.3);x1=min(x+w,e-.02)
                    last=r.choice([t_ for t_ in TONES if t_!=last])
                    E=[x]+sorted(p for w_ in o for p in (w_['x0']-.14,w_['x1']+.14) if x<p<x1-.012)+[x1-.012]
                    for xa,xb in zip(E,E[1:]+[None]):
                        joint=xb is None
                        if joint:xa,xb=x1-.012,x1
                        if xb-xa<.004:continue
                        zt=min(at(f.top,xa),at(f.top,xb,False),at(f.top,(xa+xb)/2))-.04;zb=max(at(f.low,(xa+xb)/2),.3 if out else -9)
                        cuts=sorted((w_['z0']-.14,w_['z1']+.18) for w_ in o if w_['x0']-.14<xb-.001 and w_['x1']+.14>xa+.001)
                        t=zb
                        for c0,c1 in cuts+[(zt,zt)]:
                            if min(c0,zt)-t>.1:q(f,xa,xb,t,min(c0,zt),.009 if joint else .004,JNT if joint else last,'paint')
                            t=max(t,c1)
                    x=x1
                if out:
                    band(f,o,-1.45,max(f.g(0),f.g(L),f.g(L/2))+.28,STN,.03,'stone')
                if n=='barn' and s=='N' or n=='bn' and s=='N':
                    for t,w,d in ((-.6,3.1,1),(18.2,3.3,-1)):
                        if fits(t,w):slider(f,X(t),w,3.05-max(f.g(X(t),.1),0),DBRD,d)
                    for t in (5.0,26.2):
                        if has(t):lamp(f,X(t),2.75)
                if n=='barn' and s in 'EW' and L>6:
                    slider(f,X(-13.6),3.0,2.9-max(f.g(X(-13.6),.1),0),DBRD,1 if s=='W' else -1)
                    xm=X(-13.1)
                    if 1<xm<L-1:                                            # loft door and louvre in the gable
                        bx(f,xm-.65,xm+.65,0,.05,3.6,4.85,DBRD,'paint','b')
                        for c0,c1,h0,h1 in ((-.78,.78,4.85,4.99),(-.78,.78,3.46,3.6),(-.78,-.65,3.612,4.838),(.65,.78,3.612,4.838),(-.03,.03,3.612,4.838)):bx(f,xm+c0,xm+c1,0,(.08 if c1-c0>.5 else .095),h0,h1,BTR,'wood','b')
                        louvre(f,xm,.7,5.2,5.75)
                return
            trimmed(f,L,o,TR,.45 if out else -9)
            if out:
                z0=max(f.g(0),f.g(L),f.g(L/2))+.22
                band(f,o,-1.45,z0,STN,.02,'stone');splash(f,o,z0,WHT,int(abs(p0[0]*11+p0[1]*5)))
            if n in('wb','w1','w2') and top>4.6:band(f,o,top-.26,top-.03,TR,.04,'wood',x0=a+.14,x1=e-.14)
            if n=='wb' and s=='W' and out:
                for t in (12.3,16.0):
                    if has(t):lamp(f,X(t),2.2)
                if has(17.9):meter(f,X(17.9),n=3)
            if n=='wb' and s=='S':
                spout(f,.3,top-.3,TR);spout(f,L-.3,top-.3,TR)
                if has(-34.1):hood(f,X(-34.1),.7)
            if n=='w1' and s=='N':
                spout(f,L-.25,top-.3,TR)
                if has(-25.8):gas(f,X(-25.8))
            if n=='w2' and s=='S':
                if has(-22.5):lamp(f,X(-22.5),2.15)
                spout(f,L-.25,top-.25,TR)
            if n=='w2' and s=='N':
                if has(-22.6,.55):condenser(f,X(-22.6))
                spout(f,.25,top-.25,TR)
            if n=='ls' and s=='S' and has(-29.2):lamp(f,X(-29.2),2.1)
        if n in BARN:return dict(color=BRD,slot='paint',ops=o,extra=dress)
        return dict(color=WHT,slot='clapboard',ops=o,extra=dress)
    stand(m,zones,lod,-1.45,look,cope=TR,g=g)

    # ---- the white membrane over the barn roof, 5 cm above the old roof, torn open at the east end
    hole=Polygon(TEAR)
    for v0,v1 in ((VS-.01,RIDGE),(RIDGE,VN+.01)):
        part=box(U0-.01,v0,U1+.01,v1).difference(hole)
        for p in parts(part):
            T=shp.constrained_delaunay_triangles(p.segmentize(50)).geoms
            for t in T:
                if t.area<1e-3:continue
                C=list(shp.geometry.polygon.orient(t).exterior.coords)[:-1]
                m.poly([(x,y,bz(y)+.05) for x,y in C],'roof_membrane',MEM)
    if not lod:
        # the torn edge: a lip and a few rolled folds
        P=TEAR+TEAR[:1]
        for (ax,ay),(bx_,by) in zip(P,P[1:]):
            if ax>U1 and bx_>U1:continue
            if bx_>U1:t=(U1-ax)/(bx_-ax);bx_,by=U1,ay+(by-ay)*t
            if ax>U1:t=(U1-bx_)/(ax-bx_);ax,ay=U1,by+(ay-by)*t
            cuts=[0.,1.]+([(RIDGE-ay)/(by-ay)] if (ay-RIDGE)*(by-RIDGE)<0 else [])
            cuts.sort()
            for s0,s1 in zip(cuts,cuts[1:]):
                a=(ax+(bx_-ax)*s0,ay+(by-ay)*s0);c=(ax+(bx_-ax)*s1,ay+(by-ay)*s1)
                m.tube((*a,bz(a[1])+.07),(*c,bz(c[1])+.07),.055,n=5,slot='roof_membrane',color=shade(MEM,.93),caps=False)
        def strip(a,c,w,col,up=.063,slot='roof_membrane'):
            dx,dy=c[0]-a[0],c[1]-a[1];l=math.hypot(dx,dy);nx,ny=-dy/l*w,dx/l*w
            m.poly([(x,y,bz(y)+up) for x,y in ((a[0]-nx,a[1]-ny),(c[0]-nx,c[1]-ny),(c[0]+nx,c[1]+ny),(a[0]+nx,a[1]+ny))],slot,col)
        for u in (-4.6,-.4,3.8,8.0,12.2):                                   # seams of the sheet and dirt streaks
            strip((u,VS),(u+.1,RIDGE-.05),.03,shade(MEM,.85));strip((u+.1,RIDGE+.05),(u,VN),.03,shade(MEM,.85))
        strip((15.0,RIDGE),(32.1,RIDGE),.11,shade(MEM,.96),.11)              # the ridge strip that still hangs on
        for v,runs in ((-15.4,((18.4,20.6),(21.4,24.6))),(-16.4,((20.6,23.0),(23.8,28.2))),(-17.4,((19.2,22.0),(25.0,30.4))),(-11.4,((17.2,20.4),(21.6,26.8))),(-10.3,((18.6,24.2),))):   # rows of lost shingles
            for u0,u1 in runs:
                x=u0;i=0
                while x<u1-.3:                                              # single shingles gone, side by side along the course
                    w=(.55,.3,.42,.7)[i%4];strip((x,v),(min(x+w,u1),v),.13,('#1c1a19','#262322','#2e2b29')[i%3],.008,'roof_asphalt');x+=w+(.06,.3,.12)[i%3];i+=1
        # a flap of the sheet hanging over the south eave
        z=bz(VS)+.04
        F=[(26.3,VS-.14,z),(29.6,VS-.14,z),(29.0,VS-.3,z-1.3),(27.4,VS-.26,z-.8)]
        m.poly(F[::-1],'roof_membrane',MEM);m.poly([(u,v+.012,h) for u,v,h in F],'roof_membrane',shade(MEM,.85))
    # ---- floor of the barn that is gone: broken concrete, low and flat
    for u0,u1,v0,v1,dz in ((-2.8,.9,4.2,6.3,.05),(1.3,10.9,1.7,3.0,.07),(1.0,10.6,3.35,4.6,.05),(2.6,11.2,4.95,6.1,.06),(-1.6,.6,2.0,3.4,.04),(5.0,7.4,6.45,7.3,.04)):
        n=max(1,int((u1-u0)/3.2))
        for i in range(n):
            a=u0+(u1-u0)*i/n+.08;c=u0+(u1-u0)*(i+1)/n-.08;j=(i*37%5)/20
            P=[(a,v0+j),(c,v0),(c-.1,v1-j),(a+.15,v1)];zz=[g(u,v)+dz for u,v in P]
            m.poly([(u,v,h) for (u,v),h in zip(P,zz)],'concrete',shade(CON,1-j*.3))
            if not lod:
                for k in range(4):
                    (au,av),(cu,cv)=P[k],P[(k+1)%4]
                    m.poly([(au,av,zz[k]-.15),(cu,cv,zz[(k+1)%4]-.15),(cu,cv,zz[(k+1)%4]),(au,av,zz[k])],'concrete',shade(CON,.8))
    # ---- house: chimney, porch
    stack(m,-33.45,17.55,6.0,8.25,.6,.6,lod,BRICK)
    deck=max(g(-41,13),g(-42,13))+.3
    floor(m,(-42.05,-39.75,9.05,18.45),min(deck,-.0),-1.45,'#77736a','wood','#6d695f')
    d0=min(deck,0.)
    for v in (9.2,12.55,16.05,18.3):
        z1=po.z(-41.9,v)-.2
        if lod:m.box(-41.96,-41.84,v-.06,v+.06,d0,z1,'wood',TR,'du')
        else:posts(m,[(-41.9,v)],d0,z1,.075,TR)
    if lod:return
    m.box(-41.98,-41.82,9.1,18.4,po.z(-41.9,13)-.34,po.z(-41.9,13)-.17,'wood',TR,'')
    for a_,b_ in (((-41.9,9.2),(-41.9,12.55)),((-41.9,12.55),(-41.9,13.3)),((-41.9,15.3),(-41.9,16.05)),((-41.9,16.05),(-41.9,18.3)),((-39.85,9.15),(-41.8,9.15)),((-41.8,18.35),(-39.85,18.35))):
        balustrade(m,a_,b_,d0,.85,TR,.17)
    face(m,(-42.05,15.3),(-42.05,13.3),lambda f,L:stair(f,L/2,L,d0,g(-42.6,14.3),0,False))
    for u0,u1,v,out,bd in ((-31.0,-24.95,20.25,1,w1),(-24.85,-20.05,20.45,1,w2),(-24.85,-20.05,13.8,-1,w2),(-31.3,-25.0,13.05,-1,ls)):
        gutter(m,u0,u1,v,bd.z((u0+u1)/2,v)-.04,out,'#d8d6ce',.11,.11)
    ridgecap(m,-24.9,-20.1,17.0,5.85,.6,shade(RF,.85),.2)
    ridgecap(m,-34.6,-24.9,17.3,6.92,.55,shade(RF,.85),.2)

draw.angle=A
build=turned(draw)
