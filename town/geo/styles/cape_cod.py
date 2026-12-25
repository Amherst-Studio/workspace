"""Cape Cod: one and a half storeys under a steep side gable, eaves just above the windows, centred door,
gable dormers or a rear shed dormer, lower side wing or garage. Variants: Antique Cape (centre chimney, small-pane
sash, no dormers, rear ell) and Bungalow (broad eaves, low pitch, full front porch on tapered posts)."""
import math
import numpy as np
from shapely.geometry import Polygon, Point
from compile import ccw, parts, unit, yaw_of, roof
from mesh import Mesh

# muted paints, nothing brighter than old white
WHITE, CREAM = '#e4e2da', '#dcd5bf'
NEW = [(WHITE, 28), (CREAM, 8), ('#b9bcb8', 10), ('#8f9596', 10), ('#8798a0', 9), ('#5f7283', 6), ('#8f9b86', 7),
       ('#b4a68c', 6), ('#7d3a33', 6), ('#cdbb7e', 5)]
OLD = [(WHITE, 30), (CREAM, 8), ('#7d3a33', 22), ('#cdb675', 10), ('#8f9596', 8), ('#4f5d52', 5)]
SHINGLE = ['#8b857a', '#9a9284', '#7b6a57', '#a08a6c']                    # weathered to fresh cedar
ROOFS = ['#4a4a4c', '#4b4c52', '#504c49', '#47484d']                      # close to the dormer pieces' own roof


def pick(rng, t):
    return rng.choices([c for c, _ in t], [w for _, w in t])[0]


def extent(ring, d):
    u = np.array(ring) @ d
    return float(u.min()), float(u.max())


def roofable(ring, pitch, axis):
    """roofs.py falls back to a flat roof on awkward rings, which no cape has: square the ring up until it pitches."""
    k = {} if axis is None else dict(axis=(float(axis[0]), float(axis[1])))
    pitches = lambda r: roof(Mesh(), r, 'gable', 3.0, pitch, .22, **k)['kind_used'] != 'flat'
    if pitches(ring):
        return ring
    q = Polygon(ring)
    for tol in (.8, 1.4, 2.0):
        r = ccw(q.simplify(tol))
        if len(r) >= 4 and pitches(r):
            return r
    box = q.minimum_rotated_rectangle
    return ccw(box) if box.area < 1.45 * q.area else ccw(q.convex_hull)


def plan(b, rng):
    """-> (main ring, [(ring, outward, side wing?)..])"""
    narrow = max(4.0, min(6.8, 2 * b.half_width - .8))
    main, adds = b.split(narrow)
    out = [(r, away, abs(float(away @ b.along)) > .6) for r, away, w, d in adds]
    u0, u1 = extent(main, b.along)
    v0, v1 = extent(main, b.front_n)
    width, depth = u1 - u0, v1 - v0
    # one long bar is a house plus a garage or breezeway: cut it, the far part gets its own lower roof
    if width > 14.0 and Polygon(main).area > .7 * width * depth:
        side = rng.choice([-1, 1])
        keep = min(11.5, max(8.5, width * .6))
        cut = u0 + keep if side > 0 else u1 - keep

        def half(a, c):
            q = [b.along * a + b.front_n * (v0 - 1), b.along * c + b.front_n * (v0 - 1),
                 b.along * c + b.front_n * (v1 + 1), b.along * a + b.front_n * (v1 + 1)]
            g = parts(Polygon(main).intersection(Polygon(q).convex_hull), 4)
            return ccw(g[0]) if g else None

        left, right = half(u0 - 1, cut), half(cut, u1 + 1)
        if left and right:
            main, wing = (left, right) if side > 0 else (right, left)
            out.append((wing, b.along * side, True))
    return main, out


def design(b, rng):
    bungalow = b.style == 'Bungalow'
    antique = not bungalow and (b.style == 'Antique Cape' or (b.year is not None and b.year < 1860))
    b.found = round(rng.uniform(.6, .72) if bungalow else rng.uniform(.34, .48), 2)

    main_ring, adds = plan(b, rng)
    u0, u1 = extent(main_ring, b.along)
    v0, v1 = extent(main_ring, b.front_n)
    broadside = u1 - u0 >= .85 * (v1 - v0)                 # ridge parallel to the street
    half = max(2.5, min(u1 - u0, v1 - v0) / 2)

    eave = b.found + (2.95 if bungalow else 2.6)
    lo, hi = (27, 36) if bungalow else (38, 45)
    pitch = rng.uniform(30, 35) if bungalow else rng.uniform(40, 43)
    if b.height:
        pitch = math.degrees(math.atan(max(.1, b.height - eave) / half))
    pitch = min(hi, max(lo, pitch))
    pitch = max(lo - 4, min(pitch, math.degrees(math.atan(4.8 / half))))   # a deep plan must not grow a barn roof

    # ---- walls and finish ----
    shingled = rng.random() < (.55 if bungalow else .25)
    wall = ('wall_shingle', rng.choice(SHINGLE)) if shingled else ('clapboard', pick(rng, OLD if antique else NEW))
    if antique:
        win = rng.choice(['win_dh_12x12', 'win_dh_12x12', 'win_dh_6x6'])
    elif bungalow:
        win = rng.choice(['win_dh_6x1', 'win_dh_6x1', 'win_dh_1x1'])
    else:
        win = rng.choice(['win_dh_6x6', 'win_dh_6x6', 'win_dh_6x6', 'win_dh_6x1', 'win_dh_2x2'])
    walls = dict(window=win, bay=rng.uniform(2.9, 3.5), margin=.7, corner_boards=.14, rhythm='even', shutters=False,
                 blank=.2)
    front = dict(rhythm='symmetric', bay=rng.uniform(2.3, 2.8), margin=.55,
                 shutters=not bungalow and rng.random() < (.2 if antique else .6), blank=0)
    if bungalow:
        front.update(window=rng.choice(['win_dh_pair', win]), bay=rng.uniform(2.8, 3.4))

    def mass(ring, e, p, axis, over, rules_front=front):
        ring = roofable(ring, p, axis)
        m = b.mass(ring, 1, 'gable', p, (p, p), walls=walls, front=rules_front, eave=e, overhang=over, sill=.7)
        if axis is not None:
            m['roof']['axis'] = (float(axis[0]), float(axis[1]))
        return m

    over = rng.uniform(.45, .55) if bungalow else .22       # capes have hardly any eave
    main = mass(main_ring, eave, pitch, b.along if broadside else None, over)
    masses, garage = [main], None

    # the side wing changes material where a builder would: painted clapboard on a shingled house and vice versa
    wing_wall = wall
    if rng.random() < .3:
        wing_wall = ('wall_shingle', rng.choice(SHINGLE[:2])) if wall[0] == 'clapboard' else ('clapboard', WHITE)
    for ring, away, side in adds:
        area = Polygon(ring).area
        x0, x1 = extent(ring, b.along)
        y0, y1 = extent(ring, b.front_n)
        w = (y1 - y0) if side else (x1 - x0)                # span across its own ridge
        e = b.found + 2.45
        if area >= 14 and w >= 3.2:
            ridge_main = eave + half * math.tan(math.radians(pitch))
            p = min(pitch - 6, 34, math.degrees(math.atan(min(2.4, max(.6, ridge_main - .8 - e)) / (w / 2))))
            a = mass(ring, e, max(16, p), away, .22)
        else:
            a = b.mass(ring, 1, 'shed', 18, walls=walls, front=front, eave=eave - .4, overhang=.18, frieze=False)
            a['roof'].update(back=(float(away[0]), float(away[1])), max_rise=.35)
        a['walls'].update(slot=wing_wall[0], color=wing_wall[1], corner_boards=.11)
        a['front'] = dict(a['front'], shutters=False, rhythm='even')
        if side and garage is None and not antique and x1 - x0 >= 3.3 and area >= 20:
            a['garage_wing'] = True
            garage = {'doors': 2 if x1 - x0 >= 6.3 else 1}
        masses.append(a)

    # ---- roof furniture ----
    scheme = rng.choice([0, 1, 1, 3, 4, 5, 7, 9])
    dormers, extra = None, []
    if bungalow:
        if rng.random() < .55:
            dormers = dict(kit=rng.choice(['dormer_shed', 'dormer_hip']), count=1)
    elif not antique:
        r = rng.random()
        if r < .6 or (b.year or 0) > 1975 and r < .75:
            dormers = dict(kit='dormer_gable', count=3 if u1 - u0 > 10.8 and rng.random() < .35 else 2)
        # shed dormer across the back: always the alternative to front dormers, sometimes as well
        if broadside and (dormers is None and r < .9 or dormers and rng.random() < .3):
            _, p0, p1 = b.rear_edge(main_ring)
            L = float(np.linalg.norm(p1 - p0))
            d = unit(p1 - p0)
            n = np.array([d[1], -d[0]])
            mid = (p0 + p1) / 2
            clear = not any(Polygon(r_).distance(Point(*(mid + n * .3))) < 2.2 for r_, *_ in adds)
            if L >= 6.5 and clear:
                sx = min(1.55, (L - 2.0) / 3.86)
                q = mid - n * .7
                z = eave + .7 * math.tan(math.radians(pitch)) + .08
                extra.append(['dormer_shed', round(float(q[0]), 3), round(float(q[1]), 3), round(z, 3),
                              round(yaw_of(n), 5), round(sx, 3), 1.0])

    if antique:
        chimneys = [dict(kit='chimney_wide', at=.5)]
    else:
        chimneys = [dict(kit='chimney_brick', at=rng.choice([.05, .95, .5, .42]))]
        if bungalow:
            chimneys = [dict(kit='chimney_brick', at=rng.choice([.3, .72]), side=.25)]

    porch = dict(post='column_battered' if bungalow else 'post_square', rail='rail_straight' if bungalow else None, pitch=12)
    if bungalow:
        porch['add'] = (min(9.0, (u1 - u0) * rng.uniform(.75, 1.0)), 2.2)

    return dict(
        scheme=scheme, masses=masses, wall=wall,
        roof=('roof_asphalt', rng.choice(ROOFS)),
        foundation=('stone', '#7f7a70') if antique or bungalow and (b.year or 2000) < 1925 else ('concrete', '#8f8b83'),
        door=rng.choice(['door_panel', 'door_panel', 'door_sidelights' if not antique else 'door_panel',
                         'door_half_glass' if bungalow else 'door_panel']),
        door_at=.5, back_door='door_half_glass', garage=garage, porch=porch,
        stoop='steps_stone_3' if not bungalow else 'steps_wood_3',
        chimneys=chimneys, dormers=dormers, pieces=extra,
        extras=[dict(kit='electric_meter', edge='side', near=.15), dict(kit='bulkhead_door', edge='back', near=.8),
                dict(kit='oil_fill' if antique else 'ac_condenser', edge='back', near=.2),
                dict(kit='hose_bib', edge='front', z=.3, near=.9)],
    )
