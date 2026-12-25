"""Wooden utility pole 11 m with cross-arm, pole-top transformer, street-side riser and stapled notices. Wires hang from the points in WIRES."""
from _parts import *
NAME = 'pole_utility'; KIND = 'large'; SOLID = [(-.17, .17, -.17, .17)]; SKIRT = .3
WIRES = [(-1.05, 0, 10.42), (0, 0, 11.12), (1.05, 0, 10.42), (0, -.18, 8.3), (0, -.2, 7.0)]
W = '#6f5c48'
def lod0(m, tr=1):
    m.lathe([(.17, -.3), (.155, 3), (.13, 8), (.11, 11)], n=10, slot='wood', color=W); disc(m, 0, 0, 11, .11, '#5a4b3b', 10, 'wood')
    m.box(-1.2, 1.2, .12, .22, 10.12, 10.24, 'wood', '#7b6852')
    for s in (-1, 1): beam(m, (s * .75, .17, 10.12), (s * .1, .13, 9.5), .04, .02, 'metal', GALV, False); m.lathe([(.02, 10.24), (.055, 10.3), (.03, 10.34), (.05, 10.39), (0, 10.43)], n=7, center=(s * 1.05, .17), slot='metal_panel', color='#6b4b3b')
    m.lathe([(.05, 11.0), (.055, 11.05), (0, 11.13)], n=7, slot='metal_panel', color='#6b4b3b')
    if tr:
        m.lathe([(.24, 8.75), (.26, 8.8), (.26, 9.6), (.2, 9.68), (0, 9.7)], n=12, center=(0, -.42), slot='metal', color='#8f9593'); m.poly([(.24 * math.cos(-6.2832 * i / 12), -.42 + .24 * math.sin(-6.2832 * i / 12), 8.75) for i in range(12)], 'metal', '#7f8583')
        for x in (-.1, .1): m.lathe([(.035, 9.69), (.05, 9.75), (.03, 9.8), (.02, 9.95)], n=6, center=(x, -.42), slot='metal_panel', color='#6b4b3b')
        m.box(-.06, .06, -.18, -.1, 8.9, 9.5, 'metal', GALV); rod(m, (.1, -.42, 9.95), (.6, .1, 10.12), .007, BLACK, 4); rod(m, (0, -.68, 8.95), (0, -.16, 8.3), .012, BLACK, 4)
    for x, r, h in ((.12, .035, 7.0), (-.1, .05, 3.2)): rod(m, (x, -.145, -.1), (x * .9, -.13, h), r, '#8d9190' if x > 0 else '#5f6365', 7, caps=True)
    m.box(-.045, .045, -.24, -.155, 7.0, 7.05, 'metal', GALV); m.box(-.09, .09, -.2, -.15, 1.7, 1.95, 'metal', '#a9adad')if 0 else None
    for i, (z, a, c, w, h) in enumerate(((1.25, 2.2, '#e5dfc9', .1, .28), (1.6, 2.6, '#d98d3a', .09, .2), (1.32, .6, '#8fb4c9', .1, .27), (1.7, .4, '#ece9df', .1, .26), (1.05, 1.1, '#d9c5cf', .09, .2))):
        r = .172; both(m, [(r * math.cos(a) - w * math.sin(a) * s, r * math.sin(a) + w * math.cos(a) * s, z + k) for s, k in ((-1, 0), (1, .01), (1, h + .01), (-1, h))], 'paint', c)
    m.box(-.05, .05, -.166, -.16, 2.1, 2.2, 'metal', '#d8dada', 'b')
def lod1(m, tr=1):
    pole(m, 0, 0, -.3, 11, .16, W, 5, 'wood', True, .11); m.box(-1.2, 1.2, .12, .22, 10.12, 10.24, 'wood', '#7b6852', 'lr')
    if tr: pole(m, 0, -.42, 8.75, 9.68, .25, '#8f9593', 6)
