"""Goldenrod and bramble in a neglected corner, about a metre across."""
from _parts import *
NAME = 'weeds_tall'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .04
def lod0(m):
    R = random.Random(22); blades(m, R, -.5, .5, -.35, .35, 80, .55)
    for i in range(9):
        x, y, h = R.uniform(-.4, .4), R.uniform(-.28, .28), R.uniform(.7, 1.15); dx, dy = R.uniform(-.12, .12), R.uniform(-.12, .12); rod(m, (x, y, -.02), (x + dx, y + dy, h), .006, '#6f6240', 3, 'paint')
        for k in range(5): a = R.uniform(0, 6.28); r = .09; z = h - k * .06; both(m, [(x + dx, y + dy, z + .05), (x + dx + r * math.cos(a), y + dy + r * math.sin(a), z - .01), (x + dx + .02, y + dy + .02, z - .04)], 'paint', R.choice(('#c39a35', '#a98a3d', '#8b6d3a')))
    # Folded bramble leaflets on a forked cane, light on the underside.
    root = (0.05, -0.30, -0.014)
    crown = (-0.13, -0.39, 0.63)
    fork = tuple(a + 0.68 * (b - a) for a, b in zip(root, crown))
    side = (0.047, -0.455, 0.46)
    m.tube(root, crown, 0.008, 0.003, n=3, color='#754e3e')
    m.tube(fork, side, 0.003, 0.0, n=3, color='#835b43', caps=False)
    for base, tips, green in (
        (crown, ((-0.14, -0.035, 0.008), (-0.066, -0.080, 0.10), (0.075, -0.035, 0.045)), '#466036'),
        (side, ((-0.025, -0.058, -0.035), (0.127, -0.050, 0.014), (0.063, 0.065, 0.06)), '#5a703b'),
    ):
        x, y, z = base
        for dx, dy, dz in tips:
            tip = (x + dx, y + dy, z + dz)
            left = (x + 0.48 * dx - 0.24 * dy, y + 0.48 * dy + 0.24 * dx, z + 0.48 * dz - 0.006)
            right = (x + 0.48 * dx + 0.24 * dy, y + 0.48 * dy - 0.24 * dx, z + 0.48 * dz - 0.006)
            for face in ((base, right, tip), (base, tip, left)):
                m.poly(face, 'paint', green)
            m.poly((base, left, right), 'paint', '#788457')
            m.poly((right, left, tip), 'paint', '#788457')

def lod1(m): R = random.Random(22); blades(m, R, -.45, .45, -.3, .3, 14, .95, ('#8a8a4a', '#a08d55', '#b39038'))
