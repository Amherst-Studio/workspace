"""Contemporary house and courtyard wing near Leverett Road.

MEASURED: tall west mass, low connector, broad east wing and lower
north roof from the scan. FOUND: MassGIS 2025 shows the same courtyard
plan and cool green-gray roofing. INFERRED: siding, doors, windows and
deck fittings. Main entry is taken as facing the east drive.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString,Point,Polygon,box
from shapely.geometry.polygon import orient

from cloud_downtown_2_common import Body,W,bx,cells,stand,tile,trimmed
from old_campus_common import turned,uv

NAME="Leverett Road contemporary courtyard house"
IDS=["toa-5980"]
ROOF="#809a98"
TRIM="#f1e5cf"
SIDING="#ca9e72"


def draw(mesh,record,lod,pieces):
    ring=uv(record["ring"],draw.angle)
    outline=Polygon(ring).buffer(.31,join_style=2)
    north=box(-14,11.11,1,21)
    east=box(2.45,-20.3,16,-1.02)
    connect=box(-4.10,-4.65,14.8,.15)
    west=box(-19,-2.4,-2.98,11.23)

    def pitched(bounds,planes,color=ROOF):
        return Body(outline.intersection(bounds.buffer(.10)),planes,
                    color=color,trim=TRIM,thick=0)

    main=pitched(west,[(.731,.002,14.907),(-.731,-.003,4.995),
                       (.011,.477,8.65),(0,-.38,14.29)])
    cape=pitched(north,[(.416,.002,8.082),(-.49,0,4.05)])
    garage=pitched(east,[(.199,.002,2.417),(-.160,-.005,5.044),
                        (0,.43,10.11),(0,-.36,3.32)])
    breezeway=pitched(connect,[(0,.24,4.60),(0,-.24,3.41)])
    west_bay=pitched(box(-18,1.65,-10.3,7.22),[(.38,0,12.94),(0,.59,5.96),(0,-.54,10.64)])
    terrace=pitched(box(-5.0,-2.7,.0,11.23),[(.011,.477,5.769),(-.012,-.381,8.95)])
    high=pitched(box(-10.50,-.04,-3.23,9.66),[(1.20,0,20.10),(-1.26,0,3.24),
                       (0,1.05,7.68),(0,-1.23,18.25)])
    roofs=[main,high,west_bay,terrace,cape,garage,breezeway]
    zones=tile(ring,[],("house",0,{"bodies":roofs}))

    def look(zone,neighbour,length,side,start,end):
        ops=[]
        u,v=((a+b)/2 for a,b in zip(start,end))
        name="garage" if u>2.4 and v<-1 else "north" if v>11 else "west"
        grade=.62 if side=="E" and name in ("west","court") else -.25
        if neighbour is None and length>3.3:
            if side=="E" and name in ("west","court") and length>4.9:
                ops.append(W(length*.45,1.12,grade,grade+2.11,door=True,
                             frame=TRIM,depth=.18,leaf="#365856"))
            elif side in ("S","E") and name=="garage" and length>6:
                for x in (length*.26,length*.73):
                    ops.append(W(x,min(2.7,length*.36),-.25,1.94,door=True,solid=True,
                                 frame=TRIM,depth=.15,leaf="#b3a38e"))
            for x in (length*.14,length*.33,length*.67,length*.87) if length>11 else (length*.23,length*.77) if length>6 else (length*.5,):
                if any(o["x0"]-.69<x<o["x1"]+.69 for o in ops):
                    continue
                ops.append(W(x,1.27,grade+.82,grade+2.39,frame=TRIM,depth=.16,
                             bars=(1,1),case=TRIM))
                if name in ("north","west"):
                    ops.append(W(x,1.13,grade+3.35,grade+4.74,frame=TRIM,
                                 depth=.16,bars=(0,1),case=TRIM))

        def detail(f,span,openings):
            if lod or neighbour is not None:
                return
            if span>3:
                trimmed(f,span,openings,TRIM,z0=.30)
            for o in openings:
                if o.get("door") and not o.get("solid"):
                    a,b,z=o["x0"],o["x1"],o["z0"]
                    bx(f,a-.25,b+.25,0,.87,z-.25,z,"#b3a393","stone")
                    f.extrude([(-.87,z+2.26),(0,z+2.47),(0,z+2.57),(-.87,z+2.36)],
                              a-.36,b+.36,"roof_seam",ROOF)
                    bx(f,a-.34,b+.34,.82,.89,z+2.24,z+2.36,TRIM,"wood","b")
                    for x in (a-.21,b+.21):
                        f.extrude([(-.66,z+2.25),(-.07,z+1.96),(-.07,z+2.28)],
                                  x-.04,x+.04,"wood",TRIM)
                    bx(f,b+.16,b+.30,.019,.14,z+1.65,z+1.89,"#41453c","metal")
            if span>5:
                bx(f,span-.24,span-.17,0,.10,grade,grade+2.64,"#aa9d8b","metal")

        return dict(slot="clapboard",color=SIDING,ops=ops,extra=detail,
                    base=(.15,"stone","#a59b8c"))

    bodies=stand(mesh,zones,lod,-1.43,look)
    # The west hip ends above a lower wing on its north and east sides.
    # Close both returns beneath the overhang.
    for start,end in (((-3.065,7.01),(-3.065,11.13)),
                      ((-3.065,11.13),(-6.783,11.13)),
                      ((-6.783,11.13),(-11.76,11.13))):
        x0,y0=start
        x1,y1=end
        h0,h1=main.z(x0,y0)-.075,main.z(x1,y1)-.075
        mesh.poly([(x0,y0,4.48),(x1,y1,4.48),(x1,y1,h1),(x0,y0,h0)],
                  "clapboard",SIDING)
    mesh.f[:]=[f for f in mesh.f if f[1]!="roof_asphalt"]
    inside=Polygon(ring).buffer(-.06)
    for body,(a,b,c),plane in cells(bodies):
        for tri in constrained_delaunay_triangles(plane.simplify(.002)).geoms:
            if tri.area>.00002:
                mesh.poly([(x,y,a*x+b*y+c) for x,y in orient(tri).exterior.coords[:-1]],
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
                    mesh.poly(list(dict.fromkeys(points)),"clapboard",SIDING)
            mid=Point((start[0]+end[0])/2,(start[1]+end[1])/2)
            if length<.24 or outline.boundary.distance(mid)>.012:
                continue
            x0,y0=start
            x1,y1=end
            h0,h1=a*x0+b*y0+c,a*x1+b*y1+c
            mesh.poly([(x0,y0,h0-.13),(x1,y1,h1-.13),(x1,y1,h1),(x0,y0,h0)],
                      "wood",TRIM)


draw.angle=3.2
build=turned(draw)
