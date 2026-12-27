"""Measured gable and facade components for the like blocks at Alpine Commons."""


from old_campus_common import W, bays, bx, face, q, wall

SIDING = '#aaa397'
TRIM = '#dedcd1'
GLASS = '#424d52'
SHINGLE = '#837a70'
FOUNDATION = '#a5a19a'
DOOR = '#4c4944'


def entrance(f, x, grade, canopy, lod):
    """Threshold, entry hood and hardware outside the shared stair hall."""
    bx(f, x - .99, x + .99, 0, .66, grade - .17, grade + .03, FOUNDATION, 'concrete')
    bx(f, x - .90, x + .90, 0, .08, grade + 2.10, grade + 2.23, TRIM, 'wood')
    if canopy:
        left, right = x - 1.24, x + 1.24
        eave, peak = grade + 2.48, grade + 3.08
        f.poly([(left,-1.06,eave),(x,-1.06,peak),(x,0,peak),(left,0,eave)], 'roof_asphalt', SHINGLE)
        f.poly([(x,-1.06,peak),(right,-1.06,eave),(right,0,eave),(x,0,peak)], 'roof_asphalt', SHINGLE)
        f.poly([(left,-1.06,eave),(right,-1.06,eave),(x,-1.06,peak)], 'wood', TRIM)
        f.poly([(left,0,eave),(right,0,eave),(right,-1.06,eave),(left,-1.06,eave)], 'wood', TRIM)
        for post in (left + .12, right - .12):
            bx(f, post - .055, post + .055, .87, .98, grade, eave, TRIM, 'wood', '')
    if not lod:
        bx(f, x - .025, x + .025, -.15, -.08, grade + .92, grade + 1.04, '#aba69a', 'metal', '')
        for side in (-1, 1):
            lamp = x + side * 1.04
            bx(f, lamp - .06, lamp + .06, 0, .14, grade + 1.94, grade + 2.14, DOOR, 'metal', '')
            q(f, lamp - .034, lamp + .034, grade + 1.96, grade + 2.09, .145, '#d0c4a3', 'glass')


def block(record, lod, mesh, eaves, ridge, ridge_fraction, front, canopy_edge, grades):
    """Two occupied floors, with each roof plane tied to a measured eave."""
    ring = record['ring']
    a, b, c, d = ring

    def mix(p, r, t):
        return tuple(v + (w - v) * t for v, w in zip(p, r))

    ridge_a = (*mix(a, d, ridge_fraction), ridge)
    ridge_b = (*mix(b, c, ridge_fraction), ridge)
    low = [(*p, eaves[i // 2]) for i, p in enumerate(ring)]
    mesh.poly([low[0], low[1], ridge_b, ridge_a], 'roof_asphalt', SHINGLE)
    mesh.poly([ridge_a, ridge_b, low[2], low[3]], 'roof_asphalt', SHINGLE)

    for edge, p in enumerate(ring):
        end = (edge + 1) % 4
        target = ring[end]
        gable = edge % 2 == 1
        h0, h1 = low[edge][2], low[end][2]
        grade = grades[edge]

        def side(f, length):
            hall = not gable
            center = length / 2
            top = min(h0, h1)
            opening = []
            if hall:
                opening.append(W(center, 1.10, grade + .03, grade + 2.13, door=True,
                                 depth=.18, leaf=DOOR, frame=TRIM, glass=GLASS))
                opening.append(W(center, 1.0, 3.24, 4.32, bars=(0, 1), depth=.14,
                                 head=None, sill=False, frame=TRIM, glass=GLASS))
            windows = bays(length, 2, 1.15) if gable else [
                *bays(center - 1.7, 3, .66),
                *(center + 1.7 + v for v in bays(center - 1.7, 3, .66)),
            ]
            for x in windows:
                for sill in (grade + .77, 3.11):
                    opening.append(W(x, 1.22, sill, sill + 1.21, bars=(0, 1), depth=.14,
                                     head=None, sill=False, frame=TRIM, glass=GLASS))
            wall(f, length, -.44, top, SIDING, opening, lod, 'clapboard')
            if gable:
                peak = length * (1 - ridge_fraction if edge == 1 else ridge_fraction)
                gable_outline = [(0, 0, top), (length, 0, top), (length, 0, h1),
                                 (peak, 0, ridge), (0, 0, h0)]
                f.poly(list(dict.fromkeys(gable_outline)), 'clapboard', SIDING)
                q(f, peak - .21, peak + .21, ridge - .86, ridge - .53, .027, DOOR, 'metal_panel')
                if not lod:
                    for louver in range(4):
                        z = ridge - .82 + .067 * louver
                        q(f, peak - .17, peak + .17, z, z + .023, .032, TRIM, 'metal_panel')
                roofline = [(0,h0),(peak,ridge),(length,h1)]
            else:
                roofline = [(0,h0),(length,h1)]
            for (x0,z0),(x1,z1) in zip(roofline,roofline[1:]):
                f.poly([(x0,-.045,z0-.13),(x1,-.045,z1-.13),(x1,-.045,z1),(x0,-.045,z0)], 'wood', TRIM)
            for position in (.04, length - .14):
                bx(f, position, position + .10, 0, .045, grade, top, TRIM, 'wood')
            if hall:
                entrance(f, center, grade, edge == canopy_edge, lod)
            if not lod:
                ranges = [(0, length)] if not hall else [(0, center - .56), (center + .56, length)]
                for x0, x1 in ranges:
                    bx(f, x0, x1, 0, .022, -.44, grade + .43, FOUNDATION, 'concrete')
                for o in opening:
                    if o.get('door'):
                        continue
                    x0, x1, z0 = o['x0'], o['x1'], o['z0']
                    bx(f, x0 - .07, x1 + .07, 0, .075, z0 - .065, z0 + .008, TRIM, 'wood')
                    if gable:
                        for left, right in ((x0 - .32, x0 - .04), (x1 + .04, x1 + .32)):
                            bx(f, left, right, 0, .044, z0, o['z1'], TRIM, 'wood')
                            for z in (z0 + .16, o['z1'] - .21):
                                q(f, left + .025, right - .025, z, z + .048, .048, FOUNDATION, 'wood')
                if edge == front:
                    for x in (.45, length - .45):
                        f.tube((x, -.075, grade + .16), (x, -.075, top - .14), .041, n=6,
                               slot='metal_panel', color=TRIM)

        face(mesh, p, target, side)

    if not lod:
        for side, eave in ((0, eaves[0]), (1, eaves[1])):
            for fraction in (.43, .50, .57):
                p = mix(a, b, fraction)
                other = mix(d, c, fraction)
                x, y = mix(p, other, ridge_fraction + (-.18 if side == 0 else .18))
                base = ridge - (ridge - eave) * .18 / (ridge_fraction if side == 0 else 1-ridge_fraction)
                mesh.tube((x, y, base - .05), (x, y, base + .28), .065, n=6,
                          slot='metal_panel', color='#a8a8a0')
