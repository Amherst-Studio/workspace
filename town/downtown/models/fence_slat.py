"""Chain-link panel with green privacy slats, 2.4 x 1.8 m: hides bins from neighbours."""
from _parts import *
NAME = 'fence_slat'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.05, .05)]; SKIRT = .3
def lod0(m, h=1.8):
    R = random.Random(8)
    for x in (-1.2, 1.2): pole(m, x, 0, -.3, h + .06, .03, GALV, 6)
    rod(m, (-1.2, 0, h), (1.2, 0, h), .021, GALV, 6)
    for i in range(27):
        x = -1.15 + i * .0865
        if i in (11, 19): continue
        t = R.uniform(-.01, .01); c = R.choice(('#3f5b48', '#456350', '#395341')); both(m, [(x - .034, t, .07), (x + .034, t, .07), (x + .034, t, h - .05 + R.uniform(-.03, .01)), (x - .034, t, h - .05)], 'metal_panel', c)
    weld(m, -1.17, 1.17, .05, h - .02, -.03, .009, .3, GALV)

    # Folded bottom channel captures the slat ends, and the rail sockets
    # follow the panel height.
    channel = [(-.016, .052), (.016, .052), (.016, .098), (.012, .098),
               (.012, .075), (-.012, .075), (-.012, .098), (-.016, .098)]
    m.extrude(channel, -1.155, 1.155, 'metal_panel', '#4c5951')
    for side in (-1, 1):
        m.tube((side * 1.2, 0, h), (side * 1.139, 0, h), .027, .019,
               n=6, slot='metal', color=STEEL, caps=False)

def lod1(m, h=1.8):
    for x in (-1.2, 1.2): m.box(x - .025, x + .025, -.025, .025, -.3, h + .05, 'metal', GALV, 'd')
    m.box(-1.17, 1.17, -.008, .008, .07, h - .03, 'metal_panel', '#3f5b48', 'd'); m.box(-1.17, 1.17, -.02, .02, h - .02, h + .02, 'metal', GALV, 'lr')
