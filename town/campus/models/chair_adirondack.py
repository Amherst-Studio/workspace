"""Slatted lawn chair with wide arms, painted; students drag them round the lawn."""
from _parts import *
NAME = 'chair_adirondack'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.36, .36, -.42, .4)]
def lod0(m, lod=0):
    c = 'accent'
    for i in range(1 if lod else 5):
        w = .56 if lod else .1; x = 0 if lod else -.23 + i * .115; t = 0 if lod else .06 * (2 - abs(i - 2)); plate(m, [(x - w / 2, .08, .22), (x + w / 2, .08, .22), (x + w / 2, .42, .9 + t), (x - w / 2, .42, .9 + t)], .02, 'wood', c)
    for i in range(1 if lod else 5):
        y0, y1 = (-.42, .1) if lod else (-.42 + i * .105, -.33 + i * .105); z = lambda y: .36 - (y + .42) * .27; plate(m, [(-.27, y0, z(y0)), (.27, y0, z(y0)), (.27, y1, z(y1)), (-.27, y1, z(y1))], .02, 'wood', c)
    if lod: [m.box(s * .31 - .06, s * .31 + .06, -.45, .3, -.05, .53, 'wood', c, 'd') for s in (-1, 1)]; return
    for s in (-1, 1):
        x = s * .31; plate(m, [(x - .06, -.45, .53), (x + .06, -.45, .53), (x + .06, .3, .53), (x - .06, .3, .53)], .022, 'wood', c); beam(m, (x, -.38, -.05), (x, -.38, .53), .03, .09, 'wood', c, False); beam(m, (x, .2, -.05), (x, .2, .53), .03, .07, 'wood', c, False)
def lod1(m): lod0(m, 1)
