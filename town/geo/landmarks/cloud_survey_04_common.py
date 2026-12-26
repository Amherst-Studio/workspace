"""Measured stepped gables for the three matching 1967 condo blocks."""
import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from old_campus_common import W, bx, face, wall

ROOF = "#65564f"
SIDING = "#a9a292"
TRIM = "#c9c3b4"
FOUNDATION = "#8d8980"


def condo(angle, cuts, ridges, front_sign):
    """Build the three roof levels in a frame with u across and v along the ridges."""
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))

    def uv(x, y):
        return c*x+s*y, -s*x+c*y

    def xy(u, v):
        return c*u-s*v, s*u+c*v

    def height(u, i):
        center, peak, west, east = ridges[i]
        return peak - (west if u < center else east) * abs(u-center)

    def draw(record, lod, mesh, pieces):
        ring = [uv(*p) for p in record["ring"]]
        shape = orient(Polygon(ring))
        zones = (-100, *cuts, 100)
        eaves = shape.buffer(.34, join_style=2, mitre_limit=2)

        for i, (start, stop) in enumerate(zip(zones, zones[1:])):
            center = ridges[i][0]
            for lo, hi in ((-100, center), (center, 100)):
                section = eaves.intersection(box(lo, start, hi, stop)).simplify(.001)
                parts = [section] if section.geom_type == "Polygon" else getattr(section, "geoms", [])
                for part in parts:
                    if part.geom_type == "Polygon" and part.area > .001:
                        perimeter = list(orient(part).exterior.coords)
                        mesh.poly([(*xy(u,v), height(u,i)+.06) for u,v in perimeter[:-1]],
                                  "roof_asphalt", ROOF)
                        for a,b in zip(perimeter,perimeter[1:]):
                            mid = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
                            if eaves.boundary.distance(mid) < 1e-6 and math.dist(a,b)>.008:
                                za,zb = height(a[0],i),height(b[0],i)
                                mesh.poly([(*xy(*a),za-.09),(*xy(*b),zb-.09),
                                           (*xy(*b),zb+.06),(*xy(*a),za+.06)],"wood",TRIM)
                        underside = part.difference(shape).simplify(.001,preserve_topology=False)
                        soffits = [underside] if underside.geom_type=="Polygon" else getattr(underside,"geoms",())
                        for soffit in soffits:
                            if soffit.geom_type=="Polygon" and not soffit.interiors and soffit.area>.001:
                                rim = list(orient(soffit).exterior.coords)
                                mesh.poly([(*xy(u,v),height(u,i)-.09) for u,v in rim[-2::-1]],
                                          "wood",TRIM)

        for i, v in enumerate(cuts):
            seam = eaves.intersection(LineString([(-100,v),(100,v)]))
            segments = [seam] if seam.geom_type == "LineString" else getattr(seam, "geoms", [])
            for line in segments:
                if line.geom_type != "LineString" or line.length < .001:
                    continue
                lo, hi = sorted([line.coords[0][0], line.coords[-1][0]])
                stations = sorted({lo, hi, *(u for u, *_ in ridges[i:i+2] if lo < u < hi)})
                for a,b in zip(stations,stations[1:]):
                    bottom, top = (i,i+1) if height((a+b)/2,i) < height((a+b)/2,i+1) else (i+1,i)
                    p = [(*xy(a,v),height(a,bottom)+.06), (*xy(b,v),height(b,bottom)+.06),
                         (*xy(b,v),height(b,top)+.06), (*xy(a,v),height(a,top)+.06)]
                    mesh.poly(p if top > bottom else p[::-1], "clapboard", SIDING)

        ring = list(shape.exterior.coords[:-1])
        for a,b in zip(ring, ring[1:]+ring[:1]):
            start, stop = a[1], b[1]
            stations = [0, *sorted((cut-start)/(stop-start) for cut in cuts
                                   if min(start,stop) < cut < max(start,stop)), 1]
            for low,high in zip(stations, stations[1:]):
                def at(t):
                    return tuple(x+(y-x)*t for x,y in zip(a,b))

                p,q = at(low),at(high)
                mid_v = (p[1]+q[1])/2
                i = sum(mid_v > cut for cut in cuts)
                front = (q[1]-p[1])*front_sign > abs(q[0]-p[0])
                long_side = abs(p[1]-q[1]) > abs(p[0]-q[0])
                facade(mesh, xy(*p), xy(*q), p[0], q[0], ridges[i][0],
                       lambda u: height(u,i), front, long_side, i == 1, lod)

    return draw


def facade(mesh, a, b, u0, u1, ridge, height, front, long_side, tall, lod):
    profile = [(0,height(u0)), (1,height(u1))]
    if min(u0,u1) < ridge < max(u0,u1):
        profile.insert(1, ((ridge-u0)/(u1-u0), height(ridge)))
    top = min(h for _,h in profile)
    base = -.78

    def draw(f, length):
        openings = []
        door_x = length*.5
        has_door = front and length > 4
        if has_door:
            openings.append(W(door_x, .99, .05, 2.15, door=True, depth=.17,
                              leaf="#514b42", frame=TRIM))
        if length > 3.0:
            n = max(2, round(length/3.4))
            spacing = length/n
            for j in range(n):
                x = spacing*(j+.5)
                for z in (1.04, 3.05, 5.14) if tall else (1.02, 2.86):
                    if z+1.07 > top-.09 or has_door and z < 2 and abs(x-door_x) < 1.16:
                        continue
                    openings.append(W(x, min(1.27, spacing*.58), z, z+1.07,
                                      bars=(0,1), head=None, frame=TRIM, depth=.15))
        wall(f, length, base, top, SIDING, openings, lod, "clapboard")
        for (x0,z0),(x1,z1) in zip(profile,profile[1:]):
            a0,b0 = x0*length,x1*length
            poly = [(a0,0,top),(b0,0,top)]
            if z1 > top+.001:
                poly.append((b0,0,z1))
            if z0 > top+.001:
                poly.append((a0,0,z0))
            if len(poly) >= 3:
                f.poly(poly, "clapboard", SIDING)
        if has_door:
            bx(f, door_x-.69, door_x+.69, .02, .65, -.22, .04, FOUNDATION, "concrete")
            bx(f, door_x-.71, door_x+.71, .02, .44, 2.24, 2.36, TRIM, "wood")
        if not lod and long_side and length > 4:
            x = length-.29
            f.tube((x,-.068,.08),(x,-.068,top-.12),.035,n=6,slot="metal_panel",color=TRIM)

    face(mesh,a,b,draw)
