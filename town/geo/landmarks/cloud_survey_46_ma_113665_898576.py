"""Colonial-style recreation parcel building off South Maple Street.

MEASURED: high intersecting central roofs, northeast wing and lower
south and west roof sections from the lidar. FOUND: MassGIS 2025 shows
the paved northeast approach, southeast deck and gray-brown roofs.
INFERRED: the main door faces the pavement. Use at the time of the aerial,
siding, porch support layout and wall openings are unverified.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from cloud_downtown_2_common import Body, W, bx, cells, stand, tile, trimmed
from old_campus_common import turned, uv

NAME = "South Maple recreation parcel building"
IDS = ["ma-113665_898576"]
WALL = "#e7d6a8"
TRIM = "#faf1df"
ROOF = "#999489"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], draw.angle)
    outline = Polygon(ring).buffer(.3,join_style=2)
    left = box(-17,-4,-12.18,4)
    right = box(3.87,-2,14,13)
    south = box(-1.20,-13,10,-7.16)
    lower_right = box(5.02,-12.7,10,-2.08)
    main = Body(outline.difference(left.union(right).union(south).union(lower_right)).buffer(.09).intersection(outline),
                [(.824,-.053,16.743),(-.815,.063,10.773),(.032,.657,12.007),(-.035,-.651,10.582)],
                color=ROOF,trim=TRIM,thick=0)
    cross = Body(outline.intersection(box(-11.8,-8.5,2.1,6.52)),
                 [(.565,-.117,13.445),(-.972,.087,5.998),(0,.90,13.85),(0,-.34,11.85)],
                 color=ROOF,trim=TRIM,thick=0)
    wing = Body(outline.intersection(right.buffer(.16)),
                [(1.014,-.075,1.611),(-.432,.007,11.807),(.048,.679,7.123),(0,-.56,13.57)],
                color=ROOF,trim=TRIM,thick=0)
    connector = Body(outline.intersection(box(.5,.37,8.3,5.9)),
                     [(.61,0,5.6),(-.36,0,11.14),(.048,.679,7.123),(-.035,-.651,10.582)],
                     color=ROOF,trim=TRIM,thick=0)
    west = Body(outline.intersection(left.buffer(.12)),
                [(0,.37,5.41),(0,-.39,5.46)],color="#a19c90",trim=TRIM,thick=0)
    entry = Body(outline.intersection(south.union(lower_right).buffer(.13)),
                 [(.040,.320,7.757),(-.318,.033,6.780),(0,-.28,4.05),(.42,0,4.32)],
                 color="#989488",trim=TRIM,thick=0)
    canopy = Body(outline.intersection(box(-15,5.95,4.1,8)),
                  [(0,-.25,5.56)],color="#a09b8c",trim=TRIM,thick=0)
    sections = tile(ring, [], ("house",0,{"bodies":[main,cross,wing,connector,west,entry,canopy]}))

    def look(zone, neighbour, length, side, start, end):
        ops=[]
        u,v=((a+b)/2 for a,b in zip(start,end))
        is_entry = (side=="E" and u>10) or (side=="S" and v<-11)
        upper = u>-11.9 and v>-7.2
        if neighbour is None and length > 3.1:
            if is_entry and length > 4.2:
                ops.append(W(length*.53,1.34,.09,2.24,door=True,frame=TRIM,
                             leaf="#325951",depth=.21,bars=(1,1)))
            for x in (length*.13,length*.33,length*.72,length*.88) if length>11 else (length*.21,length*.79) if length>7 else (length*.50,):
                if any(o["x0"]-.62<x<o["x1"]+.62 for o in ops):
                    continue
                ops.append(W(x,1.18,.80,2.35,frame=TRIM,case=TRIM,
                             depth=.17,bars=(1,2)))
                if upper:
                    ops.append(W(x,1.10,3.72,5.27,frame=TRIM,case=TRIM,
                                 depth=.16,bars=(1,1)))

        def details(f,span,openings):
            if lod or neighbour is not None:
                return
            if span>3:
                trimmed(f,span,openings,TRIM,z0=.28,corner=span>4.2)
            for o in openings:
                if o.get("door"):
                    a,b=o["x0"],o["x1"]
                    bx(f,a-.29,b+.29,0,.85,-.38,.08,"#aea397","stone")
                    f.extrude([(-1.05,2.47),(0,2.77),(0,2.91),(-1.05,2.61)],
                              a-.47,b+.47,"roof_asphalt",ROOF)
                    bx(f,a-.45,b+.45,1.00,1.07,2.45,2.61,TRIM,"wood","b")
                    for x in (a-.27,b+.27):
                        bx(f,x-.067,x+.067,.67,.81,.08,2.54,TRIM,"wood","du")
                    for x in (a-.19,b+.17):
                        bx(f,x-.06,x+.06,.03,.16,1.75,2.01,"#43433d","metal")
                elif is_entry and span>8:
                    for x in (o["x0"]-.20,o["x1"]+.20):
                        bx(f,x-.13,x+.13,.015,.055,o["z0"],o["z1"],"#487068","wood","b")
            if span>6:
                bx(f,.15,.23,.016,.11,-.25,2.8,"#b5afa2","metal")

        return dict(color=WALL,slot="clapboard",ops=ops,extra=details,
                    base=(.23,"concrete","#a49a8a"))

    bodies=stand(mesh,sections,lod,-1.39,look)
    # The small western gable meets the main wall below the eave.
    # Carry the wall across the width of the bay behind that lower roof.
    x=-12.125
    for v0,v1 in ((3.54,0.04),(0.04,-3.55)):
        z0,z1=west.z(x,v0)-.16,west.z(x,v1)-.16
        h0,h1=main.z(x,v0)-.06,main.z(x,v1)-.06
        mesh.poly([(x,v0,z0),(x,v1,z1),(x,v1,h1),(x,v0,h0)],"clapboard",WALL)
    # Return the trim into the south eave at the west corner.
    p0=ring[9]
    for start,end in ((p0,(-10.25,p0[1])),):
        x0,y0=start
        x1,y1=end
        h0,h1=main.z(x0,y0)-.045,main.z(x1,y1)-.045
        mesh.poly([(x0,y0,6.55),(x1,y1,6.55),(x1,y1,h1),(x0,y0,h0)],
                  "clapboard",WALL)
    v=-7.125
    for u0,u1 in ((-.74,2.11),(2.11,4.96)):
        z0,z1=entry.z(u0,v)-.18,entry.z(u1,v)-.18
        h0,h1=max(main.z(u0,v),cross.z(u0,v))-.07,max(main.z(u1,v),cross.z(u1,v))-.07
        mesh.poly([(u0,v,z0),(u1,v,z1),(u1,v,h1),(u0,v,h0)],"clapboard",WALL)
    mesh.f[:]=[f for f in mesh.f if f[1]!="roof_asphalt"]
    inside=Polygon(ring).buffer(-.06)
    for body,(a,b,c),plane in cells(bodies):
        for triangle in constrained_delaunay_triangles(plane.simplify(.002)).geoms:
            if triangle.area>=.00002:
                mesh.poly([(x,y,a*x+b*y+c) for x,y in orient(triangle).exterior.coords[:-1]],
                          body.slot,body.color)
        edge=orient(plane).exterior.coords
        for start,end in zip(edge,edge[1:]):
            length=dist(start,end)
            if length<.025:
                continue
            ux,uy=(end[0]-start[0])/length,(end[1]-start[1])/length
            nx,ny=uy,-ux
            probe=LineString([(x+.018*nx,y+.018*ny) for x,y in (start,end)])
            cuts={0.,length}
            for other in bodies:
                hit=probe.intersection(other.poly.boundary)
                for item in getattr(hit,"geoms",[hit]):
                    for xy in getattr(item,"coords",()):
                        cuts.add(probe.project(Point(xy)))
            cuts=sorted(cuts)
            for first,last in zip(cuts,cuts[1:]):
                if last-first<.024:
                    continue
                mid=probe.interpolate((first+last)/2)
                if not inside.contains(mid):
                    continue
                below=[other for other in bodies if other.poly.covers(mid)]
                if not below:
                    continue
                lower=max(below,key=lambda roof:roof.z(mid.x,mid.y))
                d,e,f=min(lower.planes,key=lambda q:q[0]*mid.x+q[1]*mid.y+q[2])
                x0,y0=start[0]+ux*first,start[1]+uy*first
                x1,y1=start[0]+ux*last,start[1]+uy*last
                h0,h1=a*x0+b*y0+c,a*x1+b*y1+c
                l0,l1=min(h0,d*x0+e*y0+f),min(h1,d*x1+e*y1+f)
                if max(h0-l0,h1-l1)>.034:
                    points=[(x0,y0,l0),(x1,y1,l1),(x1,y1,h1),(x0,y0,h0)]
                    mesh.poly(list(dict.fromkeys(points)),"clapboard",WALL)
            mid=Point((start[0]+end[0])/2,(start[1]+end[1])/2)
            if length<.24 or outline.boundary.distance(mid)>.012:
                continue
            x0,y0=start
            x1,y1=end
            h0,h1=a*x0+b*y0+c,a*x1+b*y1+c
            mesh.poly([(x0,y0,h0-.13),(x1,y1,h1-.13),(x1,y1,h1),(x0,y0,h0)],
                      "wood",TRIM)


draw.angle=38
build=turned(draw)
