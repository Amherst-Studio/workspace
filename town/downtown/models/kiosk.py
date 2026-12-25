"""Four-sided notice kiosk with a small hipped roof, thick with overlapping posters: concerts, rooms to let, lost cats."""
from _parts import *
NAME = 'kiosk'; KIND = 'large'; SOLID = [(-.55, .55, -.55, .55)]; SKIRT = .2
PAL = ('#d9c33f', '#c4533b', '#e9e4d6', '#5c8fb0', '#e08a3c', '#7fa568', '#c98fb0', '#f0eee6', '#3f4a63', '#b9d0d6', '#d8a7a0', '#e4d9a8')
def lod0(m, lod=0):
    g = '#2f4538'; m.box(-.5, .5, -.5, .5, .55, 2.05, 'wood', '#8a7a63', 'du'); m.box(-.54, .54, -.54, .54, 2.05, 2.14, 'paint', g); m.box(-.54, .54, -.54, .54, .47, .55, 'paint', g)
    for x in (-.5, .5):
        for y in (-.5, .5): m.box(x - .045, x + .045, y - .045, y + .045, -.2, 2.05, 'paint', g, 'du')
    T = (0, 0, 2.62); q = [(-.72, -.72, 2.14), (.72, -.72, 2.14), (.72, .72, 2.14), (-.72, .72, 2.14)]
    for k in range(4): m.poly([q[k], q[(k + 1) % 4], T], 'roof_seam', '#4b5a50')
    m.poly(q[::-1], 'paint', g); R = random.Random(12)
    for s in range(4):
        a = s * math.pi / 2; c, d = math.cos(a), math.sin(a)
        for i in range(5 if lod else 12):
            w, h = R.choice(((.21, .28), (.28, .43), (.15, .21), (.21, .28))); x = -.44 + (.88 - w) * ((i * .37 + R.uniform(0, .25)) % 1); z = .6 + (1.4 - h) * ((i * .29 + .1 + R.uniform(0, .2)) % 1); t = R.uniform(-.02, .02); o = -.505 - i * .0062; col = R.choice(PAL)
            P = lambda u, v, o: (u * c - o * d, u * d + o * c, v); m.poly([P(x, z, o), P(x + w, z + t, o), P(x + w - t, z + h + t, o), P(x - t, z + h, o)], 'paint', col)
            if not lod and i % 2 == 0: k = R.choice(('#22242a', '#8d2c22', '#2d4a6b')); m.poly([P(x + w * .15, z + h * .62, o - .0031), P(x + w * .85, z + h * .62 + t * .7, o - .0031), P(x + w * .85, z + h * .85 + t * .7, o - .0031), P(x + w * .15, z + h * .85, o - .0031)], 'paint', k)
def lod1(m): lod0(m, 1)
