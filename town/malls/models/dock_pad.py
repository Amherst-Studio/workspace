"""Dock leveller lip, steel edge and two rubber bumpers at the foot of a loading door."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'dock_pad'; KIND = 'wall'; SOLID = [(-1.5, 1.5, -.3, 0)]
def lod0(m):
    m.box(-1.5, 1.5, -.06, 0, 1.02, 1.2, 'metal', '#55595b', 'b')                       # edge plate
    for x in (-1.44, -.72, 0, .72, 1.44): m.tube((x, -.06, 1.11), (x, -.072, 1.11), .022, n=6, slot='metal', color='#8e9192')
    m.box(-.95, .95, -.2, -.06, 1.13, 1.2, 'metal', '#62676a', 'b')                      # leveller lip
    m.extrude([(-.3, 1.12), (-.2, 1.13), (-.2, 1.19), (-.3, 1.14)], -.95, .95, 'metal', '#6f7476')
    for i in range(7): x = -.8 + i * .25; m.poly([(x, -.19, 1.204), (x + .09, -.19, 1.204), (x + .13, -.08, 1.204), (x + .04, -.08, 1.204)], 'metal', '#878b8c')
    m.poly([(-.95, -.062, .8), (.95, -.062, .8), (.95, -.062, 1.02), (-.95, -.062, 1.02)], 'metal', '#3b3f41')
    for i in range(10): x = -.95 + i * .19; m.poly([(x, -.065, .94), (x + .095, -.065, .94), (x + .165, -.065, 1.015), (x + .07, -.065, 1.015)], 'paint', '#b8922c')
    for s in (-1, 1):
        x = s * 1.22; m.box(x - .17, x + .17, -.03, 0, .66, 1.16, 'metal', RUST, 'b')
        m.box(x - .13, x + .13, -.18, -.03, .7, 1.12, 'metal_panel', '#202223', 'b')
        for z in (.76, .9, 1.04): m.box(x - .134, x + .134, -.19, -.18, z, z + .03, 'metal_panel', '#2d2f30', 'b')
        for z in (.67, 1.13): m.tube((x, -.03, z), (x, -.045, z), .02, n=6, slot='metal', color='#8e9192')
def lod1(m):
    m.box(-1.5, 1.5, -.08, 0, 1.0, 1.2, 'metal', '#55595b', 'b')
    for s in (-1, 1): m.box(s * 1.09, s * 1.35, -.18, -.08, .7, 1.12, 'metal_panel', '#202223', 'b')
