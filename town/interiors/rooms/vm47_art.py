"""R03 stage in metres. X right, Y inward, Z up."""
import math
from lib import Mesh


def deck(m):
    bottom, top = 3.63, 3.947
    panels = [(-3.7, 3.7, .85, 5.2), (-9, 9, 5.2, 7.25),
              (-14, 14, 14.55, 19.25)]
    for left, right, front, back in [(4, 6.35, 7.25, 13.85),
                                     (9, 14, 10.5, 13.85),
                                     (4, 14, 13.85, 14.55)]:
        panels.extend([(-right, -left, front, back), (left, right, front, back)])

    loops = [((x0, y0), (x1, y0), (x1, y1), (x0, y1))
             for x0, x1, y0, y1 in panels]
    corners = {point for loop in loops for point in loop}
    boundary = set()
    for loop in loops:
        (x0, y0), _, (x1, y1), _ = loop
        center = ((x0 + x1) / 2, (y0 + y1) / 2)
        for start, end in zip(loop, loop[1:] + loop[:1]):
            fixed = 0 if start[0] == end[0] else 1
            low, high = sorted((start, end))
            # Split at neighboring panel corners so adjoining faces share edges.
            cuts = sorted((p for p in corners if low < p < high
                           and p[fixed] == start[fixed]), reverse=start > end)
            edge = [start, *cuts, end]
            for a, b in zip(edge, edge[1:]):
                m.poly([(*center, top), (*a, top), (*b, top)], 'weave', '#385250')
                underside = [center, b, a]
                m.poly([(*p, bottom) for p in underside], 'grain', '#483125',
                       uv=[(y / 1.2, x / 1.2) for x, y in underside])
                if (b, a) in boundary:
                    boundary.remove((b, a))
                else:
                    boundary.add((a, b))

    for a, b in sorted(boundary):
        # Walnut fascia and a flush brass lip with a darker folded edge.
        for lo, hi, slot, color in [(bottom, 3.901, 'grain', '#52392a'),
                                    (3.901, 3.912, 'metal', '#785735'),
                                    (3.912, top, 'metal', '#bc965a')]:
            m.poly([(*a, lo), (*b, lo), (*b, hi), (*a, hi)], slot, color)


def rail(m):
    floor = 3.947
    frame, glass, gold = "#204b4c", "#426e70", "#bc9652"
    edges = ((-4, 7.25, 1, 0, 8.0), (4, 7.25, 0, 1, 7.3),
             (4, 14.55, -1, 0, 8.0), (-4, 14.55, 0, -1, 7.3))
    cap = ((.025, .938), (.125, .938), (.125, .955), (.143, .970),
           (.143, .996), (.119, 1.02), (.031, 1.02), (.007, .996),
           (.007, .970), (.025, .955))
    pier = ((-.15, .024), (-.126, 0), (-.024, 0), (0, .024),
            (0, .126), (-.024, .15), (-.126, .15), (-.15, .126))

    for x, y, dx, dy, length in edges:
        # u follows the edge and v points onto the gallery floor.
        point = lambda u, v, z: (x + dx*u + dy*v, y + dy*u - dx*v, floor + z)
        outline = [point(u, v, 0)[:2] for u, v in reversed(pier)]
        m.prism(outline, floor, floor + .951, "metal", frame)

        # End cuts meet on the corner bisectors.
        for (v0, z0), (v1, z1) in zip(cap, cap[1:] + cap[:1]):
            m.poly([point(-v0, v0, z0), point(length + v0, v0, z0),
                    point(length + v1, v1, z1), point(-v1, v1, z1)],
                   "metal", gold)

        bay = length / 3
        parts = [(.004, length - .004, .017, .133, 0, .154, "metal", frame)]
        for joint in (bay, 2*bay):
            parts.append((joint - .045, joint + .045, .038, .112,
                          .138, .948, "metal", frame))
        for i in range(3):
            left = i*bay + (.035 if i else -.012)
            right = (i + 1)*bay + (.012 if i == 2 else -.035)
            parts.append((left, right, .063, .087, .142, .943, "pane", glass))
        for u0, u1, v0, v1, z0, z1, slot, color in parts:
            ax, ay, low = point(u0, v0, z0)
            bx, by, high = point(u1, v1, z1)
            m.box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by),
                  low, high, slot, color)


def wellrail(m):
    deck = 3.947
    teak, brass = "#42291e", "#b58a50"
    front, inner, outer = 7.30, 6.40, 8.95
    end = 13.60

    def band(side, half, low, high, slot, color):
        # One continuous mitred return at the front of each well.
        a, b = inner - half, inner + half
        c, d = front - half, front + half
        outline = [(a, c), (9, c), (9, d), (b, d), (b, end), (a, end)]
        plan = [(side * x, y) for x, y in outline]
        m.prism(plan if side > 0 else plan[::-1], low, high, slot, color)
        left, right = sorted((side * (outer - half), side * (outer + half)))
        m.box(left, right, 10.50, end, low, high, slot, color)

    def post(x, y):
        # Feet seat on the deck and the tapered heads socket into the teak.
        corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        base = [(x + u * .026, y + v * .026, deck) for u, v in corners]
        head = [(x + u * .017, y + v * .017, deck + 1.04) for u, v in corners]
        for i in range(4):
            j = (i + 1) % 4
            m.poly([base[i], base[j], head[j], head[i]], "metal", brass)

    for side in (-1, 1):
        band(side, .05, deck + 1.032, deck + 1.10, "grain", teak)
        band(side, .016, deck + .518, deck + .55, "metal", brass)
        for x in (inner, 7.675, outer):
            post(side * x, front)
        for y in (9.38, 11.46, 13.55):
            post(side * inner, y)
        for y in (10.55, 12.05, 13.55):
            post(side * outer, y)


def ceiling(m):
    tiers = (
        (3.7, 0.85, 5.2, (2.65, 4.5)),
        (9.0, 5.2, 10.5, (6.35, 8.2, 10.05)),
        (14.0, 10.5, 19.25, (11.9, 13.75, 15.6, 17.45)),
    )
    trim, cap, half = 0.11, 7.25, 0.055
    edge_color = "#dfd5bf"
    centers = [(i + 0.5) * 1.5 for i in range(-9, 9)]
    rear_stop = 19.25 - trim

    # Open tops and hidden end faces let the trim sit against the shell.
    m.box(-3.7, 3.7, 0.85, 0.85 + trim, 7.21, cap, "paint", edge_color, "uflr")
    m.box(-14, 14, rear_stop, 19.25, 7.21, cap, "paint", edge_color, "ublr")
    previous = 0
    for width, front, back, rows in tiers:
        start = front + trim
        stop = back + trim if back < 19.25 else rear_stop
        inside = width - trim
        m.box(-width, -inside, start, stop, 7.21, cap, "paint", edge_color, "ulfb")
        m.box(inside, width, start, stop, 7.21, cap, "paint", edge_color, "urfb")
        if previous:
            for lo, hi in ((-width, -previous), (previous, width)):
                m.box(lo, hi, front, start, 7.21, cap, "paint", edge_color, "uflr")

        # Main ribs follow Y uninterrupted from their first tier to the rear.
        tier_centers = [x for x in centers if abs(x) + half < inside]
        for x in tier_centers:
            if abs(x) + half < previous - trim:
                continue
            profile = (
                (x - half, cap), (x - half, 7.216), (x - 0.049, 7.21),
                (x + 0.049, 7.21), (x + half, 7.216), (x + half, cap),
            )
            for (a, za), (b, zb) in zip(profile, profile[1:]):
                m.poly([(a, start, za), (a, rear_stop, za),
                        (b, rear_stop, zb), (b, start, zb)], "plaster", "#eee4cf")

        # Cross tees land above the bevel so each end meets a vertical face.
        left_ends = [-inside] + [x + half for x in tier_centers]
        right_ends = [x - half for x in tier_centers] + [inside]
        for y in rows:
            for lo, hi in zip(left_ends, right_ends):
                m.box(lo, hi, y - 0.034, y + 0.034, 7.218, cap,
                      "paint", "#e8dec8", "ulr")
        previous = width


def pendant(m):
    center = (0.0, 10.65)
    brass = "#b58547"
    dark_brass = "#76512e"

    def polar(radius, z, angle):
        return (radius * math.cos(angle), center[1] + radius * math.sin(angle), z)

    # Octagonal ceiling rose with two stepped bevels.
    rose = ((.205, 6.99), (.25, 7.035), (.31, 7.056), (.31, 7.2))
    for i, color in enumerate((brass, "#d2a766", dark_brass)):
        m.lathe(rose[i:i + 2], 8, center, "metal", color, smooth=False)
    for (radius, z), winding in ((rose[0], -1), (rose[-1], 1)):
        cap = [polar(radius, z, i * math.tau / 8) for i in range(8)]
        m.poly(cap[::winding], "metal", dark_brass)

    # Each hoop has a folded brass crown and two opal diffuser faces.
    hoops = ((24, 1.445, 5.90), (15, 1.005, 5.64), (12, .565, 5.38))
    finishes = (("glow", "#ffddb0"), ("metal", brass),
                ("metal", dark_brass), ("glow", "#fff0d4"))
    for sides, radius, z in hoops:
        profile = ((radius + .014, z), (radius + .055, z + .064),
                   (radius - .006, z + .124), (radius - .065, z + .046))
        for i, (slot, color) in enumerate(finishes):
            edge = (profile[i], profile[(i + 1) % len(profile)])
            m.lathe(edge, sides, center, slot, color)

    # Three tension cables carry the outer hoop; brass stays carry the inner two.
    for i in range(3):
        angle = i * math.tau / 3
        outer = polar(1.445, 5.99, angle)
        m.tube(polar(.15, 7.025, angle), outer, .009, n=4,
               slot="metal", color="#55483a", caps="")
        m.tube(outer, polar(.565, 5.47, angle), .022, n=3,
               slot="metal", color=dark_brass, caps="")


def wings(m):
    def face(points, slot, color, reverse=False):
        m.poly(points[::-1] if reverse else points, slot, color)

    def rectangle(x, y0, y1, z0, z1):
        return [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]

    for floor, top in ((0, 3.63), (3.947, 7.21)):
        for side in (-1, 1):
            low, high = sorted((side * 9.285, side * 9.415))
            wall = '#45726a' if floor == 0 else '#527c73'
            m.box(low, high, 10.50, 14.20, floor, top, 'plaster', wall, 'b')
            m.box(low, high, 16.70, 19.25, floor, top, 'plaster', wall, 'f')
            m.box(low, high, 14.20, 16.70, floor + 2.62, top, 'plaster', wall, 'fbd')

            # Sweep a brass casing around the jambs and soffit.
            profile = [(9.285, 14.20, 16.70, 2.62), (9.25, 14.224, 16.676, 2.596),
                       (9.25, 14.30, 16.60, 2.50), (9.45, 14.30, 16.60, 2.50),
                       (9.45, 14.224, 16.676, 2.596), (9.415, 14.20, 16.70, 2.62)]
            casing = [[(side * x, a, floor), (side * x, a, floor + h),
                       (side * x, b, floor + h), (side * x, b, floor)]
                      for x, a, b, h in profile]
            brass = ('#866640', '#b99156', '#99764a', '#b99156', '#866640')
            for first, last, color in zip(casing, casing[1:], brass):
                for i in range(3):
                    face([first[i], first[i + 1], last[i + 1], last[i]],
                         'metal', color, side < 0)
            face([row[0] for row in casing], 'metal', brass[0], side < 0)
            face([row[3] for row in casing], 'metal', brass[0], side > 0)

            for base, out in ((low, -1), (high, 1)):
                for start, end, panels in ((10.50, 14.20, 2), (16.70, 19.25, 1)):
                    x0, x1 = sorted((base, base + out * .028))
                    m.box(x0, x1, start + .015, end - .015, floor + 1.03,
                          floor + 1.115, 'gloss', '#284f47', 'r' if out < 0 else 'l')
                    width = (end - start) / panels
                    for panel in range(panels):
                        a = start + panel * width + .065
                        b = start + (panel + 1) * width - .065
                        rim = rectangle(base, a, b, floor + .08, floor + 1.015)
                        field = rectangle(base + out * .019, a + .038, b - .038,
                                          floor + .118, floor + .977)
                        for i in range(4):
                            j = (i + 1) % 4
                            face([rim[i], rim[j], field[j], field[i]],
                                 'gloss', '#315d52', out < 0)
                        face(field, 'paint', '#38665a', out < 0)


def projection(m):
    floor, ceiling = 3.947, 7.21
    door_top = 6.447
    backing, casing = "#252842", "#1d2633"
    fabric, alternate = "#404777", "#373f6b"
    m.box(-1.27, 1.27, 5.025, 5.175, 6.515, ceiling,
          "paint", backing, skip="lr")
    m.box(-1.29, 1.29, 5.0, 5.2, door_top, 6.535, "paint", casing)
    m.box(-1.13, 1.13, 5.0, 5.2, 6.61, 7.10, "weave", fabric)

    for side in (-1, 1):
        def box(x0, x1, y0, y1, z0, z1, slot, color, skip=""):
            left, right = (x0, x1) if side == 1 else (-x1, -x0)
            m.box(left, right, y0, y1, z0, z1, slot, color, skip=skip)

        # Backing with an opening for each projection port.
        for x0, x1 in ((1.27, 1.55), (3.35, 3.70)):
            box(x0, x1, 5.025, 5.175, floor, ceiling, "paint", backing)
        for z0, z1 in ((floor, 5.13), (6.43, ceiling)):
            box(1.55, 3.35, 5.025, 5.175, z0, z1,
                "paint", backing, "lr")
        box(1.2, 1.29, 5.0, 5.2, floor, door_top, "paint", casing, "du")

        # Metal sash, deeper sill, and recessed smoked glazing.
        box(1.52, 3.38, 5.0, 5.2, 5.095, 5.19, "metal", "#555962")
        box(1.52, 3.38, 5.008, 5.192, 6.37, 6.465, "metal", casing)
        for x0, x1 in ((1.52, 1.63), (3.27, 3.38)):
            box(x0, x1, 5.008, 5.192, 5.19, 6.37, "metal", casing, "du")
        box(1.63, 3.27, 5.094, 5.106, 5.19, 6.37,
            "pane", "#728d97", "lrdu")

        # Fabric-faced absorbers stand proud of the backing on both faces.
        for x0, x1, color in ((1.38, 2.07, fabric), (2.12, 2.81, alternate),
                              (2.86, 3.59, fabric)):
            box(x0, x1, 5.0, 5.2, 4.14, 4.995, "weave", color)
        box(1.38, 3.59, 5.0, 5.2, 6.55, 7.10, "weave", alternate)
        box(1.30, 3.68, 5.0, 5.2, 3.957, 4.06, "paint", casing)


def console(m):
    brass = "#b78b4e"
    m.box(-2.28, 2.28, 1.59, 2.49, 3.947, 4.075, "paint", "#312923", "d")
    m.box(-2.43, 2.43, 1.52, 2.60, 4.06, 4.62, "grain", "#704129", "u")

    centers = (-1.64, 0.0, 1.64)
    for x in centers:
        m.box(x-.75, x+.75, 2.585, 2.63, 4.12, 4.565, "grain", "#925c38", "f")

    deck = [(1.46, 4.60), (2.64, 4.60), (2.70, 4.67), (2.70, 4.74), (1.46, 4.74)]
    body = [(1.72, 4.72), (2.55, 4.72), (2.55, 5.21), (1.94, 5.25), (1.72, 5.07)]
    sections = [(-2.55, 2.55, deck, "grain", "#9d6540")]
    sections += [(x-.31, x+.31, body, "paint", "#343b38") for x in centers]
    for left, right, profile, slot, color in sections:
        for i, a in enumerate(profile):
            b = profile[(i+1) % len(profile)]
            finish = ("metal", brass) if profile is deck and i == 1 else (slot, color)
            m.poly([(left, *a), (left, *b), (right, *b), (right, *a)], *finish)
        m.poly([(left, *p) for p in reversed(profile)], slot, color)
        m.poly([(right, *p) for p in profile], slot, color)

    for x in centers:
        m.tube((x, 1.96, 5.31), (x, 2.28, 5.31), .29,
               n=8, slot="paint", color="#252c2a")
        # Tapered barrel, brass collar and recessed glass facing the ports.
        ring_specs = [(1.74, .104), (1.45, .148), (1.35, .148), (1.367, .119)]
        angles = [i * math.tau / 6 for i in range(6)]
        rings = [[(x+r*math.cos(a), y, 4.94+r*math.sin(a)) for a in angles]
                 for y, r in ring_specs]
        for rear, front, color in zip(rings, rings[1:], ("#404643", brass, "#705333")):
            for i in range(6):
                j = (i+1) % 6
                m.poly([rear[i], rear[j], front[j], front[i]], "metal", color)
        m.poly(rings[-1], "gloss", "#233e44")

        # Identification plate and pilot light face the operator.
        for lo, hi, bottom, top, slot, color in (
            (-.19, .01, 4.94, 5.035, "metal", brass),
            (.11, .17, 4.957, 5.017, "glow", "#d98236"),
        ):
            m.poly([(x+hi, 2.551, bottom), (x+lo, 2.551, bottom),
                    (x+lo, 2.551, top), (x+hi, 2.551, top)], slot, color)


def booth(m):
    def outline(u0, u1, v0, v1, cut):
        return [(u0 + cut, v0), (u1 - cut, v0), (u1, v0 + cut),
                (u1, v1 - cut), (u1 - cut, v1), (u0 + cut, v1),
                (u0, v1 - cut), (u0, v0 + cut)]

    def loft(rings, side, slot, color, smooth=False):
        def face(points):
            points = [(side * x, y, z) for x, y, z in points]
            m.poly(points if side == 1 else points[::-1], slot, color, smooth)

        face(rings[0][::-1])
        for lower, upper in zip(rings, rings[1:]):
            for i in range(len(lower)):
                j = (i + 1) % len(lower)
                face([lower[i], lower[j], upper[j], upper[i]])
        face(rings[-1])

    walnut, brass = '#624737', '#b18d50'
    for side in (-1, 1):
        m.box(*sorted((side * 2.03, side * 3.34)), 2.05, 4.75,
              .315, .405, 'grain', walnut)
        m.box(*sorted((side * 2.019, side * 2.037)), 2.11, 4.69,
              .340, .355, 'metal', brass)
        for x, splay in ((2.18, -.045), (3.18, .045)):
            for y, spread in ((2.25, -.075), (4.55, .075)):
                rings = []
                for z, cx, cy, r in ((0, x + splay, y + spread, .033),
                                     (.333, x, y, .052)):
                    rings.append([(cx-r, cy-r, z), (cx+r, cy-r, z),
                                  (cx+r, cy+r, z), (cx-r, cy+r, z)])
                loft(rings, side, 'metal', brass)

        def back_point(depth, y, z):
            return depth + .15 * (z - 1.12), y, z

        panel = [(2.08, .393), (4.72, .393), (4.72, 1.12), (2.08, 1.12)]
        loft([[back_point(d, y, z) for y, z in panel] for d in (3.14, 3.35)],
             side, 'grain', walnut)
        for y, color in ((2.10, '#e8dfca'), (2.98, '#8d9e82'), (3.86, '#e8dfca')):
            seat = [[(x, v, z) for x, v in outline(1.95+t, 3.13-t, y+t,
                     y+.84-t, .075)] for z, t in ((.394, .05), (.448, 0), (.51, .048))]
            loft(seat, side, 'weave', color, True)
            back = [[back_point(d, v, z) for v, z in outline(y+t, y+.84-t,
                     .466+t, 1.20-t, .082)] for d, t in ((2.96, .042), (3.17, 0))]
            loft(back, side, 'weave', color, True)


def islands(m):
    def upholstery(mesh, x0, x1, profile, color):
        left = [(x0, y, z) for y, z in profile]
        right = [(x1, y, z) for y, z in profile]
        mesh.poly(left[::-1], 'weave', color)
        mesh.poly(right, 'weave', color)
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            mesh.poly([left[i], left[j], right[j], right[i]], 'weave', color)

    y = 7.675
    gold, walnut = '#ab824a', '#392821'
    for x, cloth, cushion in ((-3.76, '#28534f', '#366963'), (3.76, '#633842', '#794951')):
        def border(w, d):
            return [(x-w, y-d, .014), (x+w, y-d, .014),
                    (x+w, y+d, .014), (x-w, y+d, .014)]

        edge, stripe, field = (border(w, d) for w, d in ((1.038, .924), (.985, .871), (.954, .840)))
        m.box(x-1.038, x+1.038, y-.924, y+.924, .003, .014, 'weave', '#322a32', 'du')
        for outer, inner, color in ((edge, stripe, '#322a32'), (stripe, field, '#bb945d')):
            for i in range(4):
                j = (i + 1) % 4
                m.poly([outer[i], outer[j], inner[j], inner[i]], 'weave', color)
        m.poly(field, 'weave', '#504048')
        for u in (x-.856, x+.856):
            for v in (y-.244, y+.244):
                m.poly([(u, v-.204, .015), (u+.055, v, .015),
                        (u, v+.204, .015), (u-.055, v, .015)], 'weave', '#c3a170')

        sofa = Mesh()
        sofa.box(-.745, .745, -.205, .224, .105, .335, 'grain', walnut)
        upholstery(sofa, -.688, .688, [(-.213, .303), (-.105, .303), (-.109, .449),
                   (-.162, .821), (-.218, .860), (-.251, .827)], cloth)
        for a, b in ((-.765, -.640), (.640, .765)):
            upholstery(sofa, a, b, [(-.225, .285), (.254, .285), (.248, .537),
                       (.182, .590), (-.195, .656)], cloth)
        for a, b in ((-.651, -.009), (.009, .651)):
            upholstery(sofa, a, b, [(-.148, .325), (.249, .325), (.263, .407),
                       (.228, .449), (-.139, .451)], cushion)
        for a, b in ((-.642, -.542), (.542, .642)):
            sofa.box(a, b, -.164, .176, .012, .116, 'metal', gold, 'du')
        m.add(sofa, (x, 7.017, 0))
        m.add(sofa, (x, 8.333, 0), yaw=180)

        m.lathe([(.171, .012), (.073, .054), (.068, .354)], 8, (x, y), 'metal', gold)
        m.lathe([(0, .347), (.255, .347), (.242, .393), (0, .393)],
                10, (x, y), 'grain', walnut)


def desks(m):
    walnut, brass = '#553528', '#b38b50'
    glyphs = (
        [(0,0),(6,0),(6,1),(4,1),(4,9),(3,9),(0,7),(1,6),(2,7),(2,1),(0,1)],
        [(0,0),(6,0),(6,1),(2,1),(6,5),(6,8),(5,9),(1,9),
         (0,8),(0,7),(1,7),(2,8),(4,8),(5,7),(5,6),(0,1)],
        [(0,0),(5,0),(6,1),(6,4),(5,5),(6,6),(6,8),(5,9),(0,9),
         (0,8),(4,8),(5,7),(5,6),(4,5.5),(2,5.5),(2,4.5),(4,4.5),
         (5,4),(5,2),(4,1),(0,1)],
        [(4,0),(5,0),(5,3),(6,3),(6,4),(5,4),(5,9),(4,9),(4,4),
         (1,4),(3,9),(2,9),(0,4),(0,3),(4,3)],
    )
    for x0, x1, bays in (
        (-6.1, -2.6, ((-5.22, 0), (-3.47, 1))),
        (2.6, 6.1, ((3.47, 2), (5.22, 3))),
    ):
        m.box(x0+.16, x1-.16, 10.68, 11.17, 0, .11, 'paint', '#302623', skip='d')
        m.box(x0+.09, x1-.09, 10.636, 11.22, .10, .958, 'grain', walnut)
        m.box(x0+.10, x1-.10, 10.578, 10.675, .105, .158, 'grain', walnut, skip='b')
        m.box(x0+.10, x1-.10, 10.573, 10.678, .78, .955, 'grain', walnut, skip='b')
        m.box(x0+.065, x1-.065, 10.587, 11.245, .948, .982, 'metal', brass)
        m.box(x0, x1, 10.55, 11.35, .977, 1.05, 'gloss', '#d0c3ae', b=.015)

        for center, number in bays:
            # Nine walnut ribs die into the horizontal rails.
            for rib in range(9):
                x = center + (rib-4)*.175
                profile = ((x-.082,10.65), (x-.060,10.593),
                           (x+.060,10.593), (x+.082,10.65))
                colors = ('#624032', '#70503a', '#5b3b2e')
                for a, b, color in zip(profile, profile[1:], colors):
                    m.poly([(*a,.15), (*b,.15), (*b,.79), (*a,.79)], 'grain', color)

            m.box(center-.102, center+.102, 10.558, 10.581, .81, .922,
                  'metal', brass, skip='b')
            m.poly([(center+(u-3)*.011, 10.557, .831+v*.008)
                    for u, v in glyphs[number]], 'paint', '#29201b')
            m.box(center-.795, center+.795, 11.215, 11.24, .16, .805,
                  'grain', '#634538', skip='f')
            m.poly([(center+.09,11.241,.717), (center-.09,11.241,.717),
                    (center-.09,11.241,.737), (center+.09,11.241,.737)], 'metal', brass)


def stools(m):
    y = 11.93
    for x in (-5.22, -3.47, 3.47, 5.22):
        # Cast pedestal foot, outer sleeve and exposed swivel shaft.
        m.lathe([(.26, 0), (.077, .063), (0, .063)], 6, (x, y),
                'paint', '#333d40', smooth=False)
        m.tube((x, y, .052), (x, y, .355), .054, .048,
               n=6, slot='metal', color='#535d61', caps='b')
        m.lathe([(.033, .347), (.033, .452)], 6, (x, y),
                'chrome', '#a5adaf')

        # Clipped upholstery corners preserve the circular clearance.
        outline = [(-.155, -.208), (.155, -.208), (.212, -.145),
                   (.212, .139), (.155, .196), (-.155, .196),
                   (-.212, .139), (-.212, -.145)]
        m.prism([(x + dx, y + dy) for dx, dy in outline], .443, .511,
                'weave', '#514440')

        # Steel back stay and a tapered, slightly reclined pad.
        m.box(x - .027, x + .027, y + .148, y + .171, .478, .897,
              'metal', '#535d61', skip='du')
        lower, upper = [
            [(x + dx, y + dy, z) for dx, dy in
             [(-w, front), (w, front), (w, rear), (-w, rear)]]
            for w, front, rear, z in
            ((.181, .112, .16, .765), (.165, .155, .196, 1.02))
        ]
        m.poly(lower[::-1], 'weave', '#514440')
        m.poly(upper, 'weave', '#514440')
        for i in range(4):
            j = (i + 1) % 4
            m.poly([lower[i], lower[j], upper[j], upper[i]], 'weave', '#514440')


def coffee(m):
    m.box(-13.85, -13.82, 11, 18.8, 0, 2.9, 'paint', '#eee3cb', skip='ld')
    wall_x = -13.819
    for z in (1.64, 2.08):
        m.poly([(wall_x, y, h) for y, h in
                ((11.10, z), (18.70, z), (18.70, z+.018), (11.10, z+.018))], 'paint', '#365951')
    for i in range(7):
        y = 11.39 + 1.08*i
        for c, width, height, color in ((y, .145, .15, '#39635c'), (y+.27, .065, .057, '#af663f'),
                                         (y+.54, .145, .15, '#39635c')):
            m.poly([(wall_x, c-width, 1.87), (wall_x, c, 1.87-height),
                    (wall_x, c+width, 1.87), (wall_x, c, 1.87+height)], 'paint', color)
    m.box(-13.77, -13.07, 11.42, 18.33, 0, .105, 'paint', '#333a33', skip='ldu')
    m.box(-13.78, -12.976, 11.36, 18.39, .101, .75, 'grain', '#614937', skip='l')
    for y in (11.34, 18.37):
        m.box(-13.79, -12.943, y, y+.04, .102, .883, 'grain', '#896343', skip='lu')
    for bay in range(6):
        y = 11.40 + bay*1.16
        m.box(-12.978, -12.94, y, y+1.14, .125, .862, 'grain', '#a47954', skip='l')
        m.box(-12.941, -12.897, y+.43, y+.71, .774, .805, 'metal', '#a78a5b', skip='l')
    counter = [(-13.81, 11.32), (-12.88, 11.32), (-12.88, 18.43), (-13.81, 18.43)]
    rim = [(-13.635, 11.94), (-13.055, 11.94), (-13.055, 12.92), (-13.635, 12.92)]
    basin = [(-13.575, 12.00), (-13.115, 12.00), (-13.115, 12.86), (-13.575, 12.86)]
    for i in range(4):
        j = (i+1) % 4
        a, b = counter[i], counter[j]
        m.poly([(*a, .883), (*b, .883), (*b, .95), (*a, .95)], 'concrete', '#767b70')
        m.poly([(*rim[i], .883), (*rim[j], .883), (*b, .883), (*a, .883)], 'concrete', '#767b70')
        m.poly([(*a, .95), (*b, .95), (*rim[j], .95), (*rim[i], .95)], 'concrete', '#a0a294')
        m.poly([(*rim[i], .95), (*rim[j], .95), (*basin[j], .776), (*basin[i], .776)], 'metal', '#9da8a6')
    m.flat(-13.575, -13.115, 12.00, 12.86, .776, 'metal', '#82908f')
    m.tube((-13.35, 12.41, .776), (-13.35, 12.41, .780), .033, n=6, color='#495552', caps='b')
    m.tube((-13.725, 12.43, .949), (-13.725, 12.43, .986), .047, n=6, slot='chrome', caps='b')
    m.pipe([(-13.725, 12.43, .983), (-13.725, 12.43, 1.203), (-13.657, 12.43, 1.276),
            (-13.514, 12.43, 1.265), (-13.454, 12.43, 1.199)], .020, n=4, slot='chrome')

    m.box(-13.715, -13.155, 14.74, 15.27, .949, 1.013, 'metal', '#4e5855', skip='d')
    for y in (14.89, 15.12):
        m.flat(-13.50, -13.172, y, y+.014, 1.014, 'paint', '#303733')
    m.box(-13.71, -13.524, 14.755, 15.255, 1.012, 1.327, 'paint', '#314f4a', skip='du')
    m.box(-13.713, -13.206, 14.744, 15.266, 1.261, 1.358, 'paint', '#3c655c')
    m.box(-13.207, -13.191, 14.771, 15.239, 1.283, 1.337, 'metal', '#a6aba0', skip='l')
    m.poly([(-13.190, y, z) for y, z in ((15.15, 1.299), (15.178, 1.299),
            (15.178, 1.319), (15.15, 1.319))], 'glow', '#d49c58')
    m.tube((-13.345, 15.005, 1.211), (-13.345, 15.005, 1.263), .066, n=6, color='#747c76', caps='a')
    profile = [(0, 1.012), (.048, 1.012), (.060, 1.029), (.069, 1.157),
               (.060, 1.157), (.050, 1.035), (0, 1.035)]
    m.lathe(profile, n=7, at=(-13.345, 15.005), color='#d88c59')
    m.pipe([(-13.286, 15.005, 1.129), (-13.246, 15.005, 1.133), (-13.226, 15.005, 1.104),
            (-13.249, 15.005, 1.061), (-13.291, 15.005, 1.052)], .010, n=4, slot='gloss', color='#d88c59')


def archive(m):
    walnut, edge, backing = '#503329', '#684638', '#352922'
    brass, paper = '#b79556', '#d8c6a4'
    m.box(12.96, 13.80, 11.04, 18.76, 0, .127, 'grain', backing, 'd')
    m.box(12.75, 13.84, 11, 18.8, 3.10, 3.20, 'grain', edge)
    for lo, hi in ((11.02, 11.16), (14.81, 14.99), (18.64, 18.78)):
        m.box(12.78, 13.83, lo, hi, .09, 3.14, 'grain', walnut)

    # Box offset, width and height, then file offset, width and height.
    layouts = (
        ((.27, 1.34, .49, 2.58, .72, .59), (1.98, 1.41, .35, .42, .73, .52),
         (1.32, 1.19, .40, .20, .71, .58), (.18, 1.18, .34, 2.15, .65, .47)),
        ((1.53, 1.58, .52, .24, .67, .57), (.35, 1.28, .39, 2.32, .90, .54),
         (2.03, 1.24, .36, .45, .76, .56), (.46, 1.36, .33, 2.29, .83, .50)),
    )
    jewels = ('#186055', '#294d7a', '#77334c', '#614278', '#98632b')

    for bay, (y, rows) in enumerate(zip((11.16, 14.99), layouts)):
        m.box(13.79, 13.85, y-.012, y+3.665, .108, 3.13, 'grain', backing)
        for row, (z, layout) in enumerate(zip((.22, .96, 1.69, 2.43), rows)):
            m.box(12.82, 13.81, y-.014, y+3.662, z-.10, z, 'grain', edge)
            by, bw, bh, fy, fw, fh = layout
            x = 12.896 + .025 * ((bay + row) % 2)
            a, b, top = y+by, y+by+bw, z+bh
            m.box(x, 13.68, a, b, z-.004, top, 'paint', jewels[(row+2*bay)%5], 'd')
            m.box(x-.019, 13.70, a-.025, b+.025, top-.026, top+.037, 'weave',
                  jewels[(row+2*bay)%5])
            c = (a+b)/2
            m.poly([(x-.002,c+.18,top-.108), (x-.002,c-.18,top-.108),
                    (x-.002,c-.18,top-.047), (x-.002,c+.18,top-.047)], 'paint', paper)
            if (bay+row)%2 == 0:
                outline = [(x+.009,c-.155), (x+.009,c-.105), (x-.093,c-.076),
                           (x-.093,c+.076), (x+.009,c+.105), (x+.009,c+.155),
                           (x-.145,c+.112), (x-.145,c-.112)]
                m.prism(outline, top-.156, top-.124, 'metal', brass)
            files = [(fy, fw, fh, jewels[(row+2*bay+2)%5])]
            if bay == 0 and row == 3:
                files.append((2.86, .48, .58, jewels[2]))
            for u, w, h, tint in files:
                f = 13.015 + .055 * ((row+bay)%3)
                a, b = y+u, y+u+w
                m.box(f, 13.62, a, b, z-.003, z+h, 'weave', tint, 'd')
                c = (a+b)/2
                m.poly([(f-.002,c+.16,z+h-.22), (f-.002,c-.16,z+h-.22),
                        (f-.002,c-.16,z+h-.11), (f-.002,c+.16,z+h-.11)], 'paint', paper)


def lockers(m):
    frame, steel, dark = '#4b6263', '#8b9692', '#293736'
    m.box(-8.6, -4.2, 17.77, 19.04, 0, .16, 'paint', dark, 'd')
    m.box(-8.6, -4.2, 17.70, 19.04, 2.31, 2.4, 'paint', frame)
    m.box(-8.6, -4.2, 19.00, 19.04, .16, 2.31, 'paint', frame, 'du')
    for a, b in ((-8.6, -8.54), (-7.53, -7.47), (-6.43, -6.37),
                 (-5.33, -5.27), (-4.26, -4.2)):
        m.box(a, b, 17.72, 19.00, .16, 2.31, 'paint', frame, 'bdu')

    for a, b, color in ((-8.53, -7.54, '#728c88'), (-7.46, -6.44, '#69817f'),
                        (-5.26, -4.27, '#7c918c')):
        left, right, front = a + .19, b - .19, 17.745
        for x0, x1, z0, z1 in ((a, b, .19, 1.82), (a, b, 2.09, 2.28),
                               (a, left, 1.82, 2.09), (right, b, 1.82, 2.09)):
            m.quad(x0, x1, z0, z1, front, 'paint', color)
        m.box(a, b, front, 17.79, .19, 2.28, 'paint', color, 'fb')
        m.quad(left - .03, right + .03, 1.79, 2.12, 17.85, 'paint', dark)
        for z in (1.83, 1.90, 1.97, 2.04):
            m.poly([(left, 17.721, z), (right, 17.721, z),
                    (right, 17.78, z + .043), (left, 17.78, z + .043)], 'paint', color)
            m.quad(left, right, z - .01, z, 17.721, 'metal', steel)

        for z in (.40, 1.65):
            m.box(a - .045, a + .055, 17.698, 17.755, z, z + .09, 'metal', steel, 'b')
        m.box(b - .19, b - .07, 17.65, 17.755, .97, 1.16, 'metal', steel, 'bf')
        for x0, x1, z0, z1 in ((b - .19, b - .07, .97, 1.007),
                               (b - .19, b - .07, 1.10, 1.16),
                               (b - .19, b - .166, 1.007, 1.10),
                               (b - .094, b - .07, 1.007, 1.10)):
            m.quad(x0, x1, z0, z1, 17.65, 'metal', steel)
        m.quad(b - .166, b - .094, 1.007, 1.10, 17.672, 'paint', dark)
        m.quad(a + .35, a + .59, 1.59, 1.68, 17.742, 'paint', dark)
        m.quad(a + .368, a + .572, 1.607, 1.662, 17.738, 'paint', '#ddd2b5')

    m.box(-6.37, -5.33, 17.83, 19.00, 1.87, 1.92, 'paint', frame, 'lrb')
    for x in (-6.12, -5.62):
        m.box(x - .05, x + .05, 18.974, 19.00, 1.57, 1.75, 'metal', steel, 'b')
        m.pipe([(x, 18.979, 1.63), (x, 18.77, 1.56), (x, 18.68, 1.70)],
               .025, n=4, slot='metal', color=steel)
    m.flat(-6.20, -5.74, 17.97, 18.48, 1.921, 'paint', '#b29470', turn=-7)
    m.flat(-6.15, -5.76, 18.01, 18.49, 1.924, 'paint', '#e4d8ba', turn=8)
    m.flat(-6.10, -5.72, 17.99, 18.44, 1.927, 'paint', '#f1e9d3')
    for y, length in ((18.35, .25), (18.29, .28), (18.23, .19)):
        m.flat(-6.055, -6.055 + length, y, y + .011, 1.929, 'paint', '#747874')


def copies(m):
    # Workbench with a rolled-edge timber top and a lower shelf.
    m.box(4.2, 8.6, 17.65, 19.04, .88, .98, 'grain', '#a77950', b=.022)
    for x in (4.33, 8.34):
        for y in (17.81, 18.80):
            m.box(x, x+.13, y, y+.12, 0, .89, 'paint', '#3e494b', 'du')
    m.box(4.37, 8.43, 17.87, 18.95, .24, .31, 'grain', '#835d40')
    m.box(4.39, 8.41, 18.83, 18.90, .70, .885, 'paint', '#3e494b', 'u')

    def across(x0, x1, profile, slot, color):
        left = [(x0, y, z) for y, z in profile]
        right = [(x1, y, z) for y, z in profile]
        m.poly(left[::-1], slot, color)
        m.poly(right, slot, color)
        for i in range(len(profile)):
            m.poly([left[i-1], left[i], right[i], right[i-1]], slot, color)

    # Scanner chassis, glass platen and raised hinged lid.
    m.box(4.62, 6.44, 17.92, 18.83, .977, 1.048, 'paint', '#343d43', 'du')
    outline = [(4.62, 17.84), (6.44, 17.84), (6.51, 17.91), (6.51, 18.84),
               (6.44, 18.91), (4.62, 18.91), (4.55, 18.84), (4.55, 17.91)]
    m.prism(outline, 1.045, 1.255, 'paint', '#c9cdca')
    m.box(4.70, 6.15, 17.93, 18.73, 1.252, 1.270, 'paint', '#263337', 'd')
    m.flat(4.74, 6.11, 17.97, 18.69, 1.272, 'pane', '#799a9d')
    for x in (4.75, 5.95):
        m.box(x, x+.15, 18.76, 18.87, 1.252, 1.344, 'metal', '#525f63', 'du')
    across(4.62, 6.22, [(18.88, 1.300), (18.88, 1.365),
                       (18.05, 1.600), (18.05, 1.535)], 'paint', '#d7d9d2')
    across(4.70, 6.14, [(18.73, 1.321), (18.73, 1.350),
                       (18.12, 1.523), (18.12, 1.494)], 'paint', '#e9e7dc')

    # Forward-facing control slope, status display and two keys.
    across(6.25, 6.46, [(17.91, 1.252), (18.34, 1.252),
                       (18.34, 1.368), (17.91, 1.282)], 'paint', '#404d53')
    m.poly([(6.28, 18.12, 1.326), (6.43, 18.12, 1.326),
            (6.43, 18.30, 1.362), (6.28, 18.30, 1.362)], 'glow', '#74c6af')
    for x, color in ((6.28, '#d1d9d3'), (6.37, '#489986')):
        m.box(x, x+.053, 17.97, 18.035, 1.291, 1.320, 'gloss', color, 'd')

    # Open-front supply tray, loose stock and wrapped spare reams.
    m.box(6.75, 7.49, 17.82, 18.77, .977, 1.035, 'paint', '#375c62', 'd')
    for x in (6.753, 7.437):
        across(x, x+.05, [(17.84, 1.031), (18.75, 1.031), (18.75, 1.207),
                          (18.18, 1.207), (17.84, 1.095)], 'paint', '#446f72')
    m.box(6.802, 7.438, 18.70, 18.76, 1.033, 1.199, 'paint', '#3a6267', 'lrd')
    m.box(6.88, 7.36, 17.89, 18.55, 1.033, 1.095, 'paint', '#dbd4c1', 'd')
    m.flat(6.92, 7.39, 17.88, 18.53, 1.096, 'paint', '#f3eee0', turn=4)
    m.box(7.75, 8.39, 18.10, 18.89, .977, 1.079, 'paint', '#a66d45', 'd')
    m.box(7.72, 8.34, 18.15, 18.93, 1.077, 1.176, 'paint', '#b47c51', 'd')
    m.flat(7.82, 8.20, 18.40, 18.67, 1.177, 'paint', '#e0d7bc')


def meet(m):
    x, y, floor, top = -11.975, 15.10, 3.947, 4.710
    wood, edge, steel = '#795137', '#503526', '#34383a'
    for p in (y-.84, y+.84):
        m.box(x-.38, x+.38, p-.23, p+.23, floor, 4.006, 'metal', steel, 'd')
        m.box(x-.14, x+.14, p-.15, p+.15, 4.001, 4.634, 'grain', edge, 'du')
    angles = [math.tau*i/20 for i in range(20)]
    rings = [[(x+.605*s*math.cos(a), y+1.63*s*math.sin(a), z) for a in angles]
             for s, z in ((.95, 4.628), (1, 4.688), (.97, top))]
    m.poly(rings[0][::-1], 'grain', edge)
    for lower, upper, color in zip(rings, rings[1:], (edge, wood)):
        for i in range(20):
            j = (i+1) % 20
            m.poly([lower[i], lower[j], upper[j], upper[i]], 'grain', color)
    m.poly(rings[-1], 'grain', wood)

    chair = Mesh()
    for left in (-.198, .151):
        chair.box(left, left+.047, -.195, -.148, 0, .409, 'grain', edge, 'u')
        chair.box(left, left+.047, .151, .204, 0, .927, 'grain', edge)
    chair.box(-.219, .219, -.230, .213, .398, .458, 'weave', '#455952')
    chair.box(-.211, .211, .162, .230, .672, .964, 'weave', '#455952')
    for side in (-1, 1):
        for offset in (-.78, .78):
            m.add(chair, (x+side*.875, y+offset, floor), yaw=-side*90)
        m.add(chair, (x, y+side*2.145, floor), yaw=90-side*90)

    m.box(x-.137, x+.137, y-1.143, y-.977, top, 4.743, 'paint', steel, 'du')
    m.box(x-.178, x+.178, y-1.181, y-.940, 4.735, 4.838, 'paint', '#b1ada0')
    lens_x, lens_y, lens_z = x-.070, y-.900, 4.786
    m.tube((lens_x, y-.948, lens_z), (lens_x, lens_y, lens_z), .043, .046, n=8, slot='metal', color=steel, caps='')
    rim, glass = [[(lens_x+r*math.cos(a), lens_y+d, lens_z-r*math.sin(a))
                   for a in (math.tau*i/8 for i in range(8))] for r, d in ((.046, 0), (.031, -.010))]
    for i in range(8):
        j = (i+1) % 8
        m.poly([rim[i], rim[j], glass[j], glass[i]], 'metal', steel)
    m.poly(glass, 'pane', '#426d80')
    for i in range(4):
        p = y-1.137+.024*i
        m.flat(x+.041, x+.140, p, p+.009, 4.839, 'paint', steel)
    m.flat(x+.056, x+.073, y-.998, y-.981, 4.839, 'glow', '#83bb9b')

    for dx, dy, yaw in ((-.30, -.48, -18), (.30, -.53, 14), (-.31, .80, 9), (.30, .84, -13)):
        sheet = Mesh()
        if dx < 0:
            sheet.flat(-.115, .088, -.137, .128, .001, 'paint', '#c6b791', turn=-7)
        sheet.flat(-.10, .10, -.132, .132, .003, 'paint', '#ede5d1')
        for row, width in ((.077, .126), (.044, .092)):
            sheet.flat(-.071, width-.071, row, row+.006, .004, 'paint', '#656963')
        m.add(sheet, (x+dx, y+dy, top), yaw=yaw)


def studio(m):
    walnut, edge, dark, silver = '#704832', '#986947', '#252a30', '#b8c1c8'
    m.box(12.79, 13.71, 11.28, 18.37, 3.947, 4.06, 'paint', dark, 'du')
    m.box(12.68, 13.78, 11.22, 18.43, 4.06, 4.83, 'grain', walnut, 'du')
    for y, end in ((11.36, 13.10), (13.14, 14.78), (14.82, 16.50), (16.54, 18.29)):
        m.box(12.652, 12.68, y, end, 4.14, 4.74, 'grain', edge, 'r')
        m.box(12.62, 12.652, end-.28, end-.08, 4.61, 4.65, 'metal', silver, 'r')
    top = [(12.68, 11.10), (13.77, 11.10), (13.85, 11.18), (13.85, 18.47),
           (13.77, 18.55), (12.68, 18.55), (12.60, 18.47), (12.60, 11.18)]
    m.prism(top, 4.83, 4.94, 'grain', edge)
    def point(x, y, lift=0):
        return x, y, 4.996 + .27*(x-12.72) + lift
    def face(x0, x1, y0, y1, lift, slot, color):
        m.poly([point(x0, y0, lift), point(x1, y0, lift),
                point(x1, y1, lift), point(x0, y1, lift)], slot, color)
    corners = [point(x, y) for x, y in
               ((12.72, 13.48), (13.74, 13.48), (13.74, 16.40), (12.72, 16.40))]
    m.poly(corners, 'metal', silver)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.poly([(*a[:2], 4.94), (*b[:2], 4.94), b, a], 'paint', dark)
    for i, travel in enumerate((.10, .24, .17, .29, .13, .22)):
        y = 13.76 + .46*i
        face(12.81, 13.16, y-.013, y+.013, .002, 'paint', dark)
        for x in (12.83, 12.98, 13.13):
            face(x, x+.012, y+.033, y+.080, .002, 'paint', '#48535c')
        x = 12.81 + travel
        z = point(x, y)[2]
        m.box(x-.037, x+.037, y-.066, y+.066, z-.012, z+.047, 'paint', dark, 'd')
        m.flat(x-.008, x+.008, y-.052, y+.052, z+.048, 'glow', '#e7ae54')
        face(13.42, 13.66, y-.094, y+.094, .002, 'paint', dark)
        for j in range(4):
            x = 13.44 + .052*j
            color = ('#61e7bc' if j < 2 else '#efb153') if j < 2+i%3 else '#475a59'
            face(x, x+.035, y-.064, y+.064, .004, 'glow' if j < 2+i%3 else 'paint', color)
    for y in (13.83, 14.56, 15.29, 16.02):
        z = point(13.29, y)[2]
        m.tube((13.29, y, z-.02), (13.29, y, z+.077), .062, .057, 6, 'paint', dark, 'b')
        m.flat(13.253, 13.281, y-.007, y+.007, z+.078, 'paint', '#dbe4e7')
    for y, end in ((11.41, 13.24), (17.14, 18.24)):
        m.box(12.85, 13.72, y, end, 4.94, 5.37, 'metal', silver, 'd')
        m.poly([(12.848, y+.05, 5.00), (12.848, y+.05, 5.30),
                (12.848, end-.05, 5.30), (12.848, end-.05, 5.00)], 'paint', dark)
        for i in range(4):
            z = 5.035 + .043*i
            m.poly([(12.846, end-.43, z), (12.846, end-.43, z+.013),
                    (12.846, end-.12, z+.013), (12.846, end-.12, z)], 'metal', '#616b74')
    m.tube((13.49, 16.79, 4.94), (13.49, 16.79, 5.00), .102, .087, 8, 'metal', silver, 'b')
    m.pipe([(13.49, 16.79, 4.99), (13.49, 16.79, 5.43), (12.99, 16.74, 5.731)], .024, 6, 'metal', silver)
    m.tube((12.99, 16.81, 5.731), (12.99, 16.60, 5.731), .044, .053, 8, 'metal', dark, 'a')
    m.tube((12.99, 16.601, 5.731), (12.99, 16.47, 5.731), .069, .060, 8, 'tin', '#aeb9bb', 'ab')


def lounge(m):
    seat = [(17.34, 4.283), (18.16, 4.283), (18.22, 4.31),
            (18.22, 4.38), (18.16, 4.43), (17.37, 4.43),
            (17.29, 4.38), (17.29, 4.33)]
    back = [(18.15, 4.28), (18.54, 4.28), (18.61, 4.94),
            (18.56, 5.02), (18.35, 5.02), (18.29, 4.96)]
    for left, fabric, pillow, cover in (
        (2.25, '#335953', '#ae733f', '#293d58'),
        (-5.25, '#384e59', '#a76a50', '#7a3c34'),
    ):
        right = left + 3
        m.box(left, right, 17.34, 18.57, 4.112, 4.286, 'grain', '#553a2c')
        m.box(left + .08, right - .08, 17.325, 17.347, 4.17, 4.195,
              'grain', '#916949', skip='b')
        for x in (left + .19, right - .19):
            for y in (17.47, 18.43):
                m.box(x - .05, x + .05, y - .05, y + .05, 3.947, 4.13,
                      'grain', '#402b23', skip='du')
        for a, b in ((left + .03, left + 1.49), (left + 1.51, right - .03)):
            m.run(seat, a, b, 'weave', fabric, smooth=True)
            m.run(back, a, b, 'weave', fabric, smooth=True)

        sign = 1 if left > 0 else -1
        x = sign * 4.68
        cushion = Mesh()
        cushion.box(-.27, .27, -.23, .23, -.003, .112, 'weave', pillow, b=.05)
        m.add(cushion, at=(x, 17.85, 4.43), yaw=sign * 13)

        magazine = Mesh()
        magazine.box(-.112, .112, -.149, .149, .002, .012,
                     'paint', '#e5dac2', skip='du')
        for z in (0, .012):
            magazine.box(-.118, .118, -.155, .155, z, z + .002,
                         'paint', cover)
        magazine.flat(-.101, .101, .08, .128, .015, 'paint', '#e7d7b2')
        magazine.flat(-.101, .101, -.071, .059, .015, 'paint', '#bd9059')
        magazine.flat(-.084, .028, -.125, -.097, .015, 'paint', '#eee2cb')
        m.add(magazine, at=(x, 17.85, 4.541), yaw=-sign * 6)


def galleryart(m):
    # Cabinet return, mitered walnut face, brass inlay, and recessed reveal.
    profile = (
        (0, 19.24, "metal", "#2a2727"), (0, 19.124, "grain", "#473128"),
        (.024, 19.10, "grain", "#684838"), (.094, 19.10, "grain", "#493127"),
        (.111, 19.115, "metal", "#a98350"), (.125, 19.115, "metal", "#453933"),
        (.16, 19.203, "metal", "#453933"),
    )
    rings = []
    for inset, y, _, _ in profile:
        left, right, low, high = -6 + inset, 6 - inset, 5 + inset, 6.75 - inset
        rings.append([(left, y, low), (right, y, low), (right, y, high), (left, y, high)])
    m.poly(rings[0][::-1], "metal", "#262525")
    for outer, inner, (_, _, slot, color) in zip(rings, rings[1:], profile):
        for i in range(4):
            j = (i + 1) % 4
            m.poly([outer[i], outer[j], inner[j], inner[i]], slot, color)

    # The luminous diffuser and the cut silhouettes sit behind the front lip.
    for low, high, color in (
        (5.16, 5.75, "#e8ae7c"), (5.75, 5.91, "#e2a986"),
        (5.91, 6.05, "#ce928a"), (6.05, 6.19, "#b68189"),
        (6.19, 6.34, "#946f82"), (6.34, 6.47, "#796780"), (6.47, 6.59, "#646078"),
    ):
        m.quad(-5.84, 5.84, low, high, 19.203, "glow", color)
    for y, rx, rz, color in ((19.198, .58, .335, "#f5be8f"), (19.194, .36, .265, "#ffe0a3")):
        m.poly([(1.18 + rx * math.cos(a), y, 6.013 + rz * math.sin(a))
                for a in (math.tau * i / 24 for i in range(24))], "glow", color)

    # Successive ridges suggest a long traprock escarpment and the valley below.
    def ridge(y, color, crest):
        for (x0, z0), (x1, z1) in zip(crest, crest[1:]):
            m.poly([(x0, y, 5.16), (x1, y, 5.16), (x1, y, z1), (x0, y, z0)], "paint", color)

    ridge(19.188, "#a67178", [(-5.84, 5.65), (-4.9, 5.92), (-4.22, 5.85), (-3.73, 6.06),
          (-2.81, 5.99), (-1.89, 5.79), (-.79, 5.83), (.15, 5.64), (1.35, 5.73),
          (2.25, 5.87), (3.2, 5.77), (4.17, 5.96), (5.02, 5.91), (5.84, 5.75)])
    ridge(19.181, "#6c5364", [(-5.84, 5.48), (-4.87, 5.64), (-4.1, 5.62), (-3.42, 5.85),
          (-2.82, 5.88), (-2.61, 5.8), (-1.78, 5.81), (-1.51, 5.7), (-.66, 5.69),
          (-.23, 5.48), (.71, 5.45), (1.92, 5.53), (2.88, 5.72), (3.88, 5.68), (5.84, 5.57)])
    ridge(19.174, "#383c4d", [(-5.84, 5.49), (-4.94, 5.45), (-3.8, 5.37), (-2.52, 5.43),
          (-1.47, 5.31), (-.35, 5.37), (.88, 5.25), (1.98, 5.31), (2.99, 5.42),
          (3.43, 5.51), (4.28, 5.47), (5.08, 5.59), (5.84, 5.54)])
    m.poly([(.77, 19.169, 5.225), (1.64, 19.169, 5.277), (.73, 19.169, 5.245),
            (-.35, 19.169, 5.32)], "glow", "#c08b7d")


def rug(m):
    center = (0.0, 10.12)
    brass = '#b28e4d'

    # Rolled brass rim and a fine concentric fillet.
    m.lathe([(2.27, .004), (2.27, .012), (2.17, .012), (2.17, .004)],
            32, center, 'metal', brass)
    m.lathe([(2.022, .009), (2.0, .009)],
            32, center, 'metal', '#896837')

    for i in range(8):
        angle = math.pi * i / 4
        c, s = math.cos(angle), math.sin(angle)

        def point(r, t, z):
            return (r * c - t * s, center[1] + r * s + t * c, z)

        # Two cut pieces per vane, with a longer point into the atrium.
        if i % 2:
            length, shoulder, width = 1.26, .52, .124
            light, dark = '#aa884e', '#705433'
        else:
            length, shoulder, width = (1.91 if i == 2 else 1.73), .62, .19
            light, dark = '#d1ac62', '#927044'
        root, tip = point(.285, 0, .010), point(length, 0, .010)
        m.poly([root, point(shoulder, -width, .010), tip], 'metal', light)
        m.poly([root, tip, point(shoulder, width, .010)], 'metal', dark)

        if i % 2:
            mark = [(2.06, -.021), (2.12, 0), (2.06, .021)]
        else:
            mark = [(2.052, -.026), (2.136, -.016),
                    (2.136, .016), (2.052, .026)]
        m.poly([point(r, t, .009) for r, t in mark], 'metal', brass)

    hub = [(.238 * math.cos(i * math.pi / 4),
            center[1] + .238 * math.sin(i * math.pi / 4), .011)
           for i in range(8)]
    m.poly(hub, 'metal', '#be9a54')


def frames(m):
    champagne, indigo, forest = "#d9c5a0", "#283d68", "#284b40"
    layouts = (
        (-11.22, 1.98, 2.18, 1.36, indigo, champagne, forest, .67, False),
        (11.32, 1.99, 2.06, 1.45, champagne, forest, indigo, .37, True),
        (-11.26, 5.89, 2.37, 1.42, forest, champagne, indigo, .54, False),
        (11.28, 5.88, 2.14, 1.52, indigo, champagne, forest, .78, True),
    )
    moulding = (
        (0, 19.23, "grain", "#342a24"),
        (0, 19.14, "grain", "#534034"),
        (.026, 19.11, "grain", "#644e3e"),
        (.061, 19.11, "metal", "#a38a60"),
        (.088, 19.155, "grain", "#332a24"),
        (.088, 19.23, "grain", "#43352c"),
    )
    for cx, cz, width, height, field, disk, band, pivot, mirror in layouts:
        left, right = cx - width / 2, cx + width / 2
        low, high = cz - height / 2, cz + height / 2
        rings = [
            [(left + s, y, low + s), (right - s, y, low + s),
             (right - s, y, high - s), (left + s, y, high - s)]
            for s, y, _, _ in moulding
        ]
        for index, (_, _, slot, color) in enumerate(moulding):
            outer, inner = rings[index], rings[(index + 1) % len(rings)]
            for corner in range(4):
                next_corner = (corner + 1) % 4
                m.poly([outer[corner], outer[next_corner],
                        inner[next_corner], inner[corner]], slot, color)
        m.box(left + .090, right - .090, 19.176, 19.222,
              low + .090, high - .090, "paint", "#eee3cf")
        x0, x1 = left + .209, right - .209
        z0, z1 = low + .228, high - .180
        m.box(x0, x1, 19.164, 19.176, z0, z1, "paint", field, "b")
        radius = .195 * (z1 - z0)
        ink = (
            ([(pivot + radius / (x1 - x0) * math.cos(i * math.tau / 12),
               .64 + .195 * math.sin(i * math.tau / 12)) for i in range(12)], disk),
            ([(.001, .001), (.999, .001), (.999, .64), (pivot, .35),
              (.25, .57), (.001, .31)], band),
            ([(.10, .17), (.74, .17), (.88, .235), (.24, .235)], disk),
            ([(.10, .142), (.74, .142), (.74, .151), (.10, .151)], champagne),
        )
        for layer, (points, color) in enumerate(ink, 1):
            y = 19.164 - .0005 * layer
            m.poly([(x0 + (1 - u if mirror else u) * (x1 - x0), y, z0 + v * (z1 - z0))
                    for u, v in (points[::-1] if mirror else points)], "paint", color)


def pendants(m):
    for z, sides in ((3.61, 8), (7.18, 7)):
        for offset, y in ((5.2, 6.1), (11.6, 15.35), (5.3, 15.75)):
            for x in (-offset, offset):
                center = (x, y)
                # Tapered housing meets the mounting plane at its narrow end.
                m.lathe([(.132, z - .052), (.114, z)], sides, center,
                        "paint", "#37322d")
                # Spun brass bevel rises inward to seat the recessed lens.
                m.lathe([(.132, z - .052), (.102, z - .038)], sides, center,
                        "metal", "#b5996a")
                m.lathe([(0, z - .041), (.102, z - .038)], sides, center,
                        "glow", "#ffd8a1")


def carpet(m):
    def octagon(x, low, high, clip, z):
        return [
            (-x + clip, low, z), (x - clip, low, z),
            (x, low + clip, z), (x, high - clip, z),
            (x - clip, high, z), (-x + clip, high, z),
            (-x, high - clip, z), (-x, low + clip, z),
        ]

    backing = octagon(1.54, 1.04, 2.47, .09, .003)
    welt = octagon(1.54, 1.04, 2.47, .09, .007)
    binding = octagon(1.523, 1.057, 2.453, .08, .010)
    pile = octagon(1.455, 1.125, 2.385, .055, .010)
    m.poly(backing[::-1], "paint", "#262522")
    for lower, upper, slot, color in (
        (backing, welt, "paint", "#262522"),
        (welt, binding, "weave", "#514638"),
        (binding, pile, "weave", "#695440"),
    ):
        for i in range(8):
            j = (i + 1) % 8
            m.poly([lower[i], lower[j], upper[j], upper[i]], slot, color)
    m.poly(pile, "weave", "#243a37")

    # Angular brass strokes face the entrance, with a long raked seven.
    four = [
        (-.32, -.34), (-.225, -.34), (-.225, -.14), (-.09, -.14),
        (-.09, -.045), (-.225, -.045), (-.225, .29), (-.32, .29),
        (-.32, -.045), (-.53, -.045), (-.36, .31), (-.465, .31),
        (-.68, -.14), (-.32, -.14),
    ]
    seven = [
        (.05, -.34), (.18, -.34), (.63, .23), (.63, .31),
        (-.015, .31), (-.015, .21), (.48, .21),
    ]
    for glyph in (four, seven):
        m.prism([(x, y + 1.755) for x, y in glyph],
                .010, .012, "metal", "#b48a50", skip="d")

    for x in (-1.08, 1.08):
        diamond = [(x, 1.719), (x + .063, 1.755),
                   (x, 1.791), (x - .063, 1.755)]
        m.prism(diamond, .010, .0115, "metal", "#947141", skip="d")


def tablets(m):
    centers = (-5.22, -3.47, 3.47, 5.22)
    digits = ((1, 2), (0, 1, 6, 4, 3), (0, 1, 6, 2, 3), (5, 6, 1, 2))
    anchors = ((0, .103), (.086, .052), (.086, -.052), (0, -.103),
               (-.086, -.052), (-.086, .052), (0, 0))

    def rim(x, y, w, h, cut):
        return [(x + u, y, .68 + v) for u, v in (
            (-w + cut, -h), (w - cut, -h), (w, -h + cut), (w, h - cut),
            (w - cut, h), (-w + cut, h), (-w, h - cut), (-w, -h + cut))]

    for x, active in zip(centers, digits):
        front = rim(x, 10.450, .165, .185, .021)
        back = rim(x, 10.530, .184, .200, .023)
        for i in range(8):
            j = (i + 1) % 8
            color = '#4c565b' if i in (3, 4, 5) else '#2a343a'
            m.poly([front[i], back[i], back[j], front[j]], 'metal', color)
        m.poly(front, 'gloss', '#111b1d')

        for index in active:
            u, v = anchors[index]
            if active == digits[0]:
                u -= .086
            horizontal = index in (0, 3, 6)
            length, half_width = (.073 if horizontal else .044), .011
            heel = length - half_width
            outline = ((-length, 0), (-heel, -half_width), (heel, -half_width),
                       (length, 0), (heel, half_width), (-heel, half_width))
            if not horizontal:
                outline = [(-b, a) for a, b in outline]
            m.poly([(x + u + a, 10.448, .68 + v + b) for a, b in outline],
                   'glow', '#ffbd65')


def border(m):
    # Walnut crown with a lower bead, flat frieze, and flared upper lip.
    section = [(14.55, 3.17), (14.463, 3.17), (14.428, 3.193),
               (14.413, 3.220), (14.428, 3.244), (14.428, 3.473),
               (14.418, 3.495), (14.393, 3.516), (14.366, 3.550),
               (14.352, 3.578), (14.352, 3.603), (14.375, 3.62),
               (14.55, 3.62)]
    section.reverse()
    walnut = '#633b29'
    left = [(-3.6, y, z) for y, z in section]
    right = [(3.6, y, z) for y, z in section]
    for i in range(len(section)):
        j = (i + 1) % len(section)
        m.poly([left[i], left[j], right[j], right[i]], 'grain', walnut)
    m.poly(left[::-1], 'grain', walnut)
    m.poly(right, 'grain', walnut)

    # Split turnings bedded into the frieze at both ends.
    turning = [(0, 3.260), (.046, 3.274), (.092, 3.305), (.073, 3.347),
               (.040, 3.398), (.060, 3.431), (0, 3.463)]
    for x in (-3.29, 3.29):
        m.lathe(turning, 4, (x, 14.432), 'grain', '#754830',
                arc=(175, 365))

    # Clipped brass plate with a beveled face and domed pin heads.
    outline = [(-.37, -.073), (.37, -.073), (.46, -.029), (.46, .029),
               (.37, .073), (-.37, .073), (-.46, .029), (-.46, -.029)]
    back = [(x, 14.435, 3.365 + z) for x, z in outline]
    face = [(x * .96, 14.399, 3.365 + z * .80) for x, z in outline]
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.poly([back[i], back[j], face[j], face[i]], 'metal', '#8d6438')
    m.poly(face, 'metal', '#b28b52')
    for x in (-.327, .327):
        m.tube((x, 14.401, 3.365), (x, 14.384, 3.365), .020, .013,
               n=5, slot='metal', color='#d0a666', caps='b')
