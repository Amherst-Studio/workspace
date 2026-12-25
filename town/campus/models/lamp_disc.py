"""Walk lamp 4.6 m: straight dark post, thin round head on a short stem, as on the newer walks."""
from _parts import *
NAME = 'lamp_disc'; KIND = 'prop'; SKIRT = .25; SOLID = [(-.14, .14, -.14, .14)]
def lod0(m, lod=0):
    c = '#2c3133'; n = 6 if lod else 12; m.lathe([(.12, -.25), (.05, 4.42)] if lod else [(.13, -.25), (.13, .1), (.075, .14), (.06, .6), (.05, 4.25)], n=4 if lod else 10, slot='metal', color=c); m.lathe([(.32, 4.48), (.3, 4.58), (0, 4.64)] if lod else [(.05, 4.25), (.05, 4.42), (.31, 4.5), (.33, 4.55), (.2, 4.62), (0, 4.64)], n=n, slot='metal', color=c)
    m.poly([(.27 * math.cos(-6.2832 * i / n), .27 * math.sin(-6.2832 * i / n), 4.47) for i in range(n)], 'lit_glass', '#f2ead2')
    if not lod: m.box(-.045, .045, -.066, -.05, .45, .68, 'metal', '#3b4143', 'b')
def lod1(m): lod0(m, 1)
