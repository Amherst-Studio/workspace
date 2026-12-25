"""Two metres of a bank faced with field stones: front to the water, the lawn behind level with its top; z = 0 is that lawn. Joins end to end."""
from _stones import *
NAME = 'bank_stone'; KIND = 'large'; SKIRT = 1.2; SOLID = []
def lod0(m):
    R = random.Random(5)
    for i, (z0, z1) in enumerate(((-1.2, -.68), (-.7, -.34), (-.36, .05))):
        x = -1.; y = -.32 + i * .1
        while x < .95:
            l = min(R.uniform(.3, .6), 1. - x)
            if 1. - x - l < .18: l = 1. - x
            stone(m, R, x + .008, x + l - .008, y - R.uniform(0, .07), .3, z0, z1 + R.uniform(-.03, .05), .03, True, False); x += l
def lod1(m):
    R = random.Random(5); [stone(m, R, -1. + i, i, -.3, .3, -1.2, .03, .03, True, False) for i in range(2)]
