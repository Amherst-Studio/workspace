"""Sylvan residence halls (Brown, McNamara, Cashin): one builder, numbers per building.
MEASURED (2015 scan and record ring): entrance on the high ground 3.2 m above the low side, the porch one storey there
(roof near 6.5 m); a flat slab near 3.6 m in the notch behind, over the back door; stepped four-cluster plan; roof deck 24.6 m; end stair heads 27.35 m; penthouse 30.4 m;
midline roof units 25.9 m; ground round the walls (table below: scanned ground, capped by scan/ground-umass-halls.txt).
FOUND (photographs of Cashin, see out/research/toa-4447.md): dark red-brown brick; square windows set half a metre deep, with a pale precast
sill sloping inside the opening; one column on narrow faces and notches, two on the wide faces; blank returns; thin pale joint at each floor;
long strip windows over the entrance; brick-pier entrance porch with a pale name panel, a taller strip window just over it; dark
metal roof edge; aerials on Cashin's penthouse.
INFERRED floor height 2.6 m, eight storeys from the entrance and one more where the ground falls; same design for Brown and McNamara (same year and architect);
entrance bay of each from the record's porch bump.
MADE UP end walls' windows, door leaves and hardware, back doors, vents, rooftop unit shapes, lamps, benches and racks.
"""
import math
from mesh import Mesh
from letters import sign
from old_campus_common import face, q, bx, offset, shade, cornice, lamp, louvre, bikes, bench, bin_

NAME='cloud_umass_halls_sylvan_common'
IDS=[]
BRICK='#a4715e';SILL='#d0c8b2';COPE='#c4c0b4';FRAME='#33302e';CRETE='#aaa598';MEMB='#6c6a66';PANEL='#bfb29a';IRON='#2e3031';JOINT='#c2a294';EDGE='#4b4e4f'
GLASS=('#27323a','#313e45','#222b31','#3a464c')
DECK=24.6;TOP=24.9;BASE=3.2;FLOOR=2.6;LEVELS=range(-1,8)        # BASE: entrance floor on the high ground
# GROUND: scanned ground 4 m round points of the ring (10th percentile), capped by the ground file moved to the scan's zero.
DP=.55
GROUND={
 'toa-4447':[(-0.8,32.6,-0.45),(-4.7,32.6,-0.47),(-4.7,30.9,-0.42),(-7.2,30.9,-0.39),(-7.2,27.8,-0.29),(-10.3,27.8,-0.41),(-10.3,24.4,-0.39),(-10.4,20.9,-0.26),(-7.3,20.9,-0.11),(-7.3,17.8,-0.12),(-4.6,17.8,-0.09),(-4.6,15.3,-0.1),(-7.3,15.3,-0.12),(-7.3,12.1,-0.11),(-10.4,12.2,-0.17),(-10.4,8.7,-0.16),(-10.4,5.3,-0.1),(-7.4,5.3,-0.06),(-7.5,2.1,0.02),(-4.8,2.1,0.05),(-4.8,-0.4,0.06),(-7.4,-0.4,0.07),(-7.4,-3.5,0.06),(-10.4,-3.5,0.02),(-10.5,-7.3,0.0),(-10.5,-11.0,-0.04),(-10.5,-14.7,-0.06),(-10.5,-18.5,-0.05),(-10.6,-22.2,0.14),(-10.6,-25.9,1.0),(-7.6,-26.0,1.66),(-7.7,-29.2,2.03),(-4.9,-29.2,2.46),(-5.0,-30.8,2.5),(-1.1,-30.9,3.04),(-1.1,-29.6,3.17),(0.4,-29.6,3.22),(0.4,-30.8,3.15),(2.6,-30.9,3.09),(4.8,-30.9,3.08),(4.8,-29.3,3.14),(7.4,-29.3,3.17),(7.4,-26.1,3.17),(10.5,-26.1,3.19),(10.6,-22.7,3.22),(10.6,-19.3,3.19),(8.3,-19.2,3.19),(8.3,-16.8,3.19),(10.9,-16.8,3.18),(11.0,-13.0,3.15),(8.3,-13.0,3.18),(8.3,-10.5,3.15),(10.5,-10.5,3.12),(10.5,-7.0,2.75),(10.5,-3.5,0.03),(7.5,-3.5,-0.01),(7.5,-0.4,-0.06),(5.0,-0.4,-0.06),(5.0,2.0,-0.06),(7.5,2.0,-0.06),(7.6,5.1,-0.06),(10.6,5.1,-0.1),(10.6,8.6,-0.13),(10.6,12.1,-0.15),(7.7,12.1,-0.06),(7.7,15.2,-0.06),(5.0,15.2,-0.08),(5.0,17.7,-0.07),(7.7,17.6,-0.06),(7.7,20.8,-0.04),(10.7,20.8,-0.22),(10.7,24.2,-0.32),(10.8,27.7,-0.42),(7.6,27.7,-0.37),(7.7,30.8,-0.47),(5.1,30.8,-0.36),(5.1,32.5,-0.39),(2.9,32.5,-0.37),(0.7,32.5,-0.41),(0.7,31.3,-0.39),(-0.8,31.3,-0.43)],
 'toa-3612':[(-20.4,-7.2,-0.11),(-17.3,-7.2,-0.08),(-17.4,-4.6,-0.02),(-14.7,-4.6,-0.02),(-14.7,-7.2,-0.08),(-11.6,-7.2,-0.06),(-11.6,-10.4,-0.18),(-8.2,-10.4,-0.13),(-4.8,-10.4,-0.09),(-4.8,-7.4,-0.09),(-1.6,-7.3,-0.08),(-1.6,-4.6,-0.05),(0.9,-4.6,-0.03),(0.9,-7.3,-0.05),(4.0,-7.3,0.09),(4.0,-10.5,0.08),(7.4,-10.5,2.86),(10.9,-10.5,3.25),(10.9,-8.2,3.29),(13.9,-8.2,3.32),(13.9,-11.1,3.32),(16.6,-11.1,3.31),(16.5,-8.2,3.28),(19.6,-8.2,3.3),(19.6,-10.7,3.28),(23.0,-10.6,3.17),(26.5,-10.6,3.11),(26.5,-7.5,3.15),(29.6,-7.5,2.94),(29.6,-4.9,2.91),(31.2,-4.9,2.81),(31.2,-2.7,2.87),(31.2,-0.5,2.99),(30.2,-0.5,3.07),(30.2,1.0,3.05),(31.4,1.0,2.99),(31.3,4.9,2.27),(29.8,4.9,2.3),(29.8,7.6,1.93),(26.6,7.5,1.83),(26.6,10.6,1.11),(23.2,10.6,0.28),(19.7,10.6,0.03),(19.7,7.5,0.12),(16.6,7.5,0.12),(16.6,4.9,1.32),(14.2,4.9,1.34),(14.2,7.6,0.08),(11.0,7.5,0.08),(11.0,10.7,0.0),(7.5,10.7,-0.07),(4.1,10.7,-0.08),(4.1,7.7,-0.05),(1.0,7.7,-0.04),(1.0,5.0,-0.03),(-1.6,5.0,-0.02),(-1.6,7.6,-0.02),(-4.6,7.6,-0.03),(-4.6,10.7,-0.06),(-8.1,10.7,-0.08),(-11.5,10.7,-0.11),(-11.5,7.7,-0.04),(-14.7,7.7,-0.05),(-14.7,5.1,-0.01),(-17.1,5.1,-0.01),(-17.1,7.8,-0.07),(-20.3,7.8,-0.07),(-20.3,10.9,-0.18),(-23.7,10.9,-0.23),(-27.2,10.9,-0.29),(-27.2,7.8,-0.09),(-30.3,7.8,-0.17),(-30.3,5.2,-0.11),(-32.0,5.2,-0.18),(-32.0,1.3,-0.09),(-30.7,1.3,-0.05),(-30.7,-0.1,-0.02),(-32.0,-0.1,-0.04),(-32.0,-2.3,-0.04),(-32.0,-4.6,-0.12),(-30.4,-4.6,-0.06),(-30.4,-7.2,-0.28),(-27.2,-7.2,-0.19),(-27.2,-10.3,-0.45),(-23.8,-10.3,-0.35),(-20.4,-10.3,-0.3)],
 'toa-3598':[(11.2,-8.4,3.16),(14.2,-8.4,3.3),(14.2,-4.9,2.96),(16.8,-4.9,3.06),(16.8,-8.3,3.29),(19.9,-8.3,3.25),(19.9,-10.6,3.24),(23.3,-10.6,3.16),(26.8,-10.7,3.02),(26.9,-7.7,2.92),(29.9,-7.7,2.61),(29.9,-5.1,2.48),(31.6,-5.1,2.41),(31.6,-2.9,2.38),(31.6,-0.6,2.37),(30.4,-0.6,2.43),(30.4,0.9,2.4),(31.5,0.9,2.35),(31.5,4.7,1.88),(29.9,4.7,1.85),(29.9,7.3,1.47),(26.8,7.3,1.29),(26.8,10.4,0.62),(23.4,10.4,0.2),(19.9,10.4,-0.03),(19.9,7.4,0.04),(16.9,7.4,0.11),(16.9,4.7,0.93),(14.4,4.7,0.82),(14.4,7.5,0.18),(11.2,7.5,0.04),(11.2,10.4,-0.08),(7.8,10.5,-0.11),(4.3,10.5,-0.14),(4.3,7.5,-0.1),(1.2,7.5,-0.11),(1.2,4.8,-0.08),(-1.4,4.8,-0.09),(-1.3,7.5,-0.12),(-4.4,7.6,-0.12),(-4.4,10.6,-0.22),(-7.8,10.6,-0.27),(-11.2,10.6,-0.34),(-11.3,7.6,-0.09),(-14.4,7.7,-0.09),(-14.4,5.0,-0.09),(-16.9,5.0,-0.08),(-16.9,7.6,-0.09),(-20.0,7.6,-0.1),(-20.0,10.7,-0.6),(-23.4,10.8,-0.6),(-26.9,10.8,-0.6),(-26.9,7.7,-0.16),(-30.1,7.7,-0.39),(-30.1,5.0,-0.31),(-31.6,5.0,-0.4),(-31.7,1.2,-0.36),(-30.4,1.2,-0.32),(-30.4,-0.2,-0.3),(-31.8,-0.2,-0.33),(-31.8,-2.4,-0.34),(-31.8,-4.5,-0.42),(-30.2,-4.6,-0.42),(-30.2,-7.2,-0.42),(-27.0,-7.2,-0.24),(-27.1,-10.3,-0.33),(-23.7,-10.3,-0.33),(-20.3,-10.3,-0.3),(-20.3,-7.3,-0.06),(-16.9,-7.4,-0.07),(-16.9,-4.7,-0.07),(-14.5,-4.7,-0.07),(-14.5,-7.3,-0.07),(-11.3,-7.3,-0.08),(-11.3,-10.4,-0.22),(-8.0,-10.4,-0.19),(-4.6,-10.4,-0.11),(-4.6,-7.5,-0.05),(-1.4,-7.5,-0.04),(-1.4,-4.9,-0.05),(1.2,-4.9,-0.04),(1.1,-7.5,-0.02),(4.4,-7.5,0.22),(4.3,-10.5,0.33),(7.7,-10.6,2.67),(11.2,-10.6,3.12)],
}

def ground(i,x,y):
    P=GROUND[i];best=(1e9,0.)
    for (ax,ay,ag),(cx,cy,cg) in zip(P,P[1:]+P[:1]):
        dx,dy=cx-ax,cy-ay;l=dx*dx+dy*dy or 1;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/l))
        d=math.hypot(x-ax-t*dx,y-ay-t*dy)
        if d<best[0]:best=(d,ag+(cg-ag)*t)
    return best[1]

# ------------------------------------------------------------ a wall with its openings
def window(f,x,w,zs,zh,tone,k,low,lod):
    """Deep-set sash: brick reveals, dark frame, splayed precast sill. zs = sill top, zh = head; the hole starts .34 lower."""
    x0,x1=x-w/2,x+w/2;z0=zs-.34;rev=shade(tone,.84);gl=GLASS[k%4]
    f.poly([(x0,DP,z0),(x0,DP,zh),(x0,0,zh),(x0,0,z0)],'brick',rev)
    f.poly([(x1,0,z0),(x1,0,zh),(x1,DP,zh),(x1,DP,z0)],'brick',rev)
    f.poly([(x0,DP,zh),(x1,DP,zh),(x1,0,zh),(x0,0,zh)],'brick',rev)
    f.poly([(x0,-.03,z0),(x1,-.03,z0),(x1,DP,zs),(x0,DP,zs)],'concrete',SILL)      # the sill slopes inside the opening
    q(f,x0,x1,z0-.05,z0,.03,SILL,'concrete')
    q(f,x0,x1,zs,zh,-DP,gl,'glass')
    d=-DP+.025;t=.07;zm=zs+(zh-zs)*.42
    q(f,x0,x0+t,zs,zh,d,FRAME,'metal');q(f,x1-t,x1,zs,zh,d,FRAME,'metal')
    q(f,x0+t,x1-t,zs,zs+t,d,FRAME,'metal');q(f,x0+t,x1-t,zh-t,zh,d,FRAME,'metal')
    q(f,x0+t,x1-t,zm-.035,zm+.035,d,FRAME,'metal')
    h=(int(x*7.3)+k*5)%9
    if h<4:q(f,x0+t,x1-t,zh-t-(.22+h*.14),zh-t,-DP+.012,('#aaa89f','#8f8c83','#b4b0a4','#7f8488')[h],'paint')
    if low:                                              # within reach: real frame, mullion, handle
        bx(f,x-.03,x+.03,-DP+.03,-DP+.07,zs+t,zm-.035,FRAME,'metal')
        bx(f,x0,x1,-DP+.03,-DP+.09,zs,zs+.045,'#8b8d8c','metal')
        bx(f,x+.09,x+.2,-DP+.03,-DP+.06,zm-.1,zm-.06,'#9a9c9c','metal')

def strip(f,x0,x1,z0,z1,tone,k,lod):
    """Long window across the entrance bay."""
    rev=shade(tone,.82)
    f.poly([(x0,DP,z0),(x0,DP,z1),(x0,0,z1),(x0,0,z0)],'brick',rev)
    f.poly([(x1,0,z0),(x1,0,z1),(x1,DP,z1),(x1,DP,z0)],'brick',rev)
    f.poly([(x0,DP,z1),(x1,DP,z1),(x1,0,z1),(x0,0,z1)],'brick',rev)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,DP,z0),(x0,DP,z0)],'concrete',SILL)
    q(f,x0,x1,z0,z1,-DP,GLASS[(k+1)%4],'glass')
    d=-DP+.025;n=max(2,round((x1-x0)/.85));w=(x1-x0)/n;t=.06
    q(f,x0,x1,z0,z0+t,d,FRAME,'metal');q(f,x0,x1,z1-t,z1,d,FRAME,'metal')
    for i in range(n+1):
        c=min(max(x0+i*w,x0+t/2),x1-t/2);q(f,c-t/2,c+t/2,z0+t,z1-t,d,FRAME,'metal')

def wall(f,L,z0,cols,tone,lod,gz):
    """cols: (x0,x1,[(hole z0, hole z1, draw)]) not overlapping. The wall runs from z0 to TOP."""
    x=0
    for a,b,ops in sorted(cols,key=lambda c:c[0]):
        if lod:break
        if a>x+.002:q(f,x,a,z0,TOP,0,tone)
        z=z0
        for h0,h1,draw in sorted(ops,key=lambda o:o[0]):
            if h0>z+.002:q(f,a,b,z,h0,0,tone)
            draw();z=h1
        q(f,a,b,z,TOP,0,tone);x=b
    if lod:q(f,0,L,z0,TOP,0,tone)
    elif L>x+.002:q(f,x,L,z0,TOP,0,tone)

# ------------------------------------------------------------ entrance porch
def porch(f,W,S,lod):
    """In the entrance wall's frame (x along it, -y out). S: dd door plane, df porch front, piers ((a,b),(c,d)), name."""
    dd,df=S['dd'],S['df'];(a,b),(c,e)=S['piers'];tone=shade(BRICK,.97);zg=S['zg']
    for u0,u1 in ((a,b),(c,e)):
        bx(f,u0,u1,dd,df,zg-.3,3.6,tone,'brick','d')
        if not lod:bx(f,u0-.04,u1+.04,dd-.04,df+.04,3.6,3.7,COPE,'concrete','')
    bx(f,b,c,df-.32,df-.08,2.75,3.6,PANEL,'concrete','lr')
    bx(f,b,c,dd,df-.32,2.95,3.15,CRETE,'concrete','blr')
    if S.get('name'):sign(f,S['name'],(b+c)/2,-(df-.08),3.08,.34,0,.03,'metal','#3c3a36',lod=lod)
    # door wall
    d=dd+.02;mid=(b+c)/2
    if lod:
        q(f,b,c,zg-.3,2.95,d,'#2b3033','glass');return
    q(f,b,mid-1.2,zg-.3,2.95,d,shade(BRICK,.85));q(f,mid+1.2,c,zg-.3,2.95,d,shade(BRICK,.85))
    q(f,mid-1.2,mid+1.2,zg-.3,.02,d,CRETE,'concrete')
    q(f,mid-1.2,mid+1.2,.02,2.95,d,'#252b2e','glass')
    def fr(u0,u1,z0,z1,out=.06,col='#6d7072'):bx(f,u0,u1,d,d+out,z0,z1,col,'metal')
    for u in (-1.2,-1.02,0,.97,1.15):fr(mid+u,mid+u+.05,.02,2.95)
    fr(mid-1.15,mid+1.15,2.19,2.29,.07)
    for u0,u1,h in ((-.97,0,-.16),(.05,.97,.21)):
        for x0,x1 in ((u0,u0+.11),(u1-.11,u1)):fr(mid+x0,mid+x1,.03,2.19,.075,'#5b5f62')
        fr(mid+u0+.11,mid+u1-.11,.03,.3,.075,'#5b5f62');fr(mid+u0+.11,mid+u1-.11,2.05,2.19,.075,'#5b5f62')
        fr(mid+u0+.11,mid+u1-.11,.98,1.08,.075,'#5b5f62')
        fr(mid+h-.02,mid+h+.02,.92,1.32,.16,'#c6c8c6')                       # pull handles
        fr(mid+u0+.2,mid+u0+.55,2.1,2.16,.14,'#3f4244')                      # closers
    fr(mid+1.04,mid+1.14,1.05,1.3,.08,'#44484a')                              # card reader
    # threshold, apron, ceiling lights, rails, lamps
    bx(f,b,c,dd+.02,df+1.3,zg-.25,.015,'#98958c','concrete','bd')
    for u in (b+.5,c-.5):bx(f,u-.14,u+.14,dd+.6,min(df-.6,dd+.9),2.89,2.95,'#e8dfbc','lit_glass','u')
    for u,s in ((b,1),(c,-1)):
        x=u+s*.09
        f.tube((x,-(dd+.5),.95),(x,-(df-.25),.95),.025,n=6,slot='metal',color=IRON)
        for dv in (dd+.6,df-.35):f.tube((x,-dv,0),(x,-dv,.95),.02,n=5,slot='metal',color=IRON,caps=False)
    for u in ((a+b)/2,(c+e)/2):
        bx(f,u-.1,u+.1,df,df+.14,2.2,2.5,'#e8dcae','lit_glass')
        bx(f,u-.13,u+.13,df,df+.17,2.5,2.56,IRON,'metal')
    u=(a+b)/2;bx(f,u-.11,u+.11,df,df+.1,1.55,1.85,'#31589a','metal')
    bx(f,u-.04,u+.04,df+.1,df+.13,1.88,1.98,'#4f7fd0','lit_glass')

# ------------------------------------------------------------ roof
def box3(m,x0,x1,y0,y1,z0,z1,lod,louvres=()):
    """Brick roof house with a pale coping."""
    m.box(x0,x1,y0,y1,z0,z1-.12,'brick',shade(BRICK,.96),'du')
    if lod:m.box(x0,x1,y0,y1,z1-.12,z1,'brick',shade(BRICK,.96),'d');return
    m.box(x0-.07,x1+.07,y0-.07,y1+.07,z1-.12,z1,'concrete',COPE,'u')
    a,b,c,d=x0-.07,x1+.07,y0-.07,y1+.07;e=.3
    O=[(a,c),(b,c),(b,d),(a,d)];I=[(a+e,c+e),(b-e,c+e),(b-e,d-e),(a+e,d-e)]
    for k in range(4):
        j=(k+1)%4;m.poly([(*O[k],z1),(*O[j],z1),(*I[j],z1),(*I[k],z1)],'concrete',COPE)
    m.poly([(*v,z1) for v in I],'roof_membrane',MEMB)

def build(S,b,lod,m,pieces):
    i=b['id'];ring=S['ring'];n=len(ring);ax=S['axis'];across=1-ax
    def G(x,y):
        c=S.get('canopy')                       # under the back slab the scan sees no ground: use the ground at its mouth
        if c and c[0]-.4<x<c[1]+.4 and c[2]-.4<y<c[3]+.4:
            x,y=(c[0]-1.5,(c[2]+c[3])/2) if ax==1 else ((c[0]+c[1])/2,c[3]+1.5)
        return ground(i,x,y)
    for k,(p,p1) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L=math.dist(p,p1);d=(p1[0]-p[0],p1[1]-p[1]);along=abs(d[ax])>abs(d[across])
        gz=lambda x,p=p,d=d,L=L:G(p[0]+d[0]*x/L,p[1]+d[1]*x/L)
        low=min(gz(0),gz(L/2),gz(L))
        tone=shade(BRICK,(1,.965,1.025,.985,1.01)[(int(abs(p[ax]+p1[ax])/14))%5]*(1 if along else .97))
        entry=(tuple(p)==S['entry'][0] and tuple(p1)==S['entry'][1])
        centres=[]
        if along and not entry:
            if L>=6:centres=[1.5,L-1.5]
            elif L>=2.2:centres=[L/2]
        elif not along and L>=3 and abs((p[ax]+p1[ax])/2)>S['end']:centres=[L/2]
        back=(S.get('door') and tuple(p)==S['door'])
        def fn(f,L,p=p,entry=entry,centres=centres,gz=gz,low=low,tone=tone,along=along,back=back):
            cols=[]
            w=min(1.15,L-1.0)
            for x in centres:
                ops=[]
                for lv in LEVELS:
                    fz=BASE+lv*FLOOR;zs=fz+.75;zh=fz+2.15;g=gz(x)
                    if (back and lv<0) or zs-.43<g+.3:continue
                    if lod:
                        q(f,x-w/2,x+w/2,zs,zh,.03,GLASS[0],'glass');q(f,x-w/2,x+w/2,zs-.36,zs-.05,.035,SILL,'concrete');continue
                    ops.append((zs-.34,zh,lambda x=x,zs=zs,zh=zh,lv=lv,g=g:window(f,x,w,zs,zh,tone,lv+int(x*3)+int(abs(p[0]+p[1])),zs-g<4,lod)))
                cols.append((x-w/2,x+w/2,ops))
            if entry:
                ops=[]
                for lv in LEVELS:
                    fz=BASE+lv*FLOOR
                    if lv<1:continue
                    z0,z1=(fz+1.05,fz+2.3) if lv==1 else (fz+1.0,fz+1.95)
                    if lod:q(f,.12,L-.12,z0,z1,.03,GLASS[2],'glass');continue
                    ops.append((z0,z1,lambda z0=z0,z1=z1,lv=lv:strip(f,.12,L-.12,z0,z1,tone,lv,lod)))
                cols.append((.12,L-.12,ops))
            wall(f,L,low-.4,cols,tone,lod,gz)
            if not lod and L>1.0:
                for lv in LEVELS:                                     # the projecting course at each window head
                    z=BASE+lv*FLOOR+2.15
                    if z<max(gz(0),gz(L))+.4 or (entry and lv<1):continue
                    q(f,0,L,z,z+.05,.012,JOINT)
            if entry:
                t=Mesh();porch(t,L,dict(S['porch'],zg=low-BASE),lod);f.add(t,at=(0,0,BASE))
            if back and not lod:back_door(f,L/2,gz(L/2))
            if not lod and along and L>=6 and not back:                  # wall vents low on the wide faces
                g=gz(L/2)
                if g<BASE-1.5:louvre(f,L/2,.8,g+.5,g+1.1)
        face(m,p,p1,fn)
    # roof deck, parapet and coping
    I=offset(ring,-.3)
    if lod:m.poly([(x,y,TOP-.15) for x,y in ring],'roof_membrane',MEMB)
    else:
        m.poly([(x,y,DECK) for x,y in I],'roof_membrane',MEMB)
        for k in range(n):
            j=(k+1)%n
            m.poly([(*I[j],DECK),(*I[k],DECK),(*I[k],TOP),(*I[j],TOP)],'brick',shade(BRICK,.9))
            m.poly([(*ring[k],TOP),(*ring[j],TOP),(*I[j],TOP),(*I[k],TOP)],'metal',EDGE)
        cornice(m,ring,TOP-.22,TOP,.05,EDGE,'metal')
    if S.get('canopy'):                                              # flat slab over the back door (in the scan)
        x0,x1,y0,y1=S['canopy'];zc=3.6
        m.box(x0,x1,y0,y1,zc-.24,zc,'concrete',CRETE,'')
        if not lod:
            for x,y in S['cposts']:m.tube((x,y,G(x,y)-.2),(x,y,zc-.24),.09,n=8,slot='concrete',color=CRETE,caps=False)
    for x0,x1,y0,y1 in S['heads']:box3(m,x0,x1,y0,y1,DECK,27.35,lod)
    x0,x1,y0,y1=S['pent'];box3(m,x0,x1,y0,y1,DECK,30.4,lod)
    for x0,x1,y0,y1 in S['units']:
        m.box(x0,x1,y0,y1,DECK,25.85,'metal_panel','#8d8f8c','d')
        if not lod:
            m.box(x0-.08,x1+.08,y0-.08,y1+.08,25.85,25.93,'metal','#5c5f60','')
            cx,cy=(x0+x1)/2,(y0+y1)/2
            m.tube((cx,cy,25.93),(cx,cy,26.2),.55,n=10,slot='metal',color='#6f7374')
    if not lod:
        x0,x1,y0,y1=S['pent'];cx,cy=(x0+x1)/2,(y0+y1)/2
        for x,y in S.get('masts',()):
            m.tube((x,y,30.4),(x,y,32.6),.035,n=5,slot='metal',color='#b9bcbd')
            for z,h in ((32.55,.9),(31.9,.6)):m.tube((x-h,y,z),(x+h,y,z),.025,n=4,slot='metal',color='#b9bcbd')
        for x,y in S.get('vents',()):
            m.tube((x,y,DECK),(x,y,DECK+.55),.18,n=8,slot='metal',color='#7a7d7e')
    # things by the entrance
    if not lod:
        p,p1=S['entry'];L=math.dist(p,p1)
        def yard(f,_):
            d=S['porch']['df']
            for u,dv in S['posts']:
                f.tube((u,-dv,G(*world(p,p1,u,dv))-.1),(u,-dv,G(*world(p,p1,u,dv))+.9),.06,n=8,slot='metal',color='#3f6a52')
            u,dv=S['racks'];bikes(f,u,5,dv,G(*world(p,p1,u+1.6,dv)))
            u,dv=S['bench'];bench(f,u,dv,G(*world(p,p1,u,dv)))
            u,dv=S['bins']
            for k in range(3):bin_(f,u+k*.75,dv,G(*world(p,p1,u+k*.75,dv)))
        face(m,p,p1,yard)

def world(p,p1,u,d):
    """Point u along the wall p->p1 and d metres out from it."""
    L=math.dist(p,p1);c,s=(p1[0]-p[0])/L,(p1[1]-p[1])/L
    return p[0]+c*u+s*d,p[1]+s*u-c*d

def back_door(f,x,g):
    """Service door with a small concrete hood, at the foot of a back wall."""
    z=g+.02
    bx(f,x-.62,x+.62,0,.05,z,z+2.24,'#8d8f8c','metal')
    bx(f,x-.5,x+.5,.05,.08,z+.02,z+2.12,'#4d5356','metal')
    bx(f,x+.28,x+.4,.08,.14,z+1.0,z+1.05,'#c6c8c6','metal')
    bx(f,x-.22,x+.22,.08,.095,z+1.45,z+1.75,'#27323a','glass')
    bx(f,x-.9,x+.9,0,.9,z+2.45,z+2.6,CRETE,'concrete')
    bx(f,x-.9,x+.9,0,1.1,z-.3,z-.02,'#98958c','concrete')
    lamp(f,x+1.0,z+1.9)
