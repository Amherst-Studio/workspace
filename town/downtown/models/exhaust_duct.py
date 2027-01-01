"""Kitchen exhaust duct: grease-stained box duct from a wall fan up past the eaves, 6.5 m, strapped to the wall (y=0)."""
from _parts import *
NAME = 'exhaust_duct'; KIND = 'wall'; SOLID = []; SKIRT = 0
def lod0(m):
    g = '#a7abab'; m.box(-.35, .35, -.55, 0, 2.3, 2.95, 'metal', '#969a9a', 'b'); m.poly([(-.28, -.555, 2.36), (.28, -.555, 2.36), (.28, -.555, 2.88), (-.28, -.555, 2.88)], 'metal', '#4b4f50'); m.box(-.24, .24, -.5, -.06, 2.95, 6.3, 'metal', g, 'du')
    for z in (3.4, 4.6, 5.8): m.box(-.27, .27, -.53, -.0, z, z + .05, 'metal', '#8d9191')
    for z in (4.05, 5.2): m.box(-.255, .255, -.515, -.05, z, z + .03, 'metal', '#b5b9b9', 'b')
    m.lathe([(.2, 6.3), (.2, 6.45), (.36, 6.55), (.36, 6.8), (.1, 6.95), (0, 6.95)], n=12, center=(0, -.28), slot='metal', color='#8b8f8f'); m.box(-.3, .3, -.56, 0, 6.26, 6.3, 'metal', '#8d9191')
    m.poly([(-.12, -.504, 2.96), (.06, -.504, 2.96), (.0, -.504, 3.38), (-.08, -.504, 3.38)], 'glass', '#3a3124'); rod(m, (.42, -.05, 1.2), (.42, -.05, 2.7), .015, GALV, 5); m.box(.36, .48, -.1, 0, 1.2, 1.4, 'metal', '#7d8182', 'b')
    # Kitchen exhaust cleanout between the two lower duct bands.
    m.box(-.18, .18, -.525, -.5, 3.54, 3.94, 'metal', '#b8bcba', 'b')
    m.box(-.165, -.13, -.548, -.525, 3.57, 3.91, 'metal', STEEL, 'b')
    for z in (3.62, 3.86):
        m.box(.088, .15, -.554, -.525, z - .018, z + .018, 'metal', DARK, 'b')

def lod1(m): m.box(-.35, .35, -.55, 0, 2.3, 2.95, 'metal', '#969a9a', 'b'); m.box(-.24, .24, -.5, -.06, 2.95, 6.4, 'metal', '#a7abab', 'd'); pole(m, 0, -.28, 6.4, 6.9, .33, '#8b8f8f', 6)
