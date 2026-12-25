"""Clean ground shapes from the network: walks by surface, plazas, lots, door pads, what becomes lawn.   from shape import SH"""
from net import *
N = network()
def capsule(a, b, w): return LineString([a, b]).buffer(w / 2, quad_segs=6)
def tidy(g, least=5.):
    """No holes or slivers too small to be a bed or a lawn."""
    out = []
    for p in parts(g):
        if p.area < 2.5: continue
        out.append(Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > least and not Polygon(r).buffer(-.45).is_empty]))
    return unary_union(out)
def make():
    S = {}; by = {k: [] for k in ('concrete', 'asphalt', 'gravel')}
    for (a, b), k in N.e.items():
        p, q = N.p[a], N.p[b]; w = WIDE[k['cls']]
        by[k['mat']].append(capsule(p, q, w))
    for a, b in N.cross: by['concrete'] += parts(capsule(N.p[a], N.p[b], 2.6))
    pads = []
    for d in N.doors:
        w = max(2.4, min(7, d['w'] + 1.6)) if d['main'] else 1.8; deep = 2.6 if d['main'] else 1.6
        if d['walk']: pads.append(Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w / 2, -.3), (w / 2, -.3), (w / 2, deep), (-w / 2, deep))]))
    pad = unary_union(pads); paved = {k: unary_union(v) for k, v in by.items()}; allw = unary_union(list(paved.values()) + [pad]); lot = unary_union(LOTS); drive = unary_union(DRIVES)
    # closing rounds the inner corners of junctions and takes out strips of grass too thin to mow, also against streets, walls and lots
    solid = unary_union([allw, PLAZAS, lot, drive, STREETS]); full = solid.buffer(1.1, quad_segs=6).buffer(-1.1, quad_segs=6); walls = unary_union([allw, BUILT]).buffer(.45).buffer(-.45)
    fill = unary_union([full, walls]).difference(unary_union([STREETS, lot, BUILT, drive.difference(allw)])).buffer(-.12).buffer(.12)
    whole = tidy(fill.difference(PLAZAS)).difference(POND.buffer(.6)); asph = paved['asphalt'].buffer(.8).difference(paved['concrete'].buffer(.02)).difference(pad); grav = paved['gravel'].buffer(.5).difference(unary_union([paved['concrete'], paved['asphalt']]))
    brick = pad.difference(BUILT).buffer(0).intersection(whole.buffer(.1)); s = {'gravel': whole.intersection(grav)}; s['asphalt'] = whole.intersection(asph).difference(grav); rest = whole.difference(unary_union([grav, asph])); s['brick'] = rest.intersection(brick); s['concrete'] = rest.difference(brick)
    for k in s: s[k] = unary_union([p for p in parts(s[k].buffer(-.05).buffer(.05)) if p.area > .8]).simplify(.03)
    S['walk'] = s; S['plaza'] = PLAZAS.difference(STREETS.buffer(.02)).simplify(.05); S['lot'] = lot; S['drive'] = drive.difference(unary_union([*s.values(), S['plaza']])).buffer(-.05).buffer(.05); LB = [LIBRARY.centroid.buffer(1)];  S['all'] = unary_union([*s.values(), S['plaza'], lot, S['drive']]); S['foot'] = unary_union([*s.values(), S['plaza']]).buffer(.03).buffer(-.03)
    old = np.isin(KIND, (PAVED, WALK)) & ~raster(unary_union([S['all'], STREETS]).buffer(.25)); S['lawn'] = region(ND.binary_opening(old, iterations=1), smooth=.7, tol=.3, least=3); return S
SH = cached('shape', make)
if __name__ == '__main__':
    os.path.exists(D + '/out/cache/shape.pkl') and os.remove(D + '/out/cache/shape.pkl'); SH = cached('shape', make)
    print({k: (len(parts(v)), round(v.area)) for k, v in SH['walk'].items()}, 'plaza', round(SH['plaza'].area), 'lots', round(SH['lot'].area), 'to lawn', len(SH['lawn']), round(sum(p.area for p in SH['lawn'])))
