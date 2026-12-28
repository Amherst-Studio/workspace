"""The north end: service station corner, the long shop row and the slot behind it."""
from fill import *
def build(P):
    p = P.put; P.area('Slot between the shop rows', 'alley')
    A = wall(P, 'toa-9865', 0); n = A.L
    for t, m in ((4, 'condensers'), (9, 'pallets'), (11, 'milk_crates'), (16, 'dumpster_small'), (18.6, 'cardboard'), (24, 'gas_rack'), (29, 'condensers'), (34, 'bread_trays'), (36, 'smoke_corner'), (43, 'meter_rack'), (47, 'oddments'), (53, 'pallets_lean')):
        if t < n: A.put(m, t, turn_=3, **({'accent': '#6a3b2f'} if m == 'dumpster_small' else {}))
    p('air_pump', -390.4, 1339.6, 200) or p('air_pump', -346.0, 1338.0, 180); G_ = wall(P, 'toa-9868', 90); G_.put('propane_cage', 3); G_.put('tyres', 6); G_.put('tyres', 8); G_.put('grease_drum', 10.4); G_.put('oddments', 12.6); G_.put('bollard_pipe', 1.4)
    g = box(-336, 1300, -290, 1325).difference(shapely.union_all([BUILD[i].poly.buffer(.35) for i in ('toa-9881', 'toa-9865')])); g = [q for q in getattr(g, 'geoms', [g]) if q.contains(Point(-315, 1311.5)) or q.distance(Point(-315, 1311.5)) < 1]
    if g: q = g[0].intersection(box(-336, 1306, -290, 1318)).simplify(.1); P.poly('gravel', list(q.exterior.coords)[:-1], .001)          # trodden and driven on, no lawn grows here
    lot(P, -278, 1323, 'Lot behind the long shop row', 'staff', clip=(-334, 1311, -266, 1340), blue=(-292, 1322), bins=1)
    rest(P, (-409, 1280, -245, 1345))

def detail(P):
    # Flush brick edging along the measured retail frontage. Leave the
    # four-metre centre approach clear without assuming door positions.
    a, b = BUILD['toa-9922'].front
    h, length = heading(*a, *b), math.dist(a, b)
    for start, end in ((.5, length / 2 - 2), (length / 2 + 2, length - .5)):
        for mat, offset, width in (('brick', 2.6, .4), ('brick_dark', 2.35, .1)):
            P.rect(mat, *turn(*a, h, offset, (start + end) / 2), h, width, end - start, .002)
