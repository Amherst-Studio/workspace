"""Federal house with an arcaded entry. Measured hip, unequal ell and rear
sections from B24. Found east and south details in Hadley guide p47 lower.
Inferred entry joinery. Invented rear lights and secondary door.
"""
from math import pi, sin, cos
from mesh import Mesh

NAME = 'quoins_and_arcade'
IDS = ['ma-109589_899141']


def build(b, lod, m, pieces):
    a = Mesh()
    blue, pale, roof = '#93988d', '#efe4ce', '#808176'
    base, glass = '#908a80', '#4a555b'

    def bays(x, y, yaw, width, eave, axes, entry=-1, tiers=2):
        w = Mesh()
        w.box(.01, width-.01, -.022, .18, -.5, .46, 'stone', base)
        def field(l, r, bottom, top):
            w.poly([(l, 0, bottom), (r, 0, bottom), (r, 0, top), (l, 0, top)], 'clapboard', blue)
        last = 0
        for u in axes:
            l, r = u-.478, u+.478
            field(last, l, .45, eave)
            last = r
            z = .45
            for j in range(tiers):
                door = u == entry and j == 0
                sill = .58 if door else 1.14+j*2.84
                head = 2.72 if door else sill+1.55
                field(l, r, z, sill)
                z = head
                w.box(l, r, .125, .16, sill, head, 'wood' if door else 'glass',
                      '#394744' if door else glass, skip='lrbdu')
                for v in (l, r):
                    w.box(v-.058, v+.058, -.053, .14, sill-.045, head+.06,
                          'wood', pale, skip='bud')
                w.box(l-.094, r+.094, -.09, .15, head-.026, head+.082, 'wood', pale, skip='lrb')
                w.box(l-.082, r+.082, -.103, .136, sill-.087, sill+.01, 'wood', pale, skip='lrb')
                if not lod:
                    w.box(l-.13, r+.13, -.134, .06, head+.068, head+.124, 'wood', '#ded4c1')
                    if door:
                        for v in (u-.19, u+.19):
                            for h in (.72, 1.68):
                                w.box(v-.143, v+.143, .09, .128, h, h+.84, 'wood', '#31403d')
                        w.box(r-.15, r-.08, .024, .13, 1.48, 1.62, 'metal', '#bb9957')
                    else:
                        for j in range(1, 6):
                            t = sill+j*1.55/6
                            dy = .035 if j == 3 else .012
                            w.box(l+.02, r-.02, .085, .128, t-dy, t+dy, 'wood', '#c5bfaf')
                        for v in (u-.144, u+.144):
                            w.box(v-.014, v+.014, .064, .121, sill+.02, head-.01, 'wood', '#bfb9a6')
            field(l, r, z, eave)
        field(last, width, .45, eave)
        w.box(.02, width-.02, -.135, .06, eave-.17, eave, 'wood', pale)
        a.add(w, (x, y, 0), yaw)

    # Five axes interrupted by the porch footprint on edge 12.
    bays(13.11, -7.4, pi/2, 8.56, 6.12, [1.66, 3.63, 6.72], 6.72)
    bays(13.42, 1.16, pi/2, 4.55, 6.12, [1.3, 3.09])
    a.box(13.09, 13.4, 1.16, 1.23, .4, 6.11, 'clapboard', blue)
    bays(6.74, -7.4, 0, 6.37, 6.12, [2.27, 4.87])
    bays(13.42, 5.71, pi, 6.89, 6.12, [1.7, 4.96])
    a.box(13.08, 13.42, 1.16, 5.69, -.47, .43, 'stone', base)
    a.box(6.55, 6.75, -7.39, 5.67, -.45, 6.08, 'clapboard', blue)
    for y in (-7.33, 5.56):
        for j in range(1 if lod else 18):
            z = .39+j*.31
            d = .34 if j % 2 else .49
            shift = .31 if y > 0 else 0
            a.box(13.02+shift, 13.19+shift, y-.09 if y < 0 else y-d, y+d if y < 0 else y+.12,
                  z, z+(.299 if not lod else 5.59), 'wood', pale)
            if not lod:
                a.box(13.13+shift-d, 13.15+shift, y-.152 if y < 0 else y+.04, y-.057 if y < 0 else y+.196,
                      z+.012, z+.29, 'wood', pale)

    def hip(x, X, y, Y, u, low, high, e, h, colour):
        sw, se, ne, nw = (x,y,e), (X,y,e), (X,Y,e), (x,Y,e)
        p, q = (u,low,h), (u,high,h)
        for face in ([sw,se,p], [se,ne,q,p], [ne,nw,q], [nw,sw,p,q]):
            a.poly(face, 'roof_asphalt', colour)
        a.box(x, X, y, Y, e-.135, e, 'wood', pale)
    hip(6.27, 14.04, -8.03, 5.96, 10.88, -5.24, 2.11, 6.17, 7.79, roof)
    # The connector drops more gently to the north.
    a.extrude([(-4.74, -.43), (3.55, -.43), (3.55, 5.17), (-3.5, 6.68), (-4.74, 6.27)],
              -1.16, 6.71, 'clapboard', '#7c878c')
    for v, h in [(-5.75, 5.98), (3.9, 5.16)]:
        a.extrude([(v,h-.16), (-3.55,6.58), (-3.55,6.74), (v,h)], -1.34, 7.68, 'roof_asphalt', roof)
    bays(-1.16, -4.93, 0, 7.9, 5.93, [2.07, 4.74])
    bays(6.54, 3.73, pi, 7.7, 5.1, [1.45, 4.77], tiers=1)
    for x, X, y, Y, mid, e, h in [(-17.23,-7.45,-2.35,3.65,.04,4.89,6.99),
                                    (-7.45,-1.16,-2.35,3.65,.06,2.74,4.55),
                                    (-19.93,-17.23,-2.34,1.24,-.97,2.53,3.44)]:
        a.extrude([(y,-.42), (Y,-.42), (Y,e+.16*(h-e)/(Y+.16-mid)-.055),
                   (mid,h-.06), (y,e+.16*(h-e)/(mid-y+.16)-.055)],
                  x, X, 'clapboard', '#757f86')
        for v in (y-.16, Y+.16):
            a.extrude([(v,e-.12), (mid,h-.12), (mid,h), (v,e)], x-.13, X+.13, 'roof_asphalt', '#63635e')
    a.box(-8.7, -4.45, 3.63, 6.74, -.52, 2.61, 'clapboard', blue)
    a.extrude([(3.55,2.74), (6.88,2.45), (6.88,2.61), (3.55,2.9)], -8.83,-4.32,'roof_asphalt',roof)
    a.box(-2.95, -1.13, -4.92, -2.34, -.48, 2.79, 'clapboard', blue)
    a.box(-3.04, -1.1, -5.04, -2.31, 2.73, 2.92, 'metal', roof)
    for x, y, z in [(-15,-2.35,1), (-11.6,-2.35,1), (-15,-2.35,3), (-11.6,-2.35,3),
                    (-5,-2.35,.96), (-13.7,3.65,1), (-6.5,6.74,.95)]:
        s = 1 if y > 0 else -1
        a.box(x-.52, x+.52, y, y+s*.09, z, z+1.33, 'wood', pale)
        a.box(x-.45, x+.45, y+s*.086, y+s*.104, z+.09, z+1.24, 'glass', glass)
    for x, y, h in [(8.45,-5.17,8.63), (3.49,-1.06,7.94)]:
        a.box(x-.34, x+.34, y-.36, y+.36, h-2, h, 'brick', '#925746')
        a.box(x-.39, x+.39, y-.41, y+.41, h-.16, h+.02, 'stone', '#69615d')
    # Close the two eaves of the unequal ell above the cut boarding.
    a.box(-1.15, 6.7, -4.92, -4.71, 5.87, 6.2, 'clapboard', blue)
    a.box(-1.14, 6.54, 3.53, 3.72, 5.01, 5.1, 'wood', pale)
    # Arcaded portico with an open central flight.
    a.box(13.05, 15.42, -2.52, 1.16, -.49, .55, 'stone', base)
    # The approach at the toe is 36.2 cm below datum on the centreline.
    tread = (16.66 - 15.42) / 5
    rise = (.55 + .362) / 6
    for j in range(5):
        a.box(15.42+j*tread, 15.42+(j+1)*tread, -1.64, .28,
              -.58, .55-(j+1)*rise, 'stone', '#a09684')
    hip(13, 15.67, -2.76, 1.4, 13.89, -1.55, .19, 3.61, 3.99, '#666365')
    for y in (-2.35, -1.7, .34, .99):
        a.box(15.13, 15.27, y-.072, y+.072, .54, 3.5, 'wood', pale)
        if not lod:
            for z in (.53, 2.89, 3.31):
                a.box(15.07, 15.33, y-.125, y+.125, z, z+.18, 'wood', pale)
            for s in (-1, 1):
                for j in range(1, 6):
                    def curve(k):
                        t = k*pi/12
                        return (15.23, y+s*.305*(1-cos(t)), 2.82+.51*sin(t))
                    a.tube(curve(j), curve(j+1), .055, n=6, slot='wood', color=pale)
    for y in (-2.34, .97):
        a.box(13.06, 15.23, y-.05, y+.05, 1.18, 1.26, 'wood', pale)
        if not lod:
            for j in range(12):
                x = 13.2+j*.165
                a.box(x-.025, x+.025, y-.026, y+.026, .535, 1.21, 'wood', pale)
    for y in (-1.95, .68):
        a.box(15.125, 15.25, y-.3, y+.3, 1.17, 1.27, 'wood', pale)
        if not lod:
            for j in range(4):
                v = y-.21+.136*j
                a.box(15.158, 15.202, v-.018, v+.018, .543, 1.2, 'wood', pale)
    if not lod:
        for y in (-1.49, .13):
            a.box(13.08, 13.31, y-.065, y+.065, 2.29, 2.66, 'metal', '#383736')
            a.box(13.30, 13.34, y-.05, y+.05, 2.35, 2.6, 'glass', '#dacfa4')
    if not lod:
        for y in (-1.29, -.07):
            a.box(13.095, 13.19, y-.09, y+.09, .562, 2.79, 'wood', pale)
            for j in range(5):
                z = 1.08+j*.303
                a.box(13.18, 13.21, y-.059, y+.059, z, z+.267, 'glass', glass)
        for y in (-2.37, 1.01):
            a.tube((13.42, y, 3.459), (13.42, y, 3.21), .024, n=6, slot='metal', color='#393833')
            a.box(13.34, 13.5, y-.075, y+.075, 3.03, 3.23, 'glass', '#ddd2ae')
    # Secondary leaf at the low link and a short landing clear of the lane.
    a.box(-7.12, -5.96, -2.43, -2.33, .18, 2.44, 'wood', pale)
    a.box(-7.03, -6.05, -2.448, -2.421, .22, 2.33, 'wood', '#434a45')
    a.box(-7.23, -5.85, -2.9, -2.32, -.44, .209, 'stone', base)
    a.box(-7.24, -5.84, -3.21, -2.9, -.42, .066, 'stone', base)
    if not lod:
        a.box(-6.2,-6.14,-2.54,-2.44,1.19,1.29,'metal','#bc985a')
        for s in (-1, 1):
            for j in range(10):
                def arch(k):
                    t = pi*k/20
                    return (15.19, -.68+s*1.02*cos(t), 3.09+.32*sin(t))
                a.tube(arch(j), arch(j+1), .064, n=6, slot='wood', color=pale)
    m.add(a, yaw=.0696)
