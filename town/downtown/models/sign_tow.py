"""NO PARKING - TOW ZONE sign on a post, rusted at the bolts."""
from _parts import *
import sign_access as S
NAME = 'sign_tow'; KIND = 'prop'; SOLID = S.SOLID; SKIRT = .25
def lod0(m):
    S.post(m, 2.1); S.board(m, .32, 1.55, 2.02, WHITE); text(m, 'NO', 0, -.02, 1.88, .09, '#b4281f'); text(m, 'PARKING', 0, -.02, 1.77, .055, '#b4281f'); m.box(-.14, .14, -.022, -.018, 1.58, 1.7, 'paint', '#b4281f', 'b'); text(m, 'TOW ZONE', 0, -.023, 1.615, .043, WHITE); m.poly([(-.02, -.02, 1.98), (.02, -.02, 1.98), (.01, -.02, 2.0), (-.01, -.02, 2.0)], 'metal', RUST)
    # Seat the upper fastener over the existing oxidised patch.
    for z, y, color in ((1.99, -.02, STEEL), (1.565, -.018, GALV)):
        bolt = [(.009 * math.cos(i * math.pi / 3), y, z + .009 * math.sin(i * math.pi / 3)) for i in range(6)]
        plate(m, bolt, .005, 'metal', color, 'd')
def lod1(m): S.post(m, 2.1); S.board(m, .32, 1.55, 2.02, WHITE); m.box(-.12, .12, -.022, -.018, 1.6, 1.95, 'paint', '#c97068', 'budlr')
