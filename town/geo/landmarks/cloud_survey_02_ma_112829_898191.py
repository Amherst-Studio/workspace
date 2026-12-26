"""East Hadley Road house with high west and lower crossed east roofs.

MassGIS and the scan support the large west ridge, projecting south gable
and lower east roofs. The curved drive reaches the south side. The color
of the siding and openings are inferred for the town's 1993 house record;
no independent ground-level reference could be confirmed.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_02_ma_112829_898191'
IDS = ['ma-112829_898191']
ANGLE = math.atan2(.02405,.99971)
C,S = math.cos(ANGLE),math.sin(ANGLE)
BREAK = 2.12
SIDING, TRIM, ROOF = '#90a096','#e4ded0','#585951'
WEST = ((0.,.88,11.62),(0.,-.86,7.38))
SHED = (0.,-.12,4.45)
EAST = ((0.,.90,7.75),(0.,-.68,5.70))
CROSS = ((.85,0.,1.15),(-.83,0.,11.98))


def h(plane,u,v):
    a,b,c = plane
    return a*u+b*v+c+.10


def plane_at(u,v):
    if u < BREAK:
        gable = min(WEST,key=lambda p:h(p,u,v))
        return max((gable,SHED),key=lambda p:h(p,u,v))
    lengthwise = min(EAST,key=lambda p:h(p,u,v))
    crosswise = min(CROSS,key=lambda p:h(p,u,v))
    return max((lengthwise,crosswise),key=lambda p:h(p,u,v))


def roof_regions(site):
    cells = []
    for zone, planes in ((box(-30,-30,BREAK,30),(*WEST,SHED)),
                         (box(BREAK,-30,30,30),(*EAST,*CROSS))):
        parts = [site.intersection(zone)]
        for i,(a,b,c) in enumerate(planes):
            for d,e,f in planes[:i]:
                nx,ny,k = a-d,b-e,f-c
                if max(abs(nx),abs(ny)) < .001:
                    continue
                cut = (LineString([((k-ny*y)/nx,y) for y in (-40,40)]) if abs(nx)>abs(ny)
                       else LineString([(x,(k-nx*x)/ny) for x in (-40,40)]))
                parts = [r for p in parts for r in split(p,cut).geoms if r.area>.001]
        cells.extend(parts)
    return cells


def cover_roof(mesh,site,cover,cells):
    groups = {}
    for cell in cells:
        p = cell.representative_point()
        groups.setdefault(plane_at(p.x,p.y),[]).append(cell)
    for plane,parts in groups.items():
        shape = unary_union(parts)
        for region in shape.geoms if shape.geom_type=='MultiPolygon' else (shape,):
            ring = list(orient(region.simplify(.002),sign=1).exterior.coords)[:-1]
            mesh.poly([(x,y,h(plane,x,y)) for x,y in ring],'roof_asphalt',ROOF)
            band = region.difference(site)
            for strip in band.geoms if band.geom_type=='MultiPolygon' else (band,):
                if strip.geom_type!='Polygon' or strip.area<.002:
                    continue
                ring = list(orient(strip.simplify(.001),sign=1).exterior.coords)
                mesh.poly([(x,y,h(plane,x,y)-.15) for x,y in ring[-2::-1]],'wood',TRIM)
                for (x,y),(u,v) in zip(ring,ring[1:]):
                    mid = Point((x+u)/2,(y+v)/2)
                    if cover.boundary.distance(mid)<.001 and math.dist((x,y),(u,v))>.005:
                        a,b = h(plane,x,y),h(plane,u,v)
                        mesh.poly([(x,y,a-.15),(u,v,b-.15),(u,v,b),(x,y,a)],'paint',TRIM)


def closure(mesh,cover,cells):
    """Close the wall between the measured roofs at the west/east junction."""
    ticks = sorted({round(v,5) for cell in cells for u,v in cell.exterior.coords
                    if abs(u-BREAK)<.001})
    for a,b in zip(ticks,ticks[1:]):
        mid = (a+b)/2
        if b-a<.005 or not cover.covers(Point(BREAK,mid)):
            continue
        west,east = plane_at(BREAK-.001,mid),plane_at(BREAK+.001,mid)
        w0,w1 = h(west,BREAK,a),h(west,BREAK,b)
        e0,e1 = h(east,BREAK,a),h(east,BREAK,b)
        runs = [(a,b,w0,w1,e0,e1)]
        if (w0-e0)*(w1-e1)<0:
            cross = a+(b-a)*(w0-e0)/(w0-e0-w1+e1)
            z = h(west,BREAK,cross)
            runs = [(a,cross,w0,z,e0,z),(cross,b,z,w1,z,e1)]
        for lo,hi,p,q,r,s in runs:
            ring = [(BREAK,lo,r),(BREAK,hi,s),(BREAK,hi,q),(BREAK,lo,p)]
            ring = list(dict.fromkeys((x,y,round(z,5)) for x,y,z in ring))
            if len(ring)>=3:
                mesh.poly(ring,'clapboard',SIDING)


def outside(mesh,site,cells,lod):
    ring = list(site.exterior.coords)
    for a,b in zip(ring,ring[1:]):
        edge = LineString([a,b])
        if edge.length<.04:
            continue
        ticks = {0.,round(edge.length,5)}
        for cell in cells:
            for x,y in cell.exterior.coords:
                if edge.distance(Point(x,y))<.001:
                    ticks.add(round(edge.project(Point(x,y)),5))
        spans = []
        ticks = sorted(ticks)
        for x,y in zip(ticks,ticks[1:]):
            if y-x<.004:
                continue
            p = edge.interpolate((x+y)/2)
            plane = plane_at(p.x,p.y)
            spans.append((x,y,h(plane,*edge.interpolate(x).coords[0]),
                          h(plane,*edge.interpolate(y).coords[0])))
        z = min(min(c,d) for _,_,c,d in spans)
        entry = min(a[1],b[1])>11
        wide = edge.length>4

        def draw(f,L):
            centers = [L*.20,L*.79] if entry else [L*(k+.5)/max(1,int(L/3.))
                                                  for k in range(max(1,int(L/3.)))]
            openings = [W(c,1.00,.98,min(2.36,z-.12),frame=TRIM,glass='#444e4c',
                          bars=(0,1),head=None,sill=False,depth=.11)
                        for c in centers] if wide and z>2.2 else []
            if entry:
                openings.append(W(L*.50,1.02,.08,2.18,door=True,frame=TRIM,
                                  glass='#4b4b44',depth=.16))
            wall(f,L,-.45,.01,'#8d8b7f',slot='concrete')
            wall(f,L,.01,z,SIDING,openings,lod,slot='clapboard')
            for x,y,p,q in spans:
                top = [(a,0,b) for a,b in ((y,q),(x,p)) if b-z>.001]
                if top:
                    f.poly([(x,0,z),(y,0,z),*top],'clapboard',SIDING)
            if not lod:
                for o in openings:
                    if o.get('door'):
                        continue
                    for c in (o['x0'],o['x1']):
                        bx(f,c-.031,c+.031,0,.024,o['z0']-.045,o['z1']+.025,TRIM,'wood')
                    bx(f,o['x0']-.035,o['x1']+.035,0,.045,
                       o['z0']-.058,o['z0']-.012,TRIM,'wood')
                    bx(f,o['x0']-.035,o['x1']+.035,0,.025,
                       o['z1']+.005,o['z1']+.048,TRIM,'wood')
                if entry:
                    bx(f,L*.5-.89,L*.5+.89,0,.92,-.25,-.08,'#a2a091','concrete')
                    bx(f,L*.5-.86,L*.5+.86,0,.64,-.08,.07,'#a2a091','concrete')
                    bx(f,L*.5-.83,L*.5+.83,0,.65,2.23,2.35,TRIM,'wood')
                    lamp(f,L*.5+1.,2.36)

        face(mesh,a,b,draw)


def build(record,lod,mesh,pieces):
    local=Mesh()
    site=orient(Polygon([(C*x+S*y,-S*x+C*y) for x,y in record['ring']]),sign=1)
    cover=site.buffer(.35,join_style=2)
    cells=roof_regions(cover)
    cover_roof(local,site,cover,cells)
    closure(local,cover,cells)
    outside(local,site,roof_regions(site),lod)
    mesh.add(local,yaw=ANGLE)
