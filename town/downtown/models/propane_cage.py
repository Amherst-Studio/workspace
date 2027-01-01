"""Locked cage of grill gas bottles outside a filling station."""
from _parts import *
NAME = 'propane_cage'; KIND = 'large'; SKIRT = .1
def lod0(m):
    c = '#8a8f90'
    for x in (-.95, 0, .95):
        for y in (-.38, .38): m.box(x - .02, x + .02, y - .02, y + .02, -.1, 1.75, 'metal', c, 'd')
    for z in (.08, .88): m.box(-.95, .95, -.36, .36, z, z + .03, 'metal', '#6c7071')
    m.box(-1.0, 1.0, -.43, .43, 1.75, 1.8, 'metal_panel', '#d8d9d4')
    for z in (.11, .91):
        for x in (-.72, -.3, .28, .7): m.lathe([(.1, z), (.15, z + .08), (.15, z + .32), (.08, z + .4), (.09, z + .48)], n=9, center=(x, 0), slot='metal', color='#d9dad5')
    for i in range(18): x = -.92 + i * .108; both(m, [(x, -.39, .1), (x + .012, -.39, .1), (x + .012, -.39, 1.74), (x, -.39, 1.74)], 'metal', c)
    m.box(-.6, .6, -.41, -.4, 1.4, 1.62, 'paint', '#a33026'); text(m, 'PROPANE', 0, -.411, 1.45, .12)
    for x in (-.95, .95):
        m.box(x - .016, x + .016, -.36, .36, .69, .75, 'metal', GALV, 'fb')
    m.box(-.019, .019, -.417, -.4, 1.08, 1.145, 'metal', DARK, 'b')
    m.box(-.067, .01, -.429, -.417, 1.101, 1.125, 'metal', GALV, 'b')
def lod1(m): m.box(-1.0, 1.0, -.43, .43, 1.75, 1.8, 'metal_panel', '#d8d9d4'); m.box(-.95, .95, -.36, .36, .05, .6, 'metal', '#b5b7b3', 'd'); m.box(-.95, .95, -.36, .36, .9, 1.4, 'metal', '#b5b7b3'); [m.box(x - .02, x + .02, -.4, -.36, 0, 1.75, 'metal', '#8a8f90', 'udb') for x in (-.95, .95)]; m.box(-.6, .6, -.41, -.4, 1.42, 1.62, 'paint', '#a33026', 'b')
