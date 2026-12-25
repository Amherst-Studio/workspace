"""Everything seen from outside: panels, glass, lamps, grille, trim, wheels. q=0 near, 1 middle."""
from shape import *
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import affinity
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../_worktrees/geo/lib'))
PAINT, JAMB, BLACK, SATIN, RUB, CHROME, ALLOY = '#7a0f1c', '#4a0a12', '#141516', '#1c1d1f', '#101112', '#d9dcdf', '#b9bcbf'
TINT, TINTD, BAND = '#dfeae4', '#4b5250', '#1fc9c6'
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
UP = lambda y: belt(y)
Side = lambda pts, **k: B.side(line(pts, **k)); Front = lambda pts, **k: B.front(line(pts, **k)); Rear = lambda pts, **k: B.rear(line(pts, **k)); Top = lambda pts, **k: B.top(line(pts, **k))
def topfan():
    """Flat coordinates for the hood: x and the way round an axis across the car, so that the rolled front edge is not stretched."""
    y0, z0, R = 1.18, .45, .62
    def ray(q): q = A(q, float); a = q[:, 1] / R; return np.c_[q[:, 0], np.full(len(q), y0), np.full(len(q), z0)], np.c_[np.zeros(len(q)), np.sin(a), np.cos(a)]
    return (lambda q: B.cast(*ray(q))), (lambda p: np.c_[p[:, 0], R * np.arctan2(p[:, 1] - y0, p[:, 2] - z0)])
HS, HU = topfan(); TS = lambda q: B.top(q); TU = lambda p: A(p)[:, :2]
# ---------------------------------------------------------------- seams (side view: y, z)
A_IN = CubicSpline([.25, .30, .55, .80, 1.05], [.584, .592, .647, .692, .724], bc_type='natural')          # edge of the windscreen, x over y
Y0 = lambda x: 1.235 - .200 * (np.abs(x) / .72) ** 2
s_front = line([(.846, .30), (.846, .385), (.858, .55), (.862, .75), (.859, .95), (.847, 1.045), (.832, 1.079)], curve=True)
s_apil = line([(.832, 1.079), (.70, 1.187), (.50, 1.338), (.30, 1.470), (.12, 1.546), (-.04, 1.577), (-.17, 1.586)], curve=True)
s_b = line([(-.170, 1.586), (-.200, 1.12), (-.206, .75), (-.196, .385)], curve=True)
s_top = line([(-.17, 1.586), (-.5, 1.592), (-.85, 1.584), (-1.105, 1.568)], curve=True)
s_c = np.r_[line([(-1.105, 1.568), (-1.150, 1.36), (-1.178, 1.15), (-1.177, 1.0), (-1.142, .865)], curve=True), arc((-AX, ARC), .475, 55, 4, 16), [(-.880, .385)]]
front_of_door = s_front[s_front[:, 1] >= .384]
arcF, arcR = (AX, ARC), (-AX, ARC)
def regions():
    G = {}; uv = B.uv; S = lambda p: B.side(p)
    fd = region(uv, S(front_of_door), S(s_apil), S(s_b), S(line([(-.196, .385), (.846, .385)]))); rd = region(uv, S(s_b[::-1]), S(s_top), S(s_c), S(line([(-.880, .385), (-.196, .385)])))
    by = np.linspace(1.0, -2.3, 60); bl = lambda d: uv(S(np.c_[by, belt(by) + d])); up = lambda d: Polygon(np.r_[bl(d), [[bl(d)[-1, 0], 3.], [bl(d)[0, 0], 3.]]]); u_of = lambda y: B.u2 + B.YF0 - y
    G['door_f'], G['door_r'] = fd, rd; G['skin_f'] = largest(fd.difference(up(0))); G['skin_r'] = largest(rd.difference(up(0))); fu, ru = largest(fd.intersection(up(0))), largest(rd.intersection(up(0)))
    rnd = lambda g, r=.022: largest(g.buffer(-r).buffer(2 * r).buffer(-r)); below = lambda y: box(u_of(y), 0, 9, 9); cut = up(.015)
    wf = rnd(largest(fd.buffer(-.040).intersection(cut).intersection(below(.655)))); G['win_f'] = wf; G['frame_f'] = fu.difference(wf)
    wr = largest(rd.buffer(-.036).intersection(cut)); bar = Polygon(uv(S(np.r_[line([(-.928, 1.60), (-.948, 1.05)]), line([(-.972, 1.05), (-.952, 1.60)])]))); two = sorted(wr.difference(bar).geoms, key=lambda a: a.bounds[0]); G['win_r'], G['win_r2'] = rnd(two[0]), rnd(two[1], .016); G['frame_r'] = ru.difference(unary_union([G['win_r'], G['win_r2']]))
    qh = rnd(region(uv, S(line([(-1.194, 1.178), (-1.168, 1.36), (-1.129, 1.548)], curve=True)), S(line([(-1.129, 1.548), (-1.38, 1.541), (-1.585, 1.522)], curve=True)), S(line([(-1.585, 1.522), (-1.67, 1.37), (-1.742, 1.195)], curve=True)), S(line([(-1.742, 1.195), (-1.194, 1.178)]))), .030); G['quarter_hole'] = qh
    # lamps
    G['head'] = region(uv, Front([(.476, .737), (.500, .800), (.548, .8935)], curve=True), Front([(.548, .8935), (.62, .8995), (.70, .9080), (.775, .9155)], curve=True), Side([(1.875, .9185), (1.79, .9165)]), Side([(1.785, .913), (1.812, .83), (1.868, .738)], curve=True), Front([(.79, .737), (.476, .737)]), r=.010)
    seam = Rear([(.560, .744), (.590, .762), (.606, .85), (.645, .98), (.681, 1.080)], curve=True); up_seam = Rear([(.681, 1.080), (.690, 1.13), (.668, 1.30), (.628, 1.46), (.592, 1.555)], curve=True)
    G['tail'] = region(uv, Side([(-2.052, 1.084), (-2.030, .92), (-2.000, .748)], curve=True), Side([(-2.000, .748), (-2.10, .748)]), Rear([(.72, .748), (.588, .748)]), seam[5:], r=.010)
    tl = Side([(-2.000, .748), (-2.030, .92), (-2.052, 1.084)], curve=True)
    # fender
    bumpF = Side([(1.592, .700), (1.70, .7225), (1.81, .7330), (1.868, .7345)], curve=True); a0 = math.degrees(math.atan2(-.07, -math.sqrt(ARR ** 2 - .07 ** 2))) + 360
    hl = B.top(np.c_[hood_x(np.linspace(2.0, 1.085, 30)), np.linspace(2.0, 1.085, 30)])
    G['fender'] = region(uv, S(s_front[::-1]), S(arc(arcF, ARR, a0, 54.6, 40)), bumpF, Side([(1.868, .7345), (1.812, .83), (1.785, .913)], curve=True), Side([(1.79, .9200), (1.875, .9220)]), Front([(.775, .9190), (.703, .9120)]), hl, Top([(.727, 1.050)]))
    # front bumper, nose
    mir = lambda p: (p * [-1, 1, 1])[::-1]; low = np.r_[Side([(1.756, .30), (1.90, .292)]), Front([(.70, .286), (.45, .262), (.25, .256), (0, .255)], curve=True)]; G['low_f'] = low; topb = np.r_[Front([(0, .700), (.36, .7015), (.42, .708), (.462, .728), (.50, .7335), (.79, .7335)])[::1], bumpF[::-1]]
    ar = S(arc(arcF, ARR, 54.6, -9.95, 16)); half = lambda *r: np.concatenate(r)
    R_ = np.concatenate([topb, ar, low]); G['bumper_f'] = largest(Polygon(np.r_[uv(R_), uv(mir(R_))]).buffer(0))
    G['fog'] = Polygon(uv(B.front(arc((.672, .505), .083, 0, 354, 40)))); slot = Polygon(uv(B.front(np.r_[line([(.335, .342), (.300, .300)]), line([(.300, .300), (-.300, .300)]), line([(-.300, .300), (-.335, .342)]), line([(-.335, .342), (.335, .342)])]))); G['slot'] = largest(slot.buffer(0)); G['slot2'] = largest(region(uv, Front([(.44, .328), (.66, .334), (.655, .318), (.455, .308)]), r=.004))
    nb = np.r_[Front([(0, .7025), (.36, .704), (.42, .7105), (.462, .7305), (.4745, .7355)]), Front([(.4745, .7355), (.4985, .800), (.5465, .8950)], curve=True)]; xs = np.linspace(.5465, 0, 24); nb = np.r_[nb, B.front(np.c_[xs, ztop_front(xs) - .001])]; G['nose'] = largest(Polygon(np.r_[uv(nb), uv(mir(nb))]).buffer(0))
    gr = np.r_[Front([(0, .7205), (.340, .7215), (.368, .7300), (.379, .752), (.3995, .895), (.392, .9095), (.372, .9125), (0, .9185)])]; G['grille'] = largest(Polygon(np.r_[uv(gr), uv(mir(gr))]).buffer(0))
    # hood, in its own coordinates
    xs = np.linspace(.703, 0, 40); hb = np.r_[hl[::-1], B.front(np.c_[xs, ztop_front(xs)])]; xr = np.linspace(0, .7255, 24); hb = np.r_[B.top(np.c_[xr, Y0(xr) + .036]), hb]; G['hood'] = largest(Polygon(np.r_[HU(hb), HU(mir(hb))]).buffer(0))
    # screen, cowl, roof in the view from above
    ys = np.linspace(.300, 1.0, 40); xb = np.linspace(.716, 0, 24); xt = np.linspace(0, .592, 16); ytop = lambda x: .325 - .025 * (np.abs(x) / .592) ** 2
    h = np.r_[np.c_[xt, ytop(xt)], np.c_[A_IN(ys), ys][1:], np.c_[xb, np.minimum(Y0(xb) - .042, 1.2)]]; G['screen'] = largest(Polygon(np.r_[h, h[::-1] * [-1, 1]]).buffer(0)); G['ytop'] = ytop
    h = np.r_[np.c_[xb[::-1], Y0(xb[::-1]) - .042], np.c_[xb, Y0(xb) + .036]]; h = h[h[:, 0] >= 0]; G['cowl'] = largest(Polygon(np.r_[np.c_[xb[::-1], Y0(xb[::-1]) - .040], [(.722, 1.05)], np.c_[xb, Y0(xb) + .036]]).buffer(0)).union(affinity.scale(largest(Polygon(np.r_[np.c_[xb[::-1], Y0(xb[::-1]) - .040], [(.722, 1.05)], np.c_[xb, Y0(xb) + .036]]).buffer(0)), -1, 1, origin=(0, 0))).buffer(1e-4)
    yr = lambda x: -1.965 + .02 * (np.abs(x) / .56) ** 2; xt = np.linspace(0, .553, 16); G['roof'] = largest(Polygon(np.r_[np.c_[xt, ytop(xt) - .006], np.c_[xt[::-1], yr(xt[::-1])], np.c_[-xt, yr(xt)], np.c_[-xt[::-1], ytop(xt[::-1]) - .006]]).buffer(0)); G['sun'] = Polygon(rrect(.80, .465, .05, 4) + [0, -.075]); G['ditch'] = Polygon([(.549, .29), (.576, .29), (.576, -1.94), (.549, -1.94)])
    # tailgate
    hw = lambda p: p; tg = np.r_[Rear([(0, .744), (.560, .744)]), seam, up_seam, B.top(np.c_[np.linspace(.572, 0, 14), yr(np.linspace(.572, 0, 14))])]; G['gate'] = largest(Polygon(np.r_[uv(tg), uv(mir(tg))]).buffer(0))
    gg = np.r_[Rear([(0, 1.103), (.56, 1.107), (.640, 1.122), (.652, 1.145), (.632, 1.30), (.592, 1.45), (.566, 1.520), (.540, 1.537), (0, 1.553)])]; G['gate_glass'] = largest(Polygon(np.r_[uv(gg), uv(mir(gg))]).buffer(0)).buffer(-.015).buffer(.015)
    # rear bumper
    a1 = math.degrees(math.atan2(-.07, math.sqrt(ARR ** 2 - .07 ** 2))); t = np.r_[Side([(-1.592, .700), (-1.72, .7270), (-2.000, .7400)], curve=True), Side([(-2.000, .740), (-2.10, .740)]), Rear([(.72, .740), (0, .740)])]; bo = np.r_[Rear([(0, .350), (.55, .345), (.72, .335)]), Side([(-2.05, .318), (-1.756, .30)])]; G['low_r'] = bo[::-1]
    ra = B.side(arc(arcR, ARR, 180 - a1 * -1 - 0, 125.4, 16)) if False else B.side(arc(arcR, ARR, 189.95, 125.4, 16)); R_ = np.concatenate([bo, ra, t]); G['bumper_r'] = largest(Polygon(np.r_[uv(R_), uv(mir(R_))]).buffer(0)); st = Rear([(0, .7035), (.50, .7035), (.515, .735), (0, .737)]); G['step'] = largest(Polygon(np.r_[uv(st), uv(mir(st))]).buffer(0))
    # side frame: rocker, pillars, roof edge, rear quarter, in one piece like the real pressing
    ys = np.linspace(-1.95, .290, 50); fr = np.concatenate([S(line([(.846, .275), (-.9645, .275)])), S(arc(arcR, ARR, -13.6, 125.4, 40)), t[:-30] if False else Side([(-1.592, .700), (-1.72, .7270), (-2.000, .7420)], curve=True), tl, B.rear(line([(.74, 1.088), (.683, 1.086)])), up_seam, B.top(np.c_[np.linspace(.572, .5735, 3), np.linspace(-1.945, -1.95, 3)]), B.top(np.c_[np.full(50, .5735), ys]), B.top(np.c_[A_IN(np.linspace(.300, 1.035, 40)), np.linspace(.300, 1.035, 40)]), Top([(.727, 1.050)]), S(s_front[::-1])])
    g = largest(Polygon(uv(fr)).buffer(0)); g = g.difference(unary_union([fd, rd]).buffer(1e-4)); G['frame'] = largest(largest(g).buffer(-.0015).buffer(.0015)).difference(qh)
    G['fuel'] = Polygon(uv(B.side(rrect(.165, .165, .03, 4) + [-1.545, .955]))); return G
G = regions()
# ---------------------------------------------------------------- body
def body(car):
    mr = 'body'; low = lambda P: P[:, 2] > .29
    panel(car, 'body', 'paint', PAINT, G['frame'], None, nmax=1500, squash=.9); f2 = G['frame'].difference(G['fuel'].buffer(.002)); s = panel(Mirror(car), 'body', 'paint', PAINT, f2, None, nmax=1500, squash=.9); panel(Mirror(car), 'body', 'paint', PAINT, G['fuel'], None, gap=.0005); ribbon(Mirror(car), 'body', JAMB, G['fuel'], [(-.006, .0075), (.008, .0075)]) if Q == 0 else None
    panel(car, 'body', 'paint', PAINT, G['fender'], 'body', nmax=1100, squash=.6)
    panel(car, 'body', 'paint', PAINT, G['bumper_f'].difference(unary_union([G['fog'], Mir(G['fog']), G['slot'], G['slot2'], Mir(G['slot2'])])), nmax=1900, squash=.42, depth=.02, ang=2.2, cand=.011)
    panel(car, 'body', 'paint', PAINT, G['nose'].difference(G['grille']), nmax=500); panel(car, 'body', 'paint', PAINT, G['bumper_r'].difference(G['step']), nmax=1500, squash=.38, ang=2.0, cand=.011); s = sheet(G['step'].buffer(.006), offset(B.surf, B.nrm, .0022), B.nrm, nmax=60, squash=1.); car.add('body', 'plastic', BLACK, s.P, s.N, s.T, s.uv)
    panel(car, 'body', 'paint', PAINT, G['roof'].difference(G['sun']), surf=TS, nrm=B.nrm, nmax=500, squash=.5); panel(car, 'body', 'plastic', BLACK, G['cowl'], surf=TS, nrm=B.nrm, gap=.001, nmax=260)
    s = sheet(G['ditch'], offset(TS, B.nrm, .005), B.nrm, squash=.2, nmax=60); car.add('body', 'frame', RUB, s.P, s.N, s.T, None, 'body')
    # quarter window: rubber ring and dark glass
    ring = G['quarter_hole'].buffer(.006).difference(inset(G['quarter_hole'], .013, B.surf)); s = sheet(ring, offset(B.surf, B.nrm, .0042), B.nrm, nmax=60, squash=1., edge=.003); car.add('body', 'rubber', RUB, s.P, s.N, s.T, None, 'body'); glass(car, 'body', inset(G['quarter_hole'], .012, B.surf), 'glass_dark', TINTD, 'body', .0052)
    c_ = s_c[(s_c[:, 1] > 1.19) & (s_c[:, 1] < 1.556)] - [.0025, 0]; strip = region(B.uv, B.side(c_), B.side(np.c_[np.interp(c_[::-1, 1], [1.178, 1.36, 1.548, 1.6], [-1.203, -1.177, -1.138, -1.126]), c_[::-1, 1]])); s = sheet(strip, offset(B.surf, B.nrm, -.0011), B.nrm, nmax=30, squash=1.); car.add('body', 'gloss', BLACK, s.P, s.N, s.T, None, 'body')
    # jambs behind the gaps
    if Q == 0:
        x = np.linspace(-.715, .715, 13); e = B.top(np.c_[x, Y0(x) + .030]); car.solid('body', 'under', '#1a1a1b', facing(grid(np.stack([e - [0, 0, .004], e - [0, 0, .16], e - [0, .03, .36]], 1)), [0, 1, 0]))      # bulkhead below the cowl
        x = np.linspace(-.60, .60, 13); car.solid('body', 'under', JAMB, facing(grid(np.stack([B.rear(np.c_[x, np.full(13, z)]) + [0, .014, 0] for z in (.722, .757)], 1)), [0, -1, 0]))
        for k in ('door_f', 'door_r'): ribbon(car, 'body', JAMB, G[k], [(-.008, .014), (.018, .015), (.021, .050)], 'body')
        ribbon(car, 'body', JAMB, G['gate'], [(-.008, .016), (.020, .018), (.024, .056)]); ribbon(car, 'body', JAMB, G['hood'], [(-.008, .014), (.020, .016), (.024, .07)], surf=HS, slot='under')
        for k in ('head',): ribbon(car, 'body', BLACK, G[k], [(-.006, .010), (.004, .012), (.006, .03)], 'body', slot='rubber')
        ribbon(car, 'body', BLACK, G['tail'], [(-.016, .0125), (-.006, .0115), (.004, .012), (.006, .03)], 'body', slot='rubber')
        for k, m in (('bumper_f', None), ('bumper_r', None), ('nose', None), ('fender', 'body')): ribbon(car, 'body', JAMB, G[k], [(-.010, .012), (.012, .012)], m)
    else:                                                                # middle level: one dark band behind every gap
        for k, m, sf in (('door_f', 'body', None), ('door_r', 'body', None), ('gate', None, None), ('hood', None, HS), ('head', 'body', None), ('tail', 'body', None), ('bumper_f', None, None), ('bumper_r', None, None), ('nose', None, None), ('fender', 'body', None), ('grille', None, None)): ribbon(car, 'body', '#160a0b', G[k], [(-.012, .005), (.012, .005)], m, surf=sf, slot='frame')
        ribbon(Mirror(car), 'body', '#160a0b', G['fuel'], [(-.008, .005), (.010, .005)], slot='frame'); ribbon(car, 'body', RUB, G['sun'], [(-.004, .003), (.004, .045)], surf=TS, slot='frame')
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
def doors(car):
    for k, w, name in (('f', ('win_f',), 'door_fr'), ('r', ('win_r', 'win_r2'), 'door_rr')):
        l = name[:-1] + 'l'; fine = dict(ang=5., cand=.011) if Q == 0 else {}; panel(car, name, 'paint', PAINT, G['skin_' + k], None, nmax=900, **fine); saved = B.dents; B.dents = []; panel(Mirror(car), l, 'paint', PAINT, G['skin_' + k], None, nmax=700, **fine); B.dents = saved
        panel(car, name, 'frame', SATIN, G['frame_' + k], l, gap=.0021, nmax=420, minlen=.02, tol=.004, ang=12, edge=.0032, squash=1.)
        for i in w:
            g = G[i]; part = name if i != 'win_f' else 'window_fr'; ml = l if i != 'win_f' else 'window_fl'
            glass(car, part, g.buffer(.010), 'glass' if k == 'f' else 'glass_dark', TINT if k == 'f' else TINTD, ml, .010, edge=k == 'f')
def lids(car):
    panel(car, 'hood', 'paint', PAINT, G['hood'], surf=HS, nmax=900, squash=.75)
    if Q: s = sheet(G['hood'], offset(HS, B.nrm, .008), B.nrm, tol=.02, ang=50, edge=.01, nmax=30, cand=.15); car.add('hood', 'frame', '#1c0a0c', s.P, -s.N, s.T[:, ::-1])
    if Q == 0: s = sheet(inset(G['hood'], .0022, HS), offset(HS, B.nrm, .0125), B.nrm, tol=.006, ang=16, edge=.002, squash=.75, nmax=90); car.add('hood', 'paint', JAMB, s.P, -s.N, s.T[:, ::-1])
    recess = None; panel(car, 'tailgate', 'paint', PAINT, G['gate'].difference(G['gate_glass']), nmax=900); ring = G['gate_glass'].buffer(.006).difference(inset(G['gate_glass'], .020, B.surf)); s = sheet(ring, offset(B.surf, B.nrm, .0040), B.nrm, nmax=60, squash=1., edge=.003); car.add('tailgate', 'gloss', BLACK, s.P, s.N, s.T); glass(car, 'tailgate', inset(G['gate_glass'], .020, B.surf), 'glass_dark', TINTD, None, .0042)
def screen(car):
    g = G['screen'].buffer(-.003); y = G['ytop']; xs = np.linspace(-.62, .62, 30); band = Polygon(np.r_[np.c_[xs, y(xs) + .165], np.c_[xs[::-1], y(xs[::-1]) - .1]]); fr = g.buffer(-.024).buffer(-.02).buffer(.02); D = offset(TS, B.nrm, .002)
    s = sheet(g.difference(fr.buffer(-.004)), D, B.nrm, nmax=60, squash=1., edge=.003); car.add('body', 'frame', '#0c0d0d', s.P, s.N, s.T)
    for h, sl, c in ((fr.difference(band), 'glass', TINT), (fr.intersection(band), 'glass_band', BAND)): glass(car, 'body', largest(h), sl, c, None, .002, .005, surf=TS)
