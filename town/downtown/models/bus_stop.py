"""Bus stop flag and timetable case on a round post."""
from _parts import *
NAME = 'bus_stop'; KIND = 'prop'; SOLID = [(-.05, .05, -.05, .05)]; SKIRT = .2
def lod0(m): pole(m, 0, 0, -.2, 2.9, .03, GALV, 8); m.box(-.23, .23, -.045, -.032, 2.25, 2.85, 'paint', '#1f5a74'); text(m, 'BUS', 0, -.046, 2.62, .14, WHITE); text(m, 'STOP', 0, -.046, 2.44, .12, WHITE); m.box(-.17, .17, -.044, -.03, 2.28, 2.37, 'paint', '#e2b53a', 'b')if 0 else None; m.box(-.13, .13, -.06, -.032, 1.25, 1.65, 'metal', '#3b4043'); m.box(-.11, .11, -.064, -.06, 1.28, 1.62, 'paint', '#e8e8e2', 'b'); [m.box(-.09, .09, -.068, -.064, z, z + .015, 'paint', '#6a7074', 'b') for z in (1.34, 1.4, 1.46, 1.52)]
def lod1(m): pole(m, 0, 0, -.2, 2.9, .03, GALV, 4, cap=False); m.box(-.23, .23, -.045, -.032, 2.25, 2.85, 'paint', '#1f5a74'); m.box(-.15, .15, -.05, -.045, 2.42, 2.74, 'paint', '#a9c2cb', 'budlr'); m.box(-.13, .13, -.06, -.032, 1.25, 1.65, 'paint', '#d5d6d2')
