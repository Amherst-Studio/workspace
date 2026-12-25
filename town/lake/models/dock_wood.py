"""Straight wooden dock section 1.22 x 4.88 m on galvanised pipe posts."""
from _parts import *
NAME = 'dock_wood'; KIND = 'large'; SKIRT = 1.6; SOLID = []
GREY = ('#8d8578', '#837a6c', '#978f82', '#7a7266'); FRAME = '#6c6355'

def deck(m, x0, x1, y0, y1, n, seed, z=.40):
    """n boards running across (along X) from y0 down to y1, 1 cm gaps."""
    R = random.Random(seed); p = (y0 - y1) / n; last = None
    for i in range(n):
        c = R.choice([g for g in GREY if g != last]); last = c; d = R.uniform(-.006, .006); t = y0 - i * p
        m.box(x0 + d, x1 + d, t - p + .005, t - .005, z - .038, z, 'wood', c, 'd')

def post(m, x, y, z1=.75):
    """Pipe post outside the deck edge, its flange collar and the bracket to the frame."""
    pole(m, x, y, -1.6, z1, .03)
    m.tube((x, y, .25), (x, y, .405), .048, n=8, slot='metal', color=STEEL)
    s = -1 if x > 0 else 1
    m.box(x + s * .03, x + s * .085, y - .06, y + .06, .26, .355, 'metal', STEEL)

def lod0(m):
    deck(m, -.61, .61, 0, -4.88, 33, 3)
    for x in (-.555, 0, .555): m.box(x - .025, x + .025, -4.86, -.02, .21, .362, 'wood', FRAME)
    for y in (-.02, -4.86): m.box(-.53, .53, y - .025, y + .015, .215, .36, 'wood', FRAME)
    for y in (-.15, -2.44, -4.73):
        for x in (-.66, .66): post(m, x, y)

def lod1(m):
    for i in range(8): m.box(-.61, .61, -(i + 1) * .61, -i * .61 - .008, .362, .40, 'wood', GREY[(0, 1, 2, 0, 3, 1, 2, 3)[i]], 'd')
    for x in (-.555, .555): m.box(x - .025, x + .025, -4.86, -.02, .21, .362, 'wood', FRAME, 'ud')
    for y in (-.15, -2.44, -4.73):
        for x in (-.66, .66): pole(m, x, y, -1.6, .75, .035, n=4, cap=False)
