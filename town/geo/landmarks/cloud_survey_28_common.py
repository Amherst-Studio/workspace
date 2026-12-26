"""Survey 28's late twentieth century Colonial houses.

Each script partitions its record into the volumes visible in the aerial and
supplies the measured laser planes for each of those volumes.
"""
from dataclasses import dataclass
import math

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

from old_campus_common import W, bx, face, q, wall


def z(plane, x, y):
    a, b, c = plane
    return a*x+b*y+c


def difference(p, q):
    return tuple(a-b for a, b in zip(p, q))


def divider(plane):
    a, b, c = plane
    if abs(a)+abs(b) < .00001:
        return None
    if abs(a) > abs(b):
        return LineString([((-c+60*b)/a, -60), ((-c-60*b)/a, 60)])
    return LineString([(-60, (-c+60*a)/b), (60, (-c-60*a)/b)])


def subdivide(regions, lines):
    for line in lines:
        if line is not None:
            regions = [part for r in regions for part in split(r, line).geoms
                       if part.area > .000001]
    return regions


def local(angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return lambda x, y: (c*x+s*y, -s*x+c*y)


def cuts(angle, u=(), v=()):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [divider((c, s, -x)) for x in u] + [divider((-s, c, -y)) for y in v]


def roof_faces(mesh, region, outer, plan, planes, roof_z, colour):
    for part in subdivide([region], planes):
        # Plane intersections can meet the polygon at the same corner twice.
        shape = orient(part.simplify(.006))
        points = []
        for v in list(shape.exterior.coords)[:-1]:
            if not points or math.dist(points[-1], v) > .0001:
                points.append(v)
        if len(points) > 2 and math.dist(points[0], points[-1]) < .0001:
            points.pop()
        if len(points) < 3 or Polygon(points).area < .0001:
            continue
        surface = [(x, y, roof_z(x, y)) for x, y in points]
        mesh.poly(surface, "roof_asphalt", colour)
        for a, b in zip(surface, surface[1:]+surface[:1]):
            mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
            if outer.boundary.distance(mid) < .008:
                mesh.poly([(a[0], a[1], a[2]-.17), (b[0], b[1], b[2]-.17),
                           b, a], "paint", "#d9d5c8")
        overhang = shape.difference(plan)
        soffits = [overhang] if overhang.geom_type == "Polygon" else overhang.geoms
        for soffit in soffits:
            if soffit.geom_type != "Polygon" or soffit.area < .0002:
                continue
            xy = list(orient(soffit.simplify(.005), sign=-1).exterior.coords)[:-1]
            mesh.poly([(x, y, roof_z(x, y)-.17) for x, y in xy], "paint", "#c5c0b4")


@dataclass(frozen=True)
class Finish:
    siding: str
    trim: str
    door: str
    foundation: str
    sash_width: float
    bars: tuple
    canopy: str
    shutter: str | None = None
    slot: str = "clapboard"


def draw_house(record, lod, mesh, boundaries, groups, finish, roof, layouts):
    rim = [tuple(p) for p in record["ring"]]
    plan = orient(Polygon(rim))
    edges = [LineString((a, b)) for a, b in zip(rim, rim[1:]+rim[:1])]
    outer = plan.buffer(.32, join_style="mitre")
    for region in subdivide([outer], boundaries):
        sample = region.representative_point()
        recipe = groups(sample.x, sample.y)
        planes = list(dict.fromkeys(p for g in recipe for p in g))
        lines = [divider(difference(p, q)) for i, p in enumerate(planes) for q in planes[:i]]

        def overhang_z(x, y):
            return max(min(z(p, x, y) for p in g) for g in recipe)

        roof_faces(mesh, region, outer, plan, lines, overhang_z, roof)

    for region in subdivide([plan], boundaries):
        sample = region.representative_point()
        recipe = groups(sample.x, sample.y)
        planes = list(dict.fromkeys(p for g in recipe for p in g))

        def roof_z(x, y):
            return max(min(z(p, x, y) for p in g) for g in recipe)

        # Use only the region boundary for walls. At roof steps, the higher
        # volume's wall closes the seam and the lower roof conceals its base.
        xy = list(orient(region).exterior.coords)
        for a, b in zip(xy, xy[1:]):
            if math.dist(a, b) < .015:
                continue
            mid = Point((a[0]+b[0])/2, (a[1]+b[1])/2)
            e = min(range(len(edges)), key=lambda j: edges[j].distance(mid))
            external = edges[e].distance(mid) < .002
            layout = layouts.get(e, ()) if external else ()
            profile = [(0, roof_z(*a)), (1, roof_z(*b))]
            for i, p in enumerate(planes):
                for q in planes[:i]:
                    d = difference(p, q)
                    da, db = z(d, *a), z(d, *b)
                    if da*db < 0:
                        t = da/(da-db)
                        if min(t, 1-t)*math.dist(a, b) > .003:
                            x, y = (m+t*(n-m) for m, n in zip(a, b))
                            profile.append((t, roof_z(x, y)))
            draw_side(mesh, a, b, sorted(set(profile)), finish, lod, external,
                      edges[e], layout)


def entry(frame, x, width, bottom, top, kind, finish, lod):
    trim = finish.trim
    porch = kind in ("portico", "porch")
    half = width / 2 + (.36 if porch else .19)
    depth = .96 if porch else .53
    if kind == "stoop":
        depth = .57
    bx(frame, x-half, x+half, .009, depth, -.38, bottom-.018,
       finish.foundation, "stone")
    if bottom > .22:
        bx(frame, x-half+.07, x+half-.07, depth, depth+.29,
           -.36, bottom-.16, finish.foundation, "stone")
    if kind in ("portico", "hood"):
        eave = top+.23
        ridge = eave+(.51 if porch else .32)
        if porch:
            for post in (x-half+.13,x+half-.13):
                bx(frame, post-.062, post+.062, depth-.16, depth-.03,
                   bottom-.019, eave-.15, trim, "wood")
        bx(frame, x-half, x+half, .005, depth+.09, eave-.15, eave, trim, "wood")
        d = depth+.09
        frame.poly([(x-half,-d,eave),(x+half,-d,eave),(x,-d,ridge)],"wood",trim)
        frame.poly([(x-half,-d,eave),(x,-d,ridge),(x,0,ridge),(x-half,0,eave)],
                   "roof_asphalt","#6b716d")
        frame.poly([(x,-d,ridge),(x+half,-d,eave),(x+half,0,eave),(x,0,ridge)],
                   "roof_asphalt","#6b716d")
    elif kind in ("shed", "porch"):
        eave = top+.21
        if kind == "porch":
            for post in (x-half+.13,x+half-.13):
                bx(frame,post-.07,post+.07,depth-.17,depth-.03,bottom-.019,eave,trim,"wood")
        frame.extrude([(-depth,eave-.09),(0,eave+.14),(0,eave+.26),(-depth,eave+.02)],
                      x-half,x+half,"wood",trim)
    if not lod:
        bx(frame,x+width/2+.12,x+width/2+.21,.02,.15,bottom+1.68,bottom+1.91,
           "#48403a","metal")


def casing(frame, centre, width, low, high, trim, sill=True):
    left,right = centre-width/2,centre+width/2
    for x in (left-.07,right):
        bx(frame,x,x+.07,.005,.043,low,high,trim,"wood")
    bx(frame,left-.07,right+.07,.005,.043,high,high+.075,trim,"wood")
    if sill:
        bx(frame,left-.075,right+.075,.005,.065,low-.056,low,trim,"wood")


def draw_side(mesh, a, b, profile, finish, lod, outside, edge, layout):
    def draw(frame, length):
        top = min(h for _, h in profile)
        openings, garages, door_spans = [], [], []
        for t, level, kind in layout:
            mark = edge.interpolate(t, normalized=True)
            centre = ((mark.x-a[0])*(b[0]-a[0])+(mark.y-a[1])*(b[1]-a[1]))/length
            is_sash = kind in ("sash","pair")
            is_entry = not is_sash and kind != "garage"
            width = (1.62 if kind == "pair" else finish.sash_width) if is_sash else (
                1.04 if is_entry else 2.56)
            if not width/2+.11 < centre < length-width/2-.11:
                continue
            tall = level+(1.36 if is_sash else 2.10)
            if tall > top-.07:
                continue
            options = dict(depth=.14, frame=finish.trim, bars=finish.bars,
                           head=None, sill=False)
            if is_entry:
                options.update(door=True, leaf=finish.door, depth=.16)
                door_spans.append((centre-width/2,centre+width/2))
                entry(frame,centre,width,level,tall,
                      finish.canopy if kind == "entry" else kind,finish,lod)
            if kind == "garage":
                garages.append((centre,width,level))
            elif kind == "pair":
                for delta in (-.45,.45):
                    openings.append(W(centre+delta,.72,level,tall,**options))
                    if not lod:
                        casing(frame,centre+delta,.72,level,tall,finish.trim)
            else:
                openings.append(W(centre,width,level,tall,**options))
                if not lod:
                    casing(frame,centre,width,level,tall,finish.trim,sill=is_sash)
                    if is_sash and finish.shutter and width/2+.39<centre<length-width/2-.39:
                        for x in (centre-width/2-.33,centre+width/2+.08):
                            bx(frame,x,x+.25,.008,.054,level+.04,tall-.035,
                               finish.shutter,"wood")
        wall(frame,length,-.72,top,finish.siding,openings,lod,slot=finish.slot)
        for x,width,level in garages:
            bx(frame,x-width/2,x+width/2,.015,.06,level,level+2.10,finish.trim,"paint")
            door_spans.append((x-width/2,x+width/2))
            if not lod:
                for k in range(1,5):
                    h=level+k*.42
                    bx(frame,x-width/2+.10,x+width/2-.10,.061,.072,h,h+.024,
                       "#a4a39c","paint")
        if outside:
            end=0
            for left,right in sorted(door_spans)+[(length,length)]:
                if left-end > .02:
                    q(frame,end,left,-.71,.32,.013,finish.foundation,"stone")
                end=max(end,right)
            if not lod and length>.65:
                for end in (a,b):
                    if min(math.dist(end,p) for p in edge.coords)<.015:
                        x=.02 if end==a else length-.13
                        bx(frame,x,x+.11,.014,.044,.31,top-.015,finish.trim,"wood")
        for (t,h),(u,k) in zip(profile,profile[1:]):
            if length*(u-t) < .002:
                continue
            x,y=t*length,u*length
            if max(h,k)>top+.002:
                frame.poly([(x,0,top),(y,0,top)]
                           + ([(y,0,k)] if k>top+.002 else [])
                           + ([(x,0,h)] if h>top+.002 else []),finish.slot,finish.siding)

    face(mesh,a,b,draw)


def sash(fractions, z=1):
    return [(t, z, "sash") for t in fractions]
