"""Stop sign where a lot or alley meets the street."""
from _parts import *
import sign_access as S
NAME = 'sign_stop'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def octo(r, z): return [(r * math.cos(.3927 + k * .7854), z + r * math.sin(.3927 + k * .7854)) for k in range(8)]
def lod0(m, lod=0):
    S.post(m, 2.7)
    for r, y, c in ((.33, -.018, WHITE), (.3, -.022, '#b3231d')): m.poly([(x, y, z) for x, z in octo(r, 2.35)], 'paint', c)
    m.poly([(x, -.013, z) for x, z in octo(.33, 2.35)][::-1], 'metal', '#9fa3a4')
    if lod: m.poly([(-.2, -.026, 2.27), (.2, -.026, 2.27), (.2, -.026, 2.42), (-.2, -.026, 2.42)], 'paint', '#dfa9a5')
    else: text(m, 'STOP', 0, -.023, 2.25, .19, WHITE)
def lod1(m): lod0(m, 1)
