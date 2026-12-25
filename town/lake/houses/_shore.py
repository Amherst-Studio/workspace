"""Shared by the houses of the stretch from the owner's picture. The lake is toward -Y, the ground falls that way; z = 0 is the ground behind the house."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from cottage import House, bar, bx
from roofs import roof
FALL = .07
class K(House):
    def __init__(s, fall=FALL): s.E = [dict(yaw=0)]; s.g = lambda x, y: min(0, (y - 6) * fall)
S = {'s': ((1, 0), (0, -1), 0), 'n': ((-1, 0), (0, 1), math.pi), 'e': ((0, 1), (1, 0), math.pi / 2), 'w': ((0, -1), (-1, 0), -math.pi / 2)}
class Wall:
    """Side s n e w of a box; t metres from its middle, to the right as seen from outside for s... along the wall's own direction."""
    def __init__(s, side, x, y): s.u, s.n, s.yaw = S[side]; s.x, s.y = x, y
    def p(s, t, z, o=0.): return (s.x + s.u[0] * t + s.n[0] * o, s.y + s.u[1] * t + s.n[1] * o, z)
    def quad(s, m, a, b, z0, z1, slot, col, o=0.): m.poly([s.p(a, z0, o), s.p(b, z0, o), s.p(b, z1, o), s.p(a, z1, o)], slot, col)
    def piece(s, m, P, lod, n, t, z, w, h, sx=1, sz=1): P.append((n, *s.p(t, z), s.yaw, sx, sz)) if lod == 0 else s.quad(m, t - w * sx / 2, t + w * sx / 2, z, z + h * sz, 'glass' if 'win' in n or 'patio' in n else 'paint', '#26323a' if 'win' in n or 'patio' in n else '#6e2a26', .012)
def slab(m, x0, x1, y0, y1, z0, z1, slot, col, under=False): bx(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, slot, col, under)
def trim_board(m, w, a, b, z0, z1, col, d=.024): m.poly([w.p(a, z0, d), w.p(b, z0, d), w.p(b, z1, d), w.p(a, z1, d)], 'paint', col); m.poly([w.p(a, z1, d), w.p(b, z1, d), w.p(b, z1), w.p(a, z1)], 'paint', col); m.poly([w.p(a, z0), w.p(a, z0, d), w.p(a, z1, d), w.p(a, z1)], 'paint', col); m.poly([w.p(b, z0, d), w.p(b, z0), w.p(b, z1), w.p(b, z1, d)], 'paint', col)
