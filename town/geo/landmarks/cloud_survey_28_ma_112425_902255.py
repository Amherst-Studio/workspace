"""Sylvia Heights ranch with a broad hip and a low south projection.

MEASURED: Main hip planes and low return from the laser scan; tree returns rise
above the north eave and are excluded from the surfaces.
FOUND: The 2025 MassGIS aerial shows grey roofing and a north approach.
INFERRED: Street entry is at the recess beside the drive.
MADE UP: Wall finishes, window placement and exact projection roof junction.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_28_ma_112425_902255"
IDS = ["ma-112425_902255"]
HIP = ((.256,.153,6.698), (-.331,.044,8.911), (-.062,-.344,7.25))
SOUTH = ((-.089,.370,7.517), (-.030,-.009,5.156))
PROJECTION = ((.36,.025,6.02), (-.39,.04,6.51), (-.01,.31,9.68), (.055,-.29,2.35))
COLOUR, TRIM = "#c6a77d", "#ece0c8"
BASE = "#887569"
ROOF = "#737f7e"
JOIN = LineString([(-40,-9.52),(40,-9.52)])


def height(p, point):
    return p[0]*point[0]+p[1]*point[1]+p[2]


def roof_height(v, projection):
    if projection:
        return min(height(p, v) for p in PROJECTION)
    return min(*[height(p,v) for p in HIP], max(height(p,v) for p in SOUTH))


def roof_lines(planes):
    for i, p in enumerate(planes):
        for other in planes[:i]:
            a,b,c = (x-y for x,y in zip(p,other))
            if max(abs(a),abs(b)) < .00001:
                continue
            if abs(a)>abs(b):
                yield LineString([((-c+50*b)/a,-50),((-c-50*b)/a,50)])
            else:
                yield LineString([(-50,(-c+50*a)/b),(50,(-c-50*a)/b)])


def draw_roof(mesh, outline, footprint):
    for zone in split(outline, JOIN).geoms:
        projection = zone.representative_point().y < -9.52
        planes = PROJECTION if projection else HIP+SOUTH
        cells = [zone]
        for line in roof_lines(planes):
            cells = [p for r in cells for p in split(r,line).geoms if p.area > .0001]
        for cell in cells:
            cell = orient(cell.simplify(.008))
            xy = []
            for v in list(cell.exterior.coords)[:-1]:
                if not xy or math.dist(xy[-1],v) > .0001:
                    xy.append(v)
            if len(xy)>2 and math.dist(xy[0],xy[-1]) < .0001:
                xy.pop()
            if len(xy)<3 or Polygon(xy).area < .0001:
                continue
            surface = [(*v,roof_height(v,projection)) for v in xy]
            mesh.poly(surface,"roof_asphalt",ROOF)
            for a,b in zip(surface,surface[1:]+surface[:1]):
                middle = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
                if outline.boundary.distance(middle) < .007:
                    mesh.poly([(a[0],a[1],a[2]-.17),(b[0],b[1],b[2]-.17),b,a],
                              "paint",TRIM)
            outside = cell.difference(footprint)
            pieces = [outside] if outside.geom_type == "Polygon" else outside.geoms
            for piece in pieces:
                if piece.geom_type == "Polygon" and piece.area > .0003:
                    points = list(orient(piece.simplify(.008),sign=-1).exterior.coords)[:-1]
                    mesh.poly([(*v,roof_height(v,projection)-.17) for v in points],
                              "paint",TRIM)


def draw_walls(mesh, plan, edges, lod):
    for region in split(plan, JOIN).geoms:
        projection = region.representative_point().y < -9.52
        rim = list(orient(region).exterior.coords)
        planes = PROJECTION if projection else HIP+SOUTH
        for a,b in zip(rim,rim[1:]):
            length = math.dist(a,b)
            if length < .02:
                continue
            mid = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            index = min(range(len(edges)),key=lambda i: edges[i].distance(mid))
            external = edges[index].distance(mid) < .003
            profile = [(0.,roof_height(a,projection)),(1.,roof_height(b,projection))]
            for i,p in enumerate(planes):
                for other in planes[:i]:
                    da,db = (height(p,v)-height(other,v) for v in (a,b))
                    if da*db < 0:
                        t = da/(da-db)
                        if min(t,1-t)*length > .004:
                            v = tuple(x+t*(y-x) for x,y in zip(a,b))
                            profile.append((t,roof_height(v,projection)))
            profile = sorted(set(profile))
            top = min(h for _,h in profile)

            def draw(frame, length):
                entries = {3:.68, 18:.45, 22:.66}
                fractions = {0:(.46,),3:(.16,.34),4:(.19,.59,.81),5:(.30,.69),
                             8:(.46,),12:(.52,),14:(.52,),16:(.47,),19:(.43,),
                             21:(.18,.44,.77),22:(.22,.40,.86)}
                ops = []
                for t in fractions.get(index, ()) if external else ():
                    width = min(1.30,length*.27)
                    if index == 3:
                        width = min(2.12,length*.22) if t == .16 else .92
                    x=t*length
                    if length>1.75 and x-width/2>.1 and x+width/2<length-.1 and top>2.9:
                        low, high = (.87,2.35) if width>1.8 else (1.04,2.39)
                        ops.append(W(x,width,low,high,frame=TRIM,bars=(3,1) if width>1.8
                                     else (1,1),head=None,sill=False,depth=.13))
                        if not lod:
                            xa,xb=x-width/2,x+width/2
                            for x0 in (xa-.065,xb):
                                bx(frame,x0,x0+.065,.005,.044,low,high,TRIM,"wood")
                            bx(frame,xa-.065,xb+.065,.005,.066,low-.05,low,TRIM,"wood")
                            bx(frame,xa-.065,xb+.065,.005,.044,high,high+.065,TRIM,"wood")
                if external and index in entries and length > 2.4:
                    x = entries[index]*length
                    ops.append(W(x,1.07,.19,2.29,door=True,frame=TRIM,leaf="#754932"))
                    depth = .92 if index==3 else .50
                    bx(frame,x-.82,x+.82,.01,depth,-.29,.17,BASE,"concrete")
                    bx(frame,x-.68,x+.68,depth,depth+.24,-.3,.075,BASE,"concrete")
                    if index == 3:
                        bx(frame,x-.93,x+.93,.01,1.03,2.46,2.59,TRIM,"wood")
                        for post in (x-.76,x+.76):
                            bx(frame,post-.062,post+.062,.79,.91,.17,2.46,TRIM,"wood")
                    q(frame,0,x-.54,-.58,.30,.014,BASE,"stone")
                    q(frame,x+.54,length,-.58,.30,.014,BASE,"stone")
                elif external:
                    q(frame,0,length,-.58,.30,.014,BASE,"stone")
                wall(frame,length,-.59,top,COLOUR,ops,lod,slot="clapboard")
                for (t,h),(u,k) in zip(profile,profile[1:]):
                    x,y=t*length,u*length
                    if y-x > .003 and max(h,k)>top+.003:
                        frame.poly([(x,0,top),(y,0,top)]
                                   + ([(y,0,k)] if k>top+.002 else [])
                                   + ([(x,0,h)] if h>top+.002 else []),
                                   "clapboard",COLOUR)

            face(mesh,a,b,draw)


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    footprint = Polygon(ring)
    edges = [LineString((a,b)) for a,b in zip(ring,ring[1:]+ring[:1])]
    draw_roof(mesh,footprint.buffer(.32,join_style="mitre"),footprint)
    draw_walls(mesh,footprint,edges,lod)
