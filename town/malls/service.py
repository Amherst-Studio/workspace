"""The backs: docks with levellers, trailers and guide lines, compactors, bales, pallets, enclosures, transformers and meters behind bollards, break corners, ladders and lamps."""
from kit import *; from fill import Along, side_walls, back, rest, refuse
YARDS = [(FARMS, 'Mountain Farms service yard'), (MALL, 'Hampshire Mall service yard'), (DEPOT, 'Home Depot yard'), (MARKET, 'Supermarket yard')]
def dock(P, d, truck):
    B = BUILD[d['b']]; x, y, h = d['x'], d['y'], d['h']; T = meta('trailer_box'); R = P.R; gap = 1.08 if B.protected else .36; q = lambda u, v: turn(x, y, h, u, v)
    if not B.protected: P.put('dock_pad', x, y, h, .5, onwall=B.id, clear=False, tight=-.9)
    free = next((v for v in np.arange(1, 24, .5) if int(kind(*q(0, v))) not in (PAVED, WALK)), 24)
    for s in (-1.75, 1.75): P.strip('paint_yellow', [q(s, .4), q(s, min(free - .4, 14))], .12, .0044, wear=R.uniform(.3, .6)); P.put('bollard_pipe', *q(s + math.copysign(.35, s), 1.25 if B.protected else .6), h, front=True)
    P.blot('stain_oil', *q(.3, min(free - 2, 9)), 1.1, .5); P.blot('asphalt_old', *q(0, 5), 2.2, .6, h, h=.0015)
    for g in (gap, .7, 1.1, 1.6, 2.2, 2.9):                                      # as near to the door as the bumpers and hoods of the building let it
        for m in ('trailer_box', 'trailer_pup'):
            if truck and free > meta(m)['size'][1] + g and P.put(m, *q(0, g - meta(m)['lo'][1]), h + 180, front=True, turn_=.8, tight=-.02): return 1
    return 0
def scene(P, A, t, S, f=None):
    """A few things side by side along a wall."""
    n = 0; c = t
    for m in S:
        k = dict(accent=P.R.choice(('#2f5a43', '#35507a', '#6a3b2f', '#4b4a35', '#3f4d57'))) if 'dumpster' in m or m == 'game/wheeled_bin' else {}
        r = A.put(m, c + meta(m)['size'][0] / 2, turn_=3 if meta(m)['kind'] == 'large' or m in ('condensers', 'hvac_pad', 'transformer_pad') else 8, tries=(0, .6, 1.4, 2.4), **k)
        if r is not None: n += 1; c = r + meta(m)['size'][0] / 2 + P.R.uniform(.35, .9)
    return c if n else None
def fenced(P, A, t, S, w=7.4, d=4.9):
    """A chain-link pen against the wall with something in it: gas and electric gear, bales, bottles."""
    n0 = P.here(); a, b, c, e = A.at(t, .5 + A.off), A.at(t, d + A.off), A.at(t + w, d + A.off), A.at(t + w, .5 + A.off)
    if any(int(kind(*q)) != PAVED for q in (a, b, c, e)) or P.solid.hit(Polygon([a, b, c, e])) or P.zone.hit(Polygon([a, b, c, e])): return None
    scene(P, A, t + .6, S); P.line('fence_link', *a, *b, side=0 if A.rt > 0 else 180); P.line('fence_link', *b, *c, side=180 if A.rt > 0 else 0, skip=(1,)); P.put('gate_link', *A.at(t + w / 2, d + A.off + .1), A.o, tight=-.2, clear=False); P.line('fence_link', *c, *e, side=0 if A.rt > 0 else 180); return t + w
SCENES = [('pallets', 'pallets', 'pallets_lean'), ('bales', 'cardboard'), ('dumpster', 'dumpster_open', 'trash_bags'), ('compactor',), ('milk_crates', 'bread_trays', 'hand_truck'), ('transformer_pad', 'bollard_pipe', 'bollard_pipe'), ('picnic_table', 'ash_urn', 'chairs_stacked'), ('hvac_pad', 'bollard_pipe'), ('bales', 'bales'), ('grease_bin', 'grease_drum', 'mop_bucket'), ('soil_pallets', 'pallets'), ('dumpster', 'corral_block'),
          ('pallets', 'game/crate', 'game/crate', 'cart'), ('cart_row', 'cart', 'oddments'), ('salt_bin', 'grease_drum'), ('smoke_corner', 'bench_slab', 'ash_urn')]
def yards(P):
    for i, name in YARDS:
        B = B_(i); P.begin(f'service {i}'); R = P.R; g = LOTS[name]['g'].buffer(2); D = [d for d in doors(i, 'dock')]; n = 0; P.dressed.add(B.id)
        if i == MARKET: w = max((w for w in side_walls(B) if w[6] == 'back'), key=lambda w: w[5]); A = Along(P, B, w); D = [dict(b=B.id, x=A.at(t, 0)[0], y=A.at(t, 0)[1], h=w[4], w=3) for t in (w[5] * .3, w[5] * .3 + 4.4)]; [P.put('dock_door', d['x'], d['y'], d['h'], 1.1, onwall=B.id, clear=False) for d in D]
        tr = 0
        for k, d in enumerate(D): tr += dock(P, d, k % 3 != 1); P.keep([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-1.7, .1), (1.7, .1), (1.7, 7), (-1.7, 7))], 'a loading door')
        W = [w for w in side_walls(B, 2.5) if g.contains(Point(turn((w[0] + w[2]) / 2, (w[1] + w[3]) / 2, w[4], 0, 1.8)))]; bag = []; pens = 0
        for w in W:
            A = Along(P, B, w); t = 1.0
            if not B.protected:
                for c in np.arange(5, w[5], 14): A.wall('wall_lamp', c, 3.4)
                for c in np.arange(R.uniform(3, 9), w[5], 27): q = A.wall('kit/service_door', c); q is not None and (A.door(q), A.wall('conduit_run', q + 1.7), P.put('bollard_pipe', *A.at(q - 1.0, 1.1), w[4]))
                w[5] > 25 and A.wall('kit/ladder_cage', w[5] * .62, 0)
                for c in np.arange(1.2, w[5], 11): A.wall('kit/downspout_2st', c)
            while t < w[5] - 2:
                if w[5] - t > 12 and pens < 3 and R.random() < .16:
                    e = fenced(P, A, t, R.choice((('transformer_pad', 'hvac_pad'), ('bales', 'pallets'), ('propane_cage', 'grease_drum', 'pallets')))); 
                    if e: pens += 1; t = e + 2; continue
                if not bag: bag = SCENES[:]; R.shuffle(bag)
                e = scene(P, A, t, bag.pop()); n += e is not None; t = (e or t + 2.5) + R.uniform(1.5, 6.5)
                if e and R.random() < .4: P.blot(R.choice(('stain_grease', 'stain_rust', 'stain_oil')), *A.at(t - 4, 3.2), R.uniform(.6, 1.4), .6)
        # the outer rim of the yard: things stand against the curb, the lane between stays open
        if i in (FARMS, MALL):
            for p in polys(LOTS[name]['g']):
                for l in [l for l in merged(p.exterior.intersection(LAWN.buffer(.15))) if l.length > 9]:
                    P.curb(list(l.simplify(.05).coords), .12, .15, 'concrete_curb')
        if i == MALL:                                                           # the wide yard in the east: staff along the lane, dropped trailers opposite the corner
            from small import trailer_rank; P.area('Hampshire Mall staff row', 'parking')
            trailer_rank(P, (-2550.6, 3809.6), (-2573, 3772.3), 9, (1, 4, 7), .8)
            for a, b in (((-2616, 3856.6), (-2574, 3828.4)), ((-2655, 3882.6), (-2627, 3863.9))): P.row(*turn(*a, 56, -1.2, 0), *turn(*b, 56, -1.2, 0), lot='Hampshire Mall staff row', park=.55, wear=.45, stops=False, reverse=False)
        print(f'yard {i}: {len(D)} docks, {tr} trailers, {n} scenes')
def run(P):
    yards(P)
    P.begin('small backs')
    for B in LOCAL:
        if CORE[0] < B.x < CORE[2] and CORE[1] < B.y < CORE[3] and B.poly.area > 60 and B.id not in P.dressed and B.id != 'ma-113552_901284':
            P.begin('back ' + B.id[-6:]); back(P, B); P.dressed.add(B.id)
    # a bin store for every small lot
    P.begin('bin stores'); R = P.R
    for n, L in LOTS.items():
        if L['use'] != 'small' or L['g'].area < 500: continue
        if any(i[0].startswith('dumpster') and L['g'].buffer(6).contains(Point(i[1], i[2])) for i in P.items): continue
        c = [x for x in along(max(polys(L['g']), key=lambda q: q.area).exterior, 3)]; R.shuffle(c)
        for x, y, h in c:
            o = h + 90 if L['g'].contains(Point(turn(x, y, h + 90, 0, 1))) else h - 90; at0 = P.here(); n0 = len(P.lost)
            if any(int(kind(*turn(x, y, o, u, -3.5))) != OPEN for u in (-2.4, 2.4)) or min(q.poly.distance(Point(x, y)) for q in LOCAL) < 6: continue
            if P.put('corral_board' if zlib.crc32(n.encode()) % 2 else 'corral_block', *turn(x, y, o, 0, -2.3), o, tight=0): P.put('dumpster', *turn(x, y, o, 0, -2.3), o, accent='#35507a', tight=-.05); P.rect('concrete', *turn(x, y, o, 0, -2.0), o, 4.8, 4.6, .004); break
            del P.lost[n0:]
