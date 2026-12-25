"""Parts any car can use: wheels, letters, licence plate, lamps' bowls, wipers. Local frames, placed by the caller."""
from carkit import *
import letters
def text(s, h, slant=0., style='sans', space=1.):
    """Flat letters as (list of triangles in (a, b) metres, width). Baseline 0, starting at 0."""
    if '/' in s:                                                        # the lettering has no slash: draw one between the pieces
        a, b = s.split('/', 1); (P, w), (Q, v) = text(a, h, slant, style, space), text(b, h, slant, style, space); g = h * .55; sl = A([[(0, 0), (.14 * h, 0), (.50 * h, h)], [(0, 0), (.50 * h, h), (.36 * h, h)]]) + [w + .04 * h, 0]; return np.concatenate([P, sl, Q + [w + g, 0]]), w + g + v
    W, pos, _ = letters._layout(s, style); T = []
    for ch, at in pos:
        for t in letters.glyph(ch, style)[1]: T.append([((at * space + px + slant * pz) * h, pz * h) for px, pz in t])
    return A(T).reshape(-1, 3, 2), W * h * space
def put_text(car, part, slot, color, s, h, place, slant=0., center=True, raised=0., side=None, mirror=None, style='sans', space=1.):
    """place(ab)->(P, N): where a point of the lettering lies. raised>0 gives the letters sides."""
    n0 = len(getattr(car, 'ch', [])); T, W = text(s, h, slant, style, space); q = T.reshape(-1, 2) - ([W / 2, 0] if center else [0, 0]); P, N = place(q); t = np.arange(len(q)).reshape(-1, 3); f = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); w = (f * N[t[:, 0]]).sum(1) < 0; t[w] = t[w][:, ::-1]; car.add(part, slot, color, P + N * raised, N, t, None, mirror)
    if raised:                                                          # sides along edges used by one triangle only
        k = np.round(q * 2e5).astype(np.int64); E = {}
        for tri in np.arange(len(q)).reshape(-1, 3):
            for a, b in ((0, 1), (1, 2), (2, 0)): e = (tuple(k[tri[a]]), tuple(k[tri[b]])); r = e[::-1]; E.pop(r) if r in E else E.__setitem__(e, (tri[a], tri[b], tri))
        ms = []
        for a, b, tri in E.values(): c = P[tri].mean(0); m = (A([P[a], P[b], P[b] + N[b] * raised, P[a] + N[a] * raised]), A([(0, 1, 2), (0, 2, 3)])); ms.append(facing(m, lambda x, c=c: x - c))
        if ms: car.solid(part, slot, side or color, join(*ms), 20, mirror)
    if hasattr(car, 'freeze'): car.freeze(n0)
    return W
def ellipse_ring(w, h, r, at=(0, 0), n=28, m=6):
    """Flat ring in the x,z plane looking to +y: tube of radius r round an ellipse."""
    t = np.arange(n) * 2 * np.pi / n; c = np.stack([at[0] + w / 2 * np.cos(t), 0 * t, at[1] + h / 2 * np.sin(t)], 1); o = unit(np.stack([np.cos(t) / w, 0 * t, np.sin(t) / h], 1)); a = np.linspace(0, np.pi, m); return facing(grid(c[:, None] + r * (np.cos(a)[None, :, None] * o[:, None] + np.sin(a)[None, :, None] * A([0, 1, 0.])), close_u=True), [0, 1, 0])
def emblem(w, n=28, m=5):
    """Three chrome ovals, as the maker's badge has, looking to +y, centred."""
    h = w * .69; r = w * .034; return join(ellipse_ring(w, h, r, (0, 0), n, m), ellipse_ring(w * .62, h * .40, r * .9, (0, h * .235), max(14, n * 2 // 3), m), ellipse_ring(w * .27, h * .93, r * .9, (0, 0), max(14, n * 2 // 3), m))
def look(d, up=(0, 0, 1)):
    """Rotation that turns +y into d and keeps z as near to up as it can."""
    y = unit(A(d, float)); x = unit(np.cross(y, A(up, float))); return np.stack([x, y, np.cross(x, y)], 1)
PLATE = ['00-H14']                                                       # made up, in a form no state issues; names no state
def plate(car, part, at, d, slot='plate', frame=None, small=True):
    M = look(d); at = A(at, float); w, h = .305, .152; car.solid(part, slot, '#eceeec', move(rbox((w, h, .003), .012, n=3), at, M @ rot((1, 0, 0), -90)), 30); pl = lambda y=.0024: lambda q: (at + np.c_[-q[:, 0], np.full(len(q), y), q[:, 1]] @ M.T, np.broadcast_to(M[:, 1], (len(q), 3)))
    put_text(car, part, slot, '#a8232c', PLATE[0], .062, lambda q: pl()(q * [.90, 1] - [0, .036]), space=1.06)
    if small: put_text(car, part, slot, '#2c4f94', 'AMHERST', .0165, lambda q: pl()(q + [0, .0475]), style='serif')
    if frame: ring = [rrect(w + .016, h + .016, .014, 3), rrect(w - .012, h - .012, .010, 3)]; R = [np.c_[ring[0], np.full(16, z)] for z in (-.002, .005)] + [np.c_[ring[1], np.full(16, z)] for z in (.005, .001)]; car.solid(part, 'plastic', frame, move(facing(grid(np.stack(R, 1), close_u=True), [0, 0, 1]), at, M @ rot((1, 0, 0), -90)), 40)
def wheel(car, part, C, side, spec, q=0, disc=.148, mirror=False, face=None):
    """Tyre with tread, rim, spokes, nuts, brake disc and caliper. C: middle of the wheel; side +1 right, -1 left. The caliper goes to part+'_hub' if that exists."""
    R, W, r = spec['tyre_radius'], spec['tyre_width'], spec['rim_radius'] + .004; h = W / 2; s = A([side, 1, 1.]); C = A(C, float); n = (32, 16)[min(q, 1)]
    def put(slot, col, m, cr=42, uv=None): m = (m[0] * s + C, m[1] if side > 0 else m[1][:, ::-1]); car.solid(part, slot, col, m, cr, None, uv)
    # tyre: x outwards; bulging walls, four grooves, blocks on the shoulders
    wall = [(r - .003, h * .80), (r + .014, h * .92), (r + .058, h * 1.0), (r + .105, h * .955), (R - .012, h * .86)]; g = .0075
    if q == 0: tread = [(R - .0015, h * .70), (R, h * .44), (R - g, h * .40), (R - g, h * .32), (R, h * .28)]; prof = wall + tread + [(a, -b) for a, b in tread[::-1]] + [(a, -b) for a, b in wall[::-1]][:3]
    else: prof = [wall[0], wall[2], wall[4], (R, h * .66), (R, -h * .66), (wall[4][0], -wall[4][1]), (wall[2][0], -wall[2][1])]
    put('tyre', '#1b1b1c', facing(revolve(prof, n), lambda c: c * [0.2, 1, 1]), 38)
    if q == 0:                                                          # cross cuts of the tread as dark thin wedges on the shoulder blocks
        k = 34; t = np.arange(k) * 2 * np.pi / k; ms = []
        for sg in (1, -1):
            for i, a in enumerate(t):
                a = a + (0 if sg > 0 else np.pi / k); d = .012; pts = [(sg * h * .62, a, R + .0008), (sg * h * .74, a, R - .0012), (sg * h * .855, a + .004, R - .0108), (sg * h * .855, a + .004 + d, R - .0108), (sg * h * .74, a + d, R - .0012), (sg * h * .62, a + d, R + .0008)]
                P = A([(x, ra * math.cos(b), ra * math.sin(b)) for x, b, ra in pts]); ms.append(facing((P, A([(0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)][:4 if sg > 0 else 2])), lambda c: c * [.3, 1, 1]))
        put('rubber', '#0a0a0b', join(*ms), 60)
    # rim barrel and lip
    lip = [0, 0, 0, (r - .001, h * .83), (r + .005, h * .87), (r - .009, h * .88), (r - .016, h * .80)]
    put('alloy' if q == 0 else 'rubber', '#a9acaf' if q == 0 else '#6d6f71', facing(revolve([(r - .030, -h * .80), (r - .030, h * .45), (r - .016, h * .80)] if q else [(r - .012, -h * .85), (r - .032, -h * .5), (r - .016, h * .80)], n if q == 0 else 12), lambda c: -c * [0, 1, 1]), 50)
    put('alloy', '#c3c6c9', facing(revolve(lip[3:] if q == 0 else [lip[4], lip[6]], n if q == 0 else 16), [1, .0, 0]), 50)
    face(put, r, h, q); w = facing(revolve([(r - .004, -h * .78), (.03, -h * .55)], 14 if q == 0 else 8), [-1, 0, 0]); put('under', '#121212', w); put('under', '#1f1f20', (w[0] + [.0012, 0, 0], w[1][:, ::-1]))
    if q == 0:
        d = facing(revolve([(.062, .018), (disc, .018), (disc, -.004)], 20), [1, 0, 0]); hub = part + '_hub'; put('steel', '#8d8f91', (d[0] + [h * .10, 0, 0], d[1]), 30); put('under', '#3a3632', move(facing(revolve([(.0, .03), (.055, .03), (.062, .018)], 14), [1, 0, 0]), (h * .10, 0, 0)))
        if hub in car.parts:
            k = np.radians(np.linspace(22, 68, 5)); sec = [np.c_[np.full(4, 0), np.zeros(4), np.zeros(4)]]; ring = [A([(x, ra * -math.cos(a) * -1 * -1, ra * math.sin(a)) for x, ra in ((-.030, disc - .050), (.050, disc - .050), (.050, disc + .016), (-.030, disc + .016))]) for a in k]; m = outward(loft(ring)); m = (m[0] + [h * .10, 0, 0], m[1]); m = (m[0] * s + C, m[1] if side > 0 else m[1][:, ::-1]); car.solid(hub, 'steel', '#6a6762', m, 30)
def spoke_face(windows, dish, hubr=.034, nuts=.0572, cap=True, thick=.030, color='#b4b7ba', nut_n=5):
    """Wheel face: a disc with openings (shapely polygons in y,z), pressed to the profile x=dish(r)."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    def f(put, r, h, q):
        w = unary_union(windows); d = Polygon(np.c_[(r - .008) * np.cos(np.linspace(0, 2 * np.pi, 60, False)), (r - .008) * np.sin(np.linspace(0, 2 * np.pi, 60, False))]).difference(w); surf = lambda p: np.c_[h * .5 + dish(np.hypot(p[:, 0], p[:, 1]), p), p[:, 0], p[:, 1]]; nr = fdn(surf, [1., 0, 0])
        k = dict(tol=.0014, ang=14, edge=.0011, maxlen=.06, nmax=150, cand=.009) if q == 0 else dict(tol=.004, ang=25, edge=.0035, maxlen=.12, nmax=60, cand=.02)
        s = mesh_region(surf, nr, d, **k); put('alloy', color, (s.P, s.T), 60)
        if q == 0:
            P, N, T = flange(s, .0025, thick, which=range(1, len(s.rings))); put('alloy', color, (P, T), 35)
            for i in range(nut_n): a = 2 * math.pi * (i + .5) / nut_n + math.pi / 2; b = move(revolve([(0, .010), (.0085, .008), (.0095, -.004)], 5), (h * .5 + float(dish(A([nuts]), A([[nuts, 0.]]))[0]) + .002, nuts * math.cos(a), nuts * math.sin(a))); put('steel', '#77797c', facing(b, [1, 0, 0]), 30)
            if cap: put('alloy', '#9da0a4', move(facing(revolve([(0, .007), (hubr * .84, .0045), (hubr, -.004)], 14), [1, 0, 0]), (h * .5 + float(dish(A([.0]), A([[0., 0.]]))[0]), 0, 0))); put('chrome', '#d9dcdf', move(emblem(hubr * 1.15, 12, 2), (h * .5 + float(dish(A([.0]), A([[0., 0.]]))[0]) + .0068, 0, 0), look((1, 0, 0))), 60)
    return f
# ------------------------------------------------------------------ things inside a car
class Board:
    """A small flat work surface: a to the right and b up as the person looking at it sees them, c towards them."""
    def __init__(s, car, part, at, n, up=(0, 0, 1), mirror=None): n = unit(A(n, float)); r = unit(np.cross(A(up, float), n)); s.car, s.part, s.at, s.mirror = car, part, A(at, float), mirror; s.M = np.stack([r, np.cross(n, r), n], 1); s.n = n
    def pt(s, a, b, c=0): return s.at + s.M @ A([a, b, c])
    def sub(s, a, b, c=0): o = Board.__new__(Board); o.__dict__.update(s.__dict__); o.at = s.pt(a, b, c); return o
    def put(s, slot, col, m, crease=40): s.car.solid(s.part, slot, col, move(m, s.at, s.M), crease, s.mirror)
    def btn(s, slot, col, w, h, d, at=(0, 0), z=0, bev=.0012):
        q = lambda k, c: A([(-w / 2 + k, -h / 2 + k, c), (w / 2 - k, -h / 2 + k, c), (w / 2 - k, h / 2 - k, c), (-w / 2 + k, h / 2 - k, c)]) + [at[0], at[1], z]; s.put(slot, col, join(facing(grid(np.stack([q(0, 0), q(bev, d)], 1), close_u=True), [0, 0, 1]) if bev else (np.zeros((3, 3)), A([(0, 1, 2)])), fan(q(bev, d))), 50)
    def box(s, slot, col, w, h, d, r=.004, at=(0, 0), z=0, n=2): s.put(slot, col, rbox((w, h, d), r, (at[0], at[1], z + d / 2), n=n, bottom=False), 45)
    def face(s, slot, col, outline, z=0): s.put(slot, col, fan(np.c_[outline, np.full(len(outline), z)]))
    def disc(s, slot, col, r, at=(0, 0), z=0, n=18): t = np.arange(n) * 2 * np.pi / n; s.face(slot, col, np.c_[r * np.cos(t) + at[0], r * np.sin(t) + at[1]], z)
    def turn(s, slot, col, prof, at=(0, 0), n=18, crease=40): s.put(slot, col, facing(revolve([(r, c) for r, c in prof], n, 'z'), lambda q: np.c_[(q[:, :2] - 0), np.full(len(q), .6 * np.hypot(q[:, 0], q[:, 1]).max())]) if at == (0, 0) else move(facing(revolve(prof, n, 'z'), lambda q: np.c_[q[:, :2], np.full(len(q), .6 * np.hypot(q[:, 0], q[:, 1]).max())]), (at[0], at[1], 0)), crease)
    def knob(s, slot, col, r, d, at=(0, 0), z=0, n=18): s.turn(slot, col, [(0, z + d), (r * .80, z + d), (r * .93, z + d * .88), (r, z + d * .3), (r, z)], at, n)
    def ring(s, slot, col, r0, r1, d, at=(0, 0), z=0, n=20): s.turn(slot, col, [(r1, z), (r1 - (r1 - r0) * .3, z + d), (r0 + (r1 - r0) * .2, z + d), (r0, z)], at, n, 50)
    def text(s, slot, col, t, h, at=(0, 0), z=.0004, center=True, slant=0., space=1.05): put_text(s.car, s.part, slot, col, t, h, lambda q: (s.at + np.c_[q[:, 0] + at[0], q[:, 1] + at[1] - h / 2, np.full(len(q), z)] @ s.M.T, np.broadcast_to(s.n, (len(q), 3))), slant, center, space=space)
    def frame(s, slot, col, outer, inner, d, z=0): o = lambda q, c: np.c_[q, np.full(len(q), c)]; k = lambda t: outer * (1 - t) + inner * t; s.put(slot, col, facing(grid(np.stack([o(outer, z), o(k(.25), z + d), o(k(.8), z + d), o(inner, z)], 1), close_u=True), [0, 0, 1]), 50)
def cushion(L, prof, groove=.007, up=(0, 0, 1), fine=1):
    """Upholstery along a line. L: rows (centre xyz, half width, front height, back height, bolster height); prof: rows' frame (side, out) computed from the line. Returns a closed mesh."""
    if fine > 1: from scipy.interpolate import PchipInterpolator; F = A([[*l[0], *l[1:5]] for l in L], float); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F[:, :4], axis=0), axis=1))]; F = PchipInterpolator(k, F)(np.interp(np.linspace(0, len(k) - 1, (len(k) - 1) * fine + 1), np.arange(len(k)), k)); L = [(r[:3], *r[3:]) for r in F]
    C = A([l[0] for l in L], float); d = unit(np.gradient(C, axis=0)); X = A([1., 0, 0]); R = []
    f = A([-1, -.955, -.86, -.72, -.625, -.60, -.575, -.32, 0, .32, .575, .60, .625, .72, .86, .955, 1.]); lift = A([0, .55, .95, 1.0, .72, .30, .42, .12, 0, .12, .42, .30, .72, 1., .95, .55, 0]); gr = (np.abs(np.abs(f) - .60) < 1e-6) * 1.
    for i, l in enumerate(L):
        if i in (0, len(L) - 1): l = (*l[:5], 0.)
        o = unit(np.cross(X, d[i])) * prof; w, a, b, bo = l[1:5]; k = l[5] if len(l) > 5 else 1.; e = np.sqrt(np.clip(1 - np.abs(f) ** 7, 0, 1)); fr = C[i] + np.outer(f * w, X) + np.outer(e * a + lift * bo - gr * groove * k, o); fb = A([.93, .62, 0, -.62, -.93]); eb = (1 - np.abs(fb) ** 5) ** .5
        R.append(np.r_[fr, C[i] + np.outer(fb * w, X) - np.outer(eb * b, o)])
    return outward(loft(R))
def pillow(size, at, M=None, p=3., nu=16, nv=7):
    """Soft block: a superellipsoid."""
    s = lambda t: np.sign(t) * np.abs(t) ** (2 / p); u = np.arange(nu) * 2 * np.pi / nu; v = np.linspace(-np.pi / 2, np.pi / 2, nv); R = np.stack([np.stack([s(np.cos(v)) * s(np.cos(a)), s(np.cos(v)) * s(np.sin(a)), s(np.sin(v))], 1) for a in u]) * A(size) / 2; return move(outward(grid(R, close_u=True)), at, M)
def belt_strap(pts, w=.047, side=(0, 1, 0), t=.0012):
    P = A(pts, float); s = np.broadcast_to(A(side, float), P.shape); d = unit(np.gradient(P, axis=0)); s = unit(s - (s * d).sum(1)[:, None] * d); n = unit(np.cross(d, s)); a, b = P - s * w / 2, P + s * w / 2; return outward(loft(np.stack([a + n * t, a - n * t, b - n * t, b + n * t], 1)))
