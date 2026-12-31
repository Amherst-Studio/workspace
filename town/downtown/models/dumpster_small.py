"""Rear-load container, 2 cubic yards, on casters, with a sloped plastic lid: small shops and houses let to students."""
from _parts import *
NAME = 'dumpster_small'; KIND = 'prop'; LIE = True
def lod0(m):
    m.extrude([(-.42, .2), (.45, .2), (.5, 1.2), (-.62, .98)], -.9, .9, 'metal', 'accent')
    for x in (-.93, .9): m.box(x, x + .03, -.5, .42, .5, .56, 'metal', 'accent')
    for x in (-.45, .45): m.box(x - .025, x + .025, .5, .54, .3, 1.15, 'metal', 'accent', 'f')
    plate(m, [(-.94, -.7, 1.0), (.94, -.7, 1.0), (.94, .52, 1.235), (-.94, .52, 1.235)], .04, 'metal_panel', '#33373a')
    for x in (-.4, .4): beam(m, (x, -.6, 1.08), (x, .4, 1.272), .06, .03, 'metal_panel', '#2d3033', False)
    for x in (-.72, .72):
        for y in (-.3, .33): m.box(x - .05, x + .05, y - .03, y + .03, .13, .2, 'metal', DARK, 'ud'); m.tube((x - .025, y, .07), (x + .025, y, .07), .07, n=8, slot='metal', color='#222')if 0 else m.tube((x - .025, y, .075), (x + .025, y, .075), .075, n=8, slot='metal', color='#1e1f20')
    m.poly([(-.55, -.548, .72), (.1, -.548, .72), (.1, -.553, .74), (-.55, -.553, .74)], 'metal', RUST) if 0 else None
    # Stiffening ribs follow the sloped face of the bin.
    for x in (-.34, .34):
        plate(m, [(x - .045, -.46, .356), (x + .045, -.46, .356),
                  (x + .065, -.58, .824), (x - .065, -.58, .824)],
              .027, 'metal', '#515b55', 'd')
    # Seat the handle on the outer face of the tilted lid.
    slope = .235 / 1.22
    profile = [(-.16, 0), (-.115, 0), (-.115, .047), (.115, .047),
               (.115, 0), (.16, 0), (.16, .08), (-.16, .08)]
    front, back = [[(x, y, 1 + (y + .7) * slope + .04 * math.hypot(1, slope) + h)
                    for x, h in profile] for y in (-.57, -.522)]
    m.poly(front, 'metal_panel', '#272b2d')
    m.poly(back[::-1], 'metal_panel', '#272b2d')
    for i, j in ((1, 2), (2, 3), (3, 4), (5, 6), (6, 7), (7, 0)):
        m.poly([front[i], back[i], back[j], front[j]], 'metal_panel', '#272b2d')

def lod1(m):
    m.extrude([(-.42, .1), (.45, .1), (.5, 1.2), (-.62, .98)], -.9, .9, 'metal', 'accent'); plate(m, [(-.94, -.7, 1.0), (.94, -.7, 1.0), (.94, .52, 1.235), (-.94, .52, 1.235)], .04, 'metal_panel', '#33373a')
