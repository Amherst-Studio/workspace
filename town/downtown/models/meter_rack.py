"""Free-standing bank of six electric meters on a steel frame, with main switch and conduits into the ground."""
from _parts import *
NAME = 'meter_rack'; KIND = 'prop'; SOLID = [(-1.0, 1.0, -.25, .2)]; SKIRT = .2
def lod0(m):
    for x in (-.9, .9): m.box(x - .03, x + .03, .02, .08, -.2, 2.0, 'metal', GALV, 'd')
    for z in (.75, 1.75): m.box(-.95, .95, -.02, .02, z, z + .05, 'metal', GALV)
    for i in range(6):
        x = -.5 + (i % 3) * .42; z = .85 + (i // 3) * .5; m.box(x - .15, x + .15, -.16, -.022, z, z + .42, 'metal', '#a2a8a6'); m.tube((x, -.162, z + .26), (x, -.24, z + .26), .085, .078, n=9, slot='glass', color='#4c5658', caps=False); m.poly([(x + .078 * math.cos(6.2832 * k / 9), -.24, z + .26 + .078 * math.sin(6.2832 * k / 9)) for k in range(9)], 'paint', '#d7d9d3')
    m.box(-.93, -.7, -.2, -.022, .9, 1.7, 'metal', '#8b918f'); m.box(-.7, -.67, -.13, -.09, 1.2, 1.4, 'metal', '#a33a2c'); m.box(.62, .9, -.14, -.022, .95, 1.55, 'metal', '#969c9a')
    for x, r in ((-.82, .045), (-.5, .03), (-.08, .03), (.34, .03), (.76, .04)): rod(m, (x, -.09, -.2), (x, -.09, .95 if x > .5 else .9 if x < -.7 else .85), r, '#8f9492', 7)
    # Sloping weather hoods on both cabinets and a raised latch.
    for x0, x1, y, z in ((-.922, -.708, -.2, 1.7), (.63, .89, -.14, 1.55)):
        front = y - .026
        bottom, lip = z - .034, z - .023
        m.poly([(x0, front, lip), (x1, front, lip), (x1, y, z), (x0, y, z)], 'metal', GALV)
        m.poly([(x0, y, bottom), (x1, y, bottom), (x1, front, bottom), (x0, front, bottom)], 'metal', STEEL)
        m.poly([(x0, front, bottom), (x1, front, bottom), (x1, front, lip), (x0, front, lip)], 'metal', STEEL)
        m.poly([(x0, y, bottom), (x0, front, bottom), (x0, front, lip), (x0, y, z)], 'metal', GALV)
        m.poly([(x1, front, bottom), (x1, y, bottom), (x1, y, z), (x1, front, lip)], 'metal', GALV)
    m.box(.656, .704, -.151, -.14, 1.235, 1.285, 'metal', STEEL, 'b')
    m.box(.668, .692, -.17, -.151, 1.241, 1.279, 'metal', DARK, 'b')

def lod1(m): [m.box(x - .03, x + .03, .02, .08, -.2, 2.0, 'metal', GALV, 'd') for x in (-.9, .9)]; m.box(-.93, -.7, -.2, .015, .9, 1.7, 'metal', '#8b918f'); m.box(-.66, .5, -.18, .015, .85, 1.8, 'metal', '#a2a8a6'); m.box(.62, .9, -.14, .015, .95, 1.55, 'metal', '#969c9a')
