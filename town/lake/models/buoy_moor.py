"""White mooring buoy with a blue band and a ring."""
from _parts import *
NAME = 'buoy_moor'; KIND = 'prop'; SKIRT = .15
W, BLUE = '#e8e8e2', '#2a5d9c'

def lod0(m):
    for prof, c in (([(0, -.14), (.13, -.11), (.215, -.02), (.245, .07)], W), ([(.245, .07), (.245, .15)], BLUE), ([(.245, .15), (.22, .23), (.16, .30), (.08, .34), (.045, .35)], W)):
        m.lathe(prof, n=12, slot='paint', color=c)
    pole(m, 0, 0, .34, .40, .045, STEEL, n=8)
    P = [(.07 * math.cos(6.2832 * i / 9), 0, .455 + .07 * math.sin(6.2832 * i / 9)) for i in range(9)]
    for i in range(9): rod(m, P[i], P[(i + 1) % 9], .014, GALV, n=4)

def lod1(m):
    for prof, c in (([(0, -.14), (.245, .07)], W), ([(.245, .07), (.245, .15)], BLUE), ([(.245, .15), (.15, .31), (0, .36)], W)):
        m.lathe(prof, n=7, slot='paint', color=c)
    P = [(-.07, 0, .355), (-.06, 0, .51), (.06, 0, .51), (.07, 0, .355)]
    for a, b in zip(P, P[1:]): rod(m, a, b, .016, GALV, n=3)
