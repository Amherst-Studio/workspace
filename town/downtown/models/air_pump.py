"""Coin air and vacuum machine with its hose on a hook."""
from _parts import *
NAME = 'air_pump'; KIND = 'prop'; SKIRT = .15
def lod0(m):
    m.box(-.45, .45, -.45, .4, -.15, .12, 'concrete', CONC, 'd'); m.box(-.3, .3, -.22, .22, .12, 1.45, 'metal', '#c23a2e', 'd'); m.box(-.24, .24, -.23, -.22, .8, 1.35, 'metal', '#d9dbd8', 'b'); text(m, 'AIR', 0, -.231, 1.1, .16, '#22406e'); m.box(-.12, .0, -.24, -.23, .86, .98, 'metal', DARK, 'b')
    pts = [(.3 + .1 * math.sin(k * 1.05), -.05 + .17 * math.cos(k * 1.05), .75 + .3 * math.cos(k * .525)) for k in range(12)]
    P = [(.36, -.18 + .36 * abs(((k / 5) % 2) - 1), .35 + .75 * (.5 + .5 * math.cos(math.pi * k / 2.5))) for k in range(6)]
    c = (.345, 0, .72); r = [(c[0] + .012 * (k % 2), .17 * math.sin(6.2832 * k / 10), .72 + .28 * math.cos(6.2832 * k / 10)) for k in range(11)]
    for a, b in zip(r, r[1:]): rod(m, a, b, .017, BLACK, 5)
    m.box(-.34, .34, -.26, .26, 1.45, 1.52, 'metal', '#2f4f80'); rod(m, (-.36, 0, .4), (-.36, 0, 1.25), .035, DARK, 7, caps=True)

    # Fold the coin bezel back into the dark recess.
    outer = [(-.104, .883), (-.016, .883), (-.016, .957), (-.104, .957)]
    slot = [(-.065, .901), (-.055, .901), (-.055, .939), (-.065, .939)]
    rings = [[(x, y, z) for x, z in path] for y, path in
             ((-.24, outer), (-.248, outer), (-.248, slot), (-.24, slot))]

    # A bevel catches the light along the maintenance hatch.
    panel = [(-.246, -.22, .235), (.246, -.22, .235), (.246, -.22, .754), (-.246, -.22, .754)]
    face = [(-.230, -.239, .251), (.230, -.239, .251), (.230, -.239, .738), (-.230, -.239, .738)]
    for i in range(4):
        j = (i + 1) % 4
        for a, b, color in zip(rings, rings[1:], (STEEL, GALV, STEEL)):
            m.poly([a[i], a[j], b[j], b[i]], 'metal', color)
        m.poly([panel[i], panel[j], face[j], face[i]], 'metal', '#792d27')
    m.poly(face, 'metal', '#a9382d')
    # The nozzle and hose each rest on a saddle attached to the housing.
    m.box(-.374, -.30, -.044, .044, 1.07, 1.13, 'metal', STEEL, 'r')
    m.box(.30, .377, -.044, .044, .954, 1.005, 'metal', STEEL, 'l')

def lod1(m): m.box(-.45, .45, -.45, .4, -.15, .12, 'concrete', CONC, 'd'); m.box(-.3, .3, -.22, .22, .12, 1.45, 'metal', '#c23a2e', 'd'); m.box(-.34, .34, -.26, .26, 1.45, 1.52, 'metal', '#2f4f80'); m.box(-.24, .24, -.23, -.22, .8, 1.35, 'metal', '#d9dbd8', 'b')
