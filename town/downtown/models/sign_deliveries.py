"""LOADING ONLY sign on a post by a service yard."""
from _parts import *
import sign_access as S
NAME = 'sign_deliveries'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m):
    S.post(m, 2.05); S.board(m, .36, 1.6, 2.0, '#d9b233'); text(m, 'LOADING', 0, -.02, 1.84, .062, BLACK); text(m, 'ZONE', 0, -.02, 1.73, .075, BLACK); text(m, '15 MIN', 0, -.02, 1.64, .05, BLACK)
    for z in (1.617, 1.963):
        bolt = [(.012 * math.cos(i * math.pi / 3), -.018, z + .012 * math.sin(i * math.pi / 3)) for i in range(6)]
        plate(m, bolt, .0055, 'metal', STEEL, 'd')
def lod1(m): S.post(m, 2.05); S.board(m, .36, 1.6, 2.0, '#d9b233'); m.box(-.13, .13, -.022, -.018, 1.68, 1.92, 'paint', '#8b752a', 'budlr')
