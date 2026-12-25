"""Orange reflective stake that shows the plough driver where the kerb is."""
from _parts import *
NAME = 'snow_stake'; KIND = 'prop'; SOLID = []; SKIRT = .1
def lod0(m): pole(m, 0, 0, -.1, 1.2, .009, '#e0661f', 6, 'paint'); m.lathe([(.013, .95), (.013, 1.1)], n=6, slot='paint', color='#e9e8e2')
def lod1(m): pole(m, 0, 0, -.1, 1.2, .012, '#e0661f', 3, 'paint')
