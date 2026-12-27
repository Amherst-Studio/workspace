"""St Brigid's Pastoral Center. Scan terraces and stair head, inherited
olive canopies. Side doors, service hardware and rear lights inferred.
"""
from math import dist
from shapely.geometry import Polygon, box
from shapely.affinity import rotate
from shapely.geometry.polygon import orient

NAME = 'cloud_9795'
IDS = ['toa-9795']
BRICK, STONE, CLOTH = '#914e3e', '#d2c2a5', '#4d5048'
GLASS, FRAME = '#38525c', '#443e39'
FRONTS = {10: (1, 0), 11: (1, 0), 12: (2, 0), 14: (2, 0),
          16: (12, 4), 17: (2, None), 19: (1, 0), 21: (2, None)}
SERVICE = {22: 3, 3: 1, 6: 0, 9: 1}
PLANT = {0, 22}


def floor(i, j):
    if i == 16:
        return [-.04, .13, .29, .42, .52, .66, .8, .92, 1.08, 1.21, 1.37, 1.58][j]
    if i == 22:
        return 1.43-.16*j+(.28 if j == 3 else 0)
    if 17 <= i <= 21:
        return 1.81
    if i in (15, 23):
        return -.08
    if i == 14:
        return -2.48 if j == 0 else -.38
    return -2.51


def height(i):
    return 7.87 if i in (16, 17, 21, 22) else 4.61


def upper(i, j):
    if i in (16, 17, 21, 22):
        return [(5.53, 7.13)]
    return [(1.52, 3.38)] if floor(i, j) < -2 else []


def roof(m, ring, lod):
    plan = rotate(Polygon(ring), -20.47, origin=(0, 0))
    west = rotate(Polygon([ring[k] for k in (16, 17, 18, 21, 22, 23)]), -20.47, origin=(0, 0))
    core = plan.intersection(box(4.45, -8.31, 16.55, 8.16))
    core = core.difference(west)
    # Draw the exposed roof portions only. The tall block steps into the fan.
    for shape, h, base in [(plan.difference(west.union(core)), 4.61, 4.61),
                           (west, 7.87, 4.61), (core, 8.34, 4.61)]:
        for part in getattr(shape, 'geoms', [shape]):
            p = list(orient(rotate(part, 20.47, origin=(0, 0))).exterior.coords)
            m.poly([(*v, h) for v in p[:-1]], 'roof_membrane', '#d2cfc1')
            for a, b in zip(p, p[1:]):
                if h > 8 or (h > base and 4 < dist(a, b) < 5):
                    m.poly([(*a, base), (*b, base), (*b, h), (*a, h)], 'brick', BRICK)
                if dist(a, b) > 2 and h > 5 and not lod:
                    m.tube((*a, h), (*b, h), .065, n=4, caps=False, slot='metal', color=STONE)
    for x, y, w, h, top in [(-19.3, -6.6, 1.42, 7.87, 8.8),
                             (7.94, -5.9, 1.94, 8.34, 9.75),
                             (15.38, 6.36, .93, 4.61, 5.26)]:
        l, r = x-w/2, x+w/2
        m.box(l, r, y-.57, y+.57, h-.06, top, 'metal_panel', '#938e81')
        m.box(l-.06, r+.06, y-.62, y+.62, top, top+.06, 'metal', FRAME)
        if not lod:
            for k in range(4):
                z = top-.13-.086*k
                m.box(l+.08, r-.08, y-.61, y-.57, z, z+.045, 'metal', FRAME)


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

        street = i in FRONTS
        count, entry = FRONTS.get(i, (max(1, int(length/3.65)), SERVICE.get(i)))
        bay = length/count
        eave = height(i)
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
            if door and i == 22:
                for k in range(2):
                    h = bottom-.15*(k+1)
                    trim(a0-.14, a1+.14, h-.35, h, .74+.32*k, STONE, 'concrete', .38+.32*k)
                for u in (a0-.1, a1+.1):
                    for depth in (.46, 1.02):
                        m.tube(point(u, bottom-.34, depth), point(u, bottom+.86, depth),
                               .03, n=6, slot='metal', color=FRAME)
                    m.tube(point(u, bottom+.86, .46), point(u, bottom+.86, 1.02),
                           .035, n=6, slot='metal', color=FRAME)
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
