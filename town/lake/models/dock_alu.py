"""Low aluminium dock section 1.22 x 3.05 m with ribbed panels, pipe legs and launch wheels."""
from _parts import *
NAME = 'dock_alu'; KIND = 'large'; SKIRT = 1.6; SOLID = []
PANEL, RIB, ALU = '#aeb2b2', '#c6c9c8', '#989d9f'; LEGS = [(x, y) for x in (-.66, .66) for y in (-.35, -2.8)]

def wheel(m, x, y, z, r=.12):
    for q, c, h in ((r, '#2c2e30', .03), (r * .45, GALV, .036)):
        m.tube((x - h, y, z), (x + h, y, z), q, n=10, slot='paint' if q == r else 'metal', color=c)

def lod0(m):
    for a, b in ((-.01, -1.52), (-1.53, -3.04)):
        m.box(-.575, .575, b, a, .28, .322, 'metal', PANEL)
        for i in range(14):
            y = a - .07 - i * .106; m.box(-.55, .55, y - .022, y + .022, .322, .33, 'metal', RIB, 'dlr')
    for s in (-1, 1):
        m.box(s * .575, s * .61, -3.05, 0, .23, .332, 'metal', ALU)
    for y in (-.005, -1.525, -3.045): m.box(-.575, .575, y - .012 if y < -.1 else -.03, y + .012 if y < -.1 else 0, .235, .33, 'metal', ALU, 'lr')
    for x, y in LEGS:
        s = -1 if x > 0 else 1; pole(m, x, y, -1.6, .50, .026)
        m.tube((x, y, -1.6), (x, y, -1.565), .11, n=8, slot='metal', color=STEEL)
        m.box(x - .045, x + .045, y - .045, y + .045, .24, .33, 'metal', STEEL)
        rod(m, (x - .02 * s, y, .29), (x - .09 * s, y, .29), .012, DARK, caps=True)
    for x in (-.66, .66):
        wheel(m, x, -.10, .14)
        beam(m, (x - math.copysign(.052, x), -.10, .14), (x - math.copysign(.052, x), -.10, .27), .022, .05, 'metal', STEEL)
        rod(m, (x - math.copysign(.07, x), -.10, .14), (x, -.10, .14), .012, STEEL)

def lod1(m):
    m.box(-.575, .575, -3.04, -.01, .28, .328, 'metal', '#b9bdbc', 'lr')
    for s in (-1, 1): m.box(s * .575, s * .61, -3.05, 0, .23, .332, 'metal', ALU)
    for x, y in LEGS: pole(m, x, y, -1.6, .50, .032, n=4, cap=False)
    for x in (-.66, .66): m.box(x - .03, x + .03, -.21, .01, .03, .25, 'paint', '#2c2e30')
