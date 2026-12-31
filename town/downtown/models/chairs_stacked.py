"""Two stacks of metal cafe chairs under a chained bar, out of season."""
from _parts import *
NAME = 'chairs_stacked'; KIND = 'prop'; LIE = True
def stack(m, X, n, c, full=True):
    for x in (-.2, .2):
        for y in (-.2, .2): rod(m, (X + x * 1.06, y, 0), (X + x * .9, y * .95, .44), .013, c, 4)
    for i in range(n):
        z = .44 + i * .085; y = -.012 * i; plate(m, [(X - .2, y - .21, z), (X + .2, y - .21, z), (X + .2, y + .19, z), (X - .2, y + .19, z)], .018, 'metal', c)
        for x in (-.19, .19): rod(m, (X + x, y + .19, z), (X + x * .95, y + .27, z + .42), .012, c, 4)
        plate(m, [(X - .18, y + .235, z + .24), (X + .18, y + .235, z + .24), (X + .175, y + .272, z + .42), (X - .175, y + .272, z + .42)], .012, 'metal', c)
def lod0(m):
    stack(m, -.28, 5, '#5a5d5f')
    stack(m, .28, 4, '#6b2c28')
    # Folded steel lips under the front edges leave a gap between seats.
    for x, count, color in ((-.28, 5, '#484b4d'), (.28, 4, '#542521')):
        for i in range(count):
            y, z = -.012 * i - .21, .44 + i * .085
            a, b = (x - .152, y, z), (x + .152, y, z)
            c, d = (x - .139, y + .005, z - .028), (x + .139, y + .005, z - .028)
            e, f = (x - .152, y + .034, z), (x + .152, y + .034, z)
            m.poly([a, c, d, b], 'metal', color)
            m.poly([c, e, f, d], 'metal', color)
            m.poly([a, e, c], 'metal', color)
            m.poly([b, d, f], 'metal', color)

def lod1(m):
    for X, n, c in ((-.28, 5, '#5a5d5f'), (.28, 4, '#6b2c28')): m.box(X - .2, X + .2, -.22, .2, .42, .44 + n * .085, 'metal', c); m.box(X - .18, X + .18, .205, .25, .7, .84 + n * .085, 'metal', c, 'dlr'); m.box(X - .2, X + .2, .1, .2, 0, .42, 'metal', c, 'du')
