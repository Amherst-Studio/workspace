"""Can a 4.8 x 1.9 m car get into a bay? A search over positions 0.25 m apart and 32 headings, driving forwards and backwards on the 5.2 m turning circle of an ordinary car
(rear axle), from the middle of a street, with every other bay taken. The body is four discs of 1.08 m; the bumpers may hang 0.4 m over a verge or a walk."""
from dt import *
def raster(x0, y0, x1, y1, s, shapes):
    from PIL import Image, ImageDraw
    im = Image.new('L', (int(round((x1 - x0) / s)), int(round((y1 - y0) / s)))); dr = ImageDraw.Draw(im)
    for g in shapes: dr.polygon([((a - x0) / s - .5, (b - y0) / s - .5) for a, b in g.exterior.coords], fill=1)
    return np.asarray(im, bool)
def bay_poly(b, l=None, w=None): return Polygon([turn(b['x'], b['y'], b['heading'], u * (w or b['width']) / 2, v * (l or b['length']) / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
# ---- the car
RAD, NH, S = 5.2, 32, .25; STEP = RAD * 2 * math.pi / NH; DISC = (-.4, .8, 2.0, 3.2); REAR = 1.4                  # REAR: rear axle to the middle of the car
def moves():
    out = []
    for h in range(NH):
        a = 2 * math.pi * h / NH; L = []
        for d in (1, -1):
            for t in (-1, 0, 1):
                if t == 0: dx, dy = math.sin(a) * STEP * d, -math.cos(a) * STEP * d; h2 = h
                else: b = a + t * d * 2 * math.pi / NH; dx = t * RAD * (math.cos(a) - math.cos(b)); dy = t * RAD * (math.sin(a) - math.sin(b)); h2 = (h + t * d) % NH; 
                L.append((h2, round(dx / S), round(dy / S)))
        out.append(L)
    return out
MV = np.array(moves())
def free_states(x0, y0, nx, ny, solids, cars):
    f = 2; X, Y = np.meshgrid(x0 + (np.arange(nx * f) + .5) * S / f, y0 + (np.arange(ny * f) + .5) * S / f); k = dkind(X, Y); ok = np.isin(k, (STREET, PAVED)); hard = (k == BUILDING) | raster(x0, y0, x0 + nx * S, y0 + ny * S, S / f, solids + cars)
    soft = ND.binary_erosion(np.pad(~ok & ~hard, 3, 'edge'), iterations=3)[3:-3, 3:-3]                        # a bumper may hang 0.4 m over a verge
    d = ND.distance_transform_edt(~(hard | soft)) * S / f; F = np.zeros((NH, ny, nx), bool); cx = x0 + np.arange(nx) * S; cy = y0 + np.arange(ny) * S
    for h in range(NH):
        a = 2 * math.pi * h / NH; m = np.ones((ny, nx), bool)
        for o in DISC:
            i = np.round((cx + math.sin(a) * o - x0) / S * f - .5).astype(int); j = np.round((cy - math.cos(a) * o - y0) / S * f - .5).astype(int); good = (i >= 0) & (i < nx * f); gj = (j >= 0) & (j < ny * f); m &= d[np.clip(j, 0, ny * f - 1)][:, np.clip(i, 0, nx * f - 1)] > 1.08; m[:, ~good] = False; m[~gj] = False
        F[h] = m
    return F
def spread(F, seen, front, stop=None):
    NH_, ny, nx = F.shape; f = front
    while len(f[0]):
        h, j, i = f; A = []
        for m in range(6):
            h2, dx, dy = MV[h, m, 0], MV[h, m, 1], MV[h, m, 2]; i2, j2 = i + dx, j + dy; g = (i2 >= 0) & (i2 < nx) & (j2 >= 0) & (j2 < ny); h2, j2, i2 = h2[g], j2[g], i2[g]; g = F[h2, j2, i2] & ~seen[h2, j2, i2]; h2, j2, i2 = h2[g], j2[g], i2[g]; seen[h2, j2, i2] = True; A.append((h2, j2, i2))
        f = tuple(np.concatenate([a[c] for a in A]) for c in range(3)); q = np.unique(np.ravel_multi_index(f, F.shape)) if len(f[0]) else f[0]; f = np.unravel_index(q, F.shape) if len(q) else ((), (), ())
        if stop is not None and len(f[0]) and stop[f].any(): return True
    return False
def lot(BY, group, solids, M=26):
    """The bays of the group (indices into BY) that cannot be reached, with the reason. solids: polygons."""
    BPOLY = [bay_poly(b) for b in BY]; tree = shapely.STRtree(solids); P = [BPOLY[b] for b in group]; b = shapely.union_all(P).bounds; x0, y0 = math.floor(b[0] - M), math.floor(b[1] - M); nx, ny = int((math.ceil(b[2] + M) - x0) / S), int((math.ceil(b[3] + M) - y0) / S); area = box(x0, y0, x0 + nx * S, y0 + ny * S)
    sol = [solids[q] for q in tree.query(area)]; near = [k for k, g in enumerate(BPOLY) if g.intersects(area)]; car = {k: bay_poly(BY[k], 4.6, 1.82) for k in near}
    F = free_states(x0, y0, nx, ny, sol, list(car.values())); cx, cy = np.meshgrid(x0 + np.arange(nx) * S, y0 + np.arange(ny) * S); st = kind(cx, cy) == STREET; seen = F & st[None]
    # start from cars that stand wholly in the street and could drive along it
    for h in range(NH): a = 2 * math.pi * h / NH; seen[h] &= (kind(cx + math.sin(a) * 2.6, cy - math.cos(a) * 2.6) == STREET)
    spread(F, seen, np.nonzero(seen)); out = []; w = 13
    for k in group:
        b_ = BY[k]; i0, j0 = max(0, int((b_['x'] - w - x0) / S)), max(0, int((b_['y'] - w - y0) / S)); n = int(2 * w / S); n1, n2 = min(n, nx - i0), min(n, ny - j0); xx, yy = x0 + i0 * S, y0 + j0 * S; win = box(xx, yy, xx + n1 * S, yy + n2 * S)
        G_ = free_states(xx, yy, n1, n2, [g for g in sol if g.intersects(win)], [c for q, c in car.items() if q != k and c.intersects(win)]); goal = seen[:, j0:j0 + n2, i0:i0 + n1]; sn = np.zeros_like(G_)
        for flip in ((0, 180) if b_['kind'] != 'parallel' else (0,)):
            h = round((b_['heading'] + flip) % 360 / 360 * NH) % NH
            for dh in (0, 1, -1):
                for v in (-.3, 0, .25): rx, ry = turn(b_['x'], b_['y'], b_['heading'] + flip, 0, v - REAR); i, j = round((rx - xx) / S), round((ry - yy) / S); hh = (h + dh) % NH; sn[hh, j - 1:j + 2, i - 1:i + 2] |= G_[hh, j - 1:j + 2, i - 1:i + 2]
        if not sn.any(): out.append((k, 'the car does not fit')); continue
        if (sn & goal).any() or spread(G_, sn, np.nonzero(sn), goal): continue
        out.append((k, 'no way in or out'))
    far = [k for k, w in out if w != 'the car does not fit']                    # the street may lie further off: look again in a wider window
    return out if not far or M > 60 else [o for o in out if o[0] not in far] + lot(BY, far, solids, 78)
