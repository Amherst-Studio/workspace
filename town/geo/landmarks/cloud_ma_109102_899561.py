"""Steep light roof, shorter transverse west ell, low south slope and ridge stack.
Measured: footprint, roof planes, wall positions and chimneys. No facade photo exists, so every window,
door, step, porch and garage door is designed, not measured. The front is taken to be the south side, toward the road.
"""
import math
import openings
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.affinity import rotate

NAME = 'elmwood_west_ell'
IDS = ['ma-109102_899561']

# Openings are designed, not measured: (wall, centre from its left end, width, sill, head, kind).
WALL = '#d6d2c4'
OPENINGS = [
    (7, 2.9, 1.0, 0.3, 2.38, 'p'), (7, 1.0, 0.9, 1.15, 2.55, 's'), (7, 4.9, 0.9, 1.15, 2.55, 's'),
    (0, 1.5, 0.8, 1.15, 2.55, 'w'), (0, 3.1, 0.8, 1.15, 2.55, 'w'), (1, 2.7, 0.9, 4.2, 5.4, 's'),
    (1, 4.7, 0.9, 4.2, 5.4, 's'), (2, 2.0, 0.95, 1.15, 2.5, 'w'), (2, 4.4, 0.95, 1.15, 2.5, 'w'),
    (2, 6.8, 0.95, 1.15, 2.5, 'w'), (2, 9.0, 0.95, 1.15, 2.5, 'w'), (2, 4.0, 0.95, 3.6, 4.9, 'w'),
    (2, 7.6, 0.95, 3.6, 4.9, 'w'), (3, 1.6, 0.95, 1.15, 2.5, 'w'), (3, 4.0, 0.95, 1.15, 2.5, 'w'),
    (3, 2.6, 0.9, 3.7, 4.9, 'w'), (3, 5.5, 0.9, 0.3, 2.38, 'h'), (6, 1.5, 0.9, 1.15, 2.3, 'w'),
    (6, 3.6, 0.9, 1.15, 2.3, 'w'), (4, 2.5, 0.9, 1.15, 2.5, 'w')]


def build(b, lod, m, pieces):
    yaw = 11.994
    plan = rotate(Polygon(b['ring']), -yaw, origin=(0,0))
    local = Mesh()
    # West ell breaks against the tall north-south ridge.
    # Intersect the two pitches to close the short valley at the ell.
    x0 = -1.88
    peak = 2.04+(5.25-7.52)/.805
    drop = 5.25-(7.52+.805*(x0-2.04))
    ell = Polygon([(-10,-2),(x0,-2),(x0,.95-drop/.804),(peak,.95),
                   (x0,.95+drop/.771),(x0,8),(-10,8)])
    south = box(-8,-10,10,-4.8)
    main = plan.difference(ell.union(south))
    crest = 2.04
    facets = [(main.intersection(box(-10,-10,crest,10)),lambda x,y: 7.52+.805*(x-crest)),
              (main.intersection(box(crest,-10,10,10)),lambda x,y: 7.52-.821*(x-crest)),
              (ell.intersection(box(-10,-3,0,.95)),lambda x,y: 5.25+.804*(y-.95)),
              (ell.intersection(box(-10,.95,0,9)),lambda x,y: 5.25-.771*(y-.95)),
              (south,lambda x,y: 5.38+.317*y-.016*x)]
    skin(local,lod,plan,facets,WALL,('roof_seam','#deded8'),'#dad9cd',-.48)
    # Small cluster at 8.19–8.27 m above ground just west of crest.
    local.box(1.28,1.84,-.85,-.17,6.82,8.23,'block','#86807a',skip='du' if not lod else 'd')
    if not lod:
        local.box(1.235,1.885,-.895,-.125,8.22,8.27,'concrete','#a4a098')
    openings.apply(local, {WALL: 'clapboard', '#88857d': 'concrete'}, OPENINGS, lod, door='#7a2e28', shutter='#27352d', ground=-.2)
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

    folds = s.union_all([p.boundary for p, z in faces])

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
