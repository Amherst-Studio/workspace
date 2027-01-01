"""Cafe umbrella, folded and strapped for the night... open here: 2.6 m, role 'accent' canvas, iron base."""
from _parts import *
NAME = 'cafe_umbrella'; KIND = 'prop'; SOLID = [(-.24, .24, -.24, .24)]; SKIRT = .02
def lod0(m, n=8):
    m.lathe([(.25, 0), (.25, .05), (.06, .08), (.04, .2)], n=10, slot='metal', color=BLACK); pole(m, 0, 0, .1, 2.62, .02, '#8a7355', 6, 'wood')
    P = [(1.3 * math.cos(6.2832 * i / n), 1.3 * math.sin(6.2832 * i / n), 2.12) for i in range(n)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; t = (0, 0, 2.6); m.poly([a, b, t], 'paint', 'accent'); m.poly([b, a, (0, 0, 2.58)], 'paint', 'accent'); both(m, [(a[0], a[1], 1.96), (b[0], b[1], 1.96), b, a], 'paint', 'accent'); rod(m, (0, 0, 2.2), (a[0] * .55, a[1] * .55, 2.31), .007, STEEL, 3)

    # Brass runner receives the canopy stays. The mast lock projects from the base.
    m.lathe([(.016, 2.15), (.044, 2.163), (.044, 2.226), (.016, 2.239)],
            n=6, slot='metal', color='#aa8955', smooth=False)
    m.tube((0, -.034, .148), (0, -.097, .148), .010, .020, n=6, slot='metal', color=STEEL)

def lod1(m):
    pole(m, 0, 0, 0, 2.6, .025, '#8a7355', 3, 'wood', False); P = [(1.3 * math.cos(6.2832 * i / 8), 1.3 * math.sin(6.2832 * i / 8), 2.05) for i in range(8)]
    for i in range(8): both(m, [P[i], P[(i + 1) % 8], (0, 0, 2.6)], 'paint', 'accent')
