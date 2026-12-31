"""Precast concrete wheel stop 1.8 m, pinned with two bars, tyre-blackened."""
from _parts import *
NAME = 'wheel_stop'; KIND = 'prop'; LIE = True; SOLID = [(-.9, .9, -.075, .075)]; SKIRT = .05
def lod0(m):
    P = [(-.075, -.05), (.075, -.05), (.06, .09), (.035, .11), (-.035, .11), (-.06, .09)]; m.extrude(P, -.9, .9, 'concrete', '#b0aca2')
    m.poly([(-.55, -.0735, .01), (-.2, -.0735, .01), (-.25, -.0667, .07), (-.5, -.0667, .07)], 'paint', '#6c6963'); m.poly([(.3, -.0735, .01), (.62, -.0735, .01), (.55, -.0667, .07), (.33, -.0667, .07)], 'paint', '#74716a'); [disc(m, x, 0, .114, .018, RUST, 6) for x in (-.65, .65)]
    # Exposed anchoring pins seat in angled steel collars.
    for x in (-.65, .65):
        m.lathe([(.034, .11), (.018, .114)], n=6, center=(x, 0), slot='metal', color=STEEL, smooth=False)

def lod1(m): m.extrude([(-.075, -.05), (.075, -.05), (.05, .11), (-.05, .11)], -.9, .9, 'concrete', '#b0aca2')
