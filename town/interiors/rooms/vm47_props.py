"""R03 stage in metres. X right, Y inward, Z up."""
import math
from lib import Mesh


def terminal(m):
    def bridge(outer, inner, slot, color):
        for i in range(4):
            j = (i + 1) % 4
            m.poly([outer[j], outer[i], inner[i], inner[j]], slot, color)

    def panel(x0, x1, z0, z1, depth=0):
        return [(x, -.048 + .29 * (z - .216) + depth, z)
                for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]

    def deck(x0, x1, y0, y1, lift=0):
        return [(x, y, .059 + .24 * (y + .211) + lift)
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]

    m.box(-.168, .168, -.224, .158, 0, .034, 'paint', '#333d3e')
    m.box(-.061, .061, .044, .102, .031, .252, 'metal', '#505c5c')

    front = panel(-.197, .197, .216, .44)
    back = panel(-.159, .159, .238, .414, .119)
    screen = panel(-.158, .158, .254, .413, .012)
    bridge(front, back, 'paint', '#a2a89d')
    m.poly(back[::-1], 'paint', '#777f77')
    bridge(screen, front, 'paint', '#283435')
    m.poly(screen, 'glow', '#76c7a6')
    led = panel(.139, .159, .229, .237, .003)
    m.poly(led, 'glow', '#efb156')

    top = deck(-.153, .153, -.211, -.016)
    bottom = [(x, y, .031) for x, y, _ in top]
    bridge(top, bottom, 'paint', '#777f77')
    m.poly(top, 'paint', '#a2a89d')
    m.poly(bottom[::-1], 'paint', '#777f77')

    for x0, x1, y0, y1, color in (
        (-.128, -.009, -.121, -.042, '#354445'),
        (.004, .128, -.121, -.042, '#475958'),
        (-.093, .088, -.183, -.142, '#354445'),
    ):
        a, b, c, d = deck(x0, x1, y0, y1)
        raised_a = (a[0], a[1], a[2] + .009)
        raised_b = (b[0], b[1], b[2] + .009)
        m.poly([raised_a, raised_b, c, d], 'paint', color)
        m.poly([a, b, raised_b, raised_a], 'paint', '#2b3637')
        m.poly([a, raised_a, d], 'paint', color)
        m.poly([b, c, raised_b], 'paint', color)


def dial(m):
    def join(back, front, slot, color, smooth=False):
        for i in range(len(back)):
            j = (i + 1) % len(back)
            m.poly((back[i], back[j], front[j], front[i]), slot, color, smooth)

    petrol = "#123a3e"
    angles = [math.pi / 2 * (q + i / steps)
              for q, steps in enumerate((16, 16, 16, 15)) for i in range(steps)]
    circle = [(math.cos(a), math.sin(a)) for a in angles]
    # Turned rim, recessed enamel and a flush brass inlay.
    profile = ((1.730, .100), (1.790, .048), (1.790, -.037),
               (1.784, -.057), (1.750, -.078), (1.649, -.078), (1.614, -.052), (1.161, -.052), (1.133, -.052))
    rings = [[(r * x, y, r * z) for x, z in circle] for r, y in profile]
    finishes = (("metal", "#906b37", True), ("metal", "#79572e", True),
                ("metal", "#aa8047", True), ("metal", "#cba362", True),
                ("metal", "#b88b49", False),
                ("metal", "#a3773f", False), ("gloss", petrol, False),
                ("metal", "#c5a167", False))
    for back, front, finish in zip(rings, rings[1:], finishes):
        join(back, front, *finish)
    for i in range(len(circle)):
        j = (i + 1) % len(circle)
        m.poly(((0, .100, 0), rings[0][j], rings[0][i]), "metal", "#79572e")
        m.poly(((0, -.052, 0), rings[-1][i], rings[-1][j]), "gloss", petrol)

    for hour in range(12):
        a = math.pi / 2 - hour * math.tau / 12
        c, s = math.cos(a), math.sin(a)
        cardinal = hour % 3 == 0
        half_length = .178 if cardinal else .151
        half_width = .058 if cardinal else .049
        baton = []
        for y, inset in ((-.047, 0), (-.083, 0), (-.100, .010)):
            edge = []
            radius = .018 - inset
            for q, (u_sign, v_sign) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for k in range(3):
                    corner = (2 * q + k) * math.pi / 4
                    u = 1.401 + u_sign * (half_length - .018) + radius * math.cos(corner)
                    v = v_sign * (half_width - .018) + radius * math.sin(corner)
                    edge.append((u * c - v * s, y, u * s + v * c))
            baton.append(edge)
        join(baton[0], baton[1], "gloss", "#bacac5", True)
        join(baton[1], baton[2], "gloss", "#dee8df", True)
        m.poly(baton[0][::-1], "gloss", "#bacac5")
        m.poly(baton[2], "gloss", "#ecf0df")


def hands(m):
    bronze, edge, ridge, dark = "#8d6039", "#b88750", "#c89a60", "#60432d"
    # Clockwise from twelve, with stations of reach, half-width and relief.
    hand_specs = (
        (149.5, -.017, ((-.330, .017, .017), (-.282, .071, .022), (-.211, .080, .026),
                       (-.080, .042, .024), (.176, .043, .022), (.398, .074, .029),
                       (.594, .090, .031), (.737, .061, .025), (.982, .003, .016))),
        (-6, -.058, ((-.365, .012, .016), (-.310, .047, .020), (-.225, .050, .023),
                     (-.095, .031, .023), (.190, .028, .021), (.596, .037, .024),
                     (.918, .057, .027), (1.076, .046, .024), (1.419, .0025, .016))),
    )
    for angle, back, stations in hand_specs:
        angle = math.radians(angle)
        sine, cosine = math.sin(angle), math.cos(angle)
        rings = []
        for reach, width, depth in stations:
            section = ((-1, -.008), (-.62, -depth), (-.13, -depth-.007),
                       (.13, -depth-.007), (.62, -depth), (1, -.008),
                       (.74, 0), (-.74, 0))
            rings.append([(reach*sine + u*width*cosine, back+y,
                           reach*cosine - u*width*sine) for u, y in section])
        colors = (edge, bronze, ridge, bronze, edge, dark, dark, dark)
        for a, b in zip(rings, rings[1:]):
            for j, color in enumerate(colors):
                k = (j+1) % 8
                m.poly((a[j], a[k], b[k], b[j]), "metal", color)
        m.poly(rings[0][::-1], "metal", dark)
        m.poly(rings[-1], "metal", edge)

    profile = ((.109, 0), (.143, -.019), (.143, -.034), (.112, -.052),
               (.112, -.076), (.124, -.091), (.059, -.120))
    angles = [math.tau*j/25 for j in range(25)]
    rings = [[(r*math.cos(a), y, r*math.sin(a)) for a in angles] for r, y in profile]
    bands = (edge, bronze, edge, dark, bronze, ridge)
    for a, b, color in zip(rings, rings[1:], bands):
        for j in range(25):
            k = (j+1) % 25
            m.poly((a[j], a[k], b[k], b[j]), "metal", color, smooth=True)
    for j in range(25):
        k = (j+1) % 25
        m.poly(((0, 0, 0), rings[0][k], rings[0][j]), "metal", dark)
        m.poly(((0, -.120, 0), rings[-1][j], rings[-1][k]), "metal", edge)


def tray(m):
    # Counterclockwise perimeter with a lowered lip at each pull.
    quarter = [(1, 0, .032), (.999, .22, .025), (.995, .52, .010),
               (.982, .77, 0), (.941, .92, 0), (.853, .988, 0), (0, 1, 0)]
    outline = (quarter[:-1] + [(-x, y, d) for x, y, d in quarter[:0:-1]]
               + [(-x, -y, d) for x, y, d in quarter[:-1]]
               + [(x, -y, d) for x, y, d in quarter[:0:-1]])
    profile = [(.408, .259, 0, 0), (.424, .275, .014, 0),
               (.431, .280, .120, 1), (.407, .256, .120, 1),
               (.385, .234, .044, 0), (.369, .218, .033, 0)]
    rings = [[(x * rx, y * ry, z - d * scoop) for x, y, d in outline]
             for rx, ry, z, scoop in profile]
    bands = [('paint', '#24272b', False), ('paint', '#303439', True),
             ('paint', '#42464b', False), ('paint', '#303439', True),
             ('weave', '#454942', False)]
    m.poly(rings[0][::-1], 'paint', '#24272b')
    for lower, upper, finish in zip(rings, rings[1:], bands):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            m.poly([lower[i], lower[j], upper[j], upper[i]], *finish)
    m.poly(rings[-1], 'weave', '#55594f')

    # Mitered pulls with wider shoulders and roots set into the shell.
    sections = [((.411, -.129), (.411, -.156), .063, .090),
                ((.476, -.098), (.500, -.119), .076, .103),
                ((.476, .098), (.500, .119), .076, .103),
                ((.411, .129), (.411, .156), .063, .090)]
    for side in (1, -1):
        pull = [[(side * x, y, z) for (x, y), z in
                 ((inner, low), (outer, low), (outer, high), (inner, high))]
                for inner, outer, low, high in sections]
        faces = [pull[0], pull[-1][::-1]]
        for start, end in zip(pull, pull[1:]):
            for i in range(4):
                j = (i + 1) % 4
                faces.append([start[i], end[i], end[j], start[j]])
        for face in faces:
            m.poly(face[::side], 'metal', '#bb914e')


def bundle(m):
    outline = (
        (-.098, -.050), (-.034, -.050), (.035, -.050), (.098, -.050),
        (.105, -.043), (.105, .043), (.098, .050), (.035, .050),
        (-.034, .050), (-.098, .050), (-.105, .043), (-.105, -.043),
    )
    profile = ((0, .974), (.005, 1), (.034, .990), (.043, .996))
    rings = [[(x * scale, y * scale, z) for x, y in outline]
             for z, scale in profile]

    # Wrap the band through the same faces as the paper edges.
    for lower, upper, paper in zip(rings, rings[1:], (
        "#78836e", "#a4ae95", "#909c83",
    )):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            color = {1: "#d8b75f", 7: "#cfab55"}.get(i, paper)
            m.poly([lower[i], lower[j], upper[j], upper[i]], "paint", color)

    bottom, top = rings[0], rings[-1]
    for panel in ((8, 9, 10, 11, 0, 1), (2, 3, 4, 5, 6, 7)):
        m.poly([bottom[i] for i in reversed(panel)], "paint", "#8e9a81")
        m.poly([top[i] for i in panel], "paint", "#b4bda3")
    band = (1, 2, 7, 8)
    m.poly([bottom[i] for i in reversed(band)], "paint", "#c9a654")

    # Set the abstract ink mark into the band surface.
    a, b, c, d = (top[i] for i in band)
    z = a[2]
    p, q, r = (-.013, -.019, z), (.017, -.019, z), (.003, .022, z)
    for face in ((a, b, q, p), (b, c, r, q), (c, d, r), (d, a, p, r)):
        m.poly(face, "paint", "#ebcf7d")
    m.poly((p, q, r), "paint", "#b68b43")


def duffel(m):
    navy, binding, ochre = '#192942', '#101c2e', '#ad783a'
    # Cross-sections from the loaded belly to the rounded end panels.
    half = [(0, .240, .238), (.201, .236, .234), (.247, .232, .231),
            (.334, .218, .223), (.394, .195, .204), (.438, .163, .178),
            (.453, .135, .150), (.460, .104, .114)]
    sections = [(-x, w, h) for x, w, h in half[:0:-1]] + half
    sides, mid = 24, .221
    def signed_power(v):
        return math.copysign(abs(v)**.84, v)
    angles = [math.tau * j / sides for j in range(sides)]
    rings = [[(x, w * signed_power(math.cos(a)),
               max(0, mid + h * signed_power(math.sin(a)))) for a in angles]
             for x, w, h in sections]
    for left, right in zip(rings, rings[1:]):
        x0, x1 = left[0][0], right[0][0]
        stripe = .201 < abs((x0 + x1) / 2) < .247
        for j in range(sides):
            k = (j + 1) % sides
            panel = binding if 15 <= j < 21 or abs(x0 + x1) > .88 else navy
            color = ochre if stripe else panel
            uv = [(x0 * 3, j / 6), (x0 * 3, (j + 1) / 6),
                  (x1 * 3, (j + 1) / 6), (x1 * 3, j / 6)]
            m.poly([left[j], left[k], right[k], right[j]], 'weave', color, True, uv)
    m.poly(rings[0][::-1], 'weave', '#21334c')
    m.poly(rings[-1], 'weave', '#21334c')

    shoulder = [(-.229, .366), (-.220, .450), (-.173, .527),
                (-.115, .546), (-.058, .527)]
    grip = shoulder + [(0, .507)] + [(-x, z) for x, z in reversed(shoulder)]
    for y in (-.172, .172):
        m.pipe([(x, y, z) for x, z in grip], .014, 8, 'weave', '#253650')

    track = [(x, 0, mid + h + .003) for x, _, h in sections if abs(x) in (0, .247, .334, .394)]
    m.pipe(track, .009, 6, 'metal', '#62686e')
    for x, n in ((-.087, 8), (.087, 9)):
        m.box(x - .009, x + .009, -.015, .011, .457, .475, 'metal', '#665641')
        pull = []
        for rx, ry, lift in ((.016, .025, 0), (.008, .016, 0),
                             (.016, .025, .005), (.008, .016, .005)):
            pull.append([(x + rx * math.cos(a) - 4 * x * ry * math.sin(a),
                          -.033 + ry * math.sin(a), .464 + lift + .003 * math.sin(a))
                         for a in (math.tau * j / n for j in range(n))])
        for j in range(n):
            k = (j + 1) % n
            for a, b in ((0, 2), (3, 1), (2, 3), (1, 0)):
                m.poly([pull[a][j], pull[a][k], pull[b][k], pull[b][j]], 'metal', '#b38b53')


def ticket(m):
    left = [(-.046 - .017 * (1 - i / 7), .0014 * (1 - i / 7)**2) for i in range(7)]
    right = [(.044 + .019 * (i / 12), .0092 * (i / 12)**2) for i in range(13)]
    sections = left + [(-.046, 0)] + right
    ivory, back, edge, ink = "#f4e9ce", "#e5d6b5", "#dcceaf", "#782b40"
    def face(points, color):
        m.poly(points, "paint", color)
    def section(x, z, w):
        return [(x, -w, z), (x, w, z), (x, -w, z + .00036), (x, w, z + .00036)]
    rims = [section(x, z, .0389 if i in (0, 20) else .040)
            for i, (x, z) in enumerate(sections)]
    for (a, b, c, d), (e, f, g, h) in zip(rims, rims[1:]):
        m.poly([c, g, h, d], "paint", ivory, smooth=True)
        face([b, f, e, a], back)
        face([a, e, g, c], edge)
        face([f, b, d, h], edge)
    a, b, c, d = rims[0]
    face([b, a, c, d], edge)
    a, b, c, d = rims[-1]
    face([a, b, d, c], edge)
    def print_quad(points, z_left=0, z_right=0):
        face([(x, y, .00040 + z) for (x, y), z in
              zip(points, (z_left, z_right, z_right, z_left))], ink)
    def rule(x0, x1, y0, y1, z0=0, z1=0):
        print_quad([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    for y in (-.033, .031):
        rule(-.044, -.038, y, y + .0018)
        rule(-.035, .035, y, y + .0018)
        for (x0, z0), (x1, z1) in zip(sections[2:5], sections[3:6]):
            rule(x0, x1, y, y + .0018, z0, z1)
    (x0, z0), (x1, z1) = sections[6:8]
    rule(x0, x1, -.027, .027, z0, z1)
    rule(-.035, -.004, -.009, -.002)
    rule(-.015, -.008, -.024, -.009)
    rule(-.015, -.008, -.002, .020)
    print_quad([(-.015, .020), (-.008, .020), (-.009, .024), (-.014, .024)])
    print_quad([(-.035, -.002), (-.027, -.002), (-.019, .024), (-.027, .024)])
    outer = [(.014, -.024), (.025, -.024), (.033, -.016), (.033, -.004),
             (.025, .004), (.014, .004), (.006, -.004), (.006, -.016)]
    inner = [(.017, -.017), (.022, -.017), (.026, -.013), (.026, -.007),
             (.022, -.003), (.017, -.003), (.013, -.007), (.013, -.013)]
    for i in range(8):
        print_quad([outer[i - 1], outer[i], inner[i], inner[i - 1]])
    hook = [(outer[6], outer[5]), ((.006, .012), (.014, .012)),
            ((.010, .020), (.020, .014)), ((.019, .024), (.022, .017)),
            ((.029, .024), (.029, .017))]
    for (a, b), (c, d) in zip(hook, hook[1:]):
        print_quad([a, b, d, c])
