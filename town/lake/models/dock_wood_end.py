"""L or T head for the wooden dock, 3.05 x 2.44 m, with pipe posts, ladder and cleat."""
from _parts import *
from dock_wood import deck, post, GREY, FRAME
NAME = 'dock_wood_end'; KIND = 'large'; SKIRT = 1.6; SOLID = []

def ladder(m, x, y):
    """Galvanised ladder hung on an edge facing -Y at y, hoops standing over the deck."""
    for s in (-.2, .2):
        P = [(x + s, y + .16, .40), (x + s, y + .14, .78), (x + s, y - .02, .86), (x + s, y - .09, .70), (x + s, y - .09, -.85)]
        for a, b in zip(P, P[1:]): rod(m, a, b, .022, n=6)
        m.box(x + s - .035, x + s + .035, y + .12, y + .2, .40, .41, 'metal', STEEL, 'd')
        rod(m, (x + s, y - .09, .29), (x + s, y + .01, .29), .018, STEEL)
    for z in (.27, -.03, -.33, -.63): m.box(x - .2, x + .2, y - .125, y - .055, z - .016, z + .016, 'metal', GALV)

def cleat(m, x, y):
    c = '#4c5052'
    m.box(x - .07, x + .07, y - .03, y + .03, .40, .412, 'metal', c, 'd')
    for s in (-.04, .04): m.box(x + s - .016, x + s + .016, y - .016, y + .016, .41, .45, 'metal', c, 'd')
    rod(m, (x - .12, y, .458), (x + .12, y, .458), .018, c, n=6, caps=True)

def lod0(m):
    deck(m, -1.525, 1.525, 0, -2.44, 16, 8)
    for x in (-1.47, -.49, .49, 1.47): m.box(x - .025, x + .025, -2.42, -.02, .21, .362, 'wood', FRAME)
    for y in (-.025, -2.415): m.box(-1.445, 1.445, y - .02, y + .02, .215, .36, 'wood', FRAME)
    for x in (-1.59, 1.59):
        for y in (-.15, -2.29): post(m, x, y)
    ladder(m, .75, -2.44); cleat(m, -1.0, -2.3)

def lod1(m):
    for i in range(6): m.box(-1.525, 1.525, -(i + 1) * 2.44 / 6, -i * 2.44 / 6 - .008, .362, .40, 'wood', GREY[(0, 1, 2, 0, 3, 1)[i]], 'd')
    m.box(-1.47, 1.47, -2.41, -.03, .21, .362, 'wood', FRAME, 'ud')
    for x in (-1.59, 1.59):
        for y in (-.15, -2.29): pole(m, x, y, -1.6, .75, .035, n=4, cap=False)
    for x in (.55, .95):
        rod(m, (x, -2.53, -.85), (x, -2.53, .8), .025, n=3)
        rod(m, (x, -2.53, .8), (x, -2.3, .40), .025, n=3)
    for z in (.27, -.03): m.box(.55, .95, -2.56, -2.5, z - .02, z + .02, 'metal', GALV, 'lr')
    m.box(-1.12, -.88, -2.32, -2.28, .40, .47, 'metal', '#4c5052', 'd')
