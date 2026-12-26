"""Cape with staggered cross wings near Laurel Drive, Hadley.

MEASURED: laser and footprint show a high, narrow north gable, lower west
          block with dormers, a dropped section by the driveway and an east wing.
FOUND: 2025 MassGIS aerial shows the dark roof, aligned projections on the west
       block and narrow roof lights on the tall wing.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: main pedestrian approach from the south, roof-light framing,
          west room projection and short east deck.
MADE UP: wall treatments, window and door spacing, glazing and steps.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, wall

NAME = "cloud_survey_21_ma_111455_896547"
IDS = ["ma-111455_896547"]
ANGLE = .047
C, S = math.cos(ANGLE), math.sin(ANGLE)
PALETTE = dict(wall="#b0a495", trim="#d0c8ba", sash="#dcd4c8", door="#64584d")
ROOF = "#58595a"


def xy(u, v):
    return C*u-S*v, S*u+C*v


def west(u, v):
    return 7.59 - (.94 if v < -4.11 else .985) * abs(v + 4.11)


def west_projection(u, v):
    return 3.18 - .19 * (v - 1.05)


def annex(u, v):
    return 5.10 - (.85 if v < -4.01 else .91) * abs(v + 4.01)


def tall(u, v):
    across = 9.98 - 1.086 * abs(u - 3.30)
    # The high ridge drops into a short hipped transition at the drive end.
    return min(across, 7.7 + 1.06 * (v + 1.2))


def drive(u, v):
    return 7.42 - .87 * abs(u - 3.23) + .012 * (v + 3.)


def connector(u, v):
    return 6.5 - .60 * abs(v + 4.65)


def roof_part(m, area, height, cuts_u=(), cuts_v=()):
    for u0, u1 in zip((-20, *cuts_u), (*cuts_u, 20)):
        for v0, v1 in zip((-18, *cuts_v), (*cuts_v, 18)):
            part = area.intersection(box(u0, v0, u1, v1))
            for t in shapely.constrained_delaunay_triangles(part).geoms:
                if t.area > .0001:
                    p = list(orient(t).exterior.coords)[:-1]
                    m.poly([(*xy(*a), height(*a)) for a in p], "roof_asphalt", ROOF)


def outline_profile(a, b, roof, cuts_u, cuts_v):
    length = math.dist(a, b)
    fractions = {0., 1.}
    for axis, cuts in enumerate((cuts_u, cuts_v)):
        if abs(a[axis] - b[axis]) < .000001:
            continue
        for coordinate in cuts:
            f = (coordinate - a[axis]) / (b[axis] - a[axis])
            if .00001 < f < .99999:
                fractions.add(f)
    return [(f * length, roof(*(x + f*(y-x) for x, y in zip(a, b)))) for f in sorted(fractions)]


def gable_dormer(m, u, v, direction, lod):
    """Small west-wing dormers aligned with the aerial's roof projections."""
    half = .52
    rear = v - direction * 1.44
    z = west(u, v)
    base, shoulder, ridge = z - .15, z + .78, z + 1.28
    A, B = (u-half, v), (u+half, v)
    p0, p1 = (A, B) if direction == -1 else (B, A)
    front = wall(m, xy(*p0), xy(*p1), base, [(0, shoulder), (half, ridge), (2*half, shoulder)],
                 PALETTE, lod, wins=[(.30, .74, base+.14, shoulder-.13)])
    done(m, front)
    for mark in (-1, 1):
        points = [(u+mark*half, v, shoulder), (u, v, ridge),
                  (u, rear, west(u, rear)+.035), (u+mark*half, rear, west(u, rear)-.12)]
        a = [(*xy(x, y), h) for x, y, h in points]
        signs = sum(a[i][0]*a[(i+1)%4][1]-a[(i+1)%4][0]*a[i][1] for i in range(4))
        m.poly(a if signs > 0 else a[::-1], "roof_asphalt", ROOF)
        cheek = [(*xy(u+mark*half, v), base), a[0], a[-1]]
        if mark * direction < 0:
            cheek.reverse()
        m.poly(cheek, "clapboard", PALETTE["wall"])


def use_entrance(m, lod, region, a, b, roof, u_cuts, v_cuts):
    length = math.dist(a,b)
    if length < .035:
        return
    heights = outline_profile(a, b, roof, u_cuts, v_cuts)
    u,v = ((x+y)*.5 for x,y in zip(a,b))
    south = v < -7.5
    is_entry = south and region == "drive" and length > 6
    service = region == "projection" and v > 3.8 and length > 5
    entry = length * (.62 if is_entry else .43)
    threshold = .14 if is_entry else .09
    holes = [(entry-.46,entry+.46,threshold,threshold+2.1)] if is_entry or service else []
    if length > 9.4:
        centres = [.18*length,.42*length,.72*length,.86*length] if south else [.24*length,.53*length,.78*length]
    elif length > 2.5:
        centres = [.53*length]
    else:
        centres = []
    lights = []
    for x in centres:
        if min(z for _,z in heights) < 2.42:
            continue
        if holes and abs(x-entry) < 1.22:
            continue
        lights.append((x-.52,x+.52,1.03,2.34))
    if region == "tower" and length > 8.7 and min(z for _,z in heights) > 4.2:
        for x in (.27*length,.69*length):
            lights.append((x-.46,x+.46,2.92,4.06))
    F = wall(m,xy(*a),xy(*b),-1.05,heights,PALETTE,lod,wins=lights,holes=holes,k=round(length))
    if holes:
        door(F,entry,threshold,PALETTE,lod)
        if not lod:
            lamp(F,entry+.77,threshold+2.24)
            for x in (entry-.87,entry+.87):
                bar(F,x-.075,x+.075,threshold-.04,threshold+.94,
                    .30,.45,PALETTE["trim"],"wood","")
            bar(F,entry-.7,entry+.7,threshold-.27,threshold-.04,0,.48,"#988e7d","concrete","")
    done(m,F)


def build(record, lod, m, pieces):
    outline = [(C*x+S*y,-S*x+C*y) for x,y in record["ring"]]
    footprint = orient(Polygon(outline))
    primary = box(-1.11, -9, 9.00, 14)
    north = box(-1.11, -.25, 9.00, 14)
    south = box(-1.11, -9, 9.00, -.25)
    add_on = box(9.00, -9, 16, 14)
    west_area = footprint.difference(primary.union(add_on))
    porch = west_area.intersection(box(-16, 1.05, -.9, 6))
    main_west = west_area.difference(porch)
    connection = main_west.intersection(box(-5.5, -9, -1.11, 2))
    parts = [
        ("west", main_west.difference(connection), west, (), (-4.11,)),
        ("link", connection, connector, (), (-4.65,)),
        ("projection", porch, west_projection, (), ()),
        ("tower", footprint.intersection(north), tall, (3.30,), (1.0,)),
        ("drive", footprint.intersection(south), drive, (3.23,), ()),
        ("annex", footprint.intersection(add_on), annex, (), (-4.01,)),
    ]
    for name, shape, roof, cuts_u, cuts_v in parts:
        roof_part(m,shape,roof,cuts_u,cuts_v)
        for polygon in getattr(shape,"geoms",(shape,)):
            if polygon.geom_type != "Polygon":
                continue
            path = list(orient(polygon).exterior.coords)
            for a,b in zip(path,path[1:]):
                midpoint = tuple((x+y)/2 for x,y in zip(a,b))
                if footprint.boundary.distance(shapely.Point(midpoint)) >= .015:
                    length = math.dist(a, b)
                    if length < .008:
                        continue
                    dx, dy = (b[0]-a[0])/length, (b[1]-a[1])/length
                    outside = shapely.Point(midpoint[0]+dy*.012,midpoint[1]-dx*.012)
                    neighbour = next((q for q in parts if q[1].covers(outside)), None)
                    if neighbour is None:
                        continue
                    other = neighbour[2]
                    top = outline_profile(a,b,roof,cuts_u,cuts_v)
                    bottom = outline_profile(a,b,other,neighbour[3],neighbour[4])
                    fractions = sorted({t/length for t,_ in top+bottom})
                    for t0,t1 in zip(fractions, fractions[1:]):
                        p, q = [tuple(x+(y-x)*t for x,y in zip(a,b)) for t in (t0,t1)]
                        d0,d1 = roof(*p)-other(*p),roof(*q)-other(*q)
                        if max(d0,d1) < .002:
                            continue
                        if d0*d1 < 0:
                            m0 = -d0/(d1-d0)
                            mid = tuple(x+(y-x)*m0 for x,y in zip(p,q))
                            if d0 < 0:
                                p = mid
                            else:
                                q = mid
                        points = [(*xy(*p),other(*p)),(*xy(*q),other(*q)),
                                  (*xy(*q),roof(*q)),(*xy(*p),roof(*p))]
                        unique = []
                        for vertex in points:
                            if all(math.dist(vertex,w) > 1e-5 for w in unique):
                                unique.append(vertex)
                        if len(unique) >= 3:
                            m.poly(unique,"clapboard",PALETTE["wall"])
    route = list(footprint.exterior.coords)
    for a,b in zip(route,route[1:]):
        length = math.dist(a,b)
        dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
        fractions = {0.,1.}
        for axis, cuts in ((0,(-5.5,-1.11,9.0)),(1,(-.25,1.05,2.))):
            if abs(b[axis]-a[axis]) < 1e-5:
                continue
            for c in cuts:
                t = (c-a[axis])/(b[axis]-a[axis])
                if .001<t<.999:
                    fractions.add(t)
        stops = sorted(fractions)
        for low,high in zip(stops,stops[1:]):
            p,q = [tuple(x+(y-x)*t for x,y in zip(a,b)) for t in (low,high)]
            u,v = ((x+y)*.5 for x,y in zip(p,q))
            inside = shapely.Point(u-dy*.003,v+dx*.003)
            part = next((item for item in parts if item[1].covers(inside)), None)
            if part:
                name,_,roof,cu,cv = part
                use_entrance(m,lod,name,p,q,roof,cu,cv)
    for x in (-12.3,-8.55):
        gable_dormer(m,x,-6.4,-1,lod)
        gable_dormer(m,x,-2.0,1,lod)
    if not lod:
        for u, v, width in ((.85, 8.9, .74), (.84, 4.8, .73), (.84, 1.9, .72), (5.50, 5.0, 1.20)):
            panel = [(u-width*.5,v-.5),(u+width*.5,v-.5),(u+width*.5,v+.5),(u-width*.5,v+.5)]
            m.poly([(*xy(x,y),tall(x,y)+.035) for x,y in panel],"glass","#727d80")
