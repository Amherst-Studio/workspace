"""West-facing white barn and southern lean-to.
MEASURED spring 2024 USGS, see research for plane intersections.
FOUND Hadley Historical Commission West Street guide p.56, lower right.
INFERRED sliding door under the track. MADE UP east and long-wall openings.
"""
from mesh import Mesh

NAME = 'west_lane_bank_barn'
IDS = ['ma-109751_899203']


def build(b, lod, m, pieces):
    a = Mesh()
    white, edge, seam = '#deddd7', '#f1efe6', '#acaea9'
    iron, glass = '#595957', '#384246'
    west, east = -14.48, 18.34
    low, high = -3.44, 6.48
    ridge = .78
    # A continuous ridge above the drive, with the lower shed joined at the plate.
    a.extrude([(low, -.45), (high, -.45), (high, 5.035), (ridge, 8.435),
               (low, 5.67)], west + .16, east - .16, 'board_batten', white)
    a.extrude([(-9.57, -.45), (low, -.45), (low, 5.21), (-9.57, 2.59)],
              west + .16, -2.08, 'board_batten', '#d7d6cf')
    for y, z, u, v in [(-4.33, 5.15, ridge, 8.5), (ridge, 8.5, 6.63, 5)]:
        a.extrude([(y, z-.11), (u, v-.11), (u, v), (y, z)],
                  west-.12, east+.12, 'roof_seam', '#d9d9d2')
    a.extrude([(-9.7, 2.48), (-3.35, 5.2), (-3.35, 5.32), (-9.7, 2.6)],
              west-.12, -1.98, 'roof_seam', '#dfddd5')
    for y, z, end in [(6.5, 4.9, east), (-4.3, 4.98, east), (-9.6, 2.38, -2.06)]:
        a.box(west-.036, end+.036, y-.065, y+.065, z, z+.16, 'wood', edge)
    for y, u, z in [(low, high, 5), (-9.57, low, 2.44)]:
        a.box(west+.13, east-.13 if y == low else -2.21, y-.018, u+.018, -.55, .216, 'concrete', '#99968a')

    def endwall(x, sign, start, stop, height, holes):
        # Cut the outer boarding around the lights. The inner face is 16 cm back.
        def slab(y, u, z, v, d, e, slot, col):
            a.box(x+sign*d, x+sign*e, y, u, z, v, slot, col)
        last = start
        for y, w, z, h, kind in sorted(holes):
            l, r = y-w/2, y+w/2
            if l > last:
                slab(last, l, .23, height, -.16, 0, 'board_batten', white)
            if z > .23:
                slab(l, r, .23, z, -.16, 0, 'board_batten', white)
            slab(l, r, z+h, height, -.16, 0, 'board_batten', white)
            slab(l, r, z, z+h, -.136, -.108, 'glass' if kind == 'light' else 'wood',
                 {'light': glass, 'entry': '#aa9067', 'slide': '#d3d3ce'}[kind])
            if kind == 'entry':
                slab(l-.04, r+.04, -.42, z, -.164, .36, 'concrete', '#a29e90')
            if kind == 'slide':
                # Transition from level jambs to the crossfall of the drive.
                outer = (.055, .006) if sign < 0 else (-.121, -.152)
                apron = Mesh()
                apron.extrude([(-.15, -.39), (.65, -.39), (.65, outer[0]), (0, z),
                               (-.15, z)], l-.045, r+.045, 'concrete', '#989589')
                apron.v = [(u, v, h+(outer[1]-outer[0])*(u-l)/w if v > .6 and h > -.25 else h)
                           for u, v, h in apron.v]
                if sign > 0:
                    apron.v = [(-u, v, h) for u, v, h in apron.v]
                    apron.f = [(idx[::-1], mat, col, sm) for idx, mat, col, sm in apron.f]
                a.add(apron, (x, 0, 0), -sign*1.5707963267948966)
            last = r
            if lod:
                continue
            for k in (l, r):
                slab(k-.052, k+.052, z-.012, z+h+.06, -.122, .052, 'wood', edge)
            slab(l-.08, r+.08, z+h-.018, z+h+.095, -.12, .07, 'wood', edge)
            if kind == 'slide':
                slab(l-.55, r+.25, z+h+.11, z+h+.19, -.024, .16, 'metal', iron)
                slab(y-.03, y+.03, z, z+h, -.11, -.045, 'metal', seam)
                for k in (y-.16, y+.16):
                    slab(k-.024, k+.024, .92, 1.22, -.117, .02, 'metal', iron)
            elif kind == 'light':
                slab(l-.05, r+.05, z-.07, z+.018, -.08, .09, 'metal', seam)
                slab(y-.025, y+.025, z, z+h, -.109, -.065, 'wood', edge)
            else:
                slab(l+.01, l+.07, .42, .52, -.12, .01, 'metal', iron)
        slab(last, stop, .23, height, -.16, 0, 'board_batten', white)

    endwall(west, -1, low, high, 4.97, [(.68, 4.3, .095, 3.17, 'slide')])
    endwall(west, -1, -9.57, low, 2.48, [(-7.2, 1.18, .055, 2.1, 'entry'),
            (-5.22, .79, 1.29, .55, 'light'), (-3.95, .7, 1.29, .55, 'light')])
    endwall(east, 1, low, high, 4.97, [(1.52, 4, -.078, 3.65, 'slide')])
    # Small high light over the pair, under the rake of the extension.
    a.box(-14.365, -14.31, -4.98, -4.12, 3.21, 3.78, 'glass', glass)
    a.box(-14.39, -14.36, -4.58, -4.52, 3.19, 3.8, 'wood', edge)
    for y, s, first in [(high, 1, -12), (low, -1, .4), (-9.57, -1, -12.2)]:
        for j in range(7 if s == 1 else 4 if y == low else 3):
            x = first+j*4.38
            z = 3.45 if y > -9 else 1.38
            a.box(x-.52, x+.52, y, y+s*.065, z, z+.63, 'wood', edge)
            a.box(x-.45, x+.45, y+s*.063, y+s*.076, z+.07, z+.56, 'glass', glass)
            if not lod:
                a.box(x-.02, x+.02, y+s*.075, y+s*.102, z-.01, z+.64, 'wood', edge)
    if not lod:
        for y, h, x in [(6.46, 4.98, west), (-9.52, 2.4, west), (low, 5, east)]:
            a.box(x-.08, x+.08, y-.09, y+.09, -.36, h, 'wood', edge)
        for x in (-13.72, -1.4, 17.82):
            a.tube((x, 6.59, .2), (x, 6.59, 4.95), .06, slot='metal', color=seam)
        for y in (-8.84, -8.23):
            a.box(-14.54, -14.45, y, y+.065, -.23, 2.58, 'wood', edge)
        for j in range(6):
            y = -7.65+j*.18
            a.box(-14.391, -14.35, y, y+.016, .08, 2.12, 'wood', '#897657')
        a.box(-14.61, -14.35, -6.88, -6.81, .97, 1.08, 'metal', iron)
        a.box(-14.65, -14.43, -7.42, -7.09, 2.32, 2.42, 'metal', iron)
        a.box(-14.62, -14.5, -7.38, -7.13, 2.26, 2.33, 'glass', '#d9d4b8')
    m.add(a, yaw=.0449)
