"""Two north cross gables above the long low eave. See the site note for evidence.
Measured: footprint, roof planes, wall positions and chimneys. No facade photo exists, so every window,
door, step, porch and garage door is designed, not measured. The front is taken to be the north side, under the two gables.
"""
import math
import openings
from mesh import Mesh
from shapely.geometry import Polygon, box
from shapely.affinity import rotate

NAME = 'river_twin_peaks'
IDS = ['ma-108472_898811']

# Openings are designed, not measured: (wall, centre from its left end, width, sill, head, kind).
WALL = '#c6b998'
OPENINGS = [
    (14, 7.6, 1.05, 0.3, 2.38, 'p'), (14, 1.6, 1.0, 1.15, 2.55, 's'), (14, 3.9, 1.0, 1.15, 2.55, 's'),
    (14, 10.6, 1.0, 1.15, 2.55, 's'), (14, 12.7, 1.0, 1.15, 2.55, 's'), (13, 1.92, 2.8, 0.02, 2.3, 'g'),
    (12, 1.85, 1.0, 4.45, 5.85, 's'), (12, 3.85, 1.0, 4.45, 5.85, 's'), (10, 2.48, 0.9, 6.85, 7.9, 'a'),
    (8, 2.62, 0.9, 5.05, 6.2, 'w'), (7, 1.6, 1.0, 1.15, 2.5, 'w'),
    (7, 4.4, 1.0, 1.15, 2.5, 'w'), (7, 8.4, 1.0, 1.15, 2.5, 'w'), (7, 11.4, 1.0, 1.15, 2.5, 'w'),
    (7, 2.6, 1.0, 4.0, 5.35, 'w'), (7, 5.3, 1.0, 4.0, 5.35, 'w'), (7, 8.2, 1.0, 4.0, 5.35, 'w'),
    (7, 10.8, 1.0, 4.0, 5.35, 'w'), (7, 4.2, 0.7, 6.9, 7.8, 'a'), (1, 1.5, 1.0, 1.15, 2.5, 'w'),
    (1, 4.2, 1.0, 1.15, 2.5, 'w'), (1, 1.5, 1.0, 4.0, 5.35, 'w'), (1, 4.2, 1.0, 4.0, 5.35, 'w'),
    (24, 1.6, 1.0, 1.15, 2.5, 'w'), (24, 4.9, 1.0, 1.15, 2.5, 'w'), (24, 1.6, 1.0, 4.0, 5.35, 'w'),
    (24, 4.9, 1.0, 4.0, 5.35, 'w'), (2, 1.57, 1.6, 0.9, 2.5, 'w'), (2, 1.57, 1.0, 4.0, 5.35, 'w'),
    (19, 1.75, 1.0, 1.15, 2.5, 'w'), (19, 1.75, 1.0, 4.0, 5.35, 'w'), (22, 2.6, 1.0, 1.15, 2.5, 'w'),
    (22, 5.4, 1.0, 1.15, 2.5, 'w'), (22, 4.6, 0.9, 3.6, 4.8, 'w'), (0, 2.6, 0.95, 0.3, 2.38, 'h')]


def build(b, lod, m, pieces):
    yaw = -21.342
    plan = rotate(Polygon(b['ring']), -yaw, origin=(0,0))
    local = Mesh()
    # April–May 2024. The low west ridge intersects the lower north skirt.
    ridge = -2.19
    west = box(-15,-12,-7.35,12)
    skirt = box(-15,4.48,5.6,12)
    main = plan.difference(west.union(skirt))
    north = main.intersection(box(-15,ridge,15,12))
    facets = [(main.intersection(box(-15,-12,15,ridge)), lambda x,y: 10.7+.577*(y-ridge)),
              (west.intersection(box(-15,-12,0,.96)), lambda x,y: 6.75+.582*(y-.96)),
              (skirt.union(west).intersection(box(-15,.96,15,12)), lambda x,y: 6.75-.579*(y-.96))]
    # Each valley starts where the measured steep pitch rises through the main plane.
    for center, high, run, end in [(-3.78,9.32,2.85,5.74),(6.51,9.22,2.48,5.02)]:
        start = ridge+(10.7-high)/.574
        for sign in (-1,1):
            x1 = center+sign*run
            patch = Polygon([(center,start),(x1,start+run*.95/.574),(x1,end),(center,end)])
            north = north.difference(patch)
            def slope(x,y,c=center,h=high,k=sign):
                return h-k*.95*(x-c)
            facets.append((patch, slope))
            facets = [(p.difference(patch),z) for p,z in facets[:-1]] + facets[-1:]
    facets.append((north,lambda x,y: 10.7-.574*(y-ridge)))
    skin(local,lod,plan,facets,WALL,('roof_asphalt','#8a7364'),'#d0c9bc',-.54)
    openings.apply(local, {WALL: 'clapboard', '#88857d': 'concrete'}, OPENINGS, lod, door='#5e2b27', shutter='#33443a')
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

    for a, b, x, y, dx, dy in segments(folds):
        left, right = at(x-.0001*dx, y-.0001*dy), at(x+.0001*dx, y+.0001*dy)
        if left is None or (right and right(x,y) > left(x,y)):
            a, b, left, right = b, a, right, left
            dx, dy = -dx, -dy
        if left is None or (right and left(x,y)-right(x,y) < .001):
            continue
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
