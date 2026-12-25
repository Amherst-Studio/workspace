"""Small sign on a channel post: PERMIT ONLY, for reserved rows behind shops."""
from _parts import *
import sign_access as S
NAME = 'sign_permit'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m): S.post(m, 2.05); S.board(m, .34, 1.55, 2.0, WHITE); text(m, 'PERMIT', 0, -.02, 1.86, .066, '#1f6a3c'); text(m, 'PARKING', 0, -.02, 1.75, .06, '#1f6a3c'); text(m, 'ONLY', 0, -.02, 1.64, .066, '#1f6a3c')
def lod1(m): S.post(m, 2.05); S.board(m, .34, 1.55, 2.0, WHITE); m.box(-.13, .13, -.022, -.018, 1.65, 1.9, 'paint', '#7da58b', 'budlr')
