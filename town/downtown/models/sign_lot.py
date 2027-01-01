"""Parking-lot information sign: a white P on blue over the hours board, two posts."""
from _parts import *
NAME = 'sign_lot'; KIND = 'prop'; SOLID = [(-.42, .42, -.05, .05)]; SKIRT = .3
def lod0(m):
    for x in (-.36, .36): m.box(x - .035, x + .035, -.02, .05, -.3, 2.6, 'metal', '#34383a', 'd')
    m.box(-.48, .48, -.05, -.022, 1.55, 2.55, 'paint', '#24508f'); m.box(-.44, .44, -.055, -.05, 1.15 + .42, 1.95, 'paint', WHITE, 'b'); text(m, 'P', -.26, -.052, 2.05, .4, WHITE); text(m, 'PUBLIC', .14, -.052, 2.3, .11, WHITE); text(m, 'PARKING', .14, -.052, 2.1, .1, WHITE); text(m, 'PAY AT KIOSK', 0, -.056, 1.8, .075, BLACK); text(m, '8 AM - 8 PM', 0, -.056, 1.65, .075, BLACK)
    for z in (1.64, 2.50):
        m.box(-.325, .325, -.022, .014, z - .022, z + .022, 'metal', STEEL, 'lrf')
    for x in (-.36, .36):
        bolt = [(x + .014 * math.cos(i * math.pi / 3), -.05, 2.50 + .014 * math.sin(i * math.pi / 3)) for i in range(6)]
        plate(m, bolt, .006, 'metal', GALV, 'd')
def lod1(m): [m.box(x - .035, x + .035, -.02, .05, -.3, 2.6, 'metal', '#34383a', 'd') for x in (-.36, .36)]; m.box(-.48, .48, -.05, -.022, 1.55, 2.55, 'paint', '#24508f'); m.box(-.44, .44, -.055, -.05, 1.57, 1.95, 'paint', WHITE, 'bud'); m.box(-.36, -.16, -.055, -.05, 2.05, 2.45, 'paint', WHITE, 'bud')
