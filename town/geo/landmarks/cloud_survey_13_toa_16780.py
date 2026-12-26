"""Snell Street institutional building with paired yard dormers.

MEASURED: roof sections, six dormer rises and the low yard projection.
FOUND: 2025 MassGIS shows the standing building, north walk, and six
       dormers in three pairs facing the sloping yard.
INFERRED: primary access from the north walk; the south projection is
          a low landing.
MADE UP: the building's facade finish, door and window placement, trim.
"""
from pathlib import Path
import sys

import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, uv, wall

NAME = 'cloud_survey_13_toa_16780'
IDS = ['toa-16780']
ANGLE = -3.8
ROOF = '#777b7b'
WALL = '#aaa79d'
TRIM = '#cbc8bf'
# x bounds, ridge y, height, south and north roof pitch
WINGS = ((-22,-12.10,.601,7.677,.814,.847),(-12.10,8.22,.225,8.64,.814,.806),
         (8.22,12.27,.252,6.004,.532,.711),(12.27,19.70,.156,5.991,.724,.767))


def roof(wing,y):
    _,_,ridge,top,south,north=wing
    return top-(ridge-y)*south if y<ridge else top-(y-ridge)*north


def height(plane,x,y):
    return plane[0]*x+plane[1]*y+plane[2]


def areas(g):
    return [p for p in shapely.get_parts(g)
            if p.geom_type=='Polygon' and p.area>.0001]


def segments(g):
    return [p for p in shapely.get_parts(g)
            if p.geom_type=='LineString' and p.length>.01]


def face_y(m,a,b,h,k,low,high,slot,color):
    m.poly([(*a,low),(*b,high),(*b,k),(*a,h)],slot,color)


def dormer(m,x,lod):
    south,north=-3.38,-1.52
    left,right=x-.61,x+.61
    z0=roof(WINGS[1],south)
    eave=z0+.66
    peak=eave+.62
    z1=roof(WINGS[1],north)
    m.poly([(left,south,eave),(x,south,peak),(x,north,z1+.03),
            (left,north,z1+.03)],'roof_asphalt',ROOF)
    m.poly([(x,south,peak),(right,south,eave),(right,north,z1+.03),
            (x,north,z1+.03)],'roof_asphalt',ROOF)
    m.poly([(left,north,z1+.03),(left,south,z0),(left,south,eave)],'clapboard',WALL)
    m.poly([(right,south,z0),(right,north,z1+.03),(right,south,eave)],'clapboard',WALL)
    def show(f,l):
        opening=W(l/2,.54,z0+.10,eave-.08,frame=TRIM,bars=(1,0),
                  head=None,sill=False,depth=.095)
        wall(f,l,z0,eave,WALL,[opening],lod,'clapboard')
        f.poly([(0,0,eave),(l,0,eave),(l/2,0,peak)],'clapboard',WALL)
    face(m,(left,south),(right,south),show)


def draw(m,b,lod,pieces):
    ring=uv(b['ring'],ANGLE)
    outline=Polygon(ring)
    landing=outline.intersection(box(-5.03,-15,1.67,-4.8))
    shape=outline.difference(landing)
    panels=[]
    for wing in WINGS:
        lo,hi,ridge,peak,south,north=wing
        for y0,y1,plane in ((-20,ridge,(0,south,peak-ridge*south)),
                            (ridge,20,(0,-north,peak+ridge*north))):
            region=shape.intersection(box(lo,y0,hi,y1))
            if lo!=12.27:
                panels.extend((orient(p),plane) for p in areas(region))
                continue
            # The eastern roof has a cross ridge visible in the aerial.
            for x0,x1,across in ((lo,15.815,(.755,0,6.806-.755*15.815)),
                                 (15.815,hi,(-.8,0,6.806+.8*15.815))):
                a,e,c=(n-t for n,t in zip(across,plane))
                div=LineString([(-(e*y+c)/a,y) for y in (-30,30)])
                for p in areas(region.intersection(box(x0,y0,x1,y1))):
                    for cell in split(p,div).geoms:
                        pt=cell.representative_point()
                        panels.append((orient(cell),across if a*pt.x+e*pt.y+c>0 else plane))
    for p,wing in panels:
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            if t.area>.00015:
                m.poly([(x,y,height(wing,x,y)) for x,y in orient(t).exterior.coords[:-1]],
                       'roof_asphalt',ROOF)
        border=LineString(p.exterior.coords)
        for other,adjacent in panels:
            if adjacent==wing:
                continue
            for seg in segments(p.boundary.intersection(other.boundary)):
                if shape.boundary.distance(seg.interpolate(.5,normalized=True))<.012:
                    continue
                a,c=seg.coords[0],seg.coords[-1]
                za,zc=height(wing,*a),height(wing,*c)
                lo,hi=height(adjacent,*a),height(adjacent,*c)
                if max(za-lo,zc-hi)<.012:
                    continue
                if (border.project(Point(c))-border.project(Point(a)))%border.length>seg.length+.02:
                    a,c,za,zc,lo,hi=c,a,zc,za,hi,lo
                u,v=za-lo,zc-hi
                if u*v<0:
                    t=u/(u-v)
                    cross=tuple(x+t*(y-x) for x,y in zip(a,c))
                    if u<0:
                        a=cross
                        za=lo=height(wing,*a)
                    else:
                        c=cross
                        zc=hi=height(wing,*c)
                seam=[(*a,min(lo,za)),(*c,min(hi,zc))]
                if zc-hi>.001:
                    seam.append((*c,zc))
                if za-lo>.001:
                    seam.append((*a,za))
                if len(seam)>2:
                    m.poly(seam,'clapboard',WALL)
    for p in areas(landing):
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            if t.area>.001:
                m.poly([(*a,1.38) for a in orient(t).exterior.coords[:-1]],'concrete','#9a968d')
        path=list(orient(p).exterior.coords)
        for a,c in zip(path,path[1:]):
            if shape.boundary.distance(Point((a[0]+c[0])/2,(a[1]+c[1])/2))>.013:
                face_y(m,a,c,1.38,1.38,-2.56,-2.56,'concrete','#969188')
    for p in areas(shape):
        path=list(orient(p).exterior.coords)
        for a,c in zip(path,path[1:]):
            side(m,a,c,panels,lod)
    for x in (-9.5,-7.35,-3.75,-1.70,2.1,4.2):
        dormer(m,x,lod)


def side(m,a,b,panels,lod):
    edge=LineString([a,b]); L=edge.length
    if L<.012:
        return
    cuts={0.,L}
    for p,_ in panels:
        for seg in segments(edge.intersection(p.buffer(.0000001))):
            cuts.update(edge.project(Point(seg.coords[i])) for i in (0,-1))
    stops=[]
    for u in sorted(cuts):
        if not stops or u-stops[-1]>.014:
            stops.append(u)
    stops[-1]=L
    profile=[]
    for u,v in zip(stops,stops[1:]):
        mid=edge.interpolate((u+v)/2)
        point=Point(mid.x-(b[1]-a[1])*.006/L,mid.y+(b[0]-a[0])*.006/L)
        _,wing=min(panels,key=lambda p:p[0].distance(point))
        profile.append((u,v,height(wing,*edge.interpolate(u).coords[0]),height(wing,*edge.interpolate(v).coords[0])))
    if not profile:
        return
    top=min(min(h,k) for _,_,h,k in profile)-.13
    north=b[0]<a[0] and abs(a[1]-b[1])<.10
    floor=-.20 if north else -1.35 if (a[1]+b[1])/2 < 2 else -.42
    door=north and L>15
    openings=[]
    for t in ((.12,.30,.43,.66,.82,.92) if L>15 else (.28,.72) if L>5.4 else (.53,) if L>2.7 else ()):
        if floor+2.04<top:
            openings.append(W(L*t,min(1.13,L*.29),floor+.76,floor+1.93,
                              frame=TRIM,depth=.13,head=None,bars=(1,1)))
    south=b[0]>a[0] and (a[1]+b[1])/2<-3
    landing=south and -5.20<a[0]<-4.90 and 1.54<b[0]<1.78
    if south and top>2.80:
        for t in (.26,.75) if L>4 else (.50,):
            openings.append(W(L*t,min(1.04,L*.27),1.39,2.57,
                              frame=TRIM,depth=.13,head=None,bars=(1,1)))
    if landing and top>3.58:
        openings.append(W(L*.50,1.13,1.38,3.48,frame=TRIM,door=True,
                          leaf='#5c5d55',depth=.16,head=None))
    x=L*.545
    if door:
        openings.append(W(x,1.43,floor,floor+2.10,frame=TRIM,door=True,
                          leaf='#5c5d55',depth=.18,head=None))
    def elevation(f,size):
        wall(f,L,floor-(.30 if north else 1.21),top,WALL,openings,lod,'clapboard')
        for u,v,h,k in profile:
            f.poly([(u,0,top),(v,0,top),(v,0,k-.11),(u,0,h-.11)],'clapboard',WALL)
            f.poly([(u,0,h-.11),(v,0,k-.11),(v,0,k),(u,0,h)],'paint',TRIM)
        if not lod and door:
            bx(f,x-.91,x+.91,.018,.42,floor-.22,floor-.032,'#a49f94','concrete','b')
            lamp(f,x+1.06,floor+2.17)
    face(m,a,b,elevation)


draw.angle=ANGLE
build=turned(draw)
