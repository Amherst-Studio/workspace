"""Front-load dumpster, 6 cubic yards, lids shut: the steel is role 'accent' (tint it per place)."""
from _parts import *
NAME = 'dumpster'; KIND = 'prop'; LIE = True
def body(m, lod=0):
    m.extrude([(-.82, .16), (.8, .16), (.8, 1.52), (-.82, 1.14)], -.92, .92, 'metal', 'accent')
    if lod: return
    for x in (-.96, .92): m.box(x, x + .04, -.86, .84, .12, .2, 'metal', 'accent')
    for s in (-1, 1):
        a, b = (.924, 1.08) if s > 0 else (-1.08, -.924)
        m.box(a, b, -.55, .55, .58, .74, 'metal', 'accent'); m.box(a + .02, b - .02, -.554, -.55, .6, .72, 'metal', DARK, 'b')
        for y in (-.62, .56): m.box(*((.92, .96) if s > 0 else (-.96, -.92)), y, y + .06, .2, 1.1, 'metal', 'accent', 'd' + ('l' if s > 0 else 'r'))
    for x in (-.5, 0, .5): m.box(x - .03, x + .03, -.86, -.82, .2, 1.04, 'metal', 'accent', 'b')
    m.box(-.96, .96, -.88, -.82, 1.06, 1.13, 'metal', 'accent', 'b')
    for x in (-.75, .75):
        for y in (-.62, .6): m.box(x - .04, x + .04, y - .07, y + .07, 0, .16, 'metal', DARK, 'u')
    m.poly([(-.88, -.827, .2), (-.3, -.827, .2), (-.42, -.827, .34), (-.88, -.827, .46)], 'metal', RUST)
    m.poly([(.36, -.827, .2), (.86, -.827, .2), (.86, -.827, .36), (.6, -.827, .31)], 'metal', RUST)
    m.poly([(-.3, -.828, .62), (.3, -.828, .62), (.3, -.828, .9), (-.3, -.828, .9)], 'paint', '#d8d3c4')
    m.poly([(-.26, -.833, .66), (.26, -.833, .66), (.26, -.833, .73), (-.26, -.833, .73)], 'paint', '#a33a2c')
def lid(m, x0, x1, lod=0):
    q = [(x0, -.9, 1.16), (x1, -.9, 1.16), (x1, .8, 1.56), (x0, .8, 1.56)]; plate(m, q, .035, 'metal_panel', '#2a2c2d', 'd' if lod else '')
    if not lod:
        for k in (.3, .7): x = x0 + (x1 - x0) * k; beam(m, (x, -.8, 1.235), (x, .7, 1.588), .07, .03, 'metal_panel', '#26282a', False)

def grip(m, x):
    # Follow the inclined lid skin, with a hand opening between the two feet.
    slope = .4 / 1.7
    skin = .035 * math.hypot(1, slope)
    profile = ((-.77, -.004), (-.75, .058), (-.57, .058), (-.55, -.004),
               (-.598, -.004), (-.607, .032), (-.713, .032), (-.722, -.004))
    m.extrude([(y, 1.16 + (y + .9) * slope + skin + lift) for y, lift in profile],
              x - .04, x + .04, 'metal_panel', '#434648')

def lod0(m):
    body(m); lid(m, -.93, -.01); lid(m, .01, .93); rod(m, (-.94, .84, 1.56), (.94, .84, 1.56), .018, STEEL)

    for x in (-.47, .47):
        grip(m, x)

def lod1(m): body(m, 1); lid(m, -.93, .93, 1); [m.box(s * .924, s * 1.08, -.55, .55, .58, .74, 'metal', 'accent') for s in (-1, 1)]
