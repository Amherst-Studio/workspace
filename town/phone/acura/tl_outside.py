"""The Acura's outside: panels, doors, lids, glass. The toolkit at the top is the Highlander's, bound to this body. Q=0 near, 1 middle."""
from tlshape import *
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import affinity
PAINT, JAMB, BLACK, SATIN, RUB, CHROME, ALLOY = '#e6e2d6', '#b8b4a8', '#121314', '#1a1b1d', '#0f1011', '#d9dcdf', '#b9bcbf'
GAP = '#4a4843'
TINT, TINTD = '#9fb0a8', '#3c4543'
Q = 0
def dust(P, N=None, k=1.):
    """0..1: road dust low on the body, more behind the wheels and on faces that look up."""
    z = P[:, 2]; d = .34 * np.clip((.60 - z) / .36, 0, 1) ** 1.6; b = sum(np.exp(-((P[:, 1] - c + .52) / .22) ** 2) for c in (AX, -AX)) * .22 * np.clip((.75 - z) / .4, 0, 1)
    w = .75 + .25 * np.sin(P[:, 1] * 9.1 + z * 13) * np.sin(P[:, 1] * 23 + 1.3); return np.clip((d + b) * w * k + .03 + (.05 * np.clip(N[:, 2], 0, 1) if N is not None else 0), 0, .6)
def sheet(poly, surf=None, nrm=None, **k):
    d = dict(tol=.0016, ang=6.5, edge=.0024, maxlen=.40, squash=.4) if Q == 0 else dict(tol=.005, ang=15, edge=.005, maxlen=.6, nmax=110); d.update(k); return mesh_region(surf or B.surf, nrm or B.nrm, poly, **d)
def panel(car, part, slot, color, poly, mirror=None, gap=.0021, depth=.012, bev=.0014, surf=None, nrm=None, edge_keep=None, dirty=1., back=0., **k):
    """A body panel with rolled edges. back>0 adds the inner side at that distance."""
    surf = surf or B.surf; nrm = nrm or B.nrm; k = dict(ang=3.4, tol=.0012) | k if slot == 'paint' and Q == 0 else k; p = inset(poly, gap + bev, surf) if gap else poly; s = sheet(p, surf, nrm, **k); car.add(part, slot, color, s.P, s.N, s.T, s.uv, mirror, dust(s.P, s.N, dirty) if dirty else None)
    if depth and Q == 0: P, N, T = flange(s, bev, depth, keep=edge_keep); car.add(part, slot, color, P, N, T, None, mirror, dust(P, None, dirty) if dirty else None)
    if back: car.add(part, slot, color, s.P - s.N * back, -s.N, s.T[:, ::-1], s.uv, mirror)
    return s
def ribbon(car, part, color, poly, prof, mirror=None, surf=None, nrm=None, step=.05, slot='paint', keep=None, inner=False):
    """Door jamb and the like: a band along the border of a region. prof: (inset along the surface, depth below it)."""
    surf = surf or B.surf; nrm = nrm or B.nrm; r = rings_of(poly)[0]; d = dense(r, .012); P3 = surf(d); r = d[thin(P3, .004 if Q == 0 else .006, step * 6)]; g = Polygon(r); rows = []
    t = unit(np.roll(r, -1, 0) - np.roll(r, 1, 0)); o = np.c_[t[:, 1], -t[:, 0]] * (1 if g.exterior.is_ccw else -1); p = surf(r); n = nrm(r, p); e = surf(r - o * 5e-4) - surf(r + o * 5e-4); e = unit(e - (e * n).sum(1)[:, None] * n)
    for a, b in prof: rows.append(p + e * a - n * b)
    m = grid(np.stack(rows, 1), close_u=True); a, b = m
    if keep is not None: k = keep(p); k = np.repeat(k, len(prof)); b = b[k[b].all(1)]
    c = p.mean(0); f = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); q = a[b].mean(1); nn = n[(b[:, 0] // len(prof))]; ee = e[(b[:, 0] // len(prof))]; w = (f * ((nn + ee) if not inner else -nn)).sum(1).sum() < 0; b = b[:, ::-1] if w else b; car.solid(part, slot, color, (a, b), 50, mirror)
def Mir(g): return affinity.scale(g, -1, 1, origin=(0, 0))
class Mirror:
    """Adds to the left side what is drawn for the right."""
    def __init__(s, car): s.c = car
    def add(s, part, slot, color, P, N, T, uv=None, mirror=None, dirt=None): s.c.add(part, slot, color, A(P) * [-1, 1, 1], A(N) * [-1, 1, 1], A(T)[:, ::-1], uv, None, dirt)
    def solid(s, part, slot, color, m, crease=42, mirror=None, uv=None): s.c.solid(part, slot, color, (A(m[0]) * [-1, 1, 1], m[1][:, ::-1]), crease, None, uv)
def glass(car, part, poly, slot, color, mirror=None, sink=.004, thick=.0045, surf=None, nrm=None, edge=False):
    surf = surf or B.surf; nrm = nrm or B.nrm; s = sheet(poly, offset(surf, nrm, sink), nrm, tol=.003, ang=13, nmax=200, edge=.003); car.add(part, slot, color, s.P, s.N, s.T, s.uv, mirror)
    if Q == 0:
        car.add(part, slot, color, s.P - s.N * thick, -s.N, s.T[:, ::-1], s.uv, mirror)
        if edge: P, N, T = flange(s, .0006, thick - .0006); car.add(part, slot, '#8fb8a6', P, N, T, None, mirror)
    return s
Side = lambda pts, **k: B.side(line(pts, **k)); Front = lambda pts, **k: B.front(line(pts, **k)); Rear = lambda pts, **k: B.rear(line(pts, **k)); Top = lambda pts, **k: B.top(line(pts, **k), z=.55)
def topfan():
    """Flat coordinates for the hood: x and the way round an axis across the car, so that the rolled front edge is not stretched."""
    y0, z0, R = 1.10, .35, .62
    def ray(q): q = A(q, float); a = q[:, 1] / R; return np.c_[q[:, 0], np.full(len(q), y0), np.full(len(q), z0)], np.c_[np.zeros(len(q)), np.sin(a), np.cos(a)]
    return (lambda q: B.cast(*ray(q))), (lambda p: np.c_[p[:, 0], R * np.arctan2(p[:, 1] - y0, p[:, 2] - z0)])
HS, HU = topfan(); TS = lambda q: B.top(q); TU = lambda p: A(p)[:, :2]
# ---------------------------------------------------------------- seams (side view: y, z)
_ys = np.linspace(.96, -1.72, 80); _E = edge(_ys, .87)
RX = lambda y: np.interp(-A(y, float), -_ys, _E[:, 0])                  # where the roof skin meets the side, x over y
RL = lambda y: RX(y) - .012 - (float(RX(-.92)) - .578) * sstep(-.15, -.95, A(y, float))      # line of the roof moulding
_T = edge(_ys, .72); _top = lambda y: np.interp(-A(y, float), -_ys, _T[:, 2])
s_front = line([(.775, .19), (.782, .30), (.806, .46), (.822, .62), (.826, .76), (.818, .870), (.812, .905)], curve=True)
_a = np.linspace(.775, -.150, 40); s_apil = np.r_[[(.806, .918)], np.c_[_a, _top(_a)]]
s_b = line([(-.150, _top(-.15)), (-.185, 1.10), (-.200, .93), (-.206, .70), (-.196, .45), (-.170, .235)], curve=True); s_b[0, 0] = -.150
_a = np.linspace(-.15, -.78, 24); s_top = np.r_[np.c_[_a, _top(_a)], line([(-.78, _top(-.78)), (-.93, _top(-.93) - .006), (-1.08, 1.085), (-1.195, 1.005), (-1.262, .944)], curve=True)[1:]]
s_c = np.r_[line([(-1.262, .944), (-1.268, .895), (-1.240, .835), (-1.180, .775)], curve=True), arc((-AX, ARC), .4895, 66.8, 8, 26), [(-.868, .300), (-.852, .235)]]
arcF, arcR = (AX, ARC), (-AX, ARC)
A_BF, A_BR = 45.9, 180 - 72.                                              # where the bumper lines meet the wheel arches (degrees)
LAMP_T = lambda x: .6985 + .012 * np.clip((x - .39) / .3, 0, 2) ** 1.4      # upper edge of the headlamp, z over x
def hood_x(y): return np.interp(y, [.98, 1.3, 1.6, 1.85, 2.02, 2.20], [.716, .716, .708, .692, .672, .640])
DECK = lambda y: np.interp(-A(y), [1.70, 1.9, 2.2, 2.45], [.612, .612, .604, .590])
def regions():
    G = {}; uv = B.uv; S = lambda p: B.side(p); mir = lambda p: (p * [-1, 1, 1])[::-1]; whole = lambda R_: largest(Polygon(np.r_[uv(R_), uv(mir(R_))]).buffer(0))
    zf = .235; front_of_door = s_front[s_front[:, 1] >= zf]
    fd = region(uv, S(front_of_door), S(s_apil), S(s_b), S(line([(-.170, zf), (.778, zf)]))); rd = region(uv, S(s_b[::-1]), S(s_top), S(s_c), S(line([(-.852, zf), (-.170, zf)])))
    by = np.linspace(1.0, -1.6, 50); bl = lambda d: uv(S(np.c_[by, belt(by) + d])); up = lambda d: Polygon(np.r_[bl(d), [[bl(d)[-1, 0], 3.], [bl(d)[0, 0], 3.]]]); u_of = lambda y: B.u2 + B.YF0 - y
    G['door_f'], G['door_r'] = fd, rd; G['skin_f'] = largest(fd.difference(up(0))); G['skin_r'] = largest(rd.difference(up(0))); fu, ru = largest(fd.intersection(up(0))), largest(rd.intersection(up(0)))
    rnd = lambda g, r=.022: largest(g.buffer(-r).buffer(2 * r).buffer(-r)); cut = up(.013)
    wf = rnd(largest(fd.buffer(-.034).intersection(cut).intersection(box(u_of(.590), 0, 9, 9))), .016); G['win_f'] = wf; G['frame_f'] = fu.difference(wf)
    wr = largest(rd.buffer(-.032).intersection(cut)); bar = Polygon(uv(S(np.r_[line([(-.885, 1.26), (-.952, .90)]), line([(-.976, .90), (-.909, 1.26)])]))); two = sorted([g for g in wr.difference(bar).geoms if g.area > 1e-3], key=lambda a: a.bounds[0]); G['win_r'], G['win_r2'] = rnd(two[0], .016), rnd(two[1], .012); G['frame_r'] = ru.difference(unary_union([G['win_r'], G['win_r2']]))
    # headlamps: long, slanting, round the corner
    inner = Front([(.452, .590), (.428, .635), (.408, .6990)], curve=True); xs = np.linspace(.408, .735, 14); ltop = B.front(np.c_[xs, LAMP_T(xs)]); lout = Side([(1.822, .7285), (1.838, .700), (1.880, .640), (1.915, .603)], curve=True)
    G['head'] = region(uv, inner, ltop, Side([(1.90, .7225), (1.822, .7285)]), lout, Front([(.76, .589), (.60, .583), (.452, .590)], curve=True), r=.008)
    # hood
    xs = np.linspace(0, .402, 14); hf = B.front(np.r_[np.c_[xs, .7030 + .0 * xs], np.c_[(q := np.linspace(.408, .668, 12)), LAMP_T(q) + .0042]]); yl = np.linspace(2.055, .985, 30); hl = B.top(np.c_[hood_x(yl), yl], z=.55); hl = hl[hl[:, 1] < hf[-1, 1] - .01]
    xr = np.linspace(.700, 0, 24); hb = np.r_[hf, hl, B.top(np.c_[xr, Y0(xr) + .030])]; G['hood'] = largest(Polygon(np.r_[HU(hb), HU(mir(hb))]).buffer(0)).buffer(-.006).buffer(.006)
    # grille with its chrome surround, a wide shallow shield
    gr = np.r_[Front([(0, .6985), (.372, .6935), (.386, .688)]), Front([(.386, .688), (.372, .650), (.350, .6015), (.328, .574)], curve=True), Front([(.328, .574), (.16, .5365), (0, .5160)], curve=True)]; G['grille'] = whole(gr[::-1]).buffer(-.006).buffer(.006)
    # front bumper: up to grille, hood and lamps
    p0 = A([AX + ARR * math.cos(math.radians(A_BF)), ARC + ARR * math.sin(math.radians(A_BF))]); bl_ = Side([(1.915, .5985), (1.80, .594), tuple(p0)], curve=True)
    top_ = np.r_[Front([(0, .5135), (.16, .5340), (.330, .5715)], curve=True), Front([(.330, .5715), (.352, .6000), (.3745, .650), (.3892, .6900), (.3935, .7015)], curve=True), Front([(.3935, .7015), (.4055, .7015)]), Front([(.4055, .6985), (.4255, .635), (.4495, .5870)], curve=True), Front([(.4495, .5870), (.60, .5795), (.76, .5855)], curve=True), bl_]
    low = np.r_[Side([(1.708, .190), (1.90, .188)]), Front([(.74, .186), (.45, .180), (0, .178)], curve=True)]; G['low_f'] = low; ar = S(arc(arcF, ARR, A_BF, -21.9, 24)); G['bumper_f'] = whole(np.r_[top_, ar, low])
    ok = lambda pts, r: largest(Polygon(uv(B.front(line(pts + pts[:1])))).buffer(0)).buffer(-r).buffer(r); q = [(0, .362), (.405, .356), (.418, .335), (.392, .283), (0, .278)]; q = B.front(line(q)); G['intake'] = whole(q).buffer(-.008).buffer(.008); G['fog'] = ok([(.468, .356), (.700, .362), (.718, .345), (.708, .312), (.480, .298), (.462, .322)], .010); G['slot'] = whole(B.front(line([(0, .232), (.52, .238), (.545, .224), (0, .214)])))
    # wing
    G['fender'] = region(uv, S(s_front[::-1]), S(np.r_[[(.775, .19)], arc(arcF, ARR, 180 + 21.9, A_BF, 50)]), Side([tuple(p0), (1.80, .5985), (1.9155, .6030)], curve=True), lout[::-1], Side([(1.822, .7325), (1.90, .7265)]), B.front(np.c_[(q := np.linspace(.735, .672, 6)), LAMP_T(q) + .004]), hl, Top([(.716, .975), (.720, .915)]), S(line([(.90, .893), (.812, .905)])))
    # rear lamps, wedge shaped
    seam = Rear([(.392, .716), (.440, .775), (.500, .855), (.548, .917), (.571, .950), (.583, .966)], curve=True); nk = 5; G['tail'] = region(uv, Side([(-2.262, .866), (-2.225, .80), (-2.195, .716)], curve=True), Side([(-2.195, .716), (-2.30, .7145)]), Rear([(.70, .7140), (.392, .7140)]), seam[seam[:, 2] < .917], Rear([(.552, .9205), (.61, .9172), (.67, .9065)], curve=True), Side([(-2.355, .8980), (-2.337, .8905), (-2.318, .8835), (-2.285, .8740), (-2.262, .866)]), r=.010)
    dl = lambda k=0.: B.top(np.c_[DECK((q := np.linspace(-2.40, -1.700, 24))) + k, q], z=.7); dl = (lambda f: lambda k=0.: (lambda p: p[p[:, 1] > seam[-1, 1] + .015])(f(k)))(dl); FY = lambda x: YB(x) - .016
    xs = np.linspace(.612, 0, 24); lid = np.r_[Rear([(0, .7095), (.392, .7120)]), seam, dl(), B.top(np.c_[xs, np.minimum(FY(xs), -1.70 + 0 * xs)])]; G['gate'] = whole(lid).buffer(-.004).buffer(.004)
    # rear bumper
    p1 = A([-AX + ARR * math.cos(math.radians(A_BR)), ARC + ARR * math.sin(math.radians(A_BR))]) * [1, 1]; p1[0] = -AX - ARR * abs(math.cos(math.radians(A_BR))); tb = Side([tuple(p1), (-1.62, .688), (-1.86, .7035), (-2.195, .7100)], curve=True); t = np.r_[tb, Side([(-2.195, .7100), (-2.30, .7085)]), Rear([(.74, .7080), (.392, .7075), (0, .7050)])]; bo = np.r_[Rear([(0, .268), (.45, .262), (.72, .250)], curve=True), Side([(-2.28, .238), (-2.05, .215), (-1.708, .190)], curve=True)]; G['low_r'] = bo[::-1]
    a1 = 180 - math.degrees(math.atan2(p1[1] - ARC, -AX - p1[0])); G['bumper_r'] = whole(np.r_[bo, S(arc(arcR, ARR, 180 + 21.9, a1, 24)), t]); G['refl'] = Polygon(uv(B.rear(line([(.520, .468), (.655, .468), (.655, .494), (.520, .494), (.520, .468)]))))
    # screens, cowl, roof, seen from above
    ys = np.linspace(.215, .905, 40); xb = np.linspace(.752, 0, 24); xt = np.linspace(0, RL(.215), 16); ytop = lambda x: .262 - .047 * (np.abs(x) / .59) ** 2; G['ytop'] = ytop
    h = np.r_[np.c_[xt, ytop(xt)], np.c_[RX(ys) - .012, ys][1:], np.c_[xb, np.minimum(Y0(xb) - .040, 1.2)]]; G['screen'] = largest(Polygon(np.r_[h, h[::-1] * [-1, 1]]).buffer(0)); xc = np.linspace(-.775, .775, 41); G['cowl'] = Polygon(np.r_[np.c_[xc, Y0(xc) - .044], np.c_[xc[::-1], Y0(xc[::-1]) + .026]])
    yr = lambda x: -.930 + .035 * (np.abs(x) / .56) ** 2; G['yr'] = yr; ys = np.linspace(.205, -.905, 40); rx = RL(ys) - .002; xt = np.linspace(0, rx[0], 14); xq = np.linspace(rx[-1], 0, 14); h = np.r_[np.c_[xt, ytop(xt) - .006], np.c_[rx, ys], np.c_[xq, yr(xq)]]; G['roof'] = largest(Polygon(np.r_[h, h[::-1] * [-1, 1]]).buffer(0)); G['sun'] = Polygon(rrect(.86, .42, .05, 4) + [0, -.105])
    ys = np.linspace(.215, -.905, 40); G['ditch'] = Polygon(np.r_[np.c_[RL(ys) - .005, ys], np.c_[RL(ys[::-1]) + .017, ys[::-1]]])
    bx = lambda y: np.interp(-A(y), [.90, 1.05, 1.25, 1.45, 1.60, 1.70], [.553, .578, .612, .645, .664, .668]); G['bx'] = bx; ys = np.linspace(-.905, -1.665, 30); xt = np.linspace(0, .553, 14); xq = np.linspace(.664, 0, 24); h = np.r_[np.c_[xt, yr(xt) - .004], np.c_[bx(ys), ys], np.c_[xq, YB(xq) + .014]]; g = largest(Polygon(np.r_[h, h[::-1] * [-1, 1]]).buffer(0)); G['back'] = g.buffer(-.03).buffer(.03, quad_segs=6)
    # side frame in one piece: sill, pillars, edge of the roof, rear wing
    ys = np.linspace(.215, -.905, 40); y2 = np.linspace(-.91, -1.665, 30); fr = np.concatenate([S(line([(.775, .19), (-AX + ARR * math.cos(math.radians(21.9)), .19)])), S(arc(arcR, ARR, -21.9, a1, 60)), Side([tuple(p1), (-1.62, .6925), (-1.86, .7080), (-2.190, .7145)], curve=True), Side([(-2.191, .716), (-2.221, .80), (-2.258, .867)], curve=True), Side([(-2.262, .8700), (-2.285, .8780), (-2.318, .8875), (-2.337, .8945), (-2.355, .9020)]), Rear([(.67, .9105), (.61, .9212), (.556, .9245)], curve=True), seam[seam[:, 2] > .927], dl(.0),
        B.top(np.c_[[.640, .655, .668], [-1.700, -1.690, -1.680]]), B.top(np.c_[bx(y2[::-1]) + .004, y2[::-1]]), B.top(np.c_[RL(ys[::-1]) + .014, ys[::-1]]), B.top(np.c_[RX((q := np.linspace(.215, .905, 40))) - .008, q]), Top([(.752, .915), (.720, .912)]), S(line([(.90, .8965), (.816, .909)])), S(s_front[::-1])])
    g = largest(Polygon(uv(fr)).buffer(0)); g = g.difference(unary_union([fd, rd]).buffer(1e-4)); G['frame'] = largest(largest(g).buffer(-.0012).buffer(.0012)); G['fuel'] = Polygon(uv(B.side(rrect(.165, .150, .028, 4) + [-1.610, .815]))); return G
G = regions()

# ---------------------------------------------------------------- body
def body(car):
    cut = [G[k] for k in ('intake', 'slot', 'fog')] + [Mir(G['fog'])]; fq = dict(nmax=1500, squash=.9, maxlen=.10)
    panel(car, 'body', 'paint', PAINT, G['frame'], None, **fq); panel(Mirror(car), 'body', 'paint', PAINT, G['frame'].difference(G['fuel'].buffer(.0015)), None, **fq); panel(Mirror(car), 'body', 'paint', PAINT, G['fuel'], None, gap=.0005); ribbon(Mirror(car), 'body', GAP, G['fuel'], [(-.006, .0075), (.008, .0075)]) if Q == 0 else None
    panel(car, 'body', 'paint', PAINT, G['fender'], 'body', nmax=1000, squash=.6, maxlen=.12); panel(car, 'body', 'paint', PAINT, G['bumper_f'].difference(unary_union(cut)), nmax=1700, squash=.42, depth=.02, ang=2.4, cand=.012, maxlen=.10); panel(car, 'body', 'paint', PAINT, G['bumper_r'], nmax=1500, squash=.38, ang=2.2, cand=.012, maxlen=.10)
    panel(car, 'body', 'paint', PAINT, G['roof'].difference(G['sun']), surf=TS, nrm=B.nrm, nmax=450, squash=.5, gap=.001); panel(car, 'body', 'plastic', BLACK, G['cowl'], surf=offset(TS, B.nrm, lambda q: .002 + .011 * sstep(.685, .725, np.abs(q[:, 0]))), nrm=B.nrm, gap=.001, nmax=160, tol=.003, ang=12)
    s = sheet(G['ditch'], offset(TS, B.nrm, .0022), B.nrm, squash=.2, nmax=60); car.add('body', 'paint', PAINT, s.P, s.N, s.T, None, 'body')
    g = inset(G['sun'], .004, TS); glass(car, 'body', g, 'glass_dark', '#16191a', None, .001, .004, surf=TS); ribbon(car, 'body', RUB, G['sun'], [(-.002, .001), (.0045, .0015), (.0055, .012)], surf=TS, slot='rubber'); s = sheet(g, offset(TS, B.nrm, .016), B.nrm, nmax=60, maxlen=.16, tol=.002, ang=5); car.add('body', 'fabric', '#0c0c0c', s.P, s.N, s.T)
    if Q == 0:
        x = np.linspace(-.71, .71, 13); e = B.top(np.c_[x, Y0(x) + .024]); car.solid('body', 'under', '#1a1a1b', facing(grid(np.stack([e - [0, 0, .004], e - [0, 0, .16], e - [0, .03, .36]], 1)), [0, 1, 0]))      # bulkhead below the cowl
        x = np.linspace(-.42, .42, 9); car.solid('body', 'under', JAMB, facing(grid(np.stack([B.rear(np.c_[x, np.full(9, z)]) + [0, .012, 0] for z in (.695, .725)], 1)), [0, -1, 0]))
        for k in ('door_f', 'door_r'): ribbon(car, 'body', GAP, G[k], [(-.008, .014), (.009, .0145)], 'body'); ribbon(car, 'body', JAMB, G[k], [(.009, .0145), (.018, .015), (.021, .050)], 'body')
        ribbon(car, 'body', GAP, G['gate'], [(-.008, .016), (.009, .017)]); ribbon(car, 'body', JAMB, G['gate'], [(.009, .017), (.022, .018), (.026, .056)]); ribbon(car, 'body', JAMB, G['hood'], [(-.008, .014), (.020, .016), (.024, .07)], surf=HS, slot='under')
        for k, w in (('head', -.0016), ('tail', -.0016)): ribbon(car, 'body', BLACK, G[k], [(w, .0095), (.004, .010), (.006, .03)], 'body', slot='rubber')
        for k, m in (('bumper_f', None), ('bumper_r', None), ('fender', 'body')): ribbon(car, 'body', GAP, G[k], [(-.010, .012), (.012, .012)], m)
    else:                                                                # middle level: one dark band behind every gap
        for k, m, sf in (('door_f', 'body', None), ('door_r', 'body', None), ('gate', None, None), ('hood', None, HS), ('head', 'body', None), ('tail', 'body', None), ('bumper_f', None, None), ('bumper_r', None, None), ('fender', 'body', None)): ribbon(car, 'body', '#2b2a27', G[k], [(-.010, .005), (.010, .005)], m, surf=sf, slot='frame')
def doors(car):
    for k, w, name in (('f', ('win_f',), 'door_fr'), ('r', ('win_r', 'win_r2'), 'door_rr')):
        l = name[:-1] + 'l'; panel(car, name, 'paint', PAINT, G['skin_' + k], l, nmax=800, **(dict(ang=4.2, cand=.012, maxlen=.12) if Q == 0 else {})); panel(car, name, 'gloss', BLACK, G['frame_' + k], l, gap=.0021, nmax=300, minlen=.02, tol=.004, ang=12, edge=.0032, squash=1.)
        for i in w: glass(car, name if i != 'win_f' else 'window_fr', G[i].buffer(.008), 'glass' if k == 'f' else 'glass_dark', TINT if k == 'f' else TINTD, l if i != 'win_f' else 'window_fl', .008, edge=k == 'f')
def lids(car):
    panel(car, 'hood', 'paint', PAINT, G['hood'], surf=HS, nmax=800, squash=.75, maxlen=.12); panel(car, 'tailgate', 'paint', PAINT, G['gate'], nmax=900, squash=.8, maxlen=.07)
    if Q: s = sheet(G['hood'], offset(HS, B.nrm, .008), B.nrm, tol=.02, ang=50, edge=.01, nmax=30, cand=.15); car.add('hood', 'frame', '#55534c', s.P, -s.N, s.T[:, ::-1])
    else: s = sheet(inset(G['hood'], .0022, HS), offset(HS, B.nrm, .0125), B.nrm, tol=.006, ang=16, edge=.002, squash=.75, nmax=80); car.add('hood', 'paint', JAMB, s.P, -s.N, s.T[:, ::-1])
def screen(car):
    for k, w in (('screen', .026), ('back', .022)):
        g = G[k].buffer(-.002); fr = g.buffer(-w).buffer(-.02).buffer(.02); D = offset(TS, B.nrm, .0016); s = sheet(g.difference(fr.buffer(-.004)), D, B.nrm, nmax=60, squash=1., edge=.003); car.add('body', 'gloss', '#0b0c0c', s.P, s.N, s.T); s = sheet(g.buffer(.004).difference(fr.buffer(-.020)), offset(TS, B.nrm, .006), B.nrm, nmax=60, squash=1., edge=.004) if Q == 0 else None
        if s: car.add('body', 'frame', '#0c0d0d', s.P, -s.N, s.T[:, ::-1])
        glass(car, 'body', fr, 'glass' if k == 'screen' else 'glass_dark', '#dfeae4' if k == 'screen' else TINTD, None, .0016, .005, surf=TS)
        ribbon(car, 'body', '#0c0d0d', G[k], [(-.014, .0045), (.006, .0045)], surf=TS, slot='frame')
    # strip between the rear window and the boot lid
    x = np.linspace(-.664, .664, 25); a = B.top(np.c_[x, YB(x) + .016]); b = B.top(np.c_[x, YB(x) - .020]); n = B.grad(a); car.solid('body', 'frame', '#0d0e0e', facing(grid(np.stack([a - n * .003, a * .5 + b * .5 - n * .007, b - n * .012], 1)), [0, 0, 1]), 60)
