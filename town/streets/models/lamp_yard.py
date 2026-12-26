"""Lantern on a 2.1 m post beside a front walk."""
from _parts import *
NAME = 'lamp_yard'; KIND = 'prop'; SKIRT = .2; SOLID = [(-.09, .09, -.09, .09)]
def lod0(m):
    k = '#1f2224'; pole(m, 0, 0, -.2, 1.62, .04, k, 8); m.lathe([(.075, 0), (.06, .14), (.04, .2)], n=8, slot='metal', color=k); beam(m, (-.2, 0, 1.42), (.2, 0, 1.42), .02, .02, 'metal', k)
    a, b = .075, .12; Q = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; lo, hi = Q(a, 1.66), Q(b, 1.94)
    for i in range(4): j = (i + 1) % 4; m.poly([lo[i], lo[j], hi[j], hi[i]], 'lit_glass', '#f3dca6'); rod(m, lo[i], hi[i], .009, k, 4); m.poly([Q(.15, 1.94)[i], Q(.15, 1.94)[j], (0, 0, 2.1)], 'metal', k)
    m.poly(Q(.15, 1.94)[::-1], 'metal', k); m.box(-.08, .08, -.08, .08, 1.62, 1.66, 'metal', k); m.lathe([(.015, 2.09), (.025, 2.12), (0, 2.16)], n=6, slot='metal', color=k)
def lod1(m): pole(m, 0, 0, -.2, 1.64, .04, '#1f2224', 4, cap=False); m.box(-.09, .09, -.09, .09, 1.66, 1.94, 'lit_glass', '#f3dca6', 'du'); [m.poly([((-.15, -.15, 1.94), (.15, -.15, 1.94), (.15, .15, 1.94), (-.15, .15, 1.94))[i], ((-.15, -.15, 1.94), (.15, -.15, 1.94), (.15, .15, 1.94), (-.15, .15, 1.94))[(i + 1) % 4], (0, 0, 2.1)], 'metal', '#1f2224') for i in range(4)]
