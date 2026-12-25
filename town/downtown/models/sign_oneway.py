"""ONE WAY arrow on a post (points to its right hand, seen from the front)."""
from _parts import *
import sign_access as S
NAME = 'sign_oneway'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m, lod=0):
    S.post(m, 2.3); S.board(m, .75, 1.98, 2.26, BLACK); m.poly([(x, -.022, z) for x, z in ((-.34, 2.05), (.14, 2.05), (.14, 2.0), (.35, 2.12), (.14, 2.24), (.14, 2.19), (-.34, 2.19))], 'paint', WHITE)
    if not lod: text(m, 'ONE WAY', -.06, -.024, 2.085, .072, BLACK)
def lod1(m): lod0(m, 1)
