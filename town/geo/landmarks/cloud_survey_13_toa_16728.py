"""Snell Street ranch and solar wing.

MEASURED: roof planes and wall bases from the survey scan and ground profile.
FOUND: L-shaped roof, solar rows and east approach on MassGIS 2025 imagery.
INFERRED: primary entry from the straight east walk; garage from the driveway.
MADE UP: walls, openings, trim, solar racking details and service fittings.
"""
from pathlib import Path
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, offset, turned, uv, wall

IDS = ['toa-16728']
NAME = 'cloud_survey_13_toa_16728'
ANGLE = 16.4
ROOF = '#686765'
SIDING = '#b3aa98'
TRIM = '#d6d0c2'
GRADE = (-.01, -.12, -1.05, -1.08, -.04, .13, .08, .11, .13,
         -.02, -.03, -.16, -.48, -.21, -.31, -.13, -.37, -.33)


def height(plane, x, y):
    a,b,c = plane
    return a*x+b*y+c


def parts(shape):
    return [p for p in shapely.get_parts(shape)
            if p.geom_type == 'Polygon' and p.area > .0002]


def pitches(shape, planes):
    """Each lower plane is exposed up to its intersection with the next."""
    for a,b,c in planes:
        cells = [shape]
        for d,e,f in planes:
            j,k,l = d-a,e-b,f-c
            if abs(j)+abs(k)<1e-7:
                continue
            if abs(j)>abs(k):
                edge=LineString([(-(k*t+l)/j,t) for t in (-60,60)])
            else:
                edge=LineString([(t,-(j*t+l)/k) for t in (-60,60)])
            cells=[p for cell in cells for p in split(cell,edge).geoms
                   if j*p.representative_point().x+k*p.representative_point().y+l > -1e-7]
        for cell in cells:
            if cell.area > .0002:
                yield orient(cell), (a,b,c)


def ends(segment):
    if segment.geom_type == 'LineString' and segment.length > .009:
        yield segment.coords[0], segment.coords[-1]
    elif hasattr(segment,'geoms'):
        for part in segment.geoms:
            yield from ends(part)


def draw(m, record, lod, pieces):
    ring=uv(record['ring'],ANGLE)
    outline=Polygon(ring)
    flat=outline.intersection(box(-30,-30,20,-3.68)).union(
        outline.intersection(box(-30,-30,-1.36,-2.18)))
    cap=outline.intersection(box(-30,13.95,20,30))
    cross=outline.intersection(box(-30,2.975,-1.53,10.595))
    main=outline.difference(flat.union(cap).union(cross))
    panels=[(orient(p), (0,0,3.28)) for p in parts(flat)]
    panels.extend((orient(p),(0,0,3.49)) for p in parts(cap))
    for p in parts(main):
        panels.extend(pitches(p, ((.515,0,3.975),(-.51,0,5.95))))
    for p in parts(cross):
        panels.extend(pitches(p, ((0,.49,1.15),(0,-.51,8.02),(.74,0,7.91))))
    for panel,plane in panels:
        for triangle in shapely.constrained_delaunay_triangles(panel).geoms:
            if triangle.area > .00015:
                m.poly([(x,y,height(plane,x,y)) for x,y in orient(triangle).exterior.coords[:-1]],
                       'roof_asphalt' if plane[0] or plane[1] else 'roof_membrane',ROOF)
        # Close the vertical seam wherever a low wing meets a higher roof.
        for other,lower in panels:
            if panel is other:
                continue
            cut=panel.boundary.intersection(other.boundary)
            for a,b in ends(cut):
                midpoint=shapely.Point((a[0]+b[0])/2,(a[1]+b[1])/2)
                if outline.boundary.distance(midpoint) < .012:
                    continue
                z,t=height(plane,*a),height(plane,*b)
                u,v=height(lower,*a),height(lower,*b)
                if max(z-u,t-v)<.008:
                    continue
                direction=LineString(panel.exterior.coords)
                if (direction.project(shapely.Point(b))-direction.project(shapely.Point(a)))%direction.length > cut.length+.02:
                    a,b,z,t,u,v=b,a,t,z,v,u
                k,j=z-u,t-v
                if k*j<0:
                    point=k/(k-j)
                    split_xy=tuple(x+point*(y-x) for x,y in zip(a,b))
                    if k<0:
                        a=split_xy
                        z=u=height(plane,*a)
                    else:
                        b=split_xy
                        t=v=height(plane,*b)
                flashing=[(*a,min(z,u)),(*b,min(t,v))]
                if t-v>.001:
                    flashing.append((*b,t))
                if z-u>.001:
                    flashing.append((*a,z))
                if len(flashing)>2:
                    m.poly(flashing,'clapboard',SIDING)
    wall_ring=offset(ring,-.30)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        edge=LineString([a,b]); length=edge.length
        c,d=wall_ring[i],wall_ring[(i+1)%len(ring)]
        inner=LineString([c,d])
        wall_length=inner.length
        if wall_length<.05:
            continue
        scale=wall_length/length
        cuts={0.,length}
        for panel,_ in panels:
            for p,q in ends(edge.intersection(panel.buffer(1e-7))):
                cuts.update(edge.project(shapely.Point(t)) for t in (p,q))
        stops=[]
        for u in sorted(cuts):
            if not stops or u-stops[-1]>.012:
                stops.append(u)
        stops[-1]=length
        profiles=[]
        for u,v in zip(stops,stops[1:]):
            point=edge.interpolate((u+v)/2)
            probe=shapely.Point(point.x-(b[1]-a[1])*.006/length,
                                point.y+(b[0]-a[0])*.006/length)
            _,plane=min(panels,key=lambda pair: pair[0].distance(probe))
            start=edge.interpolate(u).coords[0]
            end=edge.interpolate(v).coords[0]
            h,k=height(plane,*start),height(plane,*end)
            v0,v1=inner.interpolate(u*scale).coords[0],inner.interpolate(v*scale).coords[0]
            fascia=[(*start,h-.13),(*end,k-.13),(*end,k),(*start,h)]
            m.poly(fascia,'paint',TRIM)
            m.poly([(*start,h-.13),(*v0,h-.13),(*v1,k-.13),(*end,k-.13)],'wood',TRIM)
            profiles.append((u*scale,v*scale,h,k))
        if not profiles:
            continue
        length=wall_length
        cap_height=min(min(z,t) for _,_,z,t in profiles)-.16
        ground=max(GRADE[i],GRADE[(i+1)%len(ring)])
        ops=[]
        if i==8:
            ops.append(W(length*.63,1.08,ground,ground+2.10,door=True,
                         leaf='#4e5450',frame=TRIM,head=None))
            centers=(.16,.36,.85)
        elif i==4:
            ops.append(W(length*.51,4.82,ground-.025,ground+2.13,door=True,
                         leaf='#9d988a',glass='#535653',frame=TRIM,head=None))
            centers=()
        elif length>6:
            centers=(.29,.71) if i!=3 else (.21,.60,.77)
        elif length>3.5:
            centers=(.5,)
        else:
            centers=()
        for t in centers:
            ops.append(W(length*t,min(1.65,length*.30),ground+.88,ground+1.98,
                         bars=(1,1),frame=TRIM,head=None,depth=.14))
        def fac(f, size):
            wall(f,size,min(GRADE[i],GRADE[(i+1)%len(ring)])-.25,
                 cap_height,SIDING,ops,lod,'clapboard')
            for u,v,z,t in profiles:
                f.poly([(u,0,cap_height),(v,0,cap_height),(v,0,t-.13),(u,0,z-.13)],'clapboard',SIDING)
                f.poly([(u,0,z-.13),(v,0,t-.13),(v,0,t),(u,0,z)],'paint',TRIM)
            if not lod and i==8:
                x=length*.63
                bx(f,x-.8,x+.8,.02,.48,ground-.19,ground-.035,'#9a9489','concrete','b')
                bx(f,x-.71,x+.71,.02,.50,ground+2.19,ground+2.30,TRIM,'wood','b')
                lamp(f,x+.81,ground+1.89)
        face(m,c,d,fac)
    for j in range(4):
        for k in range(12):
            x=-8.85+k*1.02
            y=-9.63+j*1.34
            tile=[(x,y,3.36),(x+.93,y,3.36),(x+.93,y+.79,3.53),(x,y+.79,3.53)]
            m.poly(tile,'metal','#333d48')
            if not lod:
                m.poly([tile[2],tile[3],(x,y+.79,3.33),(x+.93,y+.79,3.33)],
                       'metal','#5a6062')


draw.angle=ANGLE
build=turned(draw)
