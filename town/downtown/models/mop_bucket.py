"""Yellow mop bucket with the mop stood in it to dry."""
from _parts import *
NAME = 'mop_bucket'; KIND = 'prop'; LIE = True
def lod0(m):
    y = '#d8a520'; m.extrude([(-.17, .08), (.17, .08), (.2, .42), (-.2, .42)], -.2, .28, 'metal_panel', y); m.poly([(-.18, -.18, .425), (.26, -.18, .425), (.26, .18, .425), (-.18, .18, .425)], 'metal_panel', '#5c5a4c')
    m.box(-.2, .02, -.14, .14, .43, .62, 'metal_panel', y, 'd'); rod(m, (-.09, -.16, .6), (-.09, -.42, .78), .012, STEEL)
    for a in (-.15, .22):
        for b in (-.13, .13): m.tube((a - .015, b, .04), (a + .015, b, .04), .04, n=6, slot='metal', color='#222324')
    rod(m, (.14, 0, .43), (.2, .14, 1.42), .013, '#a88a5a', 6, 'wood', True)
    # Lever pivot and a rubber grip tapered onto the shaft.
    m.box(-.113, -.067, -.17, -.14, .555, .616, 'metal', GALV, 'b')
    m.tube((-.09, -.29, .69), (-.09, -.3082, .7026), .012, .021, n=5, slot='paint', color=DARK, caps=False)
    rod(m, (-.09, -.3082, .7026), (-.09, -.394, .762), .021, DARK, 5, 'paint')
    m.tube((-.09, -.394, .762), (-.09, -.4096, .7728), .021, .012, n=5, slot='paint', color=DARK, caps=False)
def lod1(m): m.box(-.2, .28, -.19, .19, .05, .42, 'metal_panel', '#d8a520', 'd'); m.box(-.2, .02, -.14, .14, .43, .62, 'metal_panel', '#d8a520', 'd'); beam(m, (.14, 0, .43), (.2, .14, 1.42), .025, .025, 'wood', '#a88a5a', False)
