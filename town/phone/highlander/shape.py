"""The Highlander's body as one smooth surface, from published sizes and by eye from public pictures. Y forward, front axle at +1.3575."""
from carkit import *
SPEC = dict(length=4.689, width=1.826, height=1.735, wheelbase=2.715, track_front=1.575, track_rear=1.555, clearance=.185, tyre='P225/65R17', tyre_radius=.362, tyre_width=.225, rim_radius=.2159, turning_circle=11.4)
NOSE, TAIL = 2.265, -2.424
AX = SPEC['wheelbase'] / 2; ARC = .37; ARR = .405                       # wheel arch: height of its middle, radius
WR = SPEC['tyre_radius']
belt = lambda y: 1.078 + .034 * (.85 - np.clip(y, -2., .85))
_X = spline([.18, .275, .34, .42, .52, .62, .74, .86, .96, 1.02, 1.07, 1.11, 1.16, 1.30, 1.45, 1.60], [.735, .800, .846, .874, .889, .8965, .9000, .8975, .8905, .8815, .868, .848, .8240, .776, .722, .664])
_YF = spline([.16, .24, .30, .37, .47, .57, .64, .69, .725, .76, .84, .92, 1.0], [2.05, 2.135, 2.205, 2.243, 2.261, 2.265, 2.259, 2.243, 2.212, 2.198, 2.182, 2.160, 2.125])
_YR = spline([.20, .30, .36, .45, .55, .65, .695, .735, .78, .90, 1.02, 1.10, 1.20, 1.35, 1.50, 1.62], [2.27, 2.354, 2.393, 2.4155, 2.424, 2.4145, 2.4010, 2.350, 2.334, 2.330, 2.322, 2.300, 2.258, 2.188, 2.108, 2.040])
_H = spline([1.0, 1.25, 1.5, 1.75, 1.95, 2.10, 2.25], [1.155, 1.135, 1.105, 1.066, 1.024, .982, .925])
_RF = spline([-2.15, -1.95, -1.5, -1.0, -.5, 0., .3, .5], [1.577, 1.600, 1.636, 1.655, 1.661, 1.652, 1.630, 1.606])
class Highlander(Skin):
    dents = [(.905, .3015, .868, .030, .0060), (.905, .775, .845, .034, .0075)]    # x side, y, z, radius, depth: the two dings of the front right door
    cups = [(-.055, 1.004, .064, .043), (-1.030, 1.040, .064, .043)]              # hollows behind the door handles: y, z, half length, half height
    def z1(s, y): return 1.25 - .47 * sstep(.45, 1.15, y)
    def X(s, y, z):
        w = sstep(.70, 1.0, z); x = _X(z - (belt(y) - 1.10) * w)
        x = x - .040 * np.clip((y - .75) / 1.2, 0, 2) ** 2.2 - .030 * np.clip((-y - 1.0) / 1.1, 0, 2) ** 2.2          # plan taper
        up = sstep(1.05, 1.5, z); x = x - up * (.030 * np.clip((y - .1) / .8, 0, 2) ** 2 + .035 * np.clip((-y - .9) / 1.05, 0, 2) ** 2)
        for c in (AX, -AX):                                             # flared arches: a firm lip that melts into the side
            r = np.hypot(y - c, z - ARC); x = x + .0165 * np.exp(-(np.maximum(r - ARR - .028, 0) / .050) ** 2) * sstep(.24, .40, z) + .004 * np.exp(-(np.maximum(r - ARR, 0) / .010) ** 2)
        for dy, dz, ry, rz in s.cups: q = ((y - dy) / ry) ** 2 + ((z - dz) / rz) ** 2; x = x - .021 * np.where(q < 1, (1 - np.minimum(q, 1)) ** 1.5, 0)
        return x
    def YF(s, x, z):
        a = np.abs(x); y = _YF(z) - .285 * (a / .9) ** 2.7 - .02 * (a / .9) ** 8
        va = sstep(.44, .40, a + .45 * (z - .33)) * sstep(.445, .425, z); return y - .009 * va                     # shallow raised middle of the lower bumper
    def YR(s, x, z): a = np.abs(x); return _YR(z) - .150 * (a / .85) ** 3.0
    def H(s, x, y):
        a = np.abs(x); r = .45 + (2.12 - y) * .205; hood = _H(y) - .058 * (a / .75) ** 2.4 + .010 * sstep(r + .045, r - .045, a)
        y0 = 1.235 - .200 * (a / .72) ** 2; t = np.clip((y0 - y) / .95, -.5, 1.4); wind = 1.128 + .527 * (y0 - y) + .052 * t * (1 - t)
        roof = _RF(y) - .055 * (a / .6) ** 2.4; return smax(hood, smin(wind, roof, .10), .02)
    def F(s, p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]; a = np.abs(x); side = a - s.X(y, z); f = y - s.YF(x, z); r = -y - s.YR(x, z); t = z - s.H(x, y)
        kt = .115 + .05 * sstep(1.0, 1.4, y); g = smax(smax(side, f, .20), r, .17); g = smax(g, t, np.where(y > 1.9, .11, kt))
        for dx, dy, dz, rad, dep in s.dents:
            q = np.hypot(y - dy, z - dz) / rad; m = (x > .5) & (q < 2.2); g = g + np.where(m, dep * np.exp(-q ** 2 * 1.9) - dep * .16 * np.exp(-((q - 1.35) / .35) ** 2), 0)
        return g
B = Highlander()
def ztop_front(x): a = np.abs(x); return np.interp(a, [0, .30, .42, .52, .58, .68, .80], [.9330, .9285, .9185, .9025, .9035, .9150, .9270])   # front edge of the hood
hood_x = CubicSpline([1.02, 1.2, 1.5, 1.75, 1.92], [.712, .738, .742, .728, .700], bc_type='natural')
