"""Window sills on the big buildings' kit windows stood 11-17 cm out and read as dark shelves. A real stone or precast
sill projects about 6 cm: the part of these pieces below the opening is pushed back to that, and the dormitory
window's near-black panel is lifted to a spandrel grey. Used by pack.py on the kit pieces (and by the previews)."""
import numpy as np

LARGE = ('dorm_window', 'punched_window', 'win_colleg', 'win_arch_brick', 'win_tall_contemp', 'ribbon_window')
OUT, TALL = .065, .07                       # furthest a sill stands out, and its greatest height below the opening
PANEL, SPANDREL = '#33373b', '#6f757a'


def shallow(name, lods):
    """lods as mesh.load returns them -> the same, with shallow sills."""
    if name not in LARGE:
        return lods
    out = []
    for a in lods:
        a = dict(a, pos=a['pos'].copy(), colors=a['colors'].copy())
        P = a['pos']
        low = P[:, 2] < -.001
        if low.any():
            deep, tall = -float(P[low, 1].min()), -float(P[low, 2].min())
            P[low, 1] *= min(1., OUT / max(deep, 1e-6))
            P[low, 2] *= min(1., TALL / max(tall, 1e-6))
        if name == 'dorm_window':
            a['colors'][a['colors'] == PANEL] = SPANDREL
        out.append(a)
    return out
