"""ONE WAY arrow on a post (points to its right hand, seen from the front)."""
from _parts import *
import sign_access as S
NAME = 'sign_oneway'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m, lod=0):
    S.post(m, 2.3); S.board(m, .75, 1.98, 2.26, BLACK); m.poly([(x, -.022, z) for x, z in ((-.34, 2.05), (.14, 2.05), (.14, 2.0), (.35, 2.12), (.14, 2.24), (.14, 2.19), (-.34, 2.19))], 'paint', WHITE)
    if not lod:
        text(m, 'ONE WAY', -.06, -.024, 2.085, .072, BLACK)
        for z in (2.016, 2.224):
            m.box(-.064, -.03, -.013, .009, z - .014, z + .014, 'metal', STEEL, 'fr')
            m.box(.03, .064, -.013, .009, z - .014, z + .014, 'metal', STEEL, 'fl')
            m.box(-.008, .008, -.026, -.018, z - .008, z + .008, 'metal', GALV, 'b')
def lod1(m): lod0(m, 1)
