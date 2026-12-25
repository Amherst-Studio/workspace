"""Shared wall and roof helpers for the two admin_labs buildings. Work happens in a frame turned by the building's own
angle (u across, v along); wall faces use x along the wall (left to right from outside), -y outward, z up."""
import math
from mesh import Mesh
from shapely.geometry import Polygon,Point

def face(m,p0,p1,fn):
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='concrete'):
    """Flat quad facing out, d metres outward of the wall plane."""
    if x1-x0>.002 and z1-z0>.002:f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='concrete',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def opening(f,x0,x1,a,b,depth,glass,reveal,slot,lod):
    """Glass set back `depth` behind the wall plane, with the four reveal faces."""
    if lod:q(f,x0,x1,a,b,.02,glass,'glass');return
    y=depth
    f.poly([(x0,y,a),(x1,y,a),(x1,y,b),(x0,y,b)],'glass',glass)
    f.poly([(x0,0,a),(x1,0,a),(x1,y,a),(x0,y,a)],slot,reveal[0])
    f.poly([(x0,y,b),(x1,y,b),(x1,0,b),(x0,0,b)],slot,reveal[1])
    f.poly([(x0,y,a),(x0,y,b),(x0,0,b),(x0,0,a)],slot,reveal[1])
    f.poly([(x1,0,a),(x1,0,b),(x1,y,b),(x1,y,a)],slot,reveal[1])

def pierced(f,x0,x1,z0,z1,holes,color,slot,lod):
    """Wall rectangle x0..x1, z0..z1 with a row of holes [(hx0,hx1,a,b)] that share a and b. lod1: one quad."""
    if lod or not holes:q(f,x0,x1,z0,z1,0,color,slot);return
    a,b=holes[0][2],holes[0][3]
    q(f,x0,x1,z0,a,0,color,slot);q(f,x0,x1,b,z1,0,color,slot);x=x0
    for h0,h1,_,_ in holes:q(f,x,h0,a,b,0,color,slot);x=h1
    q(f,x,x1,a,b,0,color,slot)

def doors(f,s,z,n,lod,frame='#3d3f41',leaf='#40484c',glass='#2a353a',wide=1.0,d=.03):
    """n glazed leaves 2.1 m high with a transom, centred at x=s, floor at z, proud of the wall plane."""
    w=n*wide
    q(f,s-w/2-.12,s+w/2+.12,z,z+2.75,d,frame,'metal')
    for i in range(n):
        x=s-w/2+i*wide
        q(f,x+.05,x+wide-.05,z+.08,z+2.12,d+.014,leaf,'metal')
        q(f,x+.16,x+wide-.16,z+.55,z+1.98,d+.028,glass,'glass')
        if not lod:bx(f,x+wide-.2,x+wide-.15,d+.014,d+.09,z+.95,z+1.3,'#9a9c9a','metal')
    q(f,s-w/2+.05,s+w/2-.05,z+2.2,z+2.68,d+.014,glass,'glass')

def cells(region,us,vs):
    """Rectangles of a rectilinear region, merged along u. region: shapely polygon (holes allowed)."""
    us=sorted(set(us));vs=sorted(set(vs));out=[]
    for v0,v1 in zip(vs,vs[1:]):
        run=None
        for u0,u1 in zip(us,us[1:]):
            if region.contains(Point((u0+u1)/2,(v0+v1)/2)):
                run=[run[0] if run else u0,u1]
            elif run:out.append((run[0],run[1],v0,v1));run=None
        if run:out.append((run[0],run[1],v0,v1))
    return out
def cuts(region):
    P=[region.exterior]+list(region.interiors);c=[p for r in P for p in r.coords]
    return [p[0] for p in c],[p[1] for p in c]
def deck(m,region,z,color,slot='roof_membrane'):
    for u0,u1,v0,v1 in cells(region,*cuts(region)):
        m.poly([(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)],slot,color)
def rings(region):
    """Edges of a polygon (or multipolygon) with the outside on the right hand of p0->p1."""
    out=[]
    for g in getattr(region,'geoms',[region]):
        for k,r in enumerate([g.exterior]+list(g.interiors)):
            c=list(r.coords)[:-1]
            if r.is_ccw!=(k==0):c=c[::-1]
            out+=[(c[i],c[(i+1)%len(c)]) for i in range(len(c)) if math.dist(c[i],c[(i+1)%len(c)])>.05]
    return out
def rect(u0,u1,v0,v1):return Polygon([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])

def blind(f,x0,x1,a,b,y,seed,color='#918f82'):
    """Some windows have a shade part way down, so that no two bays look alike. y = depth of the glass."""
    h=(seed*37+11)%23
    if h<9:
        z=b-(b-a)*(.18+.09*(h%6))
        q(f,x0+.03,x1-.03,z,b-.02,-(y-.007),color if h%3 else '#7a7a72','paint')
def pipe(f,x,z0,z1,color='#565955',d=.29):
    """Rain pipe with a hopper head, standing d off the wall plane."""
    f.tube((x,-d,z0),(x,-d,z1),.07,n=5,slot='metal',color=color,caps=False)
    bx(f,x-.17,x+.17,0,d+.14,z1,z1+.3,color,'metal')
def bench(f,x0,x1,d,z=0):
    for x in (x0+.15,x1-.3):bx(f,x,x+.15,d,d+.4,z-.05,z+.42,'#77746a',skip='bd')
    bx(f,x0,x1,d-.02,d+.46,z+.42,z+.5,'#6e5a45','paint',skip='')
def rack(f,x0,n,d,z=0):
    for i in range(n):
        x=x0+i*.6
        for y in (d,d+.7):f.tube((x,-y,z-.05),(x,-y,z+.82),.025,n=4,slot='metal',color='#7d8082',caps=False)
        f.tube((x,-d,z+.82),(x,-d-.7,z+.82),.025,n=4,slot='metal',color='#7d8082',caps=False)
