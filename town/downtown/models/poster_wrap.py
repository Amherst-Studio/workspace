"""Layers of stapled flyers round a lamp or pole of up to 0.16 m radius, chest to eye height."""
from _parts import *
NAME = 'poster_wrap'; KIND = 'prop'; SOLID = []; SKIRT = 0
def lod0(m, n=9, r=.085):
    R = random.Random(6)
    for i in range(n):
        a = R.uniform(0, 6.28); w = R.uniform(.5, .95); z = R.uniform(1.05, 1.75); h = R.uniform(.2, .3); q = r + .001 * i; c = R.choice(('#e5dfc9', '#d98d3a', '#8fb4c9', '#ece9df', '#d9c5cf', '#c9d38a', '#d65f4a')); K = 4
        for k in range(K): b, e = a + w * 2 * k / K, a + w * 2 * (k + 1) / K; m.poly([(q * math.cos(b), q * math.sin(b), z), (q * math.cos(e), q * math.sin(e), z), (q * math.cos(e), q * math.sin(e), z + h), (q * math.cos(b), q * math.sin(b), z + h)], 'paint', c)
def lod1(m): lod0(m, 3)
