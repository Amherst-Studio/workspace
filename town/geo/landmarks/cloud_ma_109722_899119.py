"""Twin stacks, west porch. Measured NS ridge and asymmetric ell in B24.
Found west facade and partial north in Hadley guide p55, south details in earlier image.
Inferred porch brackets and colours. Invented south service doors, ell openings and hardware.
"""
from math import pi
from mesh import Mesh

NAME = 'twin_stacks'
IDS = ['ma-109722_899119']


def build(b, lod, m, pieces):
    a = Mesh()
    wheat, ivory = '#c3a882', '#eee5d0'
    slate, pane, base = '#879399', '#424b50', '#88847c'

    # Main cross-section in east / height, extruded toward the north.
    g = Mesh()
    g.extrude([(3.36, 5.26), (13.45, 5.236), (13.45, 5.295),
               (7.98, 9.39), (3.36, 5.94)], -5.73, 6.26, 'clapboard', wheat)
    for v, h in [(13.77, 5.14), (3.02, 5.75)]:
        g.extrude([(v,h-.135), (7.98,9.31), (7.98,9.45), (v,h)],
                  -6.05, 6.47, 'roof_asphalt', slate)
    a.add(g, yaw=pi/2)
    for y in (-4.14, 2.78):
        a.box(-8.43, -7.72, y-.37, y+.37, 8.63, 11.01, 'brick', '#92604a')
        a.box(-8.5, -7.65, y-.43, y+.43, 10.86, 11.09, 'brick', '#734b3c')
        a.box(-8.38, -7.77, y-.31, y+.31, 11.08, 11.14, 'metal', '#4a4440')

    def row(x, y, yaw, width, plate, positions, entry=0, upper=True):
        w = Mesh()
        w.box(.012, width-.012, -.015, .18, -.86, .56, 'stone', base)
        def boards(l, r, z, top):
            w.poly([(l,0,z), (r,0,z), (r,0,top), (l,0,top)], 'clapboard', wheat)
        last = 0
        for c in positions:
            l, r = c-.43, c+.43
            boards(last, l, .55, plate)
            last = r
            bottom = .55
            for j in range(2 if upper else 1):
                door = c == entry and j == 0
                z, h = (.76, 2.13) if door else (1.24+2.81*j, (.946 if yaw == -pi/2 else 1.14) if j else 1.39)
                boards(l, r, bottom, z)
                bottom = z+h
                if lod:
                    w.poly([(l,0,z), (r,0,z), (r,0,bottom), (l,0,bottom)],
                           'wood' if door else 'glass', '#563c30' if door else pane)
                    continue
                w.box(l, r, .15, .19, z, bottom, 'wood' if door else 'glass',
                      '#584333' if door else pane)
                for t in (l, r):
                    w.box(t-.061, t+.061, -.061, .17, z-.05, bottom+.025, 'wood', ivory)
                w.box(l-.092, r+.092, -.12, .16, z-.079, z+.013, 'wood', '#d8ccb5')
                w.box(l-.081, r+.081, -.083, .171, bottom-.023, bottom+.1, 'wood', ivory)
                w.box(l-.115, r+.115, -.147, .014, bottom+.085, bottom+.144, 'wood', '#f0e8d9')
                if door:
                    w.box(l+.09, r-.09, .121, .155, 1.73, 2.76, 'glass', '#343838')
                    w.box(r-.141, r-.076, .02, .153, 1.58, 1.74, 'metal', '#cdb172')
                    for dx in (-.18,.18):
                        w.box(c+dx-.13, c+dx+.13, .103, .154, .91, 1.55, 'wood', '#634435')
                else:
                    for k in range(1,6):
                        v = z+h*k/6
                        d = .034 if k == 3 else .012
                        w.box(l+.03, r-.03, .091, .162, v-d, v+d, 'wood', '#cfc6ae')
                    for t in (c-.128, c+.128):
                        w.box(t-.012, t+.012, .066, .144, z+.01, bottom-.024, 'wood', ivory)
            boards(l, r, bottom, plate)
        boards(last, width, .55, plate)
        if yaw == -pi/2:
            w.box(.004, width-.004, -.11, .13, 5.083, 5.143, 'wood', ivory)
        else:
            w.box(.004, width-.004, -.11, .13, plate-.13, plate+.009, 'wood', ivory)
        a.add(w, (x, y, 0), yaw)

    row(-13.46, 6.27, -pi/2, 12.01, 5.255, [1.65, 3.42, 6.3, 9.03, 10.68], 6.3)
    row(-13.46, -5.74, 0, 10.11, 5.35, [1.69, 3.91, 7.55])
    row(-3.35, 6.27, pi, 10.11, 5.35, [2.3, 5.81, 8.13])
    row(-3.35, -5.74, pi/2, 12.01, 5.99, [10.84])
    for y, s in [(-5.74, -1), (6.27, 1)]:
        a.box(-8.4, -7.56, y-.06, y+.06, 6.57, 7.92, 'wood', ivory)
        a.box(-8.31, -7.65, y+s*.055, y+s*.085, 6.66, 7.83, 'glass', pane)
    # The ell breaks pitch on its south face.
    a.extrude([(-6.31,-.82), (3.92,-.82), (3.92,4.31), (-1.96,7.96),
               (-3.82,6.83), (-6.31,6.18)], -3.4, 3.06, 'clapboard', '#af9472')
    for y, h, v, t in [(-6.96,6.07,-3.82,6.92), (-3.82,6.92,-1.96,8.04), (-1.96,8.04,4.12,4.27)]:
        a.extrude([(y,h-.136), (v,t-.136), (v,t), (y,h)], -6.3, 4.16, 'roof_asphalt', '#5f6061')
    a.box(-6.31, -4.33, -8.11, -5.69, -.77, 3.53, 'clapboard', wheat)
    a.box(-6.44, -4.21, -8.2, -5.7, 3.5, 3.69, 'metal', '#736f68')
    a.box(-4.59, -3.18, 3.84, 5.52, -.38, 3.14, 'wood', wheat)
    a.box(-4.66, -3.1, 3.8, 5.6, 3.11, 3.37, 'metal', slate)
    a.extrude([(-2.1,-.83), (3.92,-.83), (3.92,3.32), (.1,5.43), (-2.1,4.06)],
              3.05, 18.97, 'board_batten', '#bca88b')
    for y, h in [(-3.1,3.56), (4.1,3.32)]:
        a.extrude([(y,h-.14), (.1,5.36), (.1,5.51), (y,h)], 2.94, 18.98, 'roof_seam', '#acb2af')
    for x,y,s in [(-1.77,-6.31,-1), (1.32,-6.31,-1), (-.1,3.92,1),
                  (6.5,3.92,1), (10,3.92,1), (16,3.92,1), (9,-2.1,-1), (14,-2.1,-1)]:
        for z in ([1,3.72] if y < -6 else [1.16]):
            a.box(x-.51, x+.51, y, y+s*.066, z, z+1.24, 'wood', ivory)
            a.box(x-.43, x+.43, y+s*.06, y+s*.082, z+.1, z+1.15, 'glass', pane)
    for x in (5.06, 6.66):
        a.box(x-.79, x+.79, -2.175, -2.085, -.036, 2.76, 'wood', '#756756')
        if not lod:
            for z in (.27,2.51):
                a.box(x-.71, x+.71, -2.211, -2.17, z, z+.13, 'wood', '#aa987a')
    a.box(4.17, 7.56, -2.66, -2.09, -.41, -.041, 'concrete', base)
    # West entry, four posts, paired handrails and shallow shed cover.
    a.box(-15.7, -13.42, -2.34, 2.28, -.52, .74, 'stone', base)
    canopy = Mesh()
    canopy.extrude([(-15.91,3.68), (-13.4,3.84), (-13.4,4), (-15.91,3.84)],
              -2.4, 2.46, 'roof_membrane', slate)
    a.add(canopy, yaw=-pi/2)
    for y in (-2.17, -1.05, .99, 2.11):
        a.box(-15.64, -15.46, y-.09, y+.09, .72, 3.79, 'wood', ivory)
        if not lod:
            for z in (.73,3.47):
                a.box(-15.72, -15.39, y-.16, y+.16, z, z+.24, 'wood', ivory)
    run = 1.55/6
    for j in range(6):
        a.box(-15.7-run*(j+1), -15.7-run*j, -1.06, 1, -.63, .575-.165*j, 'stone', '#928775')
    for s in (-1,1):
        y = -.03+s*.973
        def rail(x):
            return 1.56+(x+15.7)*.165/run
        a.tube((-15.56,y,rail(-15.56)), (-17.17,y,rail(-17.17)), .053,
               n=6, slot='wood', color=ivory)
        a.box(-17.22,-17.1,y-.06,y+.06,-.59,.748,'wood',ivory)
        if not lod:
            for j in range(11):
                x = -15.7-(j+.5)*run/2
                a.box(x-.022, x+.022, y-.022, y+.022, .565-.165*(j//2), rail(x), 'wood', ivory)
    for s in (-1, 1):
        y = -.03+s*2.1
        a.box(-15.56, -13.4, y-.057, y+.057, 1.48, 1.56, 'wood', ivory)
        if not lod:
            for j in range(11):
                x = -15.37+j*.17
                a.box(x-.026, x+.026, y-.026, y+.026, .735, 1.51, 'wood', ivory)
    if not lod:
        for y in (-2.17, -1.05, .99, 2.11):
            for s in (-1, 1):
                a.tube((-15.55,y,3.28), (-15.55,y+s*.32,3.71), .049,
                       n=6, slot='wood', color=ivory)
        for y in (-.62, .56):
            a.box(-13.58,-13.44,y-.09,y+.09,.71,2.97,'wood',ivory)
            for k in range(4):
                z = 1.49+k*.317
                a.box(-13.601,-13.56,y-.058,y+.058,z,z+.28,'glass',pane)
        a.box(-13.64,-13.43,-.75,.69,2.965,3.073,'wood',ivory)
        for y in (-2.02, 1.96):
            a.box(-13.67,-13.44,y-.084,y+.084,2.17,2.51,'metal','#51453a')
            a.box(-13.72,-13.66,y-.062,y+.062,2.22,2.46,'glass','#f1dcae')
        for x in (-11.71, -9.5, -5.92):
            a.box(x-.055,x+.055,-5.89,-5.73,5.23,5.39,'wood',ivory)
    m.add(a, yaw=.0916)
