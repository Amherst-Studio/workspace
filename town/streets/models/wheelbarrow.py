"""Wheelbarrow half full of leaves, left on the lawn."""
from _parts import *
NAME = 'wheelbarrow'; KIND = 'prop'; SKIRT = .04; SOLID = [(-.35, .35, -.7, .75)]
def lod0(m):
    g = '#3f6b52'; lo = [(-.2, -.35, .32), (.2, -.35, .32), (.24, .3, .32), (-.24, .3, .32)]; hi = [(-.3, -.6, .62), (.3, -.6, .62), (.33, .4, .6), (-.33, .4, .6)]
    for i in range(4): j = (i + 1) % 4; both(m, [lo[i], lo[j], hi[j], hi[i]], 'metal', g)
    m.poly(lo[::-1], 'metal', g); m.poly([(x * .92, y * .92, .55) for x, y, _ in hi], 'paint', '#94602f'); leafbed(m, random.Random(5), 60, lambda R: (R.uniform(-.24, .24), R.uniform(-.48, .32), .56 + R.uniform(0, .07)))
    for s in (-1, 1): beam(m, (s * .08, -.62, .2), (s * .27, .95, .5), .035, .035, 'wood', '#9b7d55'); beam(m, (s * .22, .3, .35), (s * .25, .36, -.04), .03, .03, 'metal', DARK, False)
    n = 12; W = lambda x, i: (x, -.62 + .19 * math.cos(6.2832 * i / n), .19 + .19 * math.sin(6.2832 * i / n)); [m.poly([W(-.04, i), W(.04, i), W(.04, i + 1), W(-.04, i + 1)][::1], 'paint', BLACK) for i in range(n)]; m.poly([W(.04, i) for i in range(n)], 'paint', '#2f3234'); m.poly([W(-.04, -i) for i in range(n)], 'paint', '#2f3234')
def lod1(m):
    g = '#3f6b52'; lo = [(-.2, -.35, .32), (.2, -.35, .32), (.24, .3, .32), (-.24, .3, .32)]; hi = [(-.3, -.6, .62), (.3, -.6, .62), (.33, .4, .6), (-.33, .4, .6)]
    for i in range(4): j = (i + 1) % 4; m.poly([lo[i], lo[j], hi[j], hi[i]], 'metal', g)
    m.poly(hi, 'paint', '#a4622c'); m.box(-.04, .04, -.79, -.45, .02, .36, 'paint', BLACK); [beam(m, (s * .08, -.6, .2), (s * .27, .95, .5), .035, .035, 'wood', '#9b7d55', False) for s in (-1, 1)]
