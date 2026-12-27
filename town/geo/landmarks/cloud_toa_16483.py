"""toa-16483. B24 intersecting ridges. North road elevation and east porch
from exterior views. Hidden rear openings held for further evidence.
"""
import math

NAME = 'cloud_toa_16483'
IDS = ['toa-16483']


def build(b, lod, m, pieces):
    box = m.box
    wall, trim, sash = '#ecdfc2', '#f5e8c9', '#332e27'
    siding, roof, slate = 'clapboard', 'roof_asphalt', '#514e49'

    def run(start, end, section, slot, color, cross=False):
        first = len(m.v)
        m.extrude(section, start, end, slot, color)
        if cross:
            # Rotate the extrusion to run north. Reverse station to keep winding.
            m.v[first:] = [(v, -u, z) for u, v, z in m.v[first:]]

    def span(a, b, profile, base, cross=False, roofing=roof):
        def section(lo, hi, points, slot, color):
            run(*((-hi, -lo) if cross else (lo, hi)), points, slot, color, cross)
        for (u, h), (v, k) in zip(profile, profile[1:]):
            section(a, b, [(u, base), (v, base), (v, k-.13), (u, h-.13)], siding, wall)
            section(a-.22, b+.22, [(u, h-.14), (v, k-.14), (v, k), (u, h)], roofing, slate)
            for f in (a-.255, b+.22):
                section(f, f+.035, [(u, h-.19), (v, k-.19), (v, k-.02), (u, h-.02)], 'wood', trim)

    def window(x, y, sill, width, height, side):
        # Local outward normal -Y. Casing stands proud of the recessed sash.
        start = len(m.v)
        w = width/2
        box(-w, w, -.036, .025, sill, sill+height, 'glass', '#253037')
        for u in [-w, w]:
            box(u-.048, u+.048, -.115, .018, sill-.05, sill+height+.08, 'wood', trim)
        for h in (sill, sill+height):
            box(-w-.08, w+.08, -.145, .01, h-.045, h+.045, 'paint', trim)
        if not lod:
            for u in [-w/3, w/3]:
                box(u-.013, u+.013, -.065, -.035, sill, sill+height, 'wood', sash)
            for i in range(1, 6):
                h = sill+height*i/6
                d = .032 if i == 3 else .012
                box(-w, w, -.082, -.04, h-d, h+d, 'wood', sash)
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][side]
        m.v[start:] = [(x+c*u-s*v, y+s*u+c*v, h) for u, v, h in m.v[start:]]

    # Long north-south ridge crossed by two offset east gables.
    span(-6.75, 6.14, [(-2.52, 5.37), (1.25, 9.04), (5.15, 5.27)], .18, True)
    span(-2.85, 7.14, [(-1.18, 5.25), (2.29, 8.68), (5.68, 5.35)], .16)
    span(-2.68, 5.56, [(-6.52, 4.81), (-3.55, 7.73), (-.42, 4.59)], .14)
    span(-8.04, -2.44, [(-2.41, 4.02), (1.05, 7.46), (3.32, 5.42)], .21)
    span(-10.16, -2.58, [(2.2, 5.31), (6.17, 3.09)], .19)
    span(-10.17, -8, [(-2.19, 3.01), (2.21, 4.81)], .2)
    span(-8, -2.46, [(-5.4, 3.1), (-1.97, 4.01)], .17)
    span(-6.85, -.92, [(5.11, 4.58), (9.16, 3.18)], .13, True)
    for l, r, f, g in [(-10.17,-2.4,-2.2,6.15),(-8,-2.45,-5.4,-2.15),
                       (-2.5,5.15,-6.81,6.14),(5.12,9.16,-6.85,-.92),
                       (5.1,7.14,-1.17,5.68)]:
        box(l,r,f,g,-1.9,.24,'concrete','#8a8477')
    box(-2.67,-2.49,-6.51,-.43,-1.85,.21,"concrete","#8a8477")
    box(.16,1.01,-2.03,-.89,7.65,10.1,'brick','#975f49')
    box(.08,1.09,-2.1,-.82,10.08,10.21,'stone','#ada394')

    for x in (-1.42, 1.13, 3.67):
        window(x,6.14,1.03,.84,1.62,2)
    for x,h in [(-1.17,1.64),(1.22,1.64),(2.95,1.08)]:
        window(x,6.14,5.32-h,.81,h,2)
    for x in (-7.16,-4.55):
        window(x,6.17,1.73,1.08,.92,2)
    for y in (1.15,3.39):
        window(7.14,y,4.04,.87,1.47,1)
    for y in (-4.38,-2.8):
        window(5.56,y,4.55,.84,1.05,1)
    for y in (-5.6,-3.14):
        window(9.16,y,.79,.93,1.59,1)
    # Porch, viewed from the yard. Lower east wing meets its south end.
    run(-5.91,1.1,[(7.05,3.74),(9.48,2.96),(9.48,3.1),(7.05,3.88)],'roof_seam','#ab916c',True)
    box(7.08,9.2,-.97,5.65,.16,.35,'wood','#907352')
    for y in (-.8,1.28,3.46,5.49):
        box(8.93,9.12,y-.09,y+.09,-1.8,3.13,'wood','#ad865d')
        box(8.86,9.19,y-.16,y+.16,2.81,2.97,'wood',trim)
    box(8.9,9.21,-1,5.7,2.96,3.15,'wood','#976e48')
    for y in (1.96,4.36):
        window(7.14,y,.97,.9,1.58,1)
    box(7.14,7.22,-.49,.53,.35,2.52,'wood','#593730')
    for y in (-.52,.56):
        box(7.13,7.28,y-.05,y+.05,.35,2.62,'paint',trim)
    box(7.12,7.29,-.58,.62,2.52,2.63,'paint',trim)
    box(7.21,7.31,.36,.42,1.31,1.38,'metal','#ac925e')
    for i in range(5):
        box(9.19+i*.29,9.48+i*.29,-.43,.89,-1.65,.20-.15*i,'stone','#91897d')
    if not lod:
        for j in range(16):
            y = -1+j*.45
            run(-y-.021,-y+.021,[(7.1,3.86),(9.47,3.1),(9.47,3.14),(7.1,3.9)],'metal','#594737',True)
        for x in (-10.09,-2.49,5.04):
            box(x-.06,x+.06,6.12,6.23,.22,2.93,'paint',trim)
        for j in range(15):
            x = 7.1+j*.145
            box(x,x+.031,5.59,5.64,.35,2.94,'wood',trim)
        for j in range(18):
            z = .39+j*.146
            box(7.1,9.14,5.63,5.67,z,z+.033,'wood',trim)
        box(-10.31,-10.2,5.95,6.08,-.15,3.06,'metal','#594f42')
        box(-10.29,-2.5,6.16,6.29,2.94,3.05,'metal','#51463a')
    box(8.91,9.16,-.91,5.56,-.04,.17,'wood','#795638')
    for y in (-.78,1.27,3.44,5.48):
        box(8.85,9.19,y-.17,y+.17,-1.92,.15,'stone','#867e72')
    for x in (-2.46,5.08):
        box(x-.075,x+.075,6.135,6.24,.24,5.16,'paint',trim)
        box(x-.24,x+.24,6.12,6.38,5.08,5.22,'wood',trim)
    for y in (-1.07,5.57):
        box(7.12,7.24,y-.065,y+.065,3.67,5.1,'paint',trim)
        box(7.09,7.43,y-.24,y+.24,5.11,5.24,'wood',trim)
    if not lod:
        for y in (-.41,.04):
            for h in (.51,1.43):
                box(7.22,7.25,y,y+.36,h,h+.76,'wood','#694136')
        box(4.58,4.91,6.14,6.33,1.3,1.76,'metal','#707065')
        box(4.72,4.77,6.16,6.21,.15,5.06,'metal','#756659')
        for x in (-2.7, -9.98):
            box(x-.04,x+.04,6.19,6.28,-.28,3.02,'metal','#554335')
    c, s = math.cos(.1566), math.sin(.1566)
    m.v[:] = [(c*x-s*y,s*x+c*y,z) for x,y,z in m.v]
