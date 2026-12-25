"""LOADING ONLY sign on a post by a service yard."""
from _parts import *
import sign_access as S
NAME = 'sign_deliveries'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m): S.post(m, 2.05); S.board(m, .36, 1.6, 2.0, '#d9b233'); text(m, 'LOADING', 0, -.02, 1.84, .062, BLACK); text(m, 'ZONE', 0, -.02, 1.73, .075, BLACK); text(m, '15 MIN', 0, -.02, 1.64, .05, BLACK)
def lod1(m): S.post(m, 2.05); S.board(m, .36, 1.6, 2.0, '#d9b233'); m.box(-.13, .13, -.022, -.018, 1.68, 1.92, 'paint', '#8b752a', 'budlr')
