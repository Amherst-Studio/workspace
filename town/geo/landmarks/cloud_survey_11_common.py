"""Draw related Swallow Farms Road house roof volumes and framed façades."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble


def house(mesh, record, lod, roofs, openings, walls, trim, footing):
    volumes = [angled((bounds, planes, "roof_asphalt", colour), angle)
               for angle, bounds, planes, colour in roofs]
    def facade(edge, length):
        return footing, openings.get(edge, ())
    assemble(mesh, record["ring"], lod, volumes, facade, walls, trim)
    finish_joins(mesh, record["ring"], volumes, walls, trim)


def finish_joins(mesh, ring, volumes, siding, trim):
    """Close fitted wing intersections and add soffits along level eaves."""
    from math import hypot
    from shapely import LineString, Point, Polygon, difference, intersection, set_precision
    from shapely.geometry.polygon import orient
    from cloud_survey_08_common import GRID, _lines, _patches, _z

    footprint = orient(Polygon(ring))
    patches = _patches(set_precision(footprint, GRID), volumes)
    for plane, upper, slot, color in patches:
        for other, lower, _, _ in patches:
            if plane == other or not upper.intersects(lower.buffer(.0012)):
                continue
            exact = upper.boundary.intersection(lower.boundary)
            near = intersection(upper.boundary, lower.buffer(.0012))
            for line in _lines(difference(near, exact.buffer(.00045))):
                vertices = list(line.coords)
                for a,b in zip(vertices, vertices[1:]):
                    length = hypot(b[0]-a[0], b[1]-a[1])
                    if length < .018:
                        continue
                    midpoint = ((a[0]+b[0])/2,(a[1]+b[1])/2)
                    dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
                    right = Point(midpoint[0]+dy*.006,midpoint[1]-dx*.006)
                    left = Point(midpoint[0]-dy*.006,midpoint[1]+dx*.006)
                    if upper.covers(right):
                        a,b,right = b,a,left
                    if not lower.covers(right):
                        continue
                    at,bt = _z(plane,*a),_z(plane,*b)
                    ab,bb = min(at,_z(other,*a)),min(bt,_z(other,*b))
                    if max(at-ab,bt-bb) < .022:
                        continue
                    points = [(*a,ab),(*b,bb)]
                    if bt-bb > .001:
                        points.append((*b,bt))
                    if at-ab > .001:
                        points.append((*a,at))
                    if len(points) > 2:
                        mesh.poly(points,"clapboard",siding)

    outline = list(footprint.exterior.coords)
    for start,end in zip(outline,outline[1:]):
        edge = LineString((start,end))
        if edge.length < 4:
            continue
        dx,dy = (end[0]-start[0])/edge.length,(end[1]-start[1])/edge.length
        for plane, roof, slot, color in patches:
            if abs(plane[0]*dx+plane[1]*dy) > .042:
                continue
            # An overhang belongs only where the roof rises into the building.
            if -plane[0]*dy+plane[1]*dx < .14:
                continue
            for span in _lines(edge.intersection(roof.buffer(.001))):
                if span.length < 2.0:
                    continue
                a,b = list(span.coords)[0],list(span.coords)[-1]
                ax,ay = a[0]+dy*.31,a[1]-dx*.31
                bx,by = b[0]+dy*.31,b[1]-dx*.31
                za,zb = _z(plane,*a),_z(plane,*b)
                iz,jz = _z(plane,ax,ay),_z(plane,bx,by)
                mesh.poly([(ax,ay,iz),(bx,by,jz),(*b,zb),(*a,za)],slot,color)
                mesh.poly([(ax,ay,iz-.13),(bx,by,jz-.13),(bx,by,jz),(ax,ay,iz)],
                          "wood",trim)
                mesh.poly([(*a,za-.18),(*b,zb-.18),(bx,by,jz-.13),(ax,ay,iz-.13)],
                          "wood",trim)
