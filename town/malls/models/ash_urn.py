"""Ash bin with a sand tray, for cigarettes."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'ash_urn'; KIND = 'prop'; SKIRT = .08; SOLID = [(-.22, .22, -.22, .22)]
C = '#5d554a'
def lod0(m):
    m.lathe([(.2, -.08), (.2, .05), (.17, .09)], n=12, slot='metal', color=DARK)
    m.lathe([(.17, .09), (.185, .72)], n=12, slot='stone', color='#8d8474')
    m.lathe([(.185, .72), (.2, .74), (.2, .8), (.13, .84), (.09, .9)], n=12, slot='metal', color=C)
    m.lathe([(.09, .9), (.17, .94), (.2, 1.0), (.18, 1.0), (.165, .965)], n=12, slot='metal', color=C)
    disc(m, 0, 0, .968, .168, '#a99c7e', 12, 'concrete')
    R = random.Random(2)
    for i in range(7):
        a, r, t = R.uniform(0, 6.28), R.uniform(0, .11), R.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
        strip(m, (x, y, .975), (x + .04 * math.cos(t), y + .04 * math.sin(t), .995), (.008 * math.sin(t), -.008 * math.cos(t), 0), R.choice(('#d8d4c6', '#b98a52')), 'paint')
    m.box(-.07, .07, -.196, -.17, .5, .58, 'metal', DARK, 'b')
def lod1(m): m.lathe([(.19, -.08), (.19, .8), (.09, .9), (.2, 1.0), (.001, .97)], n=6, slot='metal', color='#746c5e')
