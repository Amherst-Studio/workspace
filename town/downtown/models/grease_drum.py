"""Two 55 gallon drums with a funnel lid on a spill pallet, for fryer oil at the small kitchens."""
from _parts import *
NAME = 'grease_drum'; KIND = 'prop'; LIE = True
def drum(m, x, y, c, n):
    m.lathe([(.285, .16), (.285, .44), (.3, .46), (.285, .48), (.285, .74), (.3, .76), (.285, .78), (.285, 1.04)], n=n, center=(x, y), slot='metal', color=c); disc(m, x, y, 1.03, .28, '#3a3b39', n)
def lod0(m):
    m.box(-.68, .68, -.38, .38, .0, .15, 'metal_panel', '#2f3a30', 'd'); m.box(-.62, .62, -.32, .32, .15, .16, 'metal', '#1b1c1a', 'd')
    drum(m, -.32, 0, '#34506e', 12); drum(m, .32, .02, '#5d5f5c', 12); pole(m, .32, .02, 1.035, 1.13, .05, STEEL, 8); m.lathe([(.05, 1.135), (.17, 1.25)], n=10, center=(-.32, 0), slot='metal', color=GALV)
    # Seat the funnel against the drum lid and roll its edge into a darker throat.
    m.lathe([(.05, 1.03), (.05, 1.135)], n=10, center=(-.32, 0), slot='metal', color=STEEL, smooth=False)
    m.lathe([(.17, 1.25), (.162, 1.25)], n=10, center=(-.32, 0), slot='metal', color=GALV, smooth=False)
    m.lathe([(.162, 1.25), (.043, 1.135)], n=10, center=(-.32, 0), slot='metal', color=STEEL, smooth=False)

def lod1(m): m.box(-.68, .68, -.38, .38, 0, .15, 'metal_panel', '#2f3a30', 'd'); [pole(m, x, 0, .15, 1.04, .29, c, 6) for x, c in ((-.32, '#34506e'), (.32, '#5d5f5c'))]
