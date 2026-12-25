"""Three metres of an old field wall of loose stones, as they run through every wood here; joins end to end."""
from _stones import *
NAME = 'wall_field'; KIND = 'large'; SKIRT = .25; LIE = True; SOLID = [(-1.5, 1.5, -.3, .3)]
def lod0(m):
    R = random.Random(11)
    for row, (z0, z1, w) in enumerate(((-.25, .22, .38), (.2, .42, .31), (.4, .6, .22))):
        for s in (-1, 1):
            x = -1.5
            while x < 1.42:
                l = min(R.uniform(.28, .62), 1.5 - x)
                if 1.5 - x - l < .16: l = 1.5 - x
                if row < 2 or R.random() < .62: stone(m, R, x + .008, x + l - .008, *((-w, .02) if s < 0 else (-.02, w)), z0, z1 + R.uniform(-.07, .06), .055)
                x += l
def lod1(m):
    R = random.Random(11)
    for i in range(3): stone(m, R, -1.5 + i, -.5 + i, -.32, .32, -.25, .62, .05)
