"""Whately field shed east of the industrial hall.
MEASURED Two USGS 2024 slopes on the 16-corner MassGIS 109292_913161 ring.
FOUND Grey roof in 2023, much brighter west slope in 2025.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED Curing shed with hinged boards by regional analogy only.
MADE UP Weathered timber, board rhythm, openings, tracks and bolts.
"""
from math import atan2, hypot
from mesh import Mesh
from shapely import Polygon, LineString, constrained_delaunay_triangles
from shapely.ops import split
from shapely.geometry.polygon import orient

NAME = 'cloud_na312_249'
IDS = ['na312-249']


def pitches(m, ring, left, right, colours, timber):
    """Intersect two survey planes analytically, retaining perimeter breaks."""
    a,b,c = [u-v for u,v in zip(left,right)]
    def point(t):
        return ((-c-b*t)/a,t) if abs(a)>abs(b) else (t,(-c-a*t)/b)
    ridge = LineString([point(-100),point(100)])
    shape = Polygon(ring)
    for part in split(shape,ridge).geoms:
        p = orient(part)
        x,y = p.representative_point().coords[0]
        side = int(a*x+b*y+c>0)
        i,j,k = (left,right)[side]
        def height(u):
            return i*u[0]+j*u[1]+k
        for tri in constrained_delaunay_triangles(p).geoms:
            m.poly([(*u,height(u)) for u in orient(tri).exterior.coords[:-1]],
                   'roof_seam',colours[side])
        for u,v in zip(p.exterior.coords,p.exterior.coords[1:]):
            h,t = height(u),height(v)
            if ridge.distance(LineString([u,v]).centroid)<1e-6:
                if not side:
                    m.tube((*u,h),(*v,t),.095,n=6,slot='metal',color=colours[0])
                continue
            m.poly([(*u,4.4),(*v,4.4),(*v,t-.12),(*u,h-.12)],'board_batten',timber)
            m.poly([(*u,h-.12),(*v,t-.12),(*v,t),(*u,h)],'metal',colours[1])


def boards(w,lod,l,r,colour,count,tilt):
    w.box(l,r,0,.15,-1.17,.36,'concrete','#81796b',skip='lrudb')
    w.box(l,r,0,.15,.36,4.4,'board_batten',colour,skip='lrudb')
    if lod:
        return
    spacing = (r-l)/count
    for i in range(count):
        x = l+spacing*(i+.5)
        width = min(.235,spacing*.36)
        if i%3 in tilt:
            # Top hinges and a shadowed reveal behind the open vent board.
            w.box(x-width/2,x+width/2,-.012,.01,.42,4.26,'wood','#2d2721')
            for a,b in [(x-width/2,x+width/2)]:
                w.poly([(a,-.27,.46),(b,-.27,.46),(b,-.03,4.28),(a,-.03,4.28)],'wood',colour)
                for j in [a,b]:
                    pts=[(j,-.27,.46),(j,-.012,.46),(j,-.012,4.28),(j,-.03,4.28)]
                    w.poly(pts if j==b else pts[::-1],'wood','#48382d')
        else:
            w.box(x-.035,x+.035,-.044,.01,.4,4.35,'wood','#68503f',skip='b')
    w.box(l,r,-.09,.01,4.29,4.39,'wood','#584333',skip='lrb')


def gate(w,lod,x,width,z,h,finish):
    l,r=x-width/2,x+width/2
    w.box(l,r,0,.2,-1.17,z,'concrete','#797165',skip='lrdb')
    w.box(l,r,0,.18,h,4.4,'board_batten',finish,skip='lrudb')
    if lod:
        w.box(l,r,0,.1,z,h,'wood',finish,skip='lrudb')
        return
    w.box(l,r,.076,.18,z,h,'board_batten',finish,skip='b')
    for j in [l,r]:
        w.box(j-.095,j+.095,-.105,.1,z,h,'wood','#493a30')
    w.box(l-.21,r+.21,-.15,.08,h,h+.14,'metal','#484743')
    w.box(l-.1,r+.1,-.35,.06,z-.21,z,'concrete','#918779')
    if width>2:
        for j in [l+.12,x-.06,x+.06,r-.12]:
            w.box(j-.045,j+.045,-.035,.08,z+.04,h-.04,'wood','#51402f')
        for a,b in [(l+.18,x-.14),(r-.18,x+.14)]:
            w.tube((a,.015,z+.27),(b,.015,h-.27),.072,n=4,slot='wood',color='#9a8061')
        for t in [z+.2,h-.2]:
            w.box(l+.1,r-.1,-.073,.074,t-.07,t+.07,'wood','#715640')
    for j in ([x-.19,x+.19] if width>2 else [r-.23]):
        w.tube((j,-.11,z+.93),(j,-.11,z+1.26),.026,slot='metal',color='#353730')
        for t in [.93,1.26]:
            w.box(j-.042,j+.042,-.13,.09,z+t-.025,z+t+.025,'metal','#46443c')


def frame(a,b):
    x,y=b[0]-a[0],b[1]-a[1]
    return Mesh(),hypot(x,y),atan2(y,x)


def build(b,lod,m,pieces):
    ring=b['ring']
    pitches(m,ring,(.6007,.0836,8.889),(-.6015,-.0754,8.222),
            ('#c2c2b9','#888d8d'),'#756050')
    for i,(a,d) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w,L,yaw=frame(a,d)
        if i==15:
            boards(w,lod,0,2.7,'#786452',5,())
            gate(w,lod,4.92,4.44,-.21,4.15,'#695242')
            boards(w,lod,7.14,8.35,'#816958',2,())
            gate(w,lod,8.89,1.08,-.24,1.86,'#554435')
            boards(w,lod,9.43,L,'#715a47',3,())
        elif i==2:
            boards(w,lod,0,L,'#6b5140',18,(0,1))
        elif i<2:
            boards(w,lod,0,L,'#7b604a',48 if i==0 else 53,(1,))
        elif i==9:
            boards(w,lod,0,1.9,'#6c5645',3,())
            gate(w,lod,2.5,1.2,.08,2.18,'#594334')
            boards(w,lod,3.1,L,'#6c5645',4,())
        else:
            boards(w,lod,0,L,('#715944','#745d49','#7a604b')[i%3],
                   4 if i==3 else 9,(0,2) if 5<=i<=11 else ())
        m.add(w,(*a,0),yaw)
