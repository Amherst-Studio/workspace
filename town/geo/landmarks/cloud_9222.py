"""South Prospect service shop. Measured gable, south fall and parapets.
ShopRoof green awnings and fourth-index door. Inferred brick and yard details.
"""
from math import dist

NAME = 'cloud_9222'
IDS = ['toa-9222']
BRICK, STONE, CLOTH = '#885342', '#bbaa92', '#253e39'
GLASS, FRAME = '#345360', '#393c39'
FRONTS = {8: (6, 4), 1: (6, None)}
SERVICE = {2: 4, 3: 2, 6: 1}
PLANT = {2, 6}


def floor(i, j):
    return {0: -.34, 1: -.36, 2: -.37+.085*j, 3: .21, 4: .3,
            5: .33, 6: .34, 7: .32-.08*j, 8: -.19-.032*j}[i]


def height(i):
    return 3.56 if i in (0, 1, 2, 3, 4, 5) else 3.42


def upper(i, j):
    return []


def roof(m, ring, lod):
    # Ridge parallel to the north eave. Split both rake edges at the crest.
    def ridge(a, b):
        return tuple((p+q)/2 for p, q in zip(a, b))
    west, east = ridge(ring[8], ring[0]), ridge(ring[6], ring[7])
    def e(p):
        return (*p, 3.42)
    w, t = (*west, 7.83), (*east, 7.83)
    for face in ([e(ring[0]), e(ring[6]), t, w],
                 [w, t, e(ring[7]), e(ring[8])]):
        m.poly(face, 'roof_asphalt', '#555958')
    for a, b, peak in [(8, 0, w), (6, 7, t)]:
        m.poly([e(ring[a]), e(ring[b]), peak], 'brick', BRICK)
        for q in (a, b):
            m.tube(e(ring[q]), peak, .105, n=6, slot="metal", color=STONE)
        if not lod:
            for j in range(8):
                z = 4.62+.105*j
                half = .81-.046*j
                m.box(peak[0]-.16, peak[0]+.16, peak[1]-half, peak[1]+half,
                      z, z+.065, "metal", FRAME)
    m.tube(w, t, .092, n=6, slot='metal', color=FRAME)
    def deck(p):
        return (*p, 3.52+.041*(p[1]-.114*p[0]))
    m.poly([deck(p) for p in ring[:7]], 'roof_membrane', '#514e49')
    for a, b in zip(ring[:6], ring[1:7]):
        m.poly([deck(b), deck(a), (*a, 3.56), (*b, 3.56)], 'block', '#79716a')
        m.tube((*a, 3.58), (*b, 3.58), .085, n=4, slot='metal', color=FRAME)
    m.poly([e(ring[0]), e(ring[6]), deck(ring[6]), deck(ring[0])], 'block', FRAME)
    m.box(6.15, 7.15, -.55, .65, 3.37, 5.45, 'brick', BRICK)
    m.box(6.09, 7.21, -.61, .71, 5.45, 5.61, 'stone', STONE)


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
            if i == 3 and j == 1:
                panel(l, r, -3.4, base)
                panel(l, r, base+2.73, eave)
                panel(l, r, base, base+2.73, -.1, "metal_panel", "#807e72")
                for u in (l, r-.14):
                    trim(u, u+.14, base, base+2.73, .09, FRAME, "metal", -.12)
                for k in range(1, 8):
                    z = base+.34*k
                    panel(l+.14, r-.14, z-.025, z, -.08, "metal", FRAME)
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
