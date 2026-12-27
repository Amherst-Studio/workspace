"""Newton Lane cross-hip ranch.

MEASURED April 2024 USGS MA_Western_1_B24. The west ridge is higher
than the link. A second high point sits on the diagonal garage hip.
FOUND https://ssl.cdn-redfin.com/photo/52/bigphoto/761/30465761_0.jpg
Historic north view shows paired sash, shutters, broad masonry chimney,
one overhead leaf and a corner window. See research for the changed roof.
INFERRED garage on the NW face of the new wing, entry in the return.
INVENTED unseen bays, hardware, service fittings and approach details.
"""
from math import atan2, hypot, tan
from mesh import Mesh

NAME = 'cloud_ma_110655_900136'
IDS = ['ma-110655_900136']
BRICK = '#b78d78'
IVORY = '#ccc7bb'
BROWN = '#534039'
SILL = '#a99a88'
GLASS = '#405361'
ROOF = '#865c51'


def build(b, lod, m, pieces):
    ring = b['ring']
    # Hip ends, valleys and the crossing at the old ridge.
    north = (-3.6, 6.05, 4.72)
    fork = (-3.5, 0, 5.18)
    west = (-10.05, -.28, 5.24)
    cross = (-2.44, -.43, 4.83)
    south = (-2.22, -7.15, 4.73)
    elbow = (9.35, -.18, 4.75)
    garage = (12.93, 3.27, 5.22)
    tips = [north, fork, west, west, cross, south, south, cross,
            elbow, garage, garage, elbow, fork, north]
    # Extra node on each long slope keeps ridge junctions watertight.
    for i, a in enumerate(ring):
        j = (i + 1) % len(ring)
        e, f = (*a, 2.86), (*ring[j], 2.86)
        m.poly([e, f, tips[j]], 'roof_asphalt', ROOF)
        if tips[i] != tips[j]:
            chain = [tips[j]] + ([fork] if i == 3 else [cross] if i == 11 else []) + [tips[i]]
            for u, v in zip(chain, chain[1:]):
                m.poly([e, u, v], 'roof_asphalt', ROOF)
        if not lod:
            m.tube(e, tips[i], .035, n=6, slot='roof_asphalt', color='#745044')
    for a, b1 in [(north, fork), (west, fork), (fork, cross), (cross, south),
                  (cross, elbow), (elbow, garage)]:
        m.tube(a, b1, .068, n=6, slot='roof_asphalt', color='#805646')

    # Stone stack now breaks through the north hip.
    m.box(-2.94, -1.56, 6.44, 7.31, 3.28, 5.91, 'stone', '#857261')
    m.box(-3, -1.5, 6.39, 7.36, 5.91, 6, 'concrete', SILL)
    if not lod:
        for x in (-2.63, -2.14, -1.82):
            m.box(x-.12, x+.12, 6.72, 7.04, 6, 6.1, 'brick', BROWN)
        for j in range(8):
            z = 4.31 + j*.2
            m.box(-2.95, -1.55, 6.43, 7.32, z, z+.025, 'stone', '#746453')
        for x, y, h in [(4.8, -1.65, 4.22), (7.3, -1.6, 4.21)]:
            m.tube((x,y,h-.51), (x,y,h+.34), .084, slot='metal', color=BROWN)

    def yaw(k):
        a, b = ring[k], ring[(k+1) % len(ring)]
        return atan2(b[1]-a[1], b[0]-a[0])

    # Station on each edge, width and type. The two western pairs
    # flank a wide brick pier. The court has a separate glazed return.
    bays = {
        0: [(2.45, 2.16, 'pair')],
        1: [(1.76, 1.64, 'pair'), (5.61, 1.64, 'pair')],
        2: [(2.3, 1.15, 'single'), (6.91, 1.64, 'pair')],
        3: [(2, 1.6, 'pair'), (5.55, .88, 'single')],
        4: [(3.65, 1.12, 'single')],
        5: [(2, 1.68, 'pair'), (5.4, 2.33, 'triple'), (8.69, 1.1, 'single')],
        6: [(2.15, 1.28, 'single'), (5.32, 1.28, 'single')],
        7: [(2.32, 2.01, 'pair'), (6.28, 1.02, 'single')],
        8: [(3.66, 1.1, 'single'), (7.54, 1.1, 'single')],
        9: [(4.25, .98, 'single')],
        10: [(3.93, 2.96, 'garage')],
        11: [(1.77, 1.55, 'pair'), (4.94, 1.55, 'pair')],
        12: [(2.75, 1.32, 'entry'), (4.98, 1.19, 'single')],
        13: [(1.72, 1.54, 'pair'), (5.87, 1.64, 'pair')]
    }
    for i, (x, y) in enumerate(ring):
        X, Y = ring[(i+1) % len(ring)]
        length = hypot(X-x, Y-y)
        wall = Mesh()
        box = wall.box

        def face(l, r, low, high, slot='brick', colour=BRICK):
            wall.poly([(l,0,low),(r,0,low),(r,0,high),(l,0,high)], slot, colour)

        def frame(l, r, low, high, colour=IVORY):
            for u in [l, r-.065]:
                box(u,u+.065,-.043,.16,low,high,'wood',colour)
            for z in ([high-.065] if door else [low, high-.065]):
                box(l+.065,r-.065,-.043,.16,z,z+.065,'wood',colour)

        last = 0
        for s, w, kind in bays[i]:
            l, r = s-w/2, s+w/2
            door = kind in ('entry', 'garage')
            low = {'entry':.195, 'garage':.04}.get(kind, .98)
            high = 2.36 if door else 2.32
            face(last,l,.18,2.72)
            face(last,l,-.72,.18,'concrete',SILL)
            face(l,r,high,2.72)
            face(l,r,-.72,min(.18,low),'concrete',SILL)
            if not door:
                face(l,r,.18,low)
            last = r
            if lod and not door:
                face(l,r,low,high,'wood',IVORY)
                box(l+.07,r-.07,-.022,-.01,low+.07,high-.07,'glass',GLASS,skip='lrudb')
                if kind != 'single':
                    box(s-.047,s+.047,-.04,-.022,low,high,'wood',IVORY)
                if i in (0,1,2,13):
                    for u in (l-.39,r+.04):
                        box(u,u+.35,-.055,0,low,high,'wood','#b3aaa0')
                continue
            frame(l,r,low,high)
            if door:
                box(l+.065,r-.065,-.08,.17,low-.06,low+.01,'concrete',SILL)
                box(l+.065,r-.065,.111,.17,low+.01,high-.065,'wood',BROWN)
                if not lod and kind == 'garage':
                    for row in range(4):
                        for col in range(4):
                            u = l+.13+col*.69
                            z = low+.115+row*.532
                            box(u,u+.59,.078,.112,z,z+.406,'wood','#684c3d')
                            box(u+.04,u+.55,.06,.08,z+.04,z+.366,'wood',BROWN)
                if kind == 'entry':
                    box(l+.13,l+.85,.072,.113,1.2,2.14,'glass',GLASS)
                    box(r-.29,r-.105,.07,.113,.43,2.17,'glass',GLASS)
                    if not lod:
                        for z in [.43, .79]:
                            box(l+.145,l+.83,.064,.112,z,z+.28,'wood','#805e4a')
                            box(l+.18,l+.795,.05,.064,z+.035,z+.245,'wood','#664839')
                        for z in [1.47,1.8]:
                            box(l+.12,l+.87,.04,.08,z,z+.028,'wood',IVORY)
                        box(l+.48,l+.51,.022,.09,1.2,2.14,'wood',IVORY)
                        for u in (l+.088,l+.858):
                            box(u,u+.039,.024,.105,1.16,2.18,'wood','#907967')
                        box(r+.07,r+.13,-.04,0,1.24,1.37,'metal',BROWN)
                        box(r+.08,r+.12,-.057,-.04,1.28,1.33,'paint',IVORY)
                        box(l+.91,l+.98,.025,.11,low+.02,2.29,'wood',IVORY)
                        wall.tube((l+.85,.12,1.14),(l+.85,-.045,1.14),.04,slot='metal',color=SILL)
                        wall.tube((l+.85,-.045,1.14),(l+.7,-.045,1.14),.02,slot='metal',color=SILL)
                if not lod and kind == 'garage':
                    for row in range(1,4):
                        z = .105 + row*.532
                        box(l+.076,r-.076,.069,.11,z,z+.024,'metal',SILL)
                for u in ([l-.24, r+.24] if kind == 'garage' else [l-.27]):
                    box(u-.09,u+.09,-.12,0,1.72,2.02,'metal',BROWN)
                    box(u-.068,u+.068,-.18,-.12,1.76,1.98,'lit_glass','#ffdb99')
                    box(u-.11,u+.11,-.21,0,2.02,2.08,'metal',BROWN)
                continue
            box(l+.065,r-.065,.13,.16,low+.065,high-.065,'glass',GLASS)
            box(l-.07,r+.07,-.146,0,low-.077,low,'concrete',SILL)
            count = {'pair':2,'triple':3,'single':1}[kind]
            for k in range(1,count):
                u = l+w*k/count
                box(u-.036,u+.036,.012,.13,low+.065,high-.065,'wood',IVORY)
            if not lod:
                box(l+.065,r-.065,.035,.124,1.616,1.672,'wood',IVORY)
                for k in range(count):
                    u = l+w*(k+.5)/count
                    box(u-.012,u+.012,.09,.13,low+.065,high-.065,'wood',IVORY)
                box(l-.04,r+.04,-.04,0,high,high+.104,'brick','#a57860')
            if i in (0,1,2,13):
                for u in (l-.39,r+.04):
                    box(u,u+.35,-.055,0,low,high,'wood','#b3aaa0')
                    if not lod:
                        for k in range(16):
                            z = low+.065+.077*k
                            box(u+.036,u+.314,-.07,-.055,z,z+.037,'wood','#b3aba1')
        face(last,length,.18,2.72)
        face(last,length,-.72,.18,'concrete',SILL)
        # Miter the fascia and soffit around the re-entrant corners.
        left = -.24*tan((yaw(i)-yaw(i-1))/2)
        right = length+.24*tan((yaw((i+1) % len(ring))-yaw(i))/2)
        line = [(left,-.24), (right,-.24), (length,0), (0,0)]
        wall.poly([(u,v,2.68) for u,v in reversed(line)], 'wood', IVORY)
        wall.poly([(u,v,2.86) for u,v in line], 'metal', '#675850')
        wall.poly([(left,-.24,2.68), (right,-.24,2.68),
                   (right,-.24,2.86), (left,-.24,2.86)], 'wood', IVORY)
        if not lod:
            box(.28,length-.28,-.265,-.21,2.78,2.875,'metal','#675850')
            if i in (0,2,4,6,8,10,13):
                u = .42
                wall.tube((u,-.087,-.62),(u,-.087,2.72),.052,slot='metal',color=IVORY)
                for z in [.44,1.99]:
                    box(u-.069,u+.069,-.15,-.01,z,z+.035,'metal',BROWN)
            if i == 7:
                box(4.66,5.1,-.19,0,.89,1.55,'metal','#837d76')
                wall.tube((4.88,-.18,1.33),(4.88,-.28,1.33),.122,slot='glass',color=GLASS)
                wall.tube((4.88,-.08,-.62),(4.88,-.08,.89),.036,slot='metal',color=SILL)
        if i == 12:
            box(1.81,3.69,-1.32,0,-.31,.195,'concrete','#b4a592')
        if i == 10:
            # Ruled apron with three surveyed toe stations.
            for u, v, a, b2 in [(2.32,3.93,-.100,-.070),(3.93,5.54,-.070,-.060)]:
                A,B,C,D = (u,-2.4,a),(v,-2.4,b2),(v,0,.04),(u,0,.04)
                for tri in ([A,B,C],[A,C,D]):
                    wall.poly(tri,'concrete','#a19687')
            for u, z, reverse in [(2.32,-.1,True),(5.54,-.06,False)]:
                side = [(u,-2.4,z),(u,-2.4,-.35),(u,0,-.35),(u,0,.04)]
                wall.poly(side[::-1] if reverse else side,'concrete',SILL)
        m.add(wall,(x,y,0),atan2(Y-y,X-x))
