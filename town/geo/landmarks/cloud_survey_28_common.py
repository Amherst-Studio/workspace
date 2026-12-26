"""Survey 28's late twentieth century Colonial houses.

Each script partitions its record into the volumes visible in the aerial and
supplies the measured laser planes for each of those volumes.
"""
import math

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

from old_campus_common import W, bx, face, wall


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


def draw_house(record, lod, mesh, boundaries, groups, colour, roof, layouts):
    rim = [tuple(p) for p in record["ring"]]
    plan = orient(Polygon(rim))
    edges = [LineString((a, b)) for a, b in zip(rim, rim[1:]+rim[:1])]
    for region in subdivide([plan], boundaries):
        sample = region.representative_point()
        recipe = groups(sample.x, sample.y)
        planes = list(dict.fromkeys(p for g in recipe for p in g))
        lines = [divider(difference(p, q)) for i, p in enumerate(planes) for q in planes[:i]]

        def roof_z(x, y):
            return max(min(z(p, x, y) for p in g) for g in recipe)

        for part in subdivide([region], lines):
            xy = list(orient(part.simplify(.006)).exterior.coords)
            surface = [(x, y, roof_z(x, y)) for x, y in xy]
            mesh.poly(surface[:-1], "roof_asphalt", roof)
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
            draw_side(mesh, a, b, sorted(set(profile)), colour, lod, external,
                      edges[e], layout)


def draw_side(mesh, a, b, profile, colour, lod, outside, edge, layout):
    trim = "#d9d5c8"

    def draw(frame, length):
        top = min(h for _, h in profile)
        openings = []
        existing = []
        if outside:
            for t, level, kind in layout:
                mark = edge.interpolate(t, normalized=True)
                centre = ((mark.x-a[0])*(b[0]-a[0])+(mark.y-a[1])*(b[1]-a[1]))/length
                width = {"sash": .93, "entry": 1.03, "garage": 2.56}[kind]
                if not width/2+.08 < centre < length-width/2-.08:
                    continue
                tall = level+(1.22 if kind == "sash" else 2.10)
                if tall > top-.05:
                    continue
                options = dict(depth=.13, frame=trim, bars=(2, 2), head=None)
                if kind == "entry":
                    options.update(door=True, leaf="#3d4c49", depth=.16)
                if kind == "garage":
                    existing.append((centre, width, level))
                else:
                    openings.append(W(centre, width, level, tall, **options))
                if kind == "entry" and not lod:
                    bx(frame, centre-.70, centre+.70, .01, .43, level-.36, level-.01,
                       "#8e8b81", "concrete")
                    bx(frame, centre+.63, centre+.74, .02, .18, 1.85, 2.07, "#454743", "metal")
        wall(frame, length, -.72, top, colour, openings, lod, slot="clapboard")
        for x, width, level in existing:
            bx(frame, x-width/2, x+width/2, .015, .06, level, level+2.10, trim, "paint")
            if not lod:
                for k in range(1, 5):
                    h = level+k*.42
                    bx(frame, x-width/2+.10, x+width/2-.10, .061, .072,
                       h, h+.024, "#a4a39c", "paint")
        for (t, h), (u, k) in zip(profile, profile[1:]):
            if length*(u-t) < .002:
                continue
            x, y = t*length, u*length
            if max(h, k) > top+.002:
                frame.poly([(x, 0, top), (y, 0, top)]
                           + ([(y, 0, k)] if k > top+.002 else [])
                           + ([(x, 0, h)] if h > top+.002 else []), "clapboard", colour)
            if outside:
                frame.poly([(x, -.04, h-.13), (y, -.04, k-.13),
                            (y, -.04, k), (x, -.04, h)], "paint", trim)

    face(mesh, a, b, draw)


def sash(fractions, z=1):
    return [(t, z, "sash") for t in fractions]
