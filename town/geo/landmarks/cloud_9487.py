"""Amherst Police Department. Surveyed hip, gables and stack.
Town photo supplies banding and arch. Game canopies retained. Yard inferred.
"""
from math import dist, sin, cos, pi
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

NAME = 'cloud_9487'
IDS = ['toa-9487']
BRICK, STONE, CLOTH = '#803c32', '#c3ae94', '#46313e'
GLASS, FRAME = '#374750', '#564e47'
FRONTS = {21: (4, 2), 1: (1, None), 3: (3, 1), 4: (1, 0),
          8: (2, 0), 9: (1, 0), 10: (6, 3), 12: (2, None)}
SERVICE = {14: 2, 16: 0, 20: 2}
PLANT = {13, 20}


def floor(i, j):
    if i == 21:
        return -1.42+.06*j
    if i in (0, 1):
        return -1.15
    if i == 3:
        return -.84+.22*j
    if i in (4, 5):
        return -.22
    if i == 20:
        return .1-.43*j
    return .1


def height(i):
    return 5.79 if 10 <= i <= 18 else 7.94


def upper(i, j):
    return [(4.02, 5.36)] if 10 <= i <= 18 else [(4.39, 6.67)]


def roof(m, ring, lod):
    # Break the lower hip at its ridge and the two valleys into the main gable.
    c, s = cos(.052), sin(.052)
    def local(p):
        x, y = p
        return x*c+y*s, y*c-x*s

    def world(x, y, z):
        return x*c-y*s, x*s+y*c, z

    def pitch(x, y):
        return max(5.86, min(6.24+.98*(x+25), 13.06-.96*abs(y+1.17)))

    def main(x, y):
        return max(8.03, 16.08-.985*abs(x-11.02))

    slate = '#47484b'
    def tile(part, fn):
        if part.area < .0001:
            return
        for poly in getattr(part, 'geoms', [part]):
            pts = list(orient(poly).exterior.coords)[:-1]
            m.poly([world(x, y, fn(x, y)) for x, y in pts], 'roof_slate', slate)

    def block(indices, fn, level, cuts, rows):
        pts = [local(ring[i]) for i in indices]
        plan = Polygon(pts)
        for l, r in zip(cuts, cuts[1:]):
            for a, b in zip(rows, rows[1:]):
                tile(plan.intersection(box(l, a, r, b)), fn)
        for a, b in zip(pts, pts[1:]+pts[:1]):
            steps = {0, 1}
            for j, breaks in enumerate((cuts, rows)):
                for k in breaks:
                    if min(a[j], b[j]) < k < max(a[j], b[j]):
                        steps.add((k-a[j])/(b[j]-a[j]))
            path = [(a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])) for t in sorted(steps)]
            for p, q in zip(path, path[1:]):
                top = [world(*v, fn(*v)) for v in (p, q)]
                if indices[0] == 19 and a == pts[-3] and q == b:
                    # A recessed round attic light and paired upper sashes.
                    from shapely import constrained_delaunay_triangles
                    from shapely.geometry import Point
                    def face(x, z, depth=0):
                        y = p[1]+(q[1]-p[1])*(x-p[0])/(q[0]-p[0])
                        return world(x, y+depth, z)
                    wall = Polygon([(p[0], level), (q[0], level),
                                    (q[0], top[1][2]), (p[0], top[0][2])])
                    holes = [Point(10.04, 12.62).buffer(.74, quad_segs=6),
                             box(8.4, 8.62, 9.53, 10.69), box(9.72, 8.62, 10.85, 10.69)]
                    for hole in holes:
                        wall = wall.difference(hole)
                        edge = list(orient(hole).exterior.coords)
                        m.poly([face(*v, -.17) for v in edge[-2::-1]], 'glass', GLASS)
                        cx, cz = hole.centroid.coords[0]
                        for u, v in zip(edge, edge[1:]):
                            m.poly([face(*u), face(*v), face(*v, -.17), face(*u, -.17)],
                                   'stone', STONE)
                            def rim(x, z):
                                return face(cx+1.16*(x-cx), cz+1.12*(z-cz), .054)
                            m.poly([face(*u, .054), face(*v, .054), rim(*v), rim(*u)],
                                   'stone', STONE)
                    for tri in constrained_delaunay_triangles(wall).geoms:
                        m.poly([face(*v) for v in orient(tri).exterior.coords[-2::-1]], 'brick', BRICK)
                    if not lod:
                        m.tube(*top, .086, n=6, slot="metal", color=STONE, caps=False)
                    continue
                m.poly([world(*p, level), world(*q, level), *top[::-1]], 'brick', BRICK)
                if not lod and dist(p, q) > .24:
                    m.tube(*top, .086, n=6, slot='metal', color=STONE, caps=False)

    block(list(range(10, 20)), pitch, 5.79, [-26, -21.5, -18, 4],
          [-12, -8.7, -5, -1.17, 2.5, 6.3, 8])
    block([19, 20, 21, 0, 1, 2, 3, 4, 8, 9, 10], main, 7.94,
          [2, 11.02, 21], [-13, 18])
    # Cross ridges die into the two high roof planes.
    def cross(x, y, width, run, h, drop, yaw, foot):
        def p(u, v, z):
            return world(x+u*cos(yaw)-v*sin(yaw), y+u*sin(yaw)+v*cos(yaw), z)
        for side in (-1, 1):
            u = width*side
            pts = [p(0, 0, h), p(u, 0, h-drop), p(u, run, h-drop), p(0, run, h)]
            m.poly(pts[::side], 'roof_slate', slate)
            if foot:
                wall = [p(u, 0, foot), p(u, run, foot), *pts[2:0:-1]]
                m.poly(wall[::side], 'brick', BRICK)
        if foot:
            front = [p(-width, 0, foot), p(width, 0, foot),
                     p(width, 0, h-drop), p(0, 0, h), p(-width, 0, h-drop)]
            m.poly(front, 'brick', BRICK)
            # Recess the dark throat behind projecting metal slats.
            if width > 1.5:
                for j in range(7 if not lod else 1):
                    half = .59-.031*j
                    z = h-1.54+.105*j
                    depth = -.085 if j else -.036
                    high = z+.055 if j else z+.73
                    m.poly([p(-half, depth, z), p(half, depth, z),
                            p(half, depth, high), p(-half, depth, high)],
                           'metal', FRAME if j else '#272727')

    cross(3.16, -1.17, 4.9, 5.6, 13.06, 4.704, -pi/2, None)
    cross(3.18, 9.9, 3.45, 5.6, 13.94, 3.52, -pi/2, 8.52)
    cross(-3.25, -10.63, 3.13, 6.9, 10.68, 2.98, 0, 6.05)
    cross(19.85, 2.69, 2.73, 7.3, 13.46, 2.55, pi/2, 8.1)
    for y in (-1.12, 6.96):
        cross(15.65, y, 1.04, 3.85, 15.12, 1, pi/2, 11.13)
    for x in (-20.9, -14.4, -8.4, -2):
        cross(x, 6.37, 1.94, 3.24, 8.32, 1.84, pi, 5.98)
    center = world(15.43, 13.44, 11.46)
    for i in range(4, 8):
        a, b = ring[i], ring[i+1]
        m.poly([(*a, 7.94), (*b, 7.94), center], 'roof_slate', slate)
    m.box(-5.97, -4.38, -4.14, -1.04, 10, 14.81, 'brick', BRICK)
    m.box(-6.08, -4.27, -4.25, -.93, 14.81, 15.09, 'stone', STONE)
    m.box(-5.46, -4.7, -3.7, -2.89, 15.09, 15.61, 'metal', FRAME)


def build(b, lod, m, pieces):
    ring = b['ring']
    roof(m, ring, lod)
    for i, (a, end) in enumerate(zip(ring, ring[1:] + ring[:1])):
        length = dist(a, end)
        dx, dy = ((q-p)/length for p, q in zip(a, end))

        def point(u, z, out=0):
            return a[0]+dx*u+dy*out, a[1]+dy*u-dx*out, z

        def panel(l, r, low, high, depth=0, slot='brick', color=BRICK):
            m.poly([point(l, low, depth), point(r, low, depth),
                    point(r, high, depth), point(l, high, depth)], slot, color)

        def trim(l, r, low, high, depth, color=STONE, slot='stone', start=0):
            panel(l, r, low, high, depth, slot, color)
            if lod:
                return
            v = [(l, low), (r, low), (r, high), (l, high)]
            for p, q in zip(v, v[1:]+v[:1]):
                m.poly([point(*p, start), point(*q, start),
                        point(*q, depth), point(*p, depth)], slot, color)

        def light(l, r, bottom, top, door=False, display=False):
            mid = (l+r)/2
            transom = bottom+0.72*(top-bottom)
            # The masonry stops at the opening. Return the jambs to the sash.
            corners = [(l, bottom), (r, bottom), (r, top), (l, top)]
            for p, q in zip(corners, corners[1:]+corners[:1]):
                m.poly([point(*p), point(*q), point(*q, -.18), point(*p, -.18)],
                       'stone', STONE)
            panel(l, r, bottom, top, -.18, 'glass', GLASS)
            if lod:
                panel(mid-.045, mid+.045, bottom, top, -.09, 'metal', FRAME)
                return
            def bar(left, right, low, high, depth=-.066):
                trim(left, right, low, high, depth, FRAME, 'metal', -.18)
            for x in (l, r-.085):
                bar(x, x+.085, bottom, top)
            for z in (bottom, top-.085, transom):
                bar(l+.085, r-.085, z, z+.085)
            bar(mid-.04, mid+.04, bottom+.085, transom, -.05)
            bar(mid-.04, mid+.04, transom+.085, top-.085, -.05)
            if display:
                for x in ((l+mid)/2, (mid+r)/2):
                    bar(x-.02, x+.02, transom+.085, top-.085)
            if door:
                trim(l, r, bottom-.11, bottom, .38, STONE, "concrete")
                bar(l+.085, r-.085, bottom+.096, bottom+.27)
                for x in (mid-.15, mid+.15):
                    m.tube(point(x, bottom+.83, .022), point(x, bottom+1.28, .022),
                           .022, n=8, slot='metal', color='#c4aa79')
                    for z in (.85, 1.26):
                        m.tube(point(x, bottom+z, -.18), point(x, bottom+z, .022),
                               .017, n=6, slot='metal', color='#c4aa79')
            else:
                trim(l-.08, r+.08, bottom-.12, bottom, .13)
                trim(l-.06, r+.06, top, top+.11, .055)

        def canopy(l, r, base):
            for side in (l, r):
                tri = [point(side, base+3.38), point(side, base+2.86),
                       point(side, base+2.86, 1.16)]
                m.poly(tri if side == r else tri[::-1], 'paint', CLOTH)
            v = [point(l, base+3.38), point(l, base+2.86, 1.16),
                 point(r, base+2.86, 1.16), point(r, base+3.38)]
            m.poly(v, 'paint', CLOTH)
            m.poly(v[::-1], 'paint', CLOTH)
            panel(l, r, base+2.66, base+2.86, 1.16, 'paint', CLOTH)
            if not lod:
                panel(l, r, base+2.69, base+2.55, 1.17, 'paint', STONE)

        def service(x, z):
            trim(x-.36, x+.36, z+1.09, z+1.7, .16, FRAME, 'metal')
            for u in (x-.17, x+.17):
                m.tube(point(u, z+1.43, .16), point(u, z+1.43, .25),
                       .115, n=12, slot='metal', color='#a5aca6')
                m.tube(point(u, z-.45, .08), point(u, z+1.09, .08),
                       .027, n=6, slot='metal', color=FRAME)
            trim(x-.49, x+.49, z+2.04, z+2.66, .07, '#26282a', 'metal')
            for j in range(6):
                h = z+2.044+.096*j
                trim(x-.46, x+.46, h, h+.045, .12, FRAME, 'metal', .07)

        eave = height(i)
        # Continuous limestone courses echo the town photograph.
        for z in (3.84, 7.22):
            if z+.12 < eave and (i < 10 or i >= 19):
                panel(0, length, z, z+.124, .043, 'stone', STONE)
        if i == 8:
            for h in (8.42, 10.76):
                panel(0, length-.64 if h > 10 else length, h, h+.135, .046, 'stone', STONE)
            # Stone arch over the first canopy, with a projecting keystone.
            for k in range(18):
                def arch(t, radius):
                    return point(length/4+radius*cos(t), 3.18+.43*radius*sin(t), .23)
                a0, a1 = pi*k/18, pi*(k+1)/18
                m.poly([arch(a0, 2), arch(a0, 2.19), arch(a1, 2.19), arch(a1, 2)],
                       'stone', STONE if k%2 else '#baa58a')
            trim(length/4-.13, length/4+.13, 3.97, 4.24, .28)
        street = i in FRONTS
        count, entry = FRONTS.get(i, (max(1, int(length/3.65)), SERVICE.get(i)))
        bay = length/count
        if not lod and length > 3 and (not street or eave > 4):
            trim(.03, length-.03, eave-.24, eave-.07, .12)
            if not street:
                m.tube(point(.19, -1, .095), point(.19, eave-.1, .095),
                       .066, n=8, slot='metal', color=FRAME)
        for j in range(count):
            l, r = j*bay, (j+1)*bay
            x = (l+r)/2
            base = floor(i, j)
            door = entry == j
            if bay < 1.48 or (i in PLANT and j == 0):
                panel(l, r, -3.4, eave)
                if not lod and i in PLANT:
                    service(x, base)
                continue
            width = bay-.46 if street else min(1.55, bay*.55)
            a0, a1 = x-width/2, x+width/2
            bottom = base+(.08 if door else .5 if street else 1.1)
            top = base+(3.03 if street else 2.72)
            panel(l, r, -3.4, bottom)
            panel(l, a0, bottom, top)
            panel(a1, r, bottom, top)
            light(a0, a1, bottom, top, door, street)
            if street:
                canopy(l+.04*bay, r-.04*bay, base)
                if not lod:
                    trim(l+.01, l+.19, base-.2, base+3.46, .14)
                    trim(l, r, base+3.46, base+3.65, .18)
                    if not door:
                        panel(a0, a1, base+.03, bottom-.13, .03, 'metal', FRAME)
                        for u in (a0, x):
                            panel(u+.06, u+width/2-.06, base+.09, bottom-.18, .05, 'paint', CLOTH)
            for low, high in upper(i, j):
                w = min(.75, bay*.26)
                panel(l, r, top, low)
                panel(l, x-w, low, high)
                panel(x+w, r, low, high)
                light(x-w, x+w, low, high)
                top = high
            panel(l, r, top, eave)
