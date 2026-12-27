"""Waterfront bungalow with a north cross roof and a deep south apron.
Measured: footprint, roof planes, wall positions and chimneys. No facade photo exists, so every window,
door, step, porch and garage door is designed, not measured. The front is taken to be the north side, where the drive arrives.
"""
import math
import openings
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.affinity import rotate

NAME = 'waterfront_broken_pitch'
IDS = ['ma-108542_898747']

# Openings are designed, not measured: (wall, centre from its left end, width, sill, head, kind).
WALL = '#8d5348'
OPENINGS = [
    (6, 2.3, 1.0, 0.3, 2.38, 'h'), (6, 4.8, 1.05, 1.15, 2.45, 'w'), (6, 7.5, 1.05, 1.15, 2.45, 'w'),
    (8, 2.9, 1.0, 1.15, 2.45, 'w'), (8, 5.6, 1.0, 1.15, 2.45, 'w'), (7, 1.45, 0.85, 4.0, 5.2, 'w'),
    (7, 3.4, 0.85, 4.0, 5.2, 'w'), (14, 1.7, 1.1, 1.15, 2.55, 'w'), (14, 4.4, 1.1, 1.15, 2.55, 'w'),
    (14, 8.5, 1.1, 1.15, 2.55, 'w'), (14, 6.5, 1.8, 0.45, 2.5, 'w'), (0, 1.8, 1.0, 5.65, 6.95, 'w'),
    (0, 5.4, 1.0, 5.65, 6.95, 'w'), (0, 8.9, 1.0, 5.65, 6.95, 'w'), (4, 1.7, 1.0, 1.15, 2.5, 'w'),
    (4, 4.4, 1.0, 1.15, 2.5, 'w'), (4, 7.8, 1.0, 1.15, 2.5, 'w'), (4, 10.6, 1.0, 1.15, 2.5, 'w'),
    (4, 4.6, 1.0, 4.6, 5.9, 'w'), (4, 7.6, 1.0, 4.6, 5.9, 'w'), (12, 1.7, 0.95, 1.15, 2.4, 'w'),
    (12, 4.6, 0.95, 1.15, 2.4, 'w'), (12, 8.4, 0.95, 1.15, 2.4, 'w'), (12, 5.0, 0.9, 3.5, 4.6, 'w'),
    (9, 1.8, 0.95, 1.15, 2.45, 'w'), (9, 5.0, 0.95, 1.15, 2.45, 'w'), (13, 2.0, 0.95, 1.15, 2.45, 'w'),
    (13, 4.7, 0.95, 1.15, 2.45, 'w'), (13, 3.4, 0.9, 3.3, 4.45, 'w'), (3, 1.4, 0.8, 1.2, 2.4, 'w')]


def build(b, lod, m, pieces):
    yaw = -3.34
    plan = rotate(Polygon(b['ring']), -yaw, origin=(0,0))
    local = Mesh()
    # The main high ridge ends at the west wing, well south of its ridge.
    high = box(-2.24,-5.55,12,.24)
    apron = box(-2.24,-12,12,-5.55)
    east = box(-2.24,.24,12,12)
    west = box(-12,-12,-2.24,12)
    crest = -2.52
    facets = [(high.intersection(box(-12,-12,12,crest)),lambda x,y: 8.78+.383*(y-crest)),
              (high.intersection(box(-12,crest,12,12)),lambda x,y: 8.78-.43*(y-crest)),
              (apron,lambda x,y: 6.48+.187*y+.014*x),
              (east,lambda x,y: 6.78-.469*y-.03*x)]
    # The drive-facing gable interrupts only the north slope of the west wing.
    wing = west.intersection(box(-12,2.04,12,12))
    facets.append((west.difference(wing),lambda x,y: 6.8+.48*(y-2.04)))
    for side in [-1,1]:
        r = -6.25
        outer = r+side*2.42
        panel = Polygon([(r,2.44),(outer,2.44+2.42*.47/.504),(outer,8.49),(r,8.49)])
        wing = wing.difference(panel)
        facets.append((panel,lambda x,y,k=side: 6.5984-k*.47*(x+6.25)))
    facets.append((wing,lambda x,y: 6.8-.504*(y-2.04)))
    skin(local,lod,plan,facets,WALL,('roof_asphalt','#706e6a'),'#bbbcb9',-.82)
    # Parallel bands on the aerial. Their function is unresolved.
    for y in (-8.19,-7.29,-6.39):
        local.poly([(u,v,6.48+.187*v+.014*u+.012)
                    for u,v in [(-1.8,y),(5.6,y),(5.6,y+.11),(-1.8,y+.11)]],
                   'paint','#545659')
    openings.apply(local, {WALL: 'clapboard', '#88857d': 'concrete'}, OPENINGS, lod, door='#2e3d34')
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
