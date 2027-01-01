"""The same dumpster with one lid thrown back and full of bags and boxes."""
from _parts import *
import dumpster as D
NAME = 'dumpster_open'; KIND = 'prop'; LIE = True
def lod0(m):
    D.body(m); D.lid(m, -.93, -.01); plate(m, [(.93, .83, 1.52), (.01, .83, 1.52), (.01, .93, .5), (.93, .93, .5)][::-1], .035, 'metal_panel', '#2a2c2d')
    m.poly([(.03, -.78, 1.155), (.89, -.78, 1.155), (.89, .77, 1.52), (.03, .77, 1.52)], 'metal', '#151617')
    bag(m, .3, -.35, 1.22, .27, .36, '#202223', 6, 1); bag(m, .66, .2, 1.34, .26, .32, '#e4e4df', 6, 2)
    plate(m, [(.08, .25, 1.45), (.45, .1, 1.45), (.6, .62, 1.72), (.2, .72, 1.72)], .02, 'paint', '#a98458')

    D.grip(m, -.47)
    # Tapered ribs on the outward side of the folded lid.
    slope = .1 / 1.02
    skin = .035 * math.hypot(1, slope)
    for x in (.27, .67):
        base = [(x + dx, .83 + (1.52 - z) * slope + skin, z)
                for dx, z in ((.065, .81), (-.065, .81), (-.065, 1.42), (.065, 1.42))]
        cap = [(x + dx, .83 + (1.52 - z) * slope + skin + .021, z)
               for dx, z in ((.039, .86), (-.039, .86), (-.039, 1.37), (.039, 1.37))]
        m.poly(cap, 'metal_panel', '#3a3d3e')
        for i in range(4):
            m.poly([base[i-1], base[i], cap[i], cap[i-1]], 'metal_panel', '#3a3d3e')

def lod1(m): D.body(m, 1); D.lid(m, -.93, -.01, 1); plate(m, [(.93, .83, 1.52), (.01, .83, 1.52), (.01, .93, .5), (.93, .93, .5)][::-1], .035, 'metal_panel', '#2a2c2d'); m.poly([(.03, -.7, 1.3), (.89, -.7, 1.3), (.89, .75, 1.7), (.03, .75, 1.7)], 'metal_panel', '#202223')
