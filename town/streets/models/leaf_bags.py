"""Three brown paper leaf bags at the curb, one still open."""
from _parts import *
NAME = 'leaf_bags'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.65, .62, -.22, .24)]
def lod0(m):
    R = random.Random(2)
    for x, y, h, t in ((-.42, 0, .82, .1), (.02, .04, .74, -.15), (.42, -.03, .86, .3)):
        c, s = math.cos(t), math.sin(t); P = lambda u, v, z: (x + c * u - s * v, y + s * u + c * v, z); b = [(-.19, -.14), (.19, -.14), (.19, .14), (-.19, .14)]; mid = [(u * 1.12, v * 1.15) for u, v in b]
        for i in range(4): j = (i + 1) % 4; m.poly([P(*b[i], -.05), P(*b[j], -.05), P(*mid[j], h * .5), P(*mid[i], h * .5)], 'paint', '#a8845a'); m.poly([P(*mid[i], h * .5), P(*mid[j], h * .5), P(*b[j], h), P(*b[i], h)], 'paint', '#b08b60')
        m.poly([P(*q, h - .03) for q in b], 'paint', '#94602f'); leafbed(m, R, 14, lambda R: P(R.uniform(-.16, .16), R.uniform(-.11, .11), h + R.uniform(-.02, .04)), r=(.04, .06))
def lod1(m): [m.box(x - .2, x + .2, y - .15, y + .15, -.05, h, 'paint', '#ab875d', 'd') for x, y, h in ((-.42, 0, .82), (.02, .04, .74), (.42, -.03, .86))]
