"""Number 47 fixed architectural details in room space."""
import math

from lib import Mesh


def ceiling(m):
    """Recessed 600 mm acoustic grid below the separately assembled slab."""
    main = (
        (-.011, 7.155), (.011, 7.155), (.014, 7.158), (.014, 7.194),
        (.009, 7.200), (-.009, 7.199), (-.014, 7.193), (-.014, 7.158),
    )
    cross = (
        (-.009, 7.157), (.009, 7.157), (.012, 7.160), (.012, 7.190),
        (0, 7.198), (-.012, 7.190), (-.012, 7.160),
    )
    finish = ("paint", "#e8e2d8")
    # The narrower cross ribs sit 2 mm above the main rib faces.
    for along_y, count, first, start, end, profile in (
        (True, 36, -10.5, .012, 19.988, main),
        (False, 33, .4, -10.988, 10.988, cross[::-1]),
    ):
        for index in range(count):
            center = first + .60 * index
            if along_y:
                near = [(center + u, start, z) for u, z in profile]
                far = [(center + u, end, z) for u, z in profile]
            else:
                near = [(start, center + u, z) for u, z in profile]
                far = [(end, center + u, z) for u, z in profile]

            m.poly(near, *finish)
            m.poly(far[::-1], *finish)
            for i in range(len(profile)):
                j = (i + 1) % len(profile)
                m.poly([near[i], far[i], far[j], near[j]], *finish)


def lamps(m):
    lens = (0.260, 7.108)
    lip = (0.299, 7.09)
    shoulder = (0.310, 7.15)

    for x in (-6, 0, 6):
        # Give the center aisle a rounder trim at the same diameter.
        sides = 10 if x == 0 else 8
        for y in (3.3, 8.1, 12.9, 17.7):
            at = (x, y)
            m.lathe([(0, lens[1]), lens], sides, at, 'glow', '#fff0d3', False)
            m.lathe([lens, lip], sides, at, 'metal', '#a77950', False)
            m.lathe([lip, shoulder], sides, at, 'metal', '#785137')





def piers(m):
    stone = ("concrete", "#756759")
    plaster = ("plaster", "#e5d9c2")
    capital = ("concrete", "#a59075")
    # Height, half-width, flute depth as a fraction of half-width, finish above.
    rings = (
        (0.000, .240, 0, stone), (.064, .240, 0, stone),
        (.087, .219, 0, stone), (.181, .219, 0, stone),
        (.247, .169, 0, plaster), (.273, .164, .085, plaster),
        (3.266, .151, .085, plaster), (3.292, .156, 0, capital),
        (3.348, .156, 0, capital), (3.452, .222, 0, capital),
        (3.473, .240, 0, capital), (3.550, .240, 0, capital),
    )
    plain = [(-1, 0), (1, 0)]
    groove = [(-.24, 0), (-.16, .72), (0, 1), (.16, .72), (.24, 0)]
    fluted = plain[:1] + [(c + t, d) for c in (-.39, .39) for t, d in groove] + plain[1:]
    for x in (-8.85, 8.85):
        for y in (7.6, 13.25):
            levels = []
            for z, r, depth, _ in rings:
                sides = [[], [], [], []]
                for t, d in fluted if depth else plain:
                    u, v = r * t, r * (depth * d - 1)
                    for side, (a, b) in zip(sides, ((u, v), (-v, u), (-u, -v), (v, -u))):
                        side.append((x + a, y + b, z))
                levels.append(sides)
            for k, (lower, upper) in enumerate(zip(levels, levels[1:])):
                slot, color = rings[k][3]
                for lo, hi in zip(lower, upper):
                    if len(lo) == len(hi):
                        for j in range(len(lo) - 1):
                            m.poly((lo[j], lo[j+1], hi[j+1], hi[j]), slot, color,
                                   smooth=len(lo) > 2)
                        continue
                    # Stitch each half of the fluted edge to its nearest corner.
                    reverse = len(lo) > len(hi)
                    edge, flutes = (hi, lo) if reverse else (lo, hi)
                    mid = len(flutes) // 2
                    faces = [(edge[0], edge[1], flutes[mid], flutes[mid-1])]
                    for j in range(len(flutes) - 1):
                        if j != mid - 1:
                            faces.append((edge[int(j >= mid)], flutes[j+1], flutes[j]))
                    for face in faces:
                        m.poly(face[::-1] if reverse else face, slot, color)
            m.poly([side[0] for side in levels[-1]], *capital)


def brick(m):
    walnut = '#65432f'
    brass = '#a18451'
    for side in (-1, 1):
        x0, x1 = sorted((side * 4.2, side * 8.3))
        m.box(x0, x1, 19.85, 19.98, .016, 7.08, 'grain', '#36261f')
        m.box(x0 + .008, x1 - .008, 19.57, 19.87, 0, .105,
              'metal', '#77603f', skip='d')
        m.box(x0 + .008, x1 - .008, 19.583, 19.87, 7.00, 7.065,
              'metal', brass)

        a, b = sorted((side * 8.242, side * 8.286))
        m.box(a, b, 19.596, 19.865, .103, 7.002, 'metal', brass)
        jamb = [(4.214, 19.596), (4.246, 19.596), (4.258, 19.608),
                (4.258, 19.865), (4.214, 19.865)]
        jamb = [(side * x, y) for x, y in jamb]
        m.prism(jamb if side > 0 else jamb[::-1], .103, 7.002,
                'metal', brass, skip='d')

        # Each milled recess runs unbroken from the kickplate to the header.
        start = 4.247
        pitch = (8.12 - start) / 5
        section = [(start, 19.865), (start, 19.655)]
        for i in range(5):
            for fraction, depth in ((.16, 19.699), (.35, 19.744),
                                    (.65, 19.744), (.84, 19.699),
                                    (1, 19.655)):
                section.append((start + (i + fraction) * pitch, depth))
        section.extend(((8.253, 19.655), (8.253, 19.865)))

        for i, ((a, y), (b, t)) in enumerate(zip(section, section[1:])):
            face = [(side * a, y, .102), (side * b, t, .102),
                    (side * b, t, 7.003), (side * a, y, 7.003)]
            if side < 0:
                face.reverse()
            uv = [(z / 1.2, x / 1.2) for x, _, z in face]
            m.poly(face, 'grain', walnut, smooth=1 <= i <= 25, uv=uv)


def soffit(m):
    # One half of the section, from the underside to the flat mounting top.
    half = ((13.799, 0), (13.780, .019), (13.780, .043),
            (13.793, .056), (13.805, .056), (13.805, .088),
            (13.824, .088), (13.824, .122), (13.842, .140),
            (13.853, .140), (13.853, None))
    profile = half + tuple((28 - y, h) for y, h in reversed(half))
    cherry = ("grain", "#874a33")
    bands = (("grain", "#75412d"), ("metal", "#b78d47"),
             ("metal", "#cda76a"), ("grain", "#683824"),
             ("grain", "#9a593d"), ("grain", "#79432c"),
             ("metal", "#ad8144"), ("grain", "#9e5e42"),
             ("grain", "#77442e"), cherry)
    finishes = bands + (cherry,) + bands[::-1] + (("grain", "#683a27"),)

    # Segmental arch with a level top and mirrored stepped returns.
    spring = math.sqrt(1 - .84**2)
    sections = []
    for step in range(25):
        x = -4 + step / 3
        rise = 1.03 * (math.sqrt(1 - (.21 * x)**2) - spring) / (1 - spring)
        sections.append([(x, y, 6.6 if h is None else 4.4 + rise + h)
                         for y, h in profile])

    for left, right in zip(sections, sections[1:]):
        for i, (slot, color) in enumerate(finishes):
            j = (i + 1) % len(profile)
            a, b, c, d = left[i], right[i], right[j], left[j]
            u, v = (a[0] + 4) / 1.2, (b[0] + 4) / 1.2
            width_left = math.hypot(d[1] - a[1], d[2] - a[2]) / 1.2
            width_right = math.hypot(c[1] - b[1], c[2] - b[2]) / 1.2
            uv = [(u, 0), (v, 0), (v, width_right), (u, width_left)]
            m.poly([a, b, c, d], slot, color, uv=uv)

    for ring in (sections[0], sections[-1][::-1]):
        center = (ring[0][0], 14.0, 4.43)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            m.poly([center, a, b], "grain", "#78452f")


def floortrim(m):
    center_y = 6.6
    bottom, top = .001, .003
    slot, brass = 'metal', '#a58a53'

    ring = [(2.6, bottom), (2.6, top), (2.58, top),
            (2.58, bottom), (2.6, bottom)]
    m.lathe(ring, 64, (0, center_y), slot, brass)

    def oriented(outline, angle):
        c, s = math.cos(angle), math.sin(angle)
        return [(r * c - t * s, center_y + r * s + t * c)
                for r, t in outline]

    for i in range(24):
        if i % 6 == 0:
            start, half_width = 2.33, .009
        elif i % 3 == 0:
            start, half_width = 2.40, .007
        else:
            start, half_width = 2.46, .005
        tick = [(start, -half_width), (2.54, -half_width),
                (2.54, half_width), (start, half_width)]
        m.prism(oriented(tick, i * math.tau / 24), bottom, top, slot, brass)

    for i, reach in enumerate((.98, 1.72, .98, 1.36)):
        angle = i * math.pi / 2
        shoulder = .25
        outline = [(.085, 0), (shoulder, -.047),
                   (reach, 0), (shoulder, .047)]
        points = oriented(outline, angle)
        if i != 1:
            m.prism(points, bottom, top, slot, brass)
            continue

        # Divide the +Y needle along its spine for a two-tone brass face.
        m.prism(points, bottom, top, slot, brass, skip='u')
        spine = (*oriented([(shoulder, 0)], angle)[0], top)
        cap = [(*p, top) for p in points]
        for j, a in enumerate(cap):
            color = '#b19965' if j < 2 else brass
            m.poly([a, cap[(j + 1) % 4], spine], slot, color)


def entrymat(m):
    m.box(-1.948, 1.948, .152, 2.148, .002, .006, "weave", "#222526")

    # Four brass strips with narrow miter joints.
    strips = (
        ((-1.949, .15), (1.949, .15), (1.904, .195), (-1.904, .195)),
        ((-1.904, 2.105), (1.904, 2.105), (1.949, 2.15), (-1.949, 2.15)),
        ((-1.95, .151), (-1.905, .196), (-1.905, 2.104), (-1.95, 2.149)),
        ((1.905, .196), (1.95, .151), (1.95, 2.149), (1.905, 2.104)),
    )
    for outline in strips:
        m.prism(outline, .003, .0105, "metal", "#a5834b")

    # Sloped rib shoulders leave open dirt channels over the backing.
    for i in range(27):
        y = .305 + .065 * i
        profile = (
            (y - .022, .005), (y + .022, .005),
            (y + .014, .012), (y - .014, .012),
        )
        m.run(profile, -1.88, 1.88, "weave", "#303333")

    for y in (.244, 2.056):
        for side in (-1, 1):
            for offset, half_width in ((1.77, .065), (1.63, .045)):
                x = side * offset
                lozenge = ((x - half_width, y), (x, y - .022),
                           (x + half_width, y), (x, y + .022))
                m.prism(lozenge, .0055, .0072, "metal", "#b39256")


def media(m):
    def eased(x0, x1, a0, a1, r):
        return [(x0+r, a0), (x1-r, a0), (x1, a0+r), (x1, a1-r),
                (x1-r, a1), (x0+r, a1), (x0, a1-r), (x0, a0+r)]

    def rail(profile, y0, y1, color):
        near = [(x, y0, z) for x, z in reversed(profile)]
        far = [(x, y1, z) for x, z in reversed(profile)]
        m.poly(near[::-1], 'grain', color)
        m.poly(far, 'grain', color)
        for i in range(len(near)):
            j = (i+1) % len(near)
            m.poly([near[i], near[j], far[j], far[i]], 'grain', color)

    walnut = ('#74503c', '#7c5540', '#6e4a38', '#79513d', '#805641')
    ash = ('#c0a88a', '#c8b194', '#bda385', '#c5ad90')
    m.box(10.80, 10.99, 2, 7, 0, 3.30, 'grain', '#583e31')
    rail(eased(10.765, 10.83, .012, .094, .004), 2.025, 6.975, '#503629')

    for side in range(2):
        def span(a, b):
            return (a, b) if side == 0 else (9-b, 9-a)

        m.box(10.795, 10.823, *span(2.026, 3.248), .105, 3.274, 'grain', '#4e3529')
        m.box(10.768, 10.819, *span(2.004, 2.023), .103, 3.277, 'grain', walnut[1])
        m.box(10.771, 10.826, *span(3.253, 3.327), .104, 3.274, 'grain', ash[0])
        for z0, z1 in ((.108, .140), (3.238, 3.273)):
            m.box(10.767, 10.817, *span(2.027, 3.247), z0, z1, 'grain', walnut[2])
        for i in range(18):
            y = 2.039 + .067*i
            y0, y1 = span(y, y+.052)
            m.prism(eased(10.769, 10.808, y0, y1, .003), .147, 3.231,
                    'grain', walnut[(2*i+side) % len(walnut)])

    for i, color in enumerate(ash):
        y0 = 3.329 + .586*i
        m.box(10.776, 10.824, y0, y0+.584, .109, 1.029, 'grain', color)
        m.box(10.778, 10.825, y0, y0+.584, 2.381, 3.274, 'grain', color)

    m.box(10.751, 10.829, 3.325, 5.675, 1.037, 2.373, 'paint', '#161516')
    for y0, y1 in ((3.323, 3.348), (5.652, 5.677)):
        m.box(10.716, 10.765, y0, y1, 1.033, 2.377, 'metal', '#292729')
    for z0, z1 in ((1.033, 1.058), (2.352, 2.377)):
        m.box(10.716, 10.766, 3.349, 5.651, z0, z1, 'metal', '#292729')
    m.box(10.74, 10.760, 3.35, 5.65, 1.06, 2.35, 'gloss', '#101013')

    for y in (2.55, 4.50, 6.45):
        m.box(10.731, 10.831, y-.075, y+.075, 2.548, 2.581, 'metal', '#393638')
    rail(eased(10.42, 10.76, 2.525, 2.60, .006), 2, 7, '#c3aa8c')


def vases(m):
    # Profiles run from the recessed underside over the lip to the cavity floor.
    vessels = (
        (2.52, 12, '#f3efe6', .98, 0, .073, (
            (0, .004), (.058, .004), (.068, 0), (.073, .011),
            (.103, .048), (.132, .108), (.133, .176), (.113, .248),
            (.084, .297), (.079, .348), (.069, .348), (.092, .208),
            (.074, .045), (0, .037))),
        (2.92, 14, '#eaddc5', .93, -.028, 0, (
            (0, .004), (.046, .004), (.055, 0), (.081, .071),
            (.103, .173), (.099, .258), (.054, .376), (.037, .448),
            (.044, .531), (.040, .537), (.032, .535), (.028, .448),
            (.092, .197), (.066, .037), (0, .032))),
        (3.32, 16, '#f7f4eb', .82, 0, 0, (
            (0, .004), (.061, .004), (.071, 0), (.075, .011),
            (.083, .061), (.074, .153), (.063, .228), (.077, .301),
            (.102, .373), (.125, .415), (.124, .425), (.115, .424),
            (.092, .372), (.053, .224), (.064, .043), (0, .033))),
    )
    for y, sides, glaze, squash, lean, lobes, profile in vessels:
        vessel = Mesh()
        angles = [math.tau * i / sides + .13 for i in range(sides)]
        directions = [(math.cos(a), squash * math.sin(a),
                       1 + lobes * math.cos(3 * a)) for a in angles]
        height = max(z for _, z in profile)
        rings = []
        for radius, z in profile:
            drift = lean * (z / height) ** 2
            rings.append([(drift + radius * scale * dx, radius * scale * dy, z)
                          for dx, dy, scale in directions])

        for band, (lower, upper) in enumerate(zip(rings, rings[1:])):
            foot = band < 2
            slot, color = ('paint', '#ded4c4') if foot else ('gloss', glaze)
            for i in range(sides):
                j = (i + 1) % sides
                face = [lower[i], lower[j], upper[j], upper[i]]
                if band == 0:
                    del face[1]
                elif band == len(rings) - 2:
                    face.pop()
                vessel.poly(face, slot, color, smooth=not foot)
        m.add(vessel, at=(10.58, y, 2.60))


def clockrim(m):
    zc, cutoff = 2.08, .76
    # Paired stations form the outer bead, fascia and deep inner bevel.
    radii = (2.07, 2.052, 2.027, 2.009, 1.941, 1.921, 1.852, 1.83)
    front = (13.982, 13.925, 13.898, 13.920, 13.920, 13.944, 13.780, 13.806)
    rear = (14.046, 14.075, 14.100, 14.100, 14.100, 14.100, 14.083, 14.051)
    profile = list(zip(radii, front)) + list(zip(radii, rear))[::-1]
    bronze = '#775332'
    bands = (
        '#936739', '#bf9453', '#8a6036', '#ae834a', '#80603d',
        '#ae8148', '#c19a61', '#7f5c37',
    ) + (bronze,) * 7 + ('#87623b',)

    # Sample the retained arc with exact stations at the cardinal extrema.
    cut = math.asin((zc - cutoff) / radii[0])
    angles = [-cut]
    for end, count in ((0, 9), (math.pi / 2, 21), (math.pi, 22), (math.pi + cut, 9)):
        start = angles[-1]
        angles.extend(start + (end - start) * i / count for i in range(1, count))
        angles.append(end)
    rings = [
        [(r * math.cos(a), y, max(cutoff, zc + r * math.sin(a))) for r, y in profile]
        for a in angles
    ]
    for first, second in zip(rings, rings[1:]):
        for i, color in enumerate(bands):
            j = (i + 1) % len(profile)
            m.poly((first[i], second[i], second[j], first[j]),
                   'metal', color, i in (1, 3, 5, 7, 15))
    for ring, reverse in ((rings[0], False), (rings[-1], True)):
        for i in range(len(radii) - 1):
            cap = (ring[i], ring[i + 1], ring[-2 - i], ring[-1 - i])
            m.poly(cap[::-1] if reverse else cap, 'metal', bronze)

    # Square brass fastener heads seat into the flat fascia.
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i in range(7):
        a = -.36 + (math.pi + .72) * i / 6
        c, s = math.cos(a), math.sin(a)
        base, crown = (
            [((1.975 + u * w) * c - v * w * s, y,
              zc + (1.975 + u * w) * s + v * w * c) for u, v in corners]
            for w, y in ((.022, 13.921), (.013, 13.899))
        )
        for j in range(4):
            k = (j + 1) % 4
            m.poly((base[j], base[k], crown[k], crown[j]), 'metal', '#8b6237')
        m.poly(crown, 'metal', '#c19a61')


def queue(m):
    zc = 5.17
    def band(back, front, slot, color, smooth=False):
        for i in range(len(back)):
            j = (i + 1) % len(back)
            m.poly([back[i], back[j], front[j], front[i]], slot, color, smooth)
    def outline(y, hx, hz, radius):
        points = []
        for corner, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for step in range(5):
                a = (4 * corner + step) * math.pi / 8
                points.append((sx * (hx - radius) + radius * math.cos(a), y,
                               zc + sz * (hz - radius) + radius * math.sin(a)))
        return points
    # Cast case, rolled bronze lip, and recessed smoked lens.
    profile = ((13.752, .828, .383, .075), (13.729, .875, .419, .090),
               (13.599, .875, .419, .090), (13.588, .900, .450, .105),
               (13.559, .900, .450, .105), (13.548, .885, .435, .099),
               (13.548, .754, .325, .068), (13.570, .739, .310, .058))
    finishes = (('paint', '#302b27'), ('paint', '#403831'), ('metal', '#61432d'),
                ('metal', '#896042'), ('metal', '#bc9264'), ('metal', '#986d46'),
                ('metal', '#5b412d'))
    rings = [outline(*row) for row in profile]
    m.poly(rings[0][::-1], 'paint', '#302b27')
    for i, (slot, color) in enumerate(finishes):
        band(rings[i], rings[i + 1], slot, color, i in (1, 3))
    m.poly(rings[-1], 'gloss', '#282524')
    for side in (-1, 1):
        x = side * .823
        m.tube((x, 13.548, zc), (x, 13.545, zc), .026, n=12,
               color='#715135', caps='')
        m.tube((x, 13.545, zc), (x, 13.540, zc), .026, .020, n=12,
               color='#aa8258', caps='b')
        x = side * .604
        m.box(x - .065, x + .065, 13.741, 13.770, 4.875, 5.465, 'metal', '#403a33')
    for x, lit in ((-.255, 'bcfg'), (.255, 'abc')):
        for name, dx, dz in (('a', 0, .232), ('b', .156, .116), ('c', .156, -.116),
                             ('d', 0, -.232), ('e', -.156, -.116), ('f', -.156, .116),
                             ('g', 0, 0)):
            length, w = (.092 if dx else .155), .023
            hexagon = [(-length, 0), (w - length, -w), (length - w, -w),
                       (length, 0), (length - w, w), (w - length, w)]
            shape = [(-v, u) if dx else (u, v) for u, v in hexagon]
            base, face = [[(x + dx + u * k + .12 * (dz + v * k), y, zc + dz + v * k)
                           for u, v in shape] for y, k in ((13.570, 1), (13.565, .86))]
            on = name in lit
            band(base, face, 'metal', '#a04f27' if on else '#302827')
            m.poly(face, 'glow' if on else 'gloss', '#ffb35f' if on else '#493830')


def booths(m):
    # The cabinets sit on the far wall, with their doors facing the entrance.
    case = ((19.98, 3.0), (19.655, 3.0), (19.655, 0.14),
            (19.77, 0.14), (19.77, 0.0), (19.98, 0.0))
    left_end = [(-3.8, y, z) for y, z in case]
    right_end = [(3.8, y, z) for y, z in case]
    m.poly(left_end[::-1], 'paint', '#34443d')
    m.poly(right_end, 'paint', '#34443d')
    for i in range(6):
        j = (i + 1) % 6
        finish = '#28352f' if i in (2, 3, 4) else '#34443d'
        m.poly((left_end[i], left_end[j], right_end[j], right_end[i]),
               'paint', finish)

    for door in range(8):
        left = -3.756 + 0.94 * door
        right = left + 0.932
        m.box(left, right, 19.616, 19.663, 0.175, 2.956,
              'gloss', '#41554b', skip='b')

        rim = ((left + 0.087, 19.622, 0.282),
               (right - 0.087, 19.622, 0.282),
               (right - 0.087, 19.622, 2.846),
               (left + 0.087, 19.622, 2.846))
        field = ((left + 0.105, 19.597, 0.300),
                 (right - 0.105, 19.597, 0.300),
                 (right - 0.105, 19.597, 2.828),
                 (left + 0.105, 19.597, 2.828))
        m.poly(field, 'gloss', '#4b6156')
        for i in range(4):
            j = (i + 1) % 4
            m.poly((rim[i], rim[j], field[j], field[i]), 'gloss', '#486056')

        # Folded brass tabs are paired at the meeting stiles.
        pull_x = right - 0.046 if door % 2 == 0 else left + 0.046
        tab = ((19.625, 1.126), (19.56, 1.096),
               (19.564, 1.088), (19.625, 1.116))
        low_x = [(pull_x - 0.025, y, z) for y, z in tab]
        high_x = [(pull_x + 0.025, y, z) for y, z in tab]
        m.poly(low_x[::-1], 'metal', '#8d7149')
        m.poly(high_x, 'metal', '#8d7149')
        for i in range(3):
            j = i + 1
            m.poly((low_x[i], low_x[j], high_x[j], high_x[i]), 'metal', '#a88b5b')
