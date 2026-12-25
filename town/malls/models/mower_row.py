"""Two lawn tractors and two snow blowers set out for sale with blank price cards."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'mower_row'; KIND = 'large'; SKIRT = .06; LIE = True; SOLID = [(-2.75, 2.75, -.85, .85)]
OR, YE, RE = '#bd6a2a', '#c6a02e', '#96312a'
def card(m, x, y, z):
    strip(m, (x, y + .004, z - .3), (x, y + .004, z), (.015, 0, 0), STEEL)
    m.box(x - .15, x + .15, y - .012, y, z, z + .21, 'paint', '#e6e4da')
def tractor(m, x, c):
    for s in (-1, 1):
        wheel(m, x + s * .44, .45, .27, .2, 8, hub=c); wheel(m, x + s * .4, -.52, .18, .14, 8, hub=c)
        m.box(x + s * .29, x + s * .54, .18, .74, .52, .6, 'metal_panel', c)
    m.box(x - .3, x + .3, -.55, .75, .24, .48, 'metal_panel', c)
    m.extrude([(-.8, .46), (-.16, .46), (-.16, .82), (-.68, .74), (-.8, .6)], x - .25, x + .25, 'metal_panel', c)
    m.box(x - .2, x + .2, -.812, -.8, .5, .62, 'metal', DARK, 'b')
    m.box(x - .5, x + .5, -.3, .2, .1, .22, 'metal', '#3a3d3f')             # deck
    m.box(x - .3, x + .3, .2, .75, .48, .64, 'metal_panel', c, 'd')
    m.box(x - .18, x + .18, .3, .58, .64, .72, 'metal_panel', DARK, 'd'); m.box(x - .18, x + .18, .55, .66, .72, 1.02, 'metal_panel', DARK, 'd')
    rod(m, (x, -.15, .7), (x, .02, 1.0), .022, DARK, 5)
    for i in range(8):
        a, b = i * .7854, (i + 1) * .7854; P = lambda t: (x + .15 * math.cos(t), .02 + .1 * math.sin(t), 1.0 + .08 * math.sin(t))
        rod(m, P(a), P(b), .016, DARK, 3)
    card(m, x + .2, -.83, .72)
def blower(m, x, c):
    for s in (-1, 1):
        wheel(m, x + s * .3, .22, .2, .13, 8, hub='#a9aba8')
        rod(m, (x + s * .2, .25, .42), (x + s * .26, .78, .98), .02, DARK, 5)
        m.box(x + s * .385, x + s * .41, -.8, -.34, .03, .5, 'metal_panel', c)
    rod(m, (x - .32, .78, .98), (x + .32, .78, .98), .022, DARK, 5)
    m.extrude([(-.55, .06), (-.34, .12), (-.34, .52), (-.6, .52), (-.66, .44), (-.55, .38)], x - .385, x + .385, 'metal_panel', c)      # bucket
    rod(m, (x - .38, -.62, .24), (x + .38, -.62, .24), .022, STEEL, 4)
    for dx in (-.24, -.08, .08, .24):
        m.tube((x + dx, -.62, .24), (x + dx + .035, -.62, .24), .15, n=8, slot='metal', color='#3b3e40')
    m.box(x - .22, x + .22, -.34, .28, .22, .46, 'metal_panel', c)
    m.box(x - .2, x + .2, -.2, .24, .46, .72, 'metal', '#35383a', 'd'); m.box(x - .16, x + .16, -.16, .2, .72, .82, 'metal_panel', c, 'd')
    rod(m, (x, -.3, .46), (x, -.3, .86), .07, DARK, 6); rod(m, (x, -.3, .86), (x, -.44, 1.0), .075, DARK, 6, caps=True)
    card(m, x - .15, -.7, .7)
ROW = ((-2.1, tractor, OR), (-.72, blower, RE), (.66, tractor, YE), (2.08, blower, OR))
def lod0(m):
    for x, f, c in ROW: f(m, x, c)
def lod1(m):
    for x, f, c in ROW:
        big = f is tractor
        for s in (-1, 1): m.box(x + s * .32, x + s * .52, .2 if big else 0, .7 if big else .44, 0, .5 if big else .4, 'metal', BLACK, 'd')
        m.box(x - .3, x + .3, -.8 if big else -.6, .75 if big else .3, .15, .62, 'metal_panel', c)
        strip(m, (x, .5 if big else .2, .6), (x, .65 if big else .75, 1.0), (.3, 0, 0), DARK)
