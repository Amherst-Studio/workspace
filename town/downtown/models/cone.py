"""Traffic cone, sun-bleached."""
from _parts import *
NAME = 'cone'; KIND = 'prop'; LIE = True
def lod0(m): m.box(-.18, .18, -.18, .18, 0, .03, 'metal_panel', '#c25a24', 'd'); m.lathe([(.13, .03), (.095, .28)], n=12, slot='metal_panel', color='#dd6a2a'); m.lathe([(.095, .28), (.07, .44)], n=12, slot='metal_panel', color='#e8e4da'); m.lathe([(.07, .44), (.035, .7), (0, .7)], n=12, slot='metal_panel', color='#dd6a2a')
def lod1(m): m.box(-.18, .18, -.18, .18, 0, .03, 'metal_panel', '#c25a24', 'd'); m.lathe([(.13, .03), (.035, .7)], n=5, slot='metal_panel', color='#e08a5a')
