"""Portable basketball hoop at the side of a drive: water base, pole, clear board, ring and net."""
from _parts import *
NAME = 'hoop_drive'; KIND = 'prop'; SKIRT = .03; SOLID = [(-.4, .4, .1, 1.2)]
def lod0(m):
    k = '#26292c'; m.box(-.38, .38, .2, 1.15, -.03, .17, 'paint', k, 'd'); beam(m, (0, .55, .1), (0, .28, 3.0), .09, .09, 'metal', k); beam(m, (0, 1.05, .15), (0, .47, 1.1), .05, .05, 'metal', k, False)
    for z in (2.75, 3.25): [beam(m, (s * .05, .3, z - .15), (s * .2, -.28, z), .03, .04, 'metal', k, False) for s in (-1, 1)]
    m.box(-.56, .56, -.31, -.28, 2.9, 3.62, 'paint', '#dfe3e2'); [m.box(a, b, -.316, -.31, c, d, 'paint', '#b0382c', 'b') for a, b, c, d in ((-.3, .3, 3.0, 3.04), (-.3, .3, 3.4, 3.44), (-.3, -.26, 3.04, 3.4), (.26, .3, 3.04, 3.4))]
    n = 12; R_ = lambda r, z, i: (r * math.cos(6.2832 * i / n), -.55 + r * math.sin(6.2832 * i / n), z); [rod(m, R_(.225, 3.05, i), R_(.225, 3.05, i + 1), .01, '#c2541f', 4) for i in range(n)]
    for i in range(n): both(m, [R_(.22, 3.04, i), R_(.15, 2.66, i + 1), R_(.15, 2.66, i + 1.12), R_(.22, 3.04, i + .1)], 'paint', '#e8e8e2'); both(m, [R_(.22, 3.04, i), R_(.22, 3.04, i + .1), R_(.15, 2.66, i - .88), R_(.15, 2.66, i - 1)], 'paint', '#e8e8e2')
def lod1(m): m.box(-.38, .38, .2, 1.15, -.03, .17, 'paint', '#26292c', 'd'); beam(m, (0, .55, .1), (0, .1, 3.2), .09, .09, 'metal', '#26292c', False); m.box(-.56, .56, -.31, -.28, 2.9, 3.62, 'paint', '#dfe3e2'); beam(m, (0, -.3, 3.05), (0, -.77, 3.05), .4, .02, 'metal', '#c2541f', False)
