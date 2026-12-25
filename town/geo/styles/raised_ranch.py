"""Raised ranch: low gable, two levels, projecting split entry at mid height, brick (or second siding) lower front
with the garage under. The lower front is drawn here (compile leaves it blank); split_level.py reuses the helpers."""
import math
import numpy as np
from shapely.geometry import Polygon, Point
import detail
import pavement
import period
import terrain
from compile import colour, edges, ccw

GLASS = '#26313a'
ROOFS = ['#4a4a4c', '#515257', '#5c5248', '#6b625a', '#55483f']
SIDING = ['#e4e2da', '#d8d2bf', '#c3c6c4', '#9aa0a2', '#8b9ea8', '#9aa893', '#b3a288', '#cdbf9c', '#7f4a40', '#8a7a66']


def free_front(b, ring, others=()):
    """Longest uncovered stretch of a street facing edge -> (p0, p1) or None."""
    polys = [Polygon(r) for r in others]
    best = None
    for i, a, c, L, n in edges(ring):
        if n @ b.front_n < .8:
            continue
        d = (c - a) / L
        start = None
        for k in range(int(L / .2) + 1):
            u = min(L, k * .2 + .01)
            hit = any(p.contains(Point(*(a + d * u + n * o))) for p in polys for o in (.15, 1.0))
            if not hit:
                start = u if start is None else start
                if best is None or u - start > best[0]:
                    best = (u - start, a + d * start, a + d * u)
            else:
                start = None
    return (best[1], best[2]) if best and best[0] > 2.5 else None


class Front:
    """Coordinates on a wall: u along, z up, o proud of it."""
    def __init__(s, p0, p1):
        s.p0 = np.array(p0, float)
        d = np.array(p1, float) - s.p0
        s.L = float(np.linalg.norm(d))
        s.d = d / s.L
        s.n = np.array([s.d[1], -s.d[0]])
        s.yaw = round(math.atan2(s.d[1], s.d[0]), 5)

    def pt(s, u, z, o=0.):
        x, y = s.p0 + s.d * u + s.n * o
        return (float(x), float(y), float(z))

    def quad(s, m, u0, u1, z0, z1, o, slot, col):
        if u1 - u0 > .005 and z1 - z0 > .005:
            m.poly([s.pt(u0, z0, o), s.pt(u1, z0, o), s.pt(u1, z1, o), s.pt(u0, z1, o)], slot, col)

    def slab(s, m, u0, u1, z0, z1, o0, o1, slot, col):
        """A box standing from o0 to o1 off the wall (no back or bottom)."""
        s.quad(m, u0, u1, z0, z1, o1, slot, col)
        m.poly([s.pt(u0, z1, o1), s.pt(u1, z1, o1), s.pt(u1, z1, o0), s.pt(u0, z1, o0)], slot, col)
        m.poly([s.pt(u0, z0, o0), s.pt(u0, z0, o1), s.pt(u0, z1, o1), s.pt(u0, z1, o0)], slot, col)
        m.poly([s.pt(u1, z0, o1), s.pt(u1, z0, o0), s.pt(u1, z1, o0), s.pt(u1, z1, o1)], slot, col)

    def piece(s, name, u, z, o, sx=1.0, sz=1.0):
        x, y, _ = s.pt(u, z, o)
        return [name, round(x, 3), round(y, 3), round(float(z), 3), s.yaw, round(sx, 3), round(sz, 3)]


def lower_front(F, u0, u1, z0, z1, finish, garage, pieces, ground=None, door=None):
    """Veneer from z0 to z1 between u0 and u1 with a garage door or two small windows. -> draw(m, lod)
    door: period.garage_door(..), the look of the garage door"""
    W = u1 - u0
    holes = []                                   # (a, b, bottom, top, kind)
    if garage and W >= 2.6:
        two = W >= 5.6
        w = 4.9 if two else min(2.45, W - .3)
        c = (u0 + u1) / 2
        top = min(z1 - .12, 2.15)
        low = min(ground(*F.pt(u, 0, .3)[:2]) for u in (c - w / 2, c, c + w / 2)) if ground else 0
        sill = round(max(-1.35, low + .12), 3) if .05 - low > .22 else .05       # down to the drive on a slope
        high = max(ground(*F.pt(c + w * t / 4, 0, o)[:2]) for t in range(-2, 3) for o in (.05, .35)) if ground else 0
        if high > sill + .25:                                                     # uphill: no garage door in the earth
            garage = False
    if garage and W >= 2.6:
        holes.append((c - w / 2, c + w / 2, z0 if sill == .05 else sill, top + sill - .05, 'garage'))
    elif W >= 1.6 and not (garage and W >= 2.6):
        n = 2 if W >= 3.4 else 1
        for i in range(n):
            c = u0 + W * (i + .5) / n
            w, h = 1.25, .8
            zs = z1 - h - .42
            if ground and max(ground(*F.pt(c + w * t / 4, 0, o)[:2]) for t in range(-2, 3) for o in (.05, .35)) > zs - .1:
                continue                                                          # never a window in the earth
            holes.append((c - w / 2, c + w / 2, zs, zs + h, 'window'))
            pieces.append(F.piece('win_slider', c, zs, .03, w / 1.5, h / 1.05))

    def draw(m, lod):
        u = u0
        for a, b, lo, hi, kind in holes:
            F.quad(m, u, a, z0, z1, .03, *finish)
            if lo > z0:
                F.quad(m, a, b, z0, lo, .03, *finish)
            F.quad(m, a, b, hi, z1, .03, *finish)
            if not lod and kind == 'window':
                F.quad(m, a - .08, b + .08, lo - .08, hi + .09, .038, 'paint', 'trim')
            F.quad(m, a, b, lo, hi, .044, 'glass' if kind == 'window' else 'paint',
                   GLASS if kind == 'window' else door['color'] if door else 'sash')
            if kind == 'garage' and not lod and door:
                detail.garage_door(m, F, a, b, lo, hi, .044, door)
            u = b
        F.quad(m, u, u1, z0, z1, .03, *finish)
        if not lod:                              # floor-line board where the material changes
            F.slab(m, u0, u1, z1, z1 + .16, 0, .065, 'paint', 'trim')
    return draw


def design(b, rng):
    b.found = .15
    main_ring, adds = b.split()
    stories_h = (2.15, 2.4, 2.6)
    wall = rng.choice(SIDING)
    brick = rng.random() < .65
    low = ('brick', rng.choice(['#8a5344', '#7e4c40', '#96644f'])) if brick else \
        ('wall_shingle' if rng.random() < .5 else 'board_batten', rng.choice(['#6b625a', '#77705f', '#5f6b70']))
    win = rng.choice(['win_dh_6x6', 'win_dh_2x2', 'win_dh_1x1', 'win_slider'])
    walls = dict(window=win, bay=rng.uniform(2.8, 3.4), margin=.55, corner_boards=.11, rhythm='even', blank=.15)
    front = dict(window=rng.choice([win, 'win_dh_pair', 'win_picture_flank']), bay=rng.uniform(2.9, 3.6),
                 ground='blank', shutters=rng.random() < .35)
    # two levels always show: the eave never drops below 4.4 m whatever the surveyed height says
    eave = min(max((b.height or 6.2) - 1.45, b.found + 4.45), b.found + 4.75)
    pitch = float(np.clip(np.degrees(np.arctan(max(.1, (b.height or 6.2) - eave) / b.half_width)), 18, 28))
    main = b.mass(main_ring, 2, 'gable', pitch, storey=stories_h, walls=walls, front=front,
                  eave=eave, overhang=rng.uniform(.35, .5))
    h0 = 2.15
    main['floors'] = [dict(h=h0, sill=.95, use='living'), dict(h=eave - b.found - h0, sill=.75, use='living')]
    main['half'] = h0                            # two half-sunk levels, whatever the wall height
    masses = [main]
    garage_wing = b.garage_wing()
    for ring, away, w, d in adds:
        is_g = garage_wing is not None and ring == garage_wing[0]
        a = b.mass(ring, 1, 'gable' if is_g else 'shed', 22 if is_g else 14, (14, 30), walls=walls,
                   eave=min(b.found + 2.55, eave - .5), overhang=.25, frieze=False)
        if is_g:
            a['roof']['axis'] = tuple(away)
        else:
            a['roof'].update(back=tuple(away), max_rise=.45)
        a['garage_wing'] = is_g
        masses.append(a)

    pieces, draws = [], []
    door = period.garage_door(b.look, wall)
    ground = terrain.around(b.rec['origin'], b.rec['ring'])
    span = free_front(b, main_ring, [r for r, *_ in adds])
    if span:
        F = Front(*span)
        z_floor = b.found + h0
        if F.L >= 6.4:
            half = 1.2
            c = F.L / 2 + rng.choice([-.35, 0, .35]) * (1 if F.L > 9 else 0)
            face = .45
            ring = ccw(Polygon([F.pt(c - half, 0, face)[:2], F.pt(c + half, 0, face)[:2],
                                F.pt(c + half, 0, -.15)[:2], F.pt(c - half, 0, -.15)[:2]]))
            bump = b.mass(ring, 1, 'gable', 28, (20, 34), eave=eave - .04, overhang=.3, frieze=False,
                          walls=dict(window=None, corner_boards=.1, ground='blank', margin=.2),
                          front=dict(window=None, ground='blank'))
            bump['floors'] = [dict(h=eave - .04 - b.found, use='blank')]
            bump['roof']['axis'] = (float(F.n[0]), float(F.n[1]))
            masses.append(bump)
            zd = .9                                                     # landing half way between the two levels
            sw = .5 if rng.random() < .6 else 0.
            pieces.append(F.piece('door_sidelights' if sw else 'door_half_glass', c, zd, face))
            wz = min(eave - .75, zd + 2.55)
            pieces.append(F.piece('win_awning_low', c, wz, face, 1.3, 1.2))
            left = rng.random() < .5
            garage = garage_wing is None
            built = [Polygon(r) for r in b.porches + b.decks] + list(b.stairs)
            free = lambda u0, u1: not any(q.distance(Point(*F.pt(u0 + (u1 - u0) * t, 0, .8)[:2])) < .5
                                          for q in built for t in (.2, .5, .8))
            sides = free(.02, c - half), free(c + half, F.L - .02)      # no garage behind a deck or a flight of steps
            left = left if sides[0] == sides[1] else sides[0]
            garage = garage and any(sides)
            draws.append(lower_front(F, .02, c - half, b.found, z_floor, low, garage and left, pieces, ground, door))
            draws.append(lower_front(F, c + half, F.L - .02, b.found, z_floor, low, garage and not left, pieces, ground, door))
            def entry(m, lod, F=F, c=c, zd=zd, face=face, wz=wz, sw=sw):
                hw = .46 + sw * .72
                F.quad(m, c - hw - .09, c + hw + .09, zd, zd + 2.15, face + .008, 'paint', 'trim')
                F.quad(m, c - .46, c + .46, zd, zd + 2.04, face + .016, 'paint', 'door')
                if sw:
                    for s in (-1, 1):
                        F.quad(m, c + s * .65 - .13, c + s * .65 + .13, zd + .15, zd + 2.0, face + .016, 'glass', GLASS)
                F.quad(m, c - .66, c + .66, wz - .08, wz + .62, face + .008, 'paint', 'trim')
                F.quad(m, c - .58, c + .58, wz, wz + .54, face + .016, 'glass', GLASS)
                base = min(-.3, b.site.low([F.pt(c + k, 0, face + 1.05)[:2] for k in (-1.0, 1.0)]) - .2)
                F.slab(m, c - 1.0, c + 1.0, base, zd, face, face + 1.05, 'wood', '#8d877c')
                if not lod:                                           # flight from the landing to the yard
                    x, y, _ = F.pt(c, 0, face + 1.05)
                    b.site.access(m, pieces, (x, y), F.n, zd, 'wood')
                if not lod:
                    for s in (-.96, .96):                                # landing posts and hand rail
                        for o in (face + .08, face + .98):
                            F.slab(m, c + s - .035, c + s + .035, zd, zd + .92, o - .035, o + .035, 'paint', 'trim')
                        F.slab(m, c + s - .03, c + s + .03, zd + .86, zd + .93, face + .11, face + .95, 'paint', 'trim')
            draws.append(entry)
        else:
            draws.append(lower_front(F, .02, F.L - .02, b.found, z_floor, low, False, pieces, ground))

    def shell(m, lod):
        for f in draws:
            f(m, lod)

    return dict(
        scheme=rng.choice([0, 1, 2, 3, 4, 6, 9]), masses=masses, wall=('clapboard', wall),
        roof=('roof_asphalt', rng.choice(ROOFS)), door=None, back_door='door_patio' if rng.random() < .6 else None,
        garage={'doors': 2 if b.area > 230 else 1} if garage_wing else None,
        porch=dict(post='post_square', rail=None, pitch=10), stoop=None, shell=shell, pieces=pieces,
        chimneys=[dict(kit=rng.choice(['chimney_brick', 'chimney_metal']), at=rng.choice([.2, .8]))]
        if rng.random() < .7 else [],
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='ac_condenser', edge='back', near=.3)],
    )
