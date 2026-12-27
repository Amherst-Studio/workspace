"""Draw related Swallow Farms Road house roof volumes and framed façades."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble


def house(mesh, record, lod, roofs, openings, walls, trim, footing, upper, entry, accent, hood="gable", shutters=()):
    volumes = [angled((bounds, planes, "roof_asphalt", colour), angle)
               for angle, bounds, planes, colour in roofs]
    def facade(edge, length):
        return footing, openings.get(edge, ())
    assemble(mesh, record["ring"], lod, volumes, facade, walls, trim)
    finish_joins(mesh, record["ring"], volumes, walls, trim)
    dress_house(mesh, record["ring"], volumes, lod, openings, upper, trim,
                entry, accent, hood=hood, footing=footing, shutters=shutters)


def finish_joins(mesh, ring, volumes, siding, trim, join_region=None):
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
                    if join_region is not None and not join_region.covers(Point(midpoint)):
                        continue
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

    finish_eaves(mesh, ring, volumes, trim, patches=patches)


def finish_eaves(mesh, ring, volumes, trim, patches=None, minimum_height=0):
    """Project a fascia and boxed soffit from level exterior eaves."""
    from shapely import LineString, Polygon
    from shapely.geometry.polygon import orient
    from cloud_survey_08_common import _lines, _patches, _z

    footprint = orient(Polygon(ring))
    if patches is None:
        patches = _patches(footprint, volumes)
    outline = list(footprint.exterior.coords)
    for start,end in zip(outline,outline[1:]):
        edge = LineString((start,end))
        if edge.length < 4:
            continue
        dx,dy = (end[0]-start[0])/edge.length,(end[1]-start[1])/edge.length
        for plane, roof, slot, color in patches:
            along = abs(plane[0]*dx+plane[1]*dy)
            inward = -plane[0]*dy+plane[1]*dx
            if along > .18 and abs(inward) < .18:
                projection = .28  # gable rake
            elif along < .042 and inward >= .14:
                projection = .34
            else:
                continue
            for span in _lines(edge.intersection(roof.buffer(.001))):
                if span.length < 2.0:
                    continue
                a,b = list(span.coords)[0],list(span.coords)[-1]
                ax,ay = a[0]+dy*projection,a[1]-dx*projection
                bx,by = b[0]+dy*projection,b[1]-dx*projection
                za,zb = _z(plane,*a),_z(plane,*b)
                iz,jz = _z(plane,ax,ay),_z(plane,bx,by)
                if min(iz,jz)<minimum_height:
                    continue
                mesh.poly([(ax,ay,iz),(bx,by,jz),(*b,zb),(*a,za)],slot,color)
                mesh.poly([(ax,ay,iz-.13),(bx,by,jz-.13),(bx,by,jz),(ax,ay,iz)],
                          "wood",trim)
                mesh.poly([(*a,za-.18),(*b,zb-.18),(bx,by,jz-.13),(ax,ay,iz-.13)],
                          "wood",trim)
                mesh.poly([(*a,za),(*a,za-.18),(ax,ay,iz-.13),(ax,ay,iz)],
                          "wood",trim)
                mesh.poly([(*b,zb),(bx,by,jz),(bx,by,jz-.13),(*b,zb-.18)],
                          "wood",trim)


def dress_house(mesh, ring, volumes, lod, openings, upper, trim, entry, accent,
                hood="gable", footing=-.60, shutters=()):
    """Fit timber casings and a selected entrance to the measured wall shell.

    Upper windows are shallow framed units on the projecting gable walls.
    Ground-floor casings wrap the recessed openings already cut by assemble.
    """
    from shapely import LineString, Polygon
    from shapely.geometry.polygon import orient
    from cloud_survey_08_common import _lines, _patches, _z
    from old_campus_common import bx, face, q

    outline = orient(Polygon(ring))
    patches = _patches(outline, volumes)
    points = list(outline.exterior.coords)
    for edge, (a,b) in enumerate(zip(points, points[1:])):
        line = LineString((a,b))
        length = line.length
        if length < 1.6:
            continue
        spans = [(plane, span) for plane, poly, _, _ in patches
                 for span in _lines(line.intersection(poly.buffer(.002)))]
        if not spans:
            continue
        eave = min(_z(plane,*p) for plane, span in spans for p in span.coords)
        def ceiling(x):
            pt = line.interpolate(x)
            return max((_z(plane,pt.x,pt.y) for plane, span in spans
                        if span.distance(pt) < .004), default=eave)

        def draw(f,L):
            def case(x,w,z,h,proud=False):
                left,right = x-w/2,x+w/2
                if proud:
                    q(f,left,right,z+h*.5,z+h,.024,"#42545c","glass")
                    q(f,left,right,z,z+h*.5,.024,"#52696f","glass")
                if lod:
                    return
                q(f,left-.105,left+.065,z-.04,z+h+.105,.083,trim,"wood")
                q(f,right-.065,right+.105,z-.04,z+h+.105,.083,trim,"wood")
                q(f,left+.065,right-.065,z+h-.055,z+h+.105,.083,trim,"wood")
                q(f,left-.145,right+.145,z-.139,z+.025,.106,trim,"wood")
                q(f,left+.065,right-.065,z+h*.5-.026,z+h*.5+.028,.043,trim,"wood")
                if proud and edge == entry[0]:
                    q(f,x-.022,x+.022,z+h*.53,z+h-.053,.042,trim,"wood")
                if w > 1.8:
                    # A wide picture window with double-hung end lights.
                    for mullion in (x-w*.27,x+w*.27):
                        q(f,mullion-.029,mullion+.029,z+.03,z+h-.05,.047,trim,"wood")
                shutter_w = min(.34,w*.36)
                if edge in shutters and .82 < w < 1.22 and left-shutter_w>.20 and right+shutter_w<L-.20:
                    for a0,a1 in ((left-.15-shutter_w,left-.15),(right+.15,right+.15+shutter_w)):
                        if a0 < .16 or a1 > L-.16:
                            continue
                        neighbours = [item[:4] for item in openings.get(edge, ())]
                        neighbours.extend(upper.get(edge, ()))
                        if any(abs(x-u)>.04 and base < z+h and base+height > z
                               and a0 < u+width/2+.47 and a1 > u-width/2-.47
                               for u,width,base,height in neighbours):
                            continue
                        bx(f,a0,a1,.012,.053,z+.02,z+h-.025,accent,"wood")
                        for zz in (z+.20,z+h*.51,z+h-.20):
                            q(f,a0+.025,a1-.025,zz-.018,zz+.018,.059,trim,"wood")

            for x,w,z,h,door in openings.get(edge, ()):
                if x-w/2<.03 or x+w/2>L-.03 or z+h>=eave-.06:
                    continue
                if not door:
                    case(x,w,z,h)
                elif not lod and w<1.6:
                    q(f,x-w/2-.10,x-w/2+.025,z,z+h+.13,.073,trim,"wood")
                    q(f,x+w/2-.025,x+w/2+.10,z,z+h+.13,.073,trim,"wood")
                    q(f,x-w/2+.025,x+w/2-.025,z+h,z+h+.13,.073,trim,"wood")
            for x,w,z,h in upper.get(edge, ()):
                clashes = any(abs(x-u) < (w+width)/2+.18 and
                              z < base+height+.14 and base < z+h+.14
                              for u,width,base,height,_ in openings.get(edge, ()))
                if not clashes and .27 < x-w/2 and x+w/2 < L-.27 and all(
                    ceiling(t) > z+h+.24 for t in (x-w/2-.12,x,x+w/2+.12)
                ):
                    case(x,w,z,h,True)
            if lod:
                return
            for x in (.10,L-.10):
                # Keep boards between windows and below the roof and rake.
                q(f,x-.065,x+.065,footing+.18,ceiling(x)-.10,.039,trim,"wood")
            if edge != entry[0]:
                return
            x,z = entry[1:]
            posted = hood in ("porch", "portico")
            half = 1.18 if posted and 1.30<x<L-1.30 else .83
            if not (half+.08<x<L-half-.08 and ceiling(x)>z+2.55):
                return
            high = z+2.46
            depth = 1.30 if posted else .74
            # Run the masonry down to the footing so the stair is supported
            # at both the uphill side and the lower end of the approach.
            base = min(footing-.12,z-.45)
            bx(f,x-half-.10,x+half+.10,.08,depth+.26,base,z-.32,"#a9a394","concrete", "b")
            bx(f,x-half,x+half,.08,depth-.02,z-.32,z-.17,"#c5baaa","concrete", "bd")
            bx(f,x-half+.05,x+half-.05,.08,depth-.24,z-.17,z-.025,"#ded2bb","concrete","bd")
            for door_x,w,base_z,h,is_door in openings.get(edge, ()):
                if is_door and abs(door_x-x)<.01 and w<1.5:
                    q(f,x-w*.38,x+w*.38,base_z+.07,base_z+.83,-.097,accent,"wood")
                    for panel_x in (x-w*.19,x+w*.19):
                        q(f,panel_x-.10,panel_x+.10,base_z+.20,base_z+.69,-.093,
                          accent,"wood")
            if hood=="none" or min(ceiling(x-half),ceiling(x+half))<high+.08:
                return
            gabled = hood in ("gable","portico")
            if gabled and ceiling(x)<high+.31:
                gabled = False
            ridge = high+.31
            if gabled:
                for left,right,low,top in ((x-half,x,high,ridge),(x,x+half,ridge,high)):
                    f.poly([(left,-depth,low),(right,-depth,top),(right,0,top),(left,0,low)],
                           "roof_asphalt","#62615c")
                f.poly([(x-half,-depth,high-.13),(x+half,-depth,high-.13),
                        (x+half,-depth,high),(x,-depth,ridge),(x-half,-depth,high)],
                       "wood",trim)
            else:
                f.poly([(x-half,-depth,high),(x+half,-depth,high),
                        (x+half,0,high+.15),(x-half,0,high+.15)],"roof_asphalt","#62615c")
                bx(f,x-half,x+half,depth-.07,depth,high-.13,high,trim,"wood")
            low = high-.134
            f.poly([(x-half,0,low),(x+half,0,low),
                    (x+half,-depth,low),(x-half,-depth,low)],"wood",trim)
            for side in (-1,1):
                side_x = x+side*half
                cheek = [(side_x,0,low),(side_x,-depth+.074,low),
                         (side_x,-depth+.074,high),(side_x,0,high+(0 if gabled else .15))]
                f.poly(cheek[::-side],"wood",trim)
                xpost = x+side*(half-.15)
                if posted:
                    bx(f,xpost-.068,xpost+.068,depth-.19,depth-.055,z-.169,low,trim,"wood")
                    for z0,z1 in ((z-.159,z-.01),(low-.11,low-.01)):
                        bx(f,xpost-.087,xpost+.087,depth-.216,depth-.030,z0,z1,trim,"wood")
                else:
                    f.poly([(xpost-.055,0,high-.47),(xpost+.055,0,high-.47),
                            (xpost+.055,-depth*.70,low),(xpost-.055,-depth*.70,low)],
                           "wood",trim)

        face(mesh,a,b,draw)
