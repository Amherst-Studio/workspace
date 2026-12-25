"""The Acura's body as one smooth surface, from the maker's published sizes and by eye from public pictures. Y forward, front axle at +1.3725."""
import sys, os
HL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../highlander'); sys.path.insert(0, HL); sys.path.insert(0, os.path.join(HL, '../../../_worktrees/geo/lib'))
from carkit import *
SPEC = dict(length=4.890, width=1.795, height=1.365, wheelbase=2.745, track_front=1.555, track_rear=1.535, clearance=.1587, tyre='P215/50R17', tyre_radius=.3234, tyre_width=.215, rim_radius=.2159, turning_circle=11.2)
SPEC_B = dict(tyre='P205/60R16', tyre_radius=.3262, tyre_width=.205, rim_radius=.2032)          # the wheels of the first picture
NOSE, TAIL = 2.3525, -2.5375
AX = SPEC['wheelbase'] / 2; ARC = .325; ARR = .362                      # wheel arch: height of its middle, radius
WR = SPEC['tyre_radius']
belt = lambda y: .902 + .040 * (.85 - np.clip(y, -1.7, .95))
_X = spline([.15, .20, .26, .33, .42, .52, .60, .70, .78, .85, .90, .94, 1.0, 1.1, 1.2, 1.3, 1.4], [.742, .790, .832, .862, .882, .8930, .8965, .8935, .8815, .8590, .8300, .8000, .7620, .7000, .6400, .5780, .515])
_YF = spline([.15, .19, .24, .30, .38, .46, .53, .585, .62, .66, .71, .76, .82, .90], [2.235, 2.285, 2.322, 2.342, 2.351, 2.3525, 2.348, 2.334, 2.316, 2.288, 2.248, 2.200, 2.13, 2.02])
_YR = spline([.17, .22, .28, .36, .46, .56, .62, .648, .676, .700, .76, .82, .88, .94, .975, 1.02], [2.410, 2.462, 2.502, 2.5285, 2.5375, 2.5355, 2.529, 2.511, 2.484, 2.4705, 2.4655, 2.464, 2.462, 2.457, 2.447, 2.42])
_H = spline([.90, 1.1, 1.35, 1.6, 1.85, 2.05, 2.2, 2.32], [.963, .932, .897, .864, .826, .787, .744, .690])
_D = spline([-2.55, -2.42, -2.2, -2.0, -1.8, -1.6], [.976, .991, 1.011, 1.026, 1.038, 1.046])
_RF = spline([-1.25, -1.0, -.75, -.40, -.10, .15, .35, .5], [1.292, 1.326, 1.349, 1.363, 1.360, 1.343, 1.315, 1.285])
YB = lambda x: -1.800 + .115 * (np.abs(x) / .62) ** 2                   # lower edge of the rear window
Y0 = lambda x: 1.105 - .190 * (np.abs(x) / .70) ** 2                    # lower edge of the windscreen
class TL(Skin):
    cups = [(-.080, .785, .090, .036), (-1.080, .823, .090, .036)]     # hollows behind the door handles: y, z, half length, half height
    scoop = True; YR0 = -1.66
    def z1(s, y): return .985 - .335 * sstep(.55, 1.25, y) - .235 * sstep(-1.30, -1.95, y)
    def X(s, y, z):
        w = sstep(.62, .92, z); x = _X(z - (belt(y) - .905) * w)
        x = x - .050 * np.clip((y - .85) / 1.2, 0, 2) ** 2.1 - .042 * np.clip((-y - 1.05) / 1.2, 0, 2) ** 2.0          # plan taper
        up = sstep(.90, 1.25, z); x = x - up * (.030 * np.clip((y - .1) / .8, 0, 2) ** 2 + .075 * np.clip((-y - .75) / .85, 0, 2) ** 1.9)
        x = x + .0035 * np.exp(-((z - (.700 + .018 * (.85 - y))) / .030) ** 2)                                         # soft line along the side
        for c in (AX, -AX): r = np.hypot(y - c, z - ARC); x = x + .0075 * np.exp(-(np.maximum(r - ARR - .012, 0) / .034) ** 2) * sstep(.20, .36, z)
        for dy, dz, ry, rz in s.cups: q = ((y - dy) / ry) ** 2 + ((z - dz) / rz) ** 2; x = x - .019 * np.where(q < 1, (1 - np.minimum(q, 1)) ** 1.5, 0)
        return x
    def YF(s, x, z): a = np.abs(x); return _YF(z) - .335 * (a / .9) ** 2.6 - .02 * (a / .9) ** 8 + .010 * np.exp(-(a / .05) ** 1.6) * sstep(.57, .62, z) * sstep(.72, .64, z) - .012 * sstep(.23, .26, z) * sstep(.300, .275, z) * 0
    def YR(s, x, z):
        a = np.abs(x); y = _YR(z) - .195 * (a / .87) ** 2.9
        if s.scoop: y = y - .024 * sstep(.236, .205, a) * sstep(.398, .414, z) * sstep(.603, .585, z)                      # hollow for the plate
        return y
    def H(s, x, y):
        a = np.abs(x); r = .43 + np.maximum(2.2 - y, 0) * .19; hood = _H(y) - .050 * (a / .72) ** 2.5 + .007 * sstep(r + .05, r - .05, a)
        d = Y0(x) - y; t = np.clip(d / .9, -.5, 1.4); wind = .944 + .425 * d + .040 * t * (1 - t)
        e = y - YB(x); t = np.clip(e / .82, -.5, 1.4); back = _D(YB(x)) + .002 - .036 * (a / .62) ** 2.4 + .330 * e + .055 * t * (1 - t)
        roof = _RF(y) - .044 * (a / .56) ** 2.4; deck = _D(y) - .040 * (a / .64) ** 3.2 + .0035 * np.exp(-((y + 2.40) / .05) ** 2)
        hood = np.where(y > .5, hood, -1.); return smax(smax(hood, np.where(y < -.5, deck, -1.), .01), smin(smin(wind, back, .06), roof, .09), .018)
    def F(s, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; a = np.abs(x); side = a - s.X(y, z); f = y - s.YF(x, z); r = -y - s.YR(x, z); t = z - s.H(x, y)
        kt = .120 + .02 * sstep(1.0, 1.4, y) - .080 * sstep(-2.20, -2.42, y) - .05 * sstep(2.0, 2.2, y); g = smax(smax(side, f, .19), r, .15); return smax(g, t, kt)
B = TL()
def edge(y, c, hi=88.):
    """Where the cross section at y has turned so far that its normal looks up by c (0 side, 1 straight up)."""
    y = A(y, float); a, b = np.full(len(y), 2.), np.full(len(y), hi); O = np.c_[np.full(len(y), .25), y, np.full(len(y), .86)]
    for _ in range(22): m = (a + b) / 2; t = np.radians(m); p = B.cast(O, np.c_[np.cos(t), 0 * t, np.sin(t)], 1.3); n = B.grad(p); u = n[:, 2] / np.hypot(n[:, 0], n[:, 2]) < c; a = np.where(u, m, a); b = np.where(u, b, m)
    return p
