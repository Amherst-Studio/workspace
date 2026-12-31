"""Pedestrian lamp 3.6 m: fluted black post with an acorn globe, used on walks and in the little parks."""
from _parts import *
NAME = 'lamp_path'; KIND = 'prop'; SOLID = [(-.18, .18, -.18, .18)]; SKIRT = .2
def lod0(m):
    c = '#23282a'; m.lathe([(.18, -.2), (.18, .12), (.13, .2), (.12, .55), (.075, .68), (.06, .8), (.045, 2.9), (.07, 2.95), (.05, 3.0), (.1, 3.1)], n=10, slot='metal', color=c)
    m.lathe([(.1, 3.1), (.17, 3.28), (.16, 3.45), (.08, 3.62)], n=10, slot='lit_glass', color='#efe9d6'); m.lathe([(.09, 3.62), (.05, 3.68), (.012, 3.72), (0, 3.8)], n=10, slot='metal', color=c)

    # Seat a chamfered inspection cover on the sloping front facet of the post.
    outline = [(-.033, .26), (.033, .26), (.033, .45), (.022, .48), (-.022, .48), (-.033, .45)]
    face = math.cos(math.pi / 10)
    seat = [(x, -face * (.13 - .01 * (z - .2) / .35), z) for x, z in outline]
    plate(m, seat, .012, 'metal', '#41484a', 'd')
    # The collar spans the joint between the cast stem and the glass.
    m.lathe([(.095, 3.09), (.126, 3.09), (.1175, 3.145)], n=10,
            slot='metal', color='#42433c', smooth=False)

def lod1(m): pole(m, 0, 0, -.2, .6, .15, '#23282a', 4, cap=False); pole(m, 0, 0, .6, 3.1, .06, '#23282a', 4, cap=False); m.lathe([(.1, 3.1), (.17, 3.35), (0, 3.7)], n=6, slot='lit_glass', color='#efe9d6')
