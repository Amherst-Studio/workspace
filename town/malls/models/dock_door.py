"""Closed ribbed roll-up loading door with dark seal pads and a dock lamp on an arm."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'dock_door'; KIND = 'wall'; SOLID = [(-1.9, 1.9, -.3, 0)]
P = '#34383a'
def pads(m, lod=0):
    for s in (-1, 1): m.box(s * 1.5, s * 1.8, -.26, 0, 1.2, 4.2, 'metal_panel', P, 'b')
    m.box(-1.8, 1.8, -.28, 0, 4.2, 4.58, 'metal_panel', '#2d3032', 'b')
def lod0(m):
    for i in range(10):
        z = 1.2 + i * .3; c = '#cfd1cc' if i % 3 else '#c5c7c1'
        m.poly([(-1.5, -.035, z), (1.5, -.035, z), (1.5, -.06, z + .06), (-1.5, -.06, z + .06)], 'metal_panel', '#a9aca8')
        m.poly([(-1.5, -.06, z + .06), (1.5, -.06, z + .06), (1.5, -.035, z + .3), (-1.5, -.035, z + .3)], 'metal_panel', c)
    pads(m)
    for s in (-1, 1):
        for z in (1.7, 2.6, 3.5): m.box(s * 1.56, s * 1.74, -.275, -.26, z, z + .09, 'paint', '#b9962f', 'b')
    m.box(-.18, .18, -.085, -.05, 1.32, 1.4, 'metal', DARK, 'b')
    m.box(1.92, 2.06, -.04, 0, 3.0, 3.22, 'metal', STEEL, 'b'); rod(m, (1.99, -.03, 3.14), (2.05, -.45, 3.28), .022, STEEL, 5); rod(m, (2.05, -.45, 3.28), (1.82, -.62, 3.22), .022, STEEL, 5)
    m.tube((1.84, -.6, 3.23), (1.7, -.72, 3.12), .05, .1, n=8, slot='metal', color='#5f6466', caps=False)
    d = (-.62, -.53, -.49); import numpy as np
    u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u); w = np.cross(d, u); w /= np.linalg.norm(w); c = np.array((1.72, -.705, 3.135))
    m.poly([tuple(c + .075 * (math.cos(-t * .7854) * u + math.sin(-t * .7854) * w)) for t in range(8)], 'paint', '#e8dfc0')
def lod1(m):
    m.poly([(-1.5, -.045, 1.2), (1.5, -.045, 1.2), (1.5, -.045, 4.2), (-1.5, -.045, 4.2)], 'metal_panel', '#c8cac5'); pads(m, 1)
