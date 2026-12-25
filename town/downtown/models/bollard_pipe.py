"""Concrete-filled steel pipe, yellow, scraped at bumper height: guards meters, tanks and corners."""
from _parts import *
NAME = 'bollard_pipe'; KIND = 'prop'; SKIRT = .15
def lod0(m):
    m.lathe([(.085, -.15), (.085, .42)], n=12, slot='paint', color=YELLOW); m.lathe([(.085, .42), (.085, .56)], n=12, slot='paint', color='#b58f33'); m.lathe([(.085, .56), (.085, 1.02), (.07, 1.06), (0, 1.08)], n=12, slot='paint', color=YELLOW)
    m.poly([(-.05, -.088, .44), (.045, -.088, .47), (.04, -.088, .55), (-.03, -.088, .52)], 'metal', RUST)
def lod1(m): pole(m, 0, 0, -.15, 1.06, .085, YELLOW, 6, 'paint')
