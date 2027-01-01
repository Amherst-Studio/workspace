"""The same lot light with two heads, for the middle of a double row."""
from _parts import *
import lamp_lot as L
NAME = 'lamp_lot_twin'; KIND = 'prop'; SOLID = L.SOLID; SKIRT = .3
def lod0(m):
    L.lod0(m, (-1, 1))
    # Grout bed and exposed foundation nuts on the twin head.
    m.box(-.133, .133, -.133, .133, .76, .765, 'concrete', '#86837a', 'du')
    for x in (-.103, .103):
        for y in (-.103, .103):
            m.box(x - .019, x + .019, y - .019, y + .019, .79, .813, 'metal', GALV, 'd')
    m.box(-.01, .01, -.073, -.066, 1.024, 1.05, 'metal', DARK, 'b')
def lod1(m): L.lod1(m, (-1, 1))
