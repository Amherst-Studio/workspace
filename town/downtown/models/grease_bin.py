"""Used cooking oil bin of a restaurant: squat steel tank with a hinged chute, streaked down the front."""
from _parts import *
NAME = 'grease_bin'; KIND = 'prop'; LIE = True
def lod0(m):
    C = '#4a4d48'
    m.extrude([(-.42, .12), (.42, .12), (.42, 1.08), (-.2, 1.08), (-.42, .9)], -.62, .62, 'metal', C)
    m.box(-.66, .66, -.46, .46, .06, .12, 'metal', '#3a3c39'); [m.box(x - .05, x + .05, -.4, .4, 0, .06, 'metal', DARK, 'u') for x in (-.5, .5)]
    plate(m, [(-.35, -.12, 1.085), (.35, -.12, 1.085), (.35, .34, 1.085), (-.35, .34, 1.085)], .05, 'metal', '#3f423e'); rod(m, (-.12, -.14, 1.17), (.12, -.14, 1.17), .012, STEEL, caps=True)
    for x in (-.1, .1): m.box(x - .012, x + .012, -.15, -.11, 1.135, 1.17, 'metal', STEEL, 'd')
    for a, b, z in ((-.3, -.18, .3), (-.1, .06, .16), (.15, .22, .42)): m.poly([(a, -.424, z), (b, -.424, z + .05), (b - .01, -.424, .88), (a + .02, -.424, .88)], 'glass', '#241d12')
    m.poly([(-.26, -.427, .5), (.28, -.427, .5), (.28, -.427, .74), (-.26, -.427, .74)], 'paint', '#d9c94a'); text(m, 'OIL ONLY', .01, -.43, .57, .09, '#22231f')
    for s in (-1, 1): m.box(*sorted((s * .624, s * .7)), -.3, .3, .6, .68, 'metal', C)
    # Pressed lid ribs and a removable hexagonal service cap.
    for x in (-.2, .2):
        m.box(x - .023, x + .023, -.08, .30, 1.135, 1.153, 'metal', '#555b55', 'd')
    m.lathe([(.072, 1.08), (.072, 1.094), (.044, 1.094), (.044, 1.13)],
            n=6, center=(.48, .14), slot='metal', color=STEEL, smooth=False)
    disc(m, .48, .14, 1.13, .044, GALV, n=6)

def lod1(m): m.extrude([(-.42, .0), (.42, .0), (.42, 1.1), (-.2, 1.1), (-.42, .9)], -.62, .62, 'metal', '#4a4d48'); m.poly([(-.26, -.427, .5), (.28, -.427, .5), (.28, -.427, .74), (-.26, -.427, .74)], 'paint', '#d9c94a')
