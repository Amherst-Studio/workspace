"""Tobacco barns, farm barns and big sheds: long low gable, weathered vertical boards, hinged vent boards on the long
walls, big sliding doors in the gable ends, metal or old shingle roof."""
import math, random
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import polylabel
from mesh import Mesh
from compile import edges
import largedress as Ld

WOOD = ['#877b6c', '#948979', '#7f705f', '#9a9082', '#776c60', '#8d745c']
RED = ['#8a5042', '#93574a']
GAP = '#2b251f'


def design(b, rng):
    farm = 'farm' in (b.use or '').lower()
    if b.rec['kind'] == 'outbuilding' and not farm and not (b.rec.get('town') == 'hadley' and b.area >= 90):
        import compile as C
        return C.outbuilding(b, rng)
    b.found = .2
    r = Polygon(b.ring).minimum_rotated_rectangle.exterior.coords
    s = [math.dist(r[0], r[1]), math.dist(r[1], r[2])]
    W_, L_ = min(s), max(s)
    tobacco = L_ / max(W_, 1) > 2.0 and W_ < 16
    wood = rng.choice(WOOD if tobacco or rng.random() < .7 else RED)
    ridge = b.height if b.height and b.height > 3.2 else 3.5 + W_ * .28
    eave = max(2.6, min(5.2, ridge - math.tan(math.radians(30)) * min(W_, 14) / 2))
    pitch = max(18, min(40, math.degrees(math.atan(max(1.0, ridge - eave) / max(1, W_ / 2)))))
    metal = rng.random() < .65
    roof = ('roof_seam', rng.choice(['#8a8d8c', '#767a7a', '#7d5a48', '#6f7471'])) if metal else \
           ('roof_asphalt', rng.choice(['#56524d', '#4a4a4c', '#6b625a']))
    walls = dict(slot='board_batten', color=wood, window=None, margin=.2, corner_boards=None)
    mass = dict(ring=list(b.ring), floors=[dict(h=eave - b.found, use='blank')], z0=b.found, eave=eave, walls=walls,
                front={}, frieze=False, roof=dict(kind='gable', pitch=pitch, overhang=.35, trim='#5c544a'))
    seed = rng.getrandbits(30)
    E = [e for e in edges(b.ring)]
    longest = max(e[3] for e in E)
    ax = max(E, key=lambda e: e[3])
    axis = (ax[2] - ax[1]) / ax[3]
    ends = [e for e in E if abs(float((e[2] - e[1]) @ axis) / e[3]) < .5 and e[3] >= 3.6]
    ends = sorted(ends, key=lambda e: -float(e[4] @ b.front_n))[:2]
    end_ids = {e[0] for e in ends}
    doors = []
    for i, p0, p1, L, n in ends:
        d = (p1 - p0) / L
        h = min(3.6, eave - .25)
        w = min(3.4, L - 1.0)
        c = L * rng.choice([.5, .5, .36])
        doors.append((p0, d, n, c, w, h))
    if not tobacco:                                 # a row of sliding doors down the long walls of big sheds
        for i, p0, p1, L, n in E:
            d = (p1 - p0) / L
            if L >= 28 and abs(float(d @ axis)) > .7 and float(n @ b.front_n) > -.2:
                end_ids.add(i)
                k = int(L // 14)
                doors += [(p0, d, n, L * (t + .5) / k, 3.4, min(3.4, eave - .25)) for t in range(k)]

    def shell(m, lod):
        rr = random.Random(seed)
        for i, p0, p1, L, n in E:
            d = (p1 - p0) / L
            w = Mesh()
            if i not in end_ids and L >= 4 and abs(float(d @ axis)) > .7:
                step = 1.25 if tobacco else 2.4
                q = int((L - 1.0) // step)
                for t in range(q):
                    x = (L - q * step) / 2 + t * step + step / 2
                    if not tobacco and rr.random() < .55:
                        continue
                    zt = eave - .3
                    zb = .6 if tobacco else max(.9, eave - 1.7)
                    wb = .3
                    if lod == 0:
                        w.box(x, x + wb, -.014, -.006, zb, zt, 'wood', GAP, skip='b')
                    elif t % 3 == 0:
                        w.poly([(x, -.012, zb), (x + wb * 2, -.012, zb), (x + wb * 2, -.012, zt), (x, -.012, zt)], 'wood', GAP)
                    if tobacco and lod == 0:
                        o = rr.choice([.06, .16, .2, .24])        # board swung open on its hinge
                        c = rr.choice([wood, '#877d70', '#5a5047'])
                        A, B = (x - .01, -.03, zb), (x + wb * .92, -.03 - o, zb)
                        C, D = (x + wb * .92, -.03 - o, zt), (x - .01, -.03, zt)
                        w.poly([A, B, C, D], 'wood', c)
                        w.poly([D, C, B, A], 'wood', c)
            if i in {e[0] for e in ends} and L > 5 and lod == 0:
                # tie board across the gable and a dark vent high up
                w.box(.05, L - .05, -.07, -.012, eave - .08, eave + .1, 'wood', '#5c544a', skip='b')
                w.box(L / 2 - .4, L / 2 + .4, -.03, -.014, eave + .45, eave + 1.05, 'wood', GAP, skip='b') if ridge - eave > 1.6 else None
            if lod == 0:
                w.box(0.0, .16, -.05, -.001, 0, eave - .1, 'wood', '#5c544a', skip='bd')
                w.box(L - .16, L, -.052, -.001, 0, eave - .1, 'wood', '#5c544a', skip='bd')
            m.add(w, at=(p0[0], p0[1], 0), yaw=math.atan2(d[1], d[0]))
        for p0, d, n, c, wd, h in doors:
            w = Mesh()
            x0, x1 = c - wd / 2, c + wd / 2
            col = '#584e43' if wood not in RED else '#8a8175'
            if lod:
                w.poly([(x0, -.11, .05), (x1, -.11, .05), (x1, -.11, h), (x0, -.11, h)], 'board_batten', col)
                m.add(w, at=(p0[0], p0[1], 0), yaw=math.atan2(d[1], d[0]))
                continue
            w.box(x0, x1, -.11, -.075, .05, h, 'board_batten', col)
            w.box(x0 - .1, x1 + wd * .55, -.15, -.02, h + .02, h + .12, 'metal', '#45464a', skip='b')
            for z in (.2, h - .3):
                w.box(x0 + .05, x1 - .05, -.135, -.115, z, z + .14, 'wood', '#9a9184', skip='b')
            w.poly([(x0 + .1, -.133, .36), (x0 + .28, -.133, .36), (x1 - .1, -.133, h - .32), (x1 - .28, -.133, h - .32)], 'wood', '#9a9184')
            m.add(w, at=(p0[0], p0[1], 0), yaw=math.atan2(d[1], d[0]))

    pieces = []
    if not tobacco and W_ > 7 and rng.random() < .35:
        c = polylabel(Polygon(b.ring), .3)
        pieces.append(['cupola', round(c.x, 3), round(c.y, 3), round(eave + math.tan(math.radians(pitch)) * W_ / 2 - .2, 3),
                       round(math.atan2(axis[1], axis[0]), 5), 1.0, 1.0])
    D = dict(scheme=rng.choice([0, 6, 7]), masses=[mass], wall=('board_batten', wood), roof=roof,
                foundation=('stone', '#86817a'), door=None, back_door=None, garage=None, porch=None, stoop=None,
                chimneys=[], downspouts=False, shell=shell, pieces=pieces,
                extras=[dict(kit='woodpile', edge='side', near=.3)] if rng.random() < .15 else [])
    return Ld.finish(b, D, 'farm')
