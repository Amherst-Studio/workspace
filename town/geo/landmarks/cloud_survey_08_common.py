"""Compose measured intersecting roof planes for the survey's hipped houses."""
import math
import os
import sys

import numpy as np
from shapely import LineString, Point, Polygon, box, constrained_delaunay_triangles, orient_polygons, union_all, intersection, difference, set_precision
from shapely.geometry.polygon import orient
from shapely.affinity import rotate

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, wall


def _polygons(geom):
    if geom.geom_type == 'Polygon':
        return [geom] if not geom.is_empty and geom.area > .0001 else []
    return [p for p in getattr(geom,'geoms',()) if p.geom_type == 'Polygon' and p.area > .0001]


def _lines(geom):
    if geom.geom_type == 'LineString':
        return [geom] if geom.length > .0001 else []
    return [p for p in getattr(geom,'geoms',()) if p.geom_type == 'LineString' and p.length > .0001]


def _higher(a,b):
    """Half-plane where plane a is above plane b, clipped to a distant box."""
    gx,gy,c = np.subtract(a,b)
    norm = math.hypot(gx,gy)
    if norm < 1e-9:
        return box(-100,-100,100,100) if c>=0 else Polygon()
    n = np.array([gx,gy])/norm
    d = np.array([-n[1],n[0]])
    p = -c/norm*n
    length = 150+np.linalg.norm(p)
    return Polygon((p-d*length,p+d*length,p+d*length+n*length,p-d*length+n*length))


def _z(plane,x,y):
    return plane[0]*x+plane[1]*y+plane[2]


def hip(bounds, eave, slopes, slot, colour):
    """A rectangle whose four sides rise toward one or more meeting ridges."""
    x0,x1,y0,y1 = bounds
    l,r,s,n = slopes
    return bounds, [(l,0,eave-l*x0),(-r,0,eave+r*x1),
                    (0,s,eave-s*y0),(0,-n,eave+n*y1)], slot, colour


def angled(volume, angle):
    bounds,planes,slot,colour = volume
    x0,x1,y0,y1 = bounds
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    domain = rotate(box(x0,y0,x1,y1),angle,origin=(0,0))
    return domain,[(a*c-b*s,a*s+b*c,z) for a,b,z in planes],slot,colour


GRID = .0002

def _patches(footprint, volumes):
    raw = []
    for bounds, planes, slot, colour in volumes:
        domain_shape = bounds if isinstance(bounds,Polygon) else box(bounds[0],bounds[2],bounds[1],bounds[3])
        domain = intersection(footprint,domain_shape,grid_size=GRID)
        for p in planes:
            area = domain
            for other in planes:
                if other != p:
                    area = union_all(_polygons(intersection(area,_higher(other,p),grid_size=GRID)),grid_size=GRID)
            if not area.is_empty:
                raw.append((p,area,slot,colour))
    result = []
    for i,(p,area,slot,colour) in enumerate(raw):
        for j,(other,coverage,_,_) in enumerate(raw):
            if i!=j and (p!=other or j<i) and area.intersects(coverage):
                upper = union_all(_polygons(intersection(coverage,_higher(other,p),grid_size=GRID)),grid_size=GRID)
                area = union_all(_polygons(difference(area,upper,grid_size=GRID)),grid_size=GRID)
        result.extend((p,orient(poly),slot,colour) for poly in _polygons(area))
    return [(p,set_precision(area,0),slot,colour) for p,area,slot,colour in result]


def assemble(m,ring,lod,volumes,facades,siding,trim,tile='clapboard'):
    """Draw visible roof planes, exposed steps and detailed outside walls."""
    original = orient(Polygon(ring))
    footprint = set_precision(original,GRID)
    ring = list(original.exterior.coords[:-1])
    patches = _patches(footprint,volumes)
    for plane,poly,slot,colour in patches:
        for tri in constrained_delaunay_triangles(poly).geoms:
            pts = orient_polygons(tri).exterior.coords[:-1]
            m.poly([(x,y,_z(plane,x,y)) for x,y in pts],slot,colour)
    if footprint.difference(union_all([p[1] for p in patches])).area > .015:
        raise ValueError(str([(round(p.area,4),p.bounds) for p in _polygons(footprint.difference(union_all([q[1] for q in patches])))]))

    # For two planes that meet at different heights, close the exposed upper step.
    for i,(plane,poly,_,_) in enumerate(patches):
        for other,adjacent,_,_ in patches[i+1:]:
            if plane==other:
                continue
            for line in _lines(poly.boundary.intersection(adjacent.boundary)):
                for a,b in zip(line.coords,list(line.coords)[1:]):
                    za,zb = _z(plane,*a),_z(plane,*b)
                    oa,ob = _z(other,*a),_z(other,*b)
                    if max(abs(za-oa),abs(zb-ob))<.005:
                        continue
                    mid = (np.array(a)+b)/2
                    dx,dy = np.subtract(b,a)
                    side = np.array([dy,-dx])/math.hypot(dx,dy)*.005
                    plane_left = poly.covers(Point(mid-side))
                    verts = [(*a,min(za,oa)),(*b,min(zb,ob)),(*b,max(zb,ob)),(*a,max(za,oa))]
                    if abs(za-oa)<.005:
                        verts.pop()
                    if abs(zb-ob)<.005:
                        verts.pop(2)
                    if plane_left != (za+zb>oa+ob):
                        verts.reverse()
                    m.poly(verts,tile,siding)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        edge = LineString((a,b))
        length = edge.length
        spans = []
        for plane,poly,_,_ in patches:
            for part in _lines(edge.intersection(poly.buffer(.002))):
                t0,t1 = sorted(edge.project(point) for point in (part.interpolate(0),part.interpolate(part.length)))
                if t1-t0>.007:
                    spans.append((t0,t1,plane))
        if not spans:
            continue
        floor,operations = facades(i,length)
        top = min(_z(p,*edge.interpolate(t).coords[0]) for l,h,p in spans for t in (l,h))
        openings = [W(c,width,g,g+height,door=door,depth=.14,frame=trim,
                      glass='#535e57',head=None,bars=(1,0))
                    for c,width,g,height,door in operations if g+height<top-.06]

        def draw(f,L):
            wall(f,L,floor,top,siding,openings,lod,tile)
            bx(f,0,L,0,.018,floor-.40,floor,'#9c9990','concrete','b')
            for lo,hi,p in spans:
                z0 = _z(p,*edge.interpolate(lo).coords[0])
                z1 = _z(p,*edge.interpolate(hi).coords[0])
                profile = [(lo,0,top),(hi,0,top)]
                if z1>top+.002:
                    profile.append((hi,0,z1))
                if z0>top+.002:
                    profile.append((lo,0,z0))
                if len(profile)>=3:
                    f.poly(profile,tile,siding)
            if not lod:
                for opening in openings:
                    if opening.get('door'):
                        x0,x1 = opening['x0'],opening['x1']
                        bx(f,x0-.12,x1+.12,0,.43,floor-.24,opening['z0'],'#9c9990','concrete','b')
                        if x1-x0>=2.5:
                            z0,z1 = opening['z0'],opening['z1']
                            bx(f,x0+.045,x1-.045,-.036,-.021,z0+.035,z1-.055,
                               trim,'metal_panel','b')
                            for row in (1,2,3,4):
                                z = z0+row*(z1-z0)/5
                                bx(f,x0+.050,x1-.050,-.021,-.015,z-.01,z+.01,
                                   '#85857c','metal','bd')
                        elif x1+.29<L:
                            lamp(f,x1+.28,min(top-.2,opening['z1']+.19))
        face(m,a,b,draw)
