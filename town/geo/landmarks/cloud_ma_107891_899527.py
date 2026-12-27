"""Light waterfront roof with a southern return and small drive-side step.
Measured: footprint, roof planes, wall positions and chimneys. No facade photo exists, so every window,
door, step, porch and garage door is designed, not measured. The front is taken to be the east side, toward the drive.
"""
import math
import openings
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.affinity import rotate

NAME = 'waterfront_south_valley'
IDS = ['ma-107891_899527']

# Openings are designed, not measured: (wall, centre from its left end, width, sill, head, kind).
WALL = '#93a6b0'
OPENINGS = [
    (1, 3.5, 1.0, 0.3, 2.38, 'h'), (1, 1.35, 0.9, 1.2, 2.45, 'w'), (1, 5.3, 0.9, 1.2, 2.45, 'w'),
    (2, 1.5, 0.95, 1.15, 2.35, 'w'), (2, 3.6, 0.95, 1.15, 2.35, 'w'), (4, 1.35, 0.9, 1.25, 2.35, 'w'),
    (16, 1.5, 1.15, 1.05, 2.5, 'w'), (16, 3.3, 1.15, 1.05, 2.5, 'w'), (16, 5.1, 1.15, 1.05, 2.5, 'w'),
    (15, 1.7, 1.0, 1.15, 2.4, 'w'), (15, 4.6, 1.0, 1.15, 2.4, 'w'), (13, 1.6, 1.0, 1.15, 2.4, 'w'),
    (13, 4.1, 1.0, 1.15, 2.4, 'w'), (13, 6.6, 1.0, 1.15, 2.4, 'w'), (7, 1.6, 1.0, 1.2, 2.4, 'w'),
    (7, 4.4, 1.0, 1.2, 2.4, 'w'), (8, 1.7, 1.0, 1.2, 2.4, 'w'), (12, 2.1, 0.9, 1.2, 2.4, 'w')]


def build(b,lod,m,pieces):
    yaw = -20.136
    plan = rotate(Polygon(b['ring']),-yaw,origin=(0,0))
    local = Mesh()
    # Ridge line is oblique to the mapped north edge.
    line = lambda x: (.478-.048*x)/.662
    north = Polygon([(-12,line(-12)),(12,line(12)),(12,12),(-12,12)])
    side = box(6.4,-4,10,1)
    # South gable meets the broad pitch along a pair of unequal valleys.
    peak = 2.3
    facets = [(north.difference(side),lambda x,y: 5.373-.022*x-.325*y),
              (side,lambda x,y: 3.24-.19*(x-6.4))]
    rest = box(-12,-12,12,12).difference(north.union(side))
    for k,limit in [(-1,-1.72),(1,6.25)]:
        cross = lambda x,s=k: 4.55-.402*s*(x-peak)
        tie = lambda x: (cross(x)-4.895-.026*x)/.337
        patch = Polygon([(peak,-11),(limit,-11),(limit,tie(limit)),(peak,tie(peak))])
        rest = rest.difference(patch)
        facets.append((patch,lambda x,y,f=cross:f(x)))
    facets.append((rest,lambda x,y: 4.895+.026*x+.337*y))
    skin(local,lod,plan,facets,WALL,('roof_asphalt','#c1c0bc'),'#d2d2c9',-1.46)
    openings.apply(local, {WALL: 'clapboard', '#88857d': 'concrete'}, OPENINGS, lod, door='#2f4a5e')
    m.add(local,yaw=math.radians(yaw))


def skin(m, lod, plan, facets, wall, roof, edge, low):
    """Clip the measured pitches to the eaves, then cut each inset wall at every fold."""
    import shapely as s
    from shapely.geometry import LineString
    from shapely.geometry.polygon import orient

    def parts(geom):
        for p in s.get_parts(geom):
            if p.geom_type == 'Polygon' and p.area > .00001:
                yield orient(p)

    def strip(a, b, za, zb, ha, hb, slot, color):
        pts = [(*a, za), (*b, zb), (*b, hb), (*a, ha)]
        if hb - zb < .0001:
            pts.pop(2)
        if ha - za < .0001:
            pts.pop()
        if len(pts) >= 3:
            m.poly(pts, slot, color)

    footprint = orient(plan.buffer(-.2, join_style=2))
    faces = [(p, z) for shape, z in facets for p in parts(plan.intersection(shape))]
    assert abs(sum(p.area for p, z in faces) - plan.area) < .005
    for p, z in faces:
        for tri in s.constrained_delaunay_triangles(p).geoms:
            top = [(x, y, z(x, y)) for x, y in list(orient(tri).exterior.coords)[:3]]
            m.poly(top, *roof)
            m.poly([(x, y, h-.16) for x, y, h in reversed(top)], 'paint', edge)

    folds = s.union_all([p.boundary for p, z in faces], grid_size=.000001)

    def segments(line):
        for seg in s.get_parts(line):
            if seg.geom_type != 'LineString':
                continue
            for a, b in zip(seg.coords, list(seg.coords)[1:]):
                length = math.dist(a, b)
                if length < .0005:
                    continue
                x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
                dx, dy = (b[1]-a[1])/length, (a[0]-b[0])/length
                yield a, b, x, y, dx, dy

    def at(x, y):
        return next((z for p, z in faces if s.intersects_xy(p, x, y)), None)

    def finish(a, b, x, y, dx, dy):
        left, right = at(x-.0001*dx, y-.0001*dy), at(x+.0001*dx, y+.0001*dy)
        if left and right:
            da, db = left(*a)-right(*a), left(*b)-right(*b)
            if da*db < 0 and min(abs(da),abs(db)) > .0001:
                cut = tuple(t+(u-t)*da/(da-db) for t,u in zip(a,b))
                for c,d in [(a,cut),(cut,b)]:
                    finish(c,d,(c[0]+d[0])/2,(c[1]+d[1])/2,dx,dy)
                return
        if left is None or (right and right(x,y) > left(x,y)):
            a, b, left, right = b, a, right, left
            dx, dy = -dx, -dy
        if left is None or (right and left(x,y)-right(x,y) < .001):
            return
        u, v = left(*a), left(*b)
        if right:
            strip(a, b, right(*a)-.16, right(*b)-.16, u-.16, v-.16, 'paint', wall)
        strip(a, b, u-.16, v-.16, u, v, 'paint', edge)
        if not lod:
            # Fold the drip edge down over the fascia.
            c = (a[0]+.018*dx, a[1]+.018*dy)
            d = (b[0]+.018*dx, b[1]+.018*dy)
            strip(c, d, u-.045, v-.045, u, v, 'metal', '#595650')
            m.poly([(*a,u), (*c,u), (*d,v), (*b,v)], 'metal', '#68645e')
            m.poly([(*b,v-.045), (*d,v-.045), (*c,u-.045), (*a,u-.045)], 'metal', '#514d48')
            strip(a, c, u-.045, u-.045, u, u, 'metal', edge)
            strip(d, b, v-.045, v-.045, v, v, 'metal', edge)

    for segment in segments(folds):
        finish(*segment)

    from shapely.ops import split
    for a, b, x, y, dx, dy in segments(LineString(footprint.exterior)):
        line = LineString([a,b])
        for c, d, xx, yy, _, _ in segments(split(line, folds)):
            z = at(xx, yy)
            strip(c, d, .24, .24, z(*c)-.16, z(*d)-.16, 'paint', wall)
        strip(a, b, low, low, .24, .24, 'concrete', '#88857d')
        if not lod:
            c, d = (a[0]+.025*dx,a[1]+.025*dy), (b[0]+.025*dx,b[1]+.025*dy)
            strip(c, d, .22, .22, .27, .27, 'paint', edge)
            m.poly([(*a,.27), (*c,.27), (*d,.27), (*b,.27)], 'paint', edge)
            m.poly([(*b,.22), (*d,.22), (*c,.22), (*a,.22)], 'paint', edge)
            strip(a, c, .22, .22, .27, .27, 'paint', edge)
            strip(d, b, .22, .22, .27, .27, 'paint', edge)
