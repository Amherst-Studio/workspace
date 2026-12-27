"""Measured roof wings and joinery for the three contemporary survey-25 homes."""
import math

import shapely

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

from cloud_west_condos_rows_common import bar, done, door, lamp, stoop, wall


def polygons(g):
    return [p for p in getattr(g,"geoms",(g,)) if p.geom_type=="Polygon" and p.area>.001]


def height(plane,p):
    a,b,c = plane
    return a*p[0]+b*p[1]+c


def partition(wing,plane,other):
    a,b,c = (u-v for u,v in zip(plane,other))
    norm = a*a+b*b
    if norm < 1e-10:
        return [wing] if c<0 else []
    x,y = -a*c/norm,-b*c/norm
    line = LineString(((x-b*150,y+a*150),(x+b*150,y-a*150)))
    return [p for p in polygons(split(wing,line))
            if height(plane,p.representative_point().coords[0])
            <= height(other,p.representative_point().coords[0])]


def envelope(wing,planes):
    for plane in planes:
        regions = [wing]
        for other in planes:
            if other != plane:
                regions = [p for region in regions for p in partition(region,plane,other)]
        for region in regions:
            yield orient(region),plane


def seam(mesh,high,low,line,palette,slot):
    a,b = line.coords[0],line.coords[-1]
    za,zb = height(high,a),height(high,b)
    la,lb = height(low,a),height(low,b)
    if max(za-la,zb-lb)<.016:
        return
    if min(za-la,zb-lb)<0:
        t = (za-la)/((za-la)-(zb-lb))
        p = tuple(x+t*(y-x) for x,y in zip(a,b))
        if za<la:
            a,za,la = p,height(high,p),height(high,p)
        else:
            b,zb,lb = p,height(high,p),height(high,p)
    vertices = [(*a,la),(*b,lb)]
    if zb-lb>.001:
        vertices.append((*b,zb))
    if za-la>.001:
        vertices.append((*a,za))
    if len(vertices)>=3 and math.dist(a,b)>.004:
        mesh.poly(vertices,slot,palette["wall"])


def projected_zone(bounds,axis):
    """Unrotate a block measured on the building's pair of survey axes."""
    x0,y0,x1,y1 = bounds
    c,s = axis
    return Polygon([(c*x-s*y,s*x+c*y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])


def roof_panels(footprint,wings):
    candidates = [(p,z) for area,planes in wings for shape in polygons(footprint.intersection(area))
                  for p,z in envelope(shape,planes)]
    for panel,plane in candidates:
        for other,upper in candidates:
            if plane==upper or not panel.intersects(other):
                continue
            hidden = [p for region in polygons(panel.intersection(other)) for p in partition(region,plane,upper)]
            for p in hidden:
                panel=panel.difference(p)
            if panel.is_empty:
                break
        for p in polygons(panel):
            yield orient(p),plane


def stops_for(segment,panels):
    return sorted({0.,segment.length,*(segment.project(Point(p)) for panel,_ in panels
                    for p in panel.exterior.coords if segment.distance(Point(p))<.002)})


def normal(a,b):
    length=math.dist(a,b)
    return (b[1]-a[1])/length,(a[0]-b[0])/length


def corner(a,b,c):
    u,v=normal(a,b),normal(b,c)
    scale=.31/max(.25,1+u[0]*v[0]+u[1]*v[1])
    return b[0]+scale*(u[0]+v[0]),b[1]+scale*(u[1]+v[1])


def eave(mesh,u,v,plane,roof,roof_slot,trim,outer_a,outer_b):
    length=math.dist(u,v)
    if length<.025:
        return
    dx,dy=(v[0]-u[0])/length,(v[1]-u[1])/length
    a=outer_a or (u[0]+.31*dy,u[1]-.31*dx)
    b=outer_b or (v[0]+.31*dy,v[1]-.31*dx)
    strip = shapely.make_valid(Polygon((u,a,b,v)))
    for region in polygons(strip):
        for triangle in shapely.constrained_delaunay_triangles(region).geoms:
            if triangle.area>.0001:
                p=list(orient(triangle).exterior.coords)[:-1]
                mesh.poly([(*q,height(plane,q)) for q in p],roof_slot,roof)
                mesh.poly([(*q,height(plane,q)-.13) for q in p[::-1]],"paint",trim)
    A,B=(*a,height(plane,a)),(*b,height(plane,b))
    if (b[0]-a[0])*dx+(b[1]-a[1])*dy>.006:
        mesh.poly([(*a,A[2]-.13),(*b,B[2]-.13),B,A],"paint",trim)


def emit(mesh,record,lod,wings,finishes,openings,entries,roof,roof_slot="roof_asphalt",
         facade_slot="clapboard",garage=None):
    ring = record["ring"]
    footprint = Polygon(ring)
    panels = list(roof_panels(footprint,wings))
    for panel,plane in panels:
        for tri in shapely.constrained_delaunay_triangles(panel).geoms:
            if tri.area>.0001:
                mesh.poly([(*p,height(plane,p)) for p in orient(tri).exterior.coords[:-1]],roof_slot,roof)
        for a,b in zip(panel.exterior.coords,list(panel.exterior.coords)[1:]):
            segment = LineString((a,b))
            midpoint = segment.interpolate(.5,normalized=True)
            if segment.length<.016 or footprint.boundary.distance(midpoint)<.002:
                continue
            stops = stops_for(segment,panels)
            for lo,hi in zip(stops,stops[1:]):
                if hi-lo<.004:
                    continue
                q = segment.interpolate((lo+hi)/2)
                neighbor = next((other for p,other in panels if other!=plane and p.boundary.distance(q)<.002),None)
                if neighbor is not None:
                    seam(mesh,plane,neighbor,LineString((segment.interpolate(lo),segment.interpolate(hi))),
                         finishes,facade_slot)

    for i,a in enumerate(ring):
        b=ring[(i+1)%len(ring)]
        edge = LineString((a,b))
        stops = stops_for(edge,panels)
        for lo,hi in zip(stops,stops[1:]):
            if hi-lo<.005:
                continue
            u,v = [edge.interpolate(t).coords[0] for t in (lo,hi)]
            mid = edge.interpolate((lo+hi)/2)
            candidates = (p for shape,p in panels if shape.distance(mid)<.003)
            plane = max(candidates,key=lambda p:height(p,mid.coords[0]),default=None)
            if plane is None:
                continue
            ds = [x-lo for x in entries.get(i,()) if lo+.48<x<hi-.48]
            candidate = openings.get(i,())
            window_intervals = [(l-lo,r-lo,z,h) for l,r,z,h in candidate if lo+.07<l<r<hi-.07]
            holes = [(x-.46,x+.46,.165,2.265) for x in ds]
            vehicle = None
            if garage and garage[0]==i and lo+.12<garage[1]<garage[2]<hi-.10:
                _,gl,gr = garage
                vehicle = (gl-lo,gr-lo)
                holes.append((*vehicle,-.09,2.54))
            z0,z1=height(plane,u),height(plane,v)
            tops = [(0,z0),(hi-lo,z1)]
            if min(z0,z1)<2.72:
                window_intervals = [w for w in window_intervals if w[3]<min(z0,z1)-.13]
                ds = [x for x in ds if min(z0,z1)>2.48]
                if min(z0,z1)<2.66:
                    vehicle = None
                holes = [(x-.46,x+.46,.165,2.265) for x in ds]
                if vehicle:
                    holes.append((*vehicle,-.09,2.54))
            else:
                window_intervals = [w for w in window_intervals if w[3]<min(z0,z1)-.13]
            frame = wall(mesh,u,v,-.63,tops,finishes,lod,wins=window_intervals,holes=holes,k=i,slot=facade_slot)
            for x in ds:
                door(frame,x,.165,finishes,lod)
                if not lod:
                    stoop(frame,x,0,.165,-.11,1.29,lod)
                    if x+.65<hi-lo:
                        lamp(frame,x+.63,2.36)
            if vehicle:
                x,y = vehicle
                bar(frame,x,y,-.09,2.54,-.12,-.08,finishes["door"],"metal_panel","")
                if not lod:
                    for z in (.41,.84,1.27,1.70,2.13):
                        bar(frame,x+.044,y-.044,z,z+.025,-.076,-.053,finishes["sash"],"metal_panel")
                    bar(frame,x-.1,y+.1,2.51,2.66,-.08,.044,finishes["trim"])
                    for q in (x,y):
                        bar(frame,q-.071,q+.071,-.09,2.53,-.08,.032,finishes["trim"])
            done(mesh,frame)
            outer_a=corner(ring[i-1],a,b) if lo<.005 else None
            outer_b=corner(a,b,ring[(i+2)%len(ring)]) if edge.length-hi<.005 else None
            eave(mesh,u,v,plane,roof,roof_slot,finishes["trim"],outer_a,outer_b)
    return panels


def solar(mesh,panels,axis,arrays,lod):
    """Draw the mapped rows as offset planes, keeping each cell on its own slope."""
    for u,v,cols,rows in arrays:
        for i in range(cols):
            for j in range(rows):
                x,y=u+i*1.04,v+j*1.36
                cell = projected_zone((x,y,x+.987,y+1.303),axis)
                matching = next((plane for panel,plane in panels if panel.buffer(.002).covers(cell)),None)
                if matching is None:
                    continue
                points=list(cell.exterior.coords)[:-1]
                mesh.poly([(*p,height(matching,p)+.095) for p in points],"glass","#48515a")
                if not lod:
                    inner=cell.buffer(-.039)
                    mesh.poly([(*p,height(matching,p)+.102) for p in orient(inner).exterior.coords[:-1]],
                              "metal_panel","#394748" if (i+j)%4 else "#424f50")
