"""Valley Mutual public hall and upper gallery. Metres, Z up."""
import math

from lib import Mesh


def stairs(m):
    height = 3.947
    walnut, cheek = "#75472f", "#5b3929"
    oak, edge = "#d1ad78", "#bc9563"
    brass = "#b68d48"
    for left, right in ((-6.55, -4.45), (4.45, 6.55)):
        for step in range(22):
            front = 1.50 + 0.30 * step
            back = 8.10 if step == 21 else 1.50 + 0.30 * (step + 1)
            low = height * step / 22
            high = height * (step + 1) / 22
            tread_base, lip_base = high - 0.032, high - 0.006
            bevel_end, strip_end = front + 0.003, front + 0.023

            # Closed cheeks carry the tread profile down to the floor.
            m.box(left, right, front, back, 0, tread_base, "grain", cheek, "fbdu")
            profile = [(front, tread_base), (back, tread_base), (back, high),
                       (bevel_end, high), (front, lip_base)]
            m.poly([(left, y, z) for y, z in reversed(profile)], "grain", edge)
            m.poly([(right, y, z) for y, z in profile], "grain", edge)

            # Walnut riser, oak edge and folded, flush brass nosing.
            for base, top, slot, color in (
                (low, tread_base, "grain", walnut),
                (tread_base, lip_base, "grain", edge),
            ):
                m.poly([(left, front, base), (right, front, base),
                        (right, front, top), (left, front, top)], slot, color)
            m.poly([(left, front, lip_base), (right, front, lip_base),
                    (right, bevel_end, high), (left, bevel_end, high)], "metal", brass)
            m.box(left, right, bevel_end, strip_end, lip_base, high, "metal", brass, "lrfbd")
            m.box(left, right, strip_end, back, tread_base, high, "grain", oak, "lrfbd")

        # The rear enclosure uses ten vertical veneer boards.
        for board in range(10):
            a = left + (right - left) * board / 10
            b = right if board == 9 else left + (right - left) * (board + 1) / 10
            color = ("#61402e", "#654330", "#694632")[board % 3]
            m.poly([(b, 8.10, 0), (a, 8.10, 0),
                    (a, 8.10, height), (b, 8.10, height)], "grain", color)


def handrail(m):
    start, end = 1.5, 8.1
    rise = 3.947 / (end - start)
    brass, shoe, iron = "#b89455", "#493c33", "#302a27"
    angles = [math.tau * i / 10 for i in range(10)]
    stretch = math.sqrt(1 + rise * rise)

    for x in (-6.52, -4.48, 4.48, 6.52):
        outer = abs(x) > 5
        # Vertical end cuts keep the full round grip inside the run.
        profile = [(start + .003, .029), (start + .018, .036),
                   (end - .018, .036), (end - .003 * outer, .029)]
        rings = [[(x + r * math.cos(a), y,
                   1 + rise * (y - start) - r * stretch * math.sin(a))
                  for a in angles] for y, r in profile]
        for a, b in zip(rings, rings[1:]):
            for i in range(10):
                j = (i + 1) % 10
                m.poly([a[i], a[j], b[j], b[i]], "metal", brass, True)
        lower, upper = rings[0], rings[-1]
        for i in range(10):
            j = (i + 1) % 10
            m.poly([(x, start, 1.0), lower[j], lower[i]], "metal", brass)
            if outer:
                m.poly([(x, end, 4.947), upper[i], upper[j]], "metal", brass)
        if not outer:
            m.poly(upper, "metal", brass)

        for y in (1.68, 4.80, 7.92):
            # The cast shoes follow the pitch and seat slightly into it.
            foot = [(.053, -.003), (.053, .021), (.028, .049)]
            if y == 4.80:
                foot = [(.042, -.003), (.024, .036)]
            profile = foot + [(.019, .980)]
            rings = [[(x + u * w, y + v * w,
                       rise * (y - start + v * w) + h)
                      for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                     for w, h in profile]
            for k, (a, b) in enumerate(zip(rings, rings[1:])):
                slot, color = ("metal", shoe) if k < len(foot) - 1 else ("paint", iron)
                for i in range(4):
                    j = (i + 1) % 4
                    m.poly([a[i], a[j], b[j], b[i]], slot, color)
            m.poly(rings[0][::-1], "metal", shoe)
            m.poly(rings[-1], "paint", iron)


def deck(m):
    profile = (
        (3.630, .018), (3.647, .008), (3.668, .004),
        (3.906, .000), (3.926, .004), (3.947, .007),
    )
    bands = (
        ("grain", "#493026"), ("metal", "#725335"),
        ("metal", "#997441"), ("metal", "#ba9558"), ("weave", "#354633"),
    )
    slabs = [(-8.55, 8.55, 1.0, 3.35)]
    for x0, x1, y0, y1 in (
        (8.55, 10.99, 1.0, 19.44),
        (4.45, 8.55, 8.1, 10.55),
        (4.2, 8.55, 14.25, 19.44),
    ):
        slabs.extend(((x0, x1, y0, y1), (-x1, -x0, y0, y1)))

    for index, (x0, x1, y0, y1) in enumerate(slabs):
        rings = []
        along_y = y1 - y0 > x1 - x0
        for z, inset in profile:
            a, b, c, d = x0 + inset, x1 - inset, y0 + inset, y1 - inset
            ring = [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
            rings.append(ring[1:] + ring[:1] if along_y else ring)
        for lower, upper, (slot, color) in zip(rings, rings[1:], bands):
            for i in range(4):
                j = (i + 1) % 4
                m.poly([lower[i], lower[j], upper[j], upper[i]], slot, color)

        for top, (slot, color, scale) in enumerate((
            ("grain", "#55382a", 1.2), ("weave", "#40543b", .6),
        )):
            a, b, c, d = rings[-1 if top else 0]
            x, y, z = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2, a[2]
            if index == 0:
                center = (x, y, z)
                faces = ([a, b, center], [b, c, center], [c, d, center], [d, a, center])
            else:
                dx, dy = (b[0] - a[0]) / 6, (b[1] - a[1]) / 6
                p, q = (x - dx, y - dy, z), (x + dx, y + dy, z)
                faces = ([a, b, q, p], [b, c, q], [c, d, p, q], [d, a, p])
            for face in faces:
                corners = face if top else face[::-1]
                uv = [((v if along_y else u) / scale, (u if along_y else v) / scale)
                      for u, v, _ in corners]
                m.poly(corners, slot, color, uv=uv)


def rails(m):
    base, top = 3.947, 4.967
    brass, bronze, glass = "#b48b52", "#61503b", "#365c5c"
    runs = [
        (False, 3.35, -8.55, 8.55, 6, "rear"),
        (False, 1.0, -10.98, 10.98, 8, "free"),
    ]
    for x in (-8.55, 8.55):
        runs.extend(((True, x, 3.35, 8.1, 2, "return"),
                     (True, x, 10.55, 14.25, 2, "free")))

    for side, center, start, end, bays, joint in runs:
        part = Mesh()
        cap_start = start + .056 if joint == "return" else start
        cap_end = end
        shoe_start, shoe_end = start, end
        if joint == "rear":
            cap_start, cap_end = start - .055, end + .055
            shoe_start, shoe_end = start - .034, end + .034
        elif joint == "return":
            shoe_start += .035
        profile = [(-.055, top - .067), (.055, top - .067),
                   (.055, top - .016), (.039, top),
                   (-.039, top), (-.055, top - .016)]
        near = [(cap_start, y, z) for y, z in profile]
        far = [(cap_end, y, z) for y, z in profile]
        part.poly(near[::-1], "metal", brass)
        part.poly(far, "metal", brass)
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            part.poly([near[i], near[j], far[j], far[i]], "metal", brass)
        part.box(shoe_start, shoe_end, -.034, .034,
                 base + .008, base + .077, "metal", bronze)
        inset = 0 if joint == "rear" else .043
        first = start if joint == "return" else start + inset
        last = end - inset
        posts = [first + (last - first) * i / bays for i in range(bays + 1)]
        for x in posts[int(joint == "return"):]:
            part.box(x - .043, x + .043, -.042, .042,
                     base, top - .045, "metal", bronze, skip="u")

        for left, right in zip(posts, posts[1:]):
            a, b = left + .026, right - .026
            low, high = base + .052, top - .046
            for y in (-.009, .009):
                face = [(a, y, low), (b, y, low), (b, y, high), (a, y, high)]
                part.poly(face if y < 0 else face[::-1], "pane", glass)
        # Map side runs from local +X to room +Y without flipping winding.
        m.add(part, at=(center, 0, 0) if side else (0, center, 0),
              yaw=90 if side else 0)


def returns(m):
    teal, brass = '#153b3d', '#b38a50'
    foot, rail, shoulder, crown = 3.947, 4.868, 4.951, 4.980
    # The rail widths sit on the landing side of the edge lines.
    runs = (
        ((6.55, 8.10), (8.55, 8.10), (8.55, 8.20), (6.55, 8.20)),
        ((4.45, 8.10), (4.55, 8.10), (4.55, 10.45),
         (8.55, 10.45), (8.55, 10.55), (4.45, 10.55)),
    )
    bevels = (
        ((1, 1), (-1, 1), (-1, -1), (1, -1)),
        ((1, 1), (-1, 1), (-1, 1), (-1, 1), (-1, -1), (1, -1)),
    )
    posts = ((6.62, 8.15), (8.48, 8.15), (4.50, 8.17),
             (6.52, 10.50), (8.48, 10.50))
    for side in (1, -1):
        for outline, offsets in zip(runs, bevels):
            base = [(side * x, y, rail) for x, y in outline]
            seam = [(side * x, y, shoulder) for x, y in outline]
            top = [(side * (x + .012 * dx), y + .012 * dy, crown)
                   for (x, y), (dx, dy) in zip(outline, offsets)]
            if side < 0:
                base, seam, top = base[::-1], seam[::-1], top[::-1]
            m.poly(base[::-1], 'paint', teal)
            m.poly(top, 'metal', brass)
            for i in range(len(base)):
                j = (i + 1) % len(base)
                m.poly([base[i], base[j], seam[j], seam[i]], 'paint', teal)
                m.poly([seam[i], seam[j], top[j], top[i]], 'metal', brass)

        # The posts enter the underside of the rail and seat into the deck.
        for x, y in posts:
            x *= side
            m.box(x - .031, x + .031, y - .031, y + .031,
                  foot, rail + .014, 'paint', teal, skip='d')
        corner = [(4.46, 10.46), (4.52, 10.46), (4.54, 10.48),
                  (4.54, 10.54), (4.46, 10.54)]
        corner = [(side * x, y) for x, y in corner]
        m.prism(corner[::side], foot, rail + .014, 'paint', teal, skip='d')
    return m


def rooms(m):
    for base, top, near, far, colors in (
        (0.0, 3.63, 6.05, 8.15, ("#22604e", "#733748")),
        (3.947, 7.10, 9.00, 10.65, ("#2f4a73", "#554169")),
    ):
        for sign, plaster in zip((1, -1), colors):
            lo, hi = sorted((sign * 4.20, sign * 10.98))
            a, b = sorted((sign * near, sign * far))
            left, right = a - .085, b + .085
            head = base + 2.45
            spring, dado = head + .085, base + .88
            front, back = 14.262, 14.388

            # Plaster wings and the continuous header, with buried faces omitted.
            for x0, x1, inner in ((lo, left, "r"), (right, hi, "l")):
                m.box(x0, x1, front, back, base, dado, "plaster", "#253139", inner + "u")
                m.box(x0, x1, front, back, dado, spring, "plaster", plaster, inner + "du")
            for x0, x1, seam in ((lo, left, "r"), (left, right, "lr"), (right, hi, "l")):
                m.box(x0, x1, front, back, spring, top, "plaster", plaster, seam + "d")

            # Full-depth liner and proud brass casing on each face.
            for y0, y1, mount, brass in (
                (14.25, front, "b", "#bd9554"),
                (front, back, "fb", "#997444"),
                (back, 14.40, "f", "#b48c51"),
            ):
                left_end, right_end = ("l", "r") if mount == "fb" else ("", "")
                lintel_ends = "lru" if mount == "fb" else ""
                m.box(left, a, y0, y1, base, head, "metal", brass, mount + "u" + left_end)
                m.box(b, right, y0, y1, base, head, "metal", brass, mount + "u" + right_end)
                m.box(left, right, y0, y1, head, spring, "metal", brass, mount + "d" + lintel_ends)
                m.poly([(a, y1, head), (b, y1, head), (b, y0, head), (a, y0, head)], "metal", brass)

            # Cast brass room marker with a raised enamel diamond.
            x, z = (a + b) / 2, spring + .21
            outline = [(-.21, 0), (-.15, -.068), (.15, -.068),
                       (.21, 0), (.15, .068), (-.15, .068)]
            face = [(x + dx, 14.252, z + dz) for dx, dz in outline]
            seat = [(x + dx, front, z + dz) for dx, dz in outline]
            m.poly(face, "metal", "#a9844a")
            for i in range(len(face)):
                j = (i + 1) % len(face)
                m.poly([face[j], face[i], seat[i], seat[j]], "metal", "#795831")
            m.poly([(x, 14.251, z - .04), (x + .065, 14.251, z),
                    (x, 14.251, z + .04), (x - .065, 14.251, z)], "gloss", plaster)


def study(m):
    for side, sky, sun, far, near in (
        (-1, '#c0c9bc', '#d6a354', '#778c84', '#58796e'),
        (1, '#d3c2ab', '#bc7655', '#938785', '#697d77'),
    ):
        m.box(*sorted((side * 4.21, side * 4.32)), 14.4, 19.45, 3.947, 7.14,
              'plaster', '#d8cdb7')
        rectangles = [(1, sky, -2.18, 2.18, 4.40, 6.85)]
        for edge in (-2.24, 2.18):
            rectangles.append((2, '#4c6057', edge, edge + .06, 4.40, 6.85))
        for base in (4.34, 6.85):
            rectangles.append((2, '#4c6057', -2.24, 2.24, base, base + .06))
        shapes = [(3, sun, [(1.12 + .37 * math.cos(i * math.tau / 16),
                             6.26 + .37 * math.sin(i * math.tau / 16)) for i in range(16)])]
        for depth, color, a, b, peak, shoulder in (
            (4, far, -2.18, .62, (-1.18, 6.13), (-.43, 5.80)),
            (4, far, .62, 2.18, (1.49, 5.98), (1.88, 5.82)),
            (5, near, -2.18, .19, (-1.48, 5.64), (-.68, 5.51)),
            (6, near, -.13, 2.18, (.83, 5.57), (1.63, 5.67)),
        ):
            shapes.append((depth, color, [(a, 4.40), (b, 4.40), (b, 5.16), shoulder, peak]))
        for i, color in enumerate(('#a6a16c', '#c0ae72', '#8e9967') * 2):
            a = -2.12 + .46 * i if i < 3 else .66 + .46 * (i - 3)
            shapes.append((7, color, [(a, 4.40), (a + .40, 4.40),
                                     (.64 * a + .24, 5.05), (.64 * a, 5.09)]))
        banks = [(-.71, .66, 4.40), (-.42, .59, 4.52), (-.09, .59, 4.67),
                 (.08, .54, 4.82), (.04, .32, 4.96), (-.15, .02, 5.09), (-.24, -.18, 5.21)]
        for i, ((a, b, z), (c, d, h)) in enumerate(zip(banks, banks[1:])):
            color = ('#799e9d', '#87aaa6', '#93b0a9')[i // 2]
            shapes.append((8, color, [(a, z), (b, z), (d, h), (c, h)]))
        for u, z, h in ((-1.86, 4.68, .51), (-1.55, 4.78, .38),
                        (1.55, 4.69, .49), (1.85, 4.63, .60)):
            rectangles.append((9, '#6a5643', u - .024, u + .024, z, z + .27 * h))
            shapes.append((10, '#395e52', [(u - .25*h, z + .24*h), (u + .23*h, z + .24*h),
                                          (u + .12*h, z + .61*h), (u - .12*h, z + .61*h)]))
            shapes.append((10, '#4b7160', [(u - .12*h, z + .61*h), (u + .12*h, z + .61*h),
                                          (u + .025*h, z + h), (u - .035*h, z + h)]))
        for a, b, z, h in ((-1.99, -1.93, 6.40, 6.67), (-1.99, -1.68, 6.34, 6.40),
                           (-1.74, -1.68, 6.40, 6.67), (-1.74, -1.68, 6.21, 6.34),
                           (-1.58, -1.25, 6.61, 6.67)):
            rectangles.append((10, '#374f49', a, b, z, h))
        for a, b, z, h in ((-1.50, -1.43, 6.21, 6.41), (-1.40, -1.33, 6.41, 6.61)):
            shapes.append((10, '#374f49', [(a, z), (b, z), (b + .10, h), (a + .10, h)]))
        for depth, color, a, b, z, h in rectangles:
            shapes.append((depth, color, [(a, z), (b, z), (b, h), (a, h)]))
        for depth, color, outline in shapes:
            x = side * (4.2 + (10 - depth) * .001)
            m.poly([(x, 16.925 - side * u, z) for u, z in outline], 'paint', color)


def coffee(m):
    walnut, dark = '#73513b', '#42352e'
    steel, chrome = '#a6afb1', '#c4cdd0'
    m.box(-10.86, -10.12, 15.44, 18.76, 0, .105, 'paint', dark, 'du')
    m.box(-10.87, -10.055, 15.42, 18.78, .105, .895, 'grain', walnut, 'u')
    for lo, hi in ((15.44, 16.55), (16.564, 17.45), (17.464, 18.76)):
        m.box(-10.055, -10.015, lo, hi, .132, .873, 'grain', '#805c44', 'l')
        m.box(-10.019, -9.988, hi-.24, hi-.055, .805, .828, 'metal', dark, 'l')

    # Worktop with a flush rim and a tapered stainless bowl.
    m.box(-10.88, -9.96, 15.4, 18.8, .895, .94, 'concrete', '#d1c5af', 'du')
    rings = []
    for a, b, c, d, z in ((-10.88, -9.96, 15.4, 18.8, .94),
                          (-10.69, -10.09, 17.69, 18.48, .94),
                          (-10.66, -10.12, 17.72, 18.45, .935),
                          (-10.61, -10.17, 17.78, 18.39, .76)):
        rings.append([(a,c,z), (b,c,z), (b,d,z), (a,d,z)])
    for outer, inner, slot, color in zip(rings, rings[1:],
            ('concrete', 'chrome', 'metal'), ('#d1c5af', chrome, steel)):
        for i in range(4):
            j = (i+1) % 4
            m.poly([outer[i], outer[j], inner[j], inner[i]], slot, color)
    m.poly(rings[-1], 'metal', steel)
    m.poly([(-10.42+.035*math.cos(i*math.tau/6), 18.08+.035*math.sin(i*math.tau/6), .761)
            for i in range(6)], 'metal', '#555f61')
    m.pipe([(-10.768, 18.08, .938), (-10.768, 18.08, 1.195),
            (-10.555, 18.08, 1.195), (-10.521, 18.08, 1.131)], .016, 5, 'chrome', chrome)
    # Tiled splashback and a shallow wall cabinet.
    m.box(-10.88, -10.848, 15.4, 18.8, .94, 1.63, 'paint', '#79837a', 'ldu')
    for row in range(2):
        z = .943 + .342*row
        for col in range(5):
            y = 15.404 + .678*col
            tint = ('#a5b7ac', '#adbbb0', '#9daf9f')[(col+2*row) % 3]
            m.poly([(-10.845,y,z), (-10.845,y+.672,z),
                    (-10.845,y+.672,z+.337), (-10.845,y,z+.337)], 'tile', tint)
    m.box(-10.88, -10.525, 16.83, 18.76, 1.63, 2.5, 'grain', walnut, 'l')
    for lo, hi, pull in ((16.855, 17.786, 17.72), (17.8, 18.735, 17.866)):
        m.box(-10.525, -10.491, lo, hi, 1.655, 2.477, 'paint', '#8b9e91', 'l')
        m.box(-10.495, -10.46, pull-.012, pull+.012, 1.735, 1.845, 'metal', dark, 'l')

    # Urn pedestal, spun vessel, stepped lid and dispensing tap.
    center = (-10.394, 16.18)
    m.lathe([(.175, .94), (.175, 1.015)], 8, center, 'paint', dark)
    m.lathe([(.175, 1.015), (.209, 1.065), (.209, 1.485)], 8, center, 'metal', steel)
    m.lathe([(.209, 1.485), (.153, 1.542), (0, 1.542)],
            8, center, 'chrome', chrome)
    m.box(-10.435, -10.353, 16.157, 16.203, 1.538, 1.576, 'paint', dark, 'd')
    m.tube((-10.202, 16.18, 1.147), (-10.12, 16.18, 1.147), .022,
           n=4, color=chrome, caps='b')


def archive(m):
    # Three pairs of steel posts carry the oak decks across two bays.
    for x0, x1 in ((9.94, 10.008), (10.812, 10.88)):
        for y0, y1 in ((15.4, 15.478), (17.061, 17.139), (18.722, 18.8)):
            m.box(x0, x1, y0, y1, 0, 2.55, 'paint', '#49554e')
    for top in (0.20, 0.68, 1.19, 1.76, 2.29):
        m.box(9.975, 10.846, 15.432, 18.768, top - 0.045, top,
              'grain', '#775638')

    # Kraft-wrapped files with cloth ties across the stack.
    for x, y, z, width, height, paper in (
        (10.12, 15.65, 0.20, 0.65, 0.18, '#a68d66'),
        (10.20, 17.51, 0.68, 0.71, 0.21, '#b59a72'),
        (10.17, 17.37, 1.19, 0.58, 0.14, '#c0aa85'),
        (10.10, 16.03, 1.76, 0.61, 0.16, '#a99576'),
    ):
        m.box(x, x + 0.49, y, y + width, z - 0.002, z + height,
              'paint', paper)
        tie = y + width * 0.46
        m.box(x - 0.004, x + 0.494, tie, tie + 0.034,
              z + 0.004, z + height + 0.005, 'weave', '#5a5140')

    # Ledger and a counterweighted reading lamp on the working deck.
    m.box(10.036, 10.335, 16.23, 16.64, 1.188, 1.222, 'paint', '#733f35')
    m.box(10.50, 10.77, 15.82, 16.12, 1.187, 1.227, 'metal', '#454039')
    m.box(10.616, 10.650, 15.949, 15.991, 1.224, 1.567, 'metal', '#a18150')
    m.box(10.241, 10.646, 15.952, 15.987, 1.537, 1.573, 'metal', '#a18150')
    m.box(10.238, 10.282, 15.947, 15.993, 1.498, 1.550, 'metal', '#65513b')

    # Enamel shade with a rolled rim and a warm underside diffuser.
    ring = [(math.cos(i * math.tau / 6), math.sin(i * math.tau / 6))
            for i in range(6)]
    lower, rim, upper = [
        [(10.26 + r * x, 15.97 + r * y, z) for x, y in ring]
        for r, z in ((0.136, 1.385), (0.145, 1.403), (0.049, 1.509))
    ]
    for bottom, top, slot, color in (
        (lower, rim, 'metal', '#81704e'),
        (rim, upper, 'gloss', '#2c5749'),
    ):
        for i in range(6):
            j = (i + 1) % 6
            m.poly([bottom[i], bottom[j], top[j], top[i]], slot, color)
    m.poly(upper, 'gloss', '#2c5749')
    m.poly(lower[::-1], 'glow', '#ffe0a5')


def boardroom(m):
    wood, edge, cloth = "#694739", "#50332a", "#3f554b"
    rings = []
    for rx, ry, z in ((.505, 1.062, 4.66), (.555, 1.112, 4.696),
                      (.543, 1.100, 4.713)):
        rings.append([(-6.5 + rx * math.cos(a), 16.875 + ry * math.sin(a), z)
                      for a in (math.tau * i / 16 for i in range(16))])
    m.poly(rings[0][::-1], "grain", edge)
    for low, high, color in zip(rings, rings[1:], (edge, wood)):
        for i in range(16):
            j = (i + 1) % 16
            m.poly([low[i], low[j], high[j], high[i]], "grain", color)
    m.poly(rings[-1], "grain", wood,
           uv=[(y / .65, x / .65) for x, y, z in rings[-1]])

    for y in (16.36, 17.39):
        m.box(-6.85, -6.15, y-.155, y+.155, 3.947, 4.003, "grain", edge)
        m.box(-6.65, -6.35, y-.105, y+.105, 4.001, 4.619, "grain", wood, "du")
        m.box(-6.72, -6.28, y-.135, y+.135, 4.617, 4.662, "grain", edge, "u")

    chair = Mesh()
    chair.box(-.238, .238, -.235, .224, .418, .479, "weave", cloth)
    for x in (-.198, .198):
        for y, top in ((-.188, .423), (.198, .875)):
            chair.box(x-.021, x+.021, y-.021, y+.021, 0, top, "grain", edge, "du")
    back = Mesh()
    back.box(-.233, .233, -.032, .031, 0, .330, "weave", cloth)
    chair.add(back, (0, .171, .635), tilt=-8)
    for x, yaw in ((-7.45, 90), (-5.55, -90)):
        for y in (16.375, 17.375):
            m.add(chair, (x, y, 3.947), yaw)

    for x, y, angle in ((-6.27, 16.42, -81), (-6.73, 17.38, 94),
                        (-6.48, 17.66, 9)):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        for u, v, w, h, z, color in (
            (.014, -.013, .204, .278, 4.714, "#c9c2af"),
            (0, 0, .204, .278, 4.715, "#f4eedf"),
            (-.023, .087, .112, .008, 4.716, "#676c65"),
            (-.009, .059, .140, .004, 4.716, "#94958a"),
        ):
            px, py = x + c*u - s*v, y + s*u + c*v
            m.flat(px-w/2, px+w/2, py-h/2, py+h/2, z, "paint", color, turn=angle)


def studio(m):
    # Cabinet pedestals, cable chase, and walnut worktop.
    m.box(4.5, 5.8, 15, 18.7, 4.642, 4.717, "grain", "#805943")
    m.box(4.53, 4.62, 15.13, 18.57, 4.558, 4.656, "paint", "#302a28")
    m.box(5.644, 5.737, 15.56, 18.14, 4.177, 4.3, "metal", "#343a40")
    for y in (15.14, 17.94):
        m.box(4.656, 5.71, y, y + .62, 3.947, 4.651, "paint", "#2e343a")
        m.box(4.625, 4.672, y + .035, y + .585, 4.254, 4.547, "grain", "#6c4b39")

    # Monitor stands, bezels, and emissive display surfaces face the operator at -X.
    for y, tint in ((16.31, "#173432"), (17.41, "#242b36")):
        m.box(5.298, 5.722, y - .22, y + .22, 4.708, 4.752, "metal", "#30363d", skip="d")
        m.box(5.558, 5.649, y - .058, y + .058, 4.742, 5.115, "metal", "#404952", skip="d")
        m.box(5.375, 5.673, y - .49, y + .49, 4.986, 5.55, "paint", "#232a30")
        m.box(5.358, 5.382, y - .448, y + .448, 5.045, 5.511, "glow", tint, skip="r")
    for y0, y1, z0, z1 in ((15.96, 16.17, 5.24, 5.36),
                           (16.17, 16.36, 5.36, 5.17), (16.36, 16.68, 5.17, 5.31)):
        m.poly([(5.356, y0, z0), (5.356, y0, z0 + .014),
                (5.356, y1, z1 + .014), (5.356, y1, z1)], "glow", "#67deba")
    for y, height, tint in ((17.15, .18, "#6bdcaa"), (17.34, .28, "#6bdcaa"), (17.53, .35, "#f2b25f")):
        m.poly([(5.356, y, 5.105), (5.356, y, 5.105 + height),
                (5.356, y + .105, 5.105 + height), (5.356, y + .105, 5.105)], "glow", tint)

    # Sloped console chassis with four fader channels and three rotary pots.
    def deck(x):
        return 4.75 + .245 * (x - 4.61)

    outline = [(4.61, 16.24), (5.18, 16.24), (5.18, 17.52), (4.61, 17.52)]
    lower = [(x, y, 4.712) for x, y in outline]
    upper = [(x, y, deck(x)) for x, y in outline]
    m.poly(lower[::-1], "paint", "#242930")
    m.poly(upper, "paint", "#3a4349")
    for i in range(4):
        j = (i + 1) % 4
        m.poly([lower[i], lower[j], upper[j], upper[i]], "paint", "#242930")
    for y, x in ((16.46, 4.82), (16.73, 4.75), (17.0, 4.88), (17.27, 4.79)):
        m.poly([(a, b, deck(a) + .001) for a, b in
                ((4.69, y - .009), (4.96, y - .009), (4.96, y + .009), (4.69, y + .009))],
               "paint", "#101519")
        m.box(x - .028, x + .028, y - .048, y + .048,
              deck(x - .028) - .002, deck(x + .028) + .017, "metal", "#b0bac0")
    for y, tint in ((16.54, "#1d252b"), (16.88, "#1d252b"), (17.22, "#9b5940")):
        m.tube((5.068, y, deck(5.068) - .012), (5.068, y, deck(5.068) + .035),
               .036, .029, n=6, slot="paint", color=tint, caps="b")
    m.box(5.148, 5.176, 16.32, 17.44, 4.875, 4.954, "gloss", "#1d252c", skip="d")
    m.poly([(5.147, y, z) for y, z in ((16.4, 4.911), (16.4, 4.927),
           (17.0, 4.927), (17.0, 4.911))], "glow", "#e8a759")
    m.box(4.8, 5.15, 15.31, 15.79, 4.707, 4.804, "metal", "#414750", skip="d")
    m.flat(4.825, 4.861, 15.36, 15.49, 4.805, "glow", "#76c897")


def carpets(m):
    for sign in (-1, 1):
        def face(points, color):
            if sign < 0:
                points = points[::-1]
            m.poly([(sign * x, y, .012) for x, y in points], "weave", color,
                   uv=[(x / .6, y / .6) for x, y in points])

        def frame(inset):
            return ((.97 + inset, 2.02 + inset), (4.08 - inset, 2.02 + inset),
                    (4.08 - inset, 6.68 - inset), (.97 + inset, 6.68 - inset))

        outline = frame(0)
        for inset, color in ((.075, "#24213d"), (.115, "#c69a52"),
                             (.295, "#532747"), (.333, "#a97d47")):
            inner = frame(inset)
            for i, a in enumerate(outline):
                j = (i + 1) % 4
                b, c, d = outline[j], inner[j], inner[i]
                if i == 0 and inset == .075:
                    split = ((a[0] + b[0]) / 2, a[1])
                    for points in ((a, split, d), (split, c, d), (split, b, c)):
                        face(points, color)
                else:
                    face((a, b, c, d), color)
            outline = inner

        (left, start), _, (right, end), _ = outline
        rows = (start, 3.65, 5.05, end)
        x = (left + right) / 2
        for row, (low, high) in enumerate(zip(rows, rows[1:])):
            y = (low + high) / 2
            south, east, north, west = (x, low), (right, y), (x, high), (left, y)
            for points in ((west, (left, low), south), (south, (right, low), east),
                           (east, (right, high), north), (north, (left, high), west)):
                face(points, "#174449")
            half = (right - x) * (1 - .30 / (y - low))
            sw, se = (x - half, y - .30), (x + half, y - .30)
            nw, ne = (x - half, y + .30), (x + half, y + .30)
            face((south, se, sw), "#752b50")
            face((nw, ne, north), "#752b50")
            if row == 1:
                for points in ((sw, se, (x, y)), (se, east, (x, y)),
                               ((x, y), east, ne), ((x, y), ne, nw),
                               (west, (x, y), nw), (sw, (x, y), west)):
                    face(points, "#cd9f5b" if points[0] in (sw, (x, y)) else "#e1bb75")
            else:
                face((sw, se, east, west), "#355b76")
                face((west, east, ne, nw), "#3c7672")


def foliage(m):
    # Faceted brass shell, beveled mouth, and recessed soil.
    rings = [
        [(r * math.cos(a), r * math.sin(a), z)
         for a in (math.tau * i / 6 for i in range(6))]
        for r, z in ((.206, 0), (.243, .432), (.253, .454), (.222, .420))
    ]
    for lower, upper, brass in zip(rings, rings[1:], ("#a77b43", "#cfa76a", "#795330")):
        for i in range(6):
            j = (i + 1) % 6
            m.poly([lower[i], lower[j], upper[j], upper[i]], "metal", brass)
    m.poly(rings[0][::-1], "metal", "#745334")
    for i in range(6):
        m.poly([(0, 0, .425), rings[-1][i], rings[-1][(i + 1) % 6]],
               "paint", ("#322b22", "#3b3126")[i % 2])

    # Azimuth, hub radius and height, then blade run, rise, width, and tips.
    for yaw, hub, z, run, rise, width, tips in (
        (18, .098, 1.36, .16, .44, .29, 5),
        (79, .190, 1.13, .36, .26, .34, 5),
        (148, .168, 1.25, .33, .34, .32, 6),
        (223, .188, 1.04, .35, .20, .35, 5),
        (296, .161, 1.21, .34, .30, .33, 5),
    ):
        a = math.radians(yaw)
        c, s = math.cos(a), math.sin(a)
        top = (hub * c, hub * s, z)
        bottom = (top[0], top[1], z - .017)
        inset = .018
        end = ((hub + inset) * c, (hub + inset) * s, z + inset * rise / run - .009)
        m.tube((.055 * c, .055 * s, .408), end, .015, .004, n=3,
               slot="paint", color="#425139", caps="")
        outline = []
        for i in range(2 * tips - 1):
            spread = i / (tips - 1) - 1
            angle = 1.17 * spread
            cleft = i % 2
            length = (1 - .19 * spread**2 + .022 * spread) * (.73 if cleft else 1)
            radial = length * math.cos(angle)
            side = width * length * math.sin(angle)
            reach = hub + run * radial
            outline.append((reach * c - side * s, reach * s + side * c,
                            z + rise * radial - .027 * cleft))
        for i, (left, right) in enumerate(zip(outline, outline[1:])):
            m.poly([top, left, right], "paint", ("#214933", "#305b3d")[i % 2])
            m.poly([bottom, right, left], "paint", ("#172f24", "#234332")[i % 2])
        m.poly([bottom, outline[0], top], "paint", "#244533")
        m.poly([top, outline[-1], bottom], "paint", "#244533")


def letter(m):
    # Folded paper, with the rounded spine toward +Y.
    paper = Mesh()
    profile = [(-.061, 0), (.060, 0), (.064, .002),
               (.060, .004), (-.060, .003)]
    edge_colors = ("#ded6c0", "#ece2cb", "#f1e8d3", "#fbf4e3", "#c9bda5")
    left = [(-.088, y, z) for y, z in profile]
    right = [(.088, y, z) for y, z in profile]
    for i, color in enumerate(edge_colors):
        j = (i + 1) % len(profile)
        paper.poly([left[i], left[j], right[j], right[i]], "paint", color)
    paper.poly(left[::-1], "paint", "#ddd2ba")
    paper.poly(right, "paint", "#ddd2ba")

    # Masthead, issue panel and three blocks of print.
    for x0, x1, y0, y1, color in (
        (-.075, .040, .030, .047, "#254549"),
        (.047, .075, .030, .047, "#9c493b"),
        (-.075, -.032, -.036, .014, "#9e9988"),
        (-.022, .021, -.024, .014, "#b4aa96"),
        (.031, .075, -.032, .014, "#a7a08d"),
    ):
        corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        paper.poly([(x, y, .00315 + (y + .060) / 120)
                    for x, y in corners], "paint", color)
    m.add(paper, (-.028, .021, 0), yaw=-9)

    # Hexagonal lacquered pencil, exposed cedar, and graphite point.
    pencil = Mesh()
    radius = .0042
    half_height = radius * math.sqrt(3) / 2
    section = [(radius, 0), (radius / 2, half_height),
               (-radius / 2, half_height), (-radius, 0),
               (-radius / 2, -half_height), (radius / 2, -half_height)]
    rear, shoulder, lead = [
        [(x, y * scale, half_height + z * scale) for y, z in section]
        for x, scale in ((-.085, 1), (.068, 1), (.083, .22))
    ]
    pencil.poly(rear[::-1], "paint", "#be9360")
    for i in range(6):
        j = (i + 1) % 6
        pencil.poly([rear[i], rear[j], shoulder[j], shoulder[i]],
                    "paint", "#d6a03a")
        pencil.poly([shoulder[i], shoulder[j], lead[j], lead[i]],
                    "paint", "#dfb982")
        pencil.poly([lead[i], lead[j], (.087, 0, half_height)],
                    "paint", "#353332")
    m.add(pencil, (.041, -.085, 0), yaw=12)


def planting(m):
    """Three cast-concrete troughs with recessed soil and folded sedge blades."""
    def ring(left, right, inset, z):
        x0, x1 = left + inset, right - inset
        y0, y1 = 1.04 + inset, 1.48 - inset
        return ((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))

    wall = ("#a19d8b", "#a9a595", "#aaa595", "#9b9787")
    greens = (("#60734b", "#829463"), ("#536a52", "#74896a"),
              ("#788350", "#9aa36b"), ("#49604b", "#667c5d"))
    for bay, (left, right) in enumerate(((-3, -1.02), (-.99, .99), (1.02, 3))):
        m.box(left + .026, right - .026, 1.066, 1.454, 3.947, 3.998,
              "concrete", "#807c6e")
        foot = ring(left, right, .038, 3.998)
        lip = ring(left, right, 0, 4.245)
        throat = ring(left, right, .047, 4.237)
        bed = ring(left, right, .054, 4.189)
        for i in range(4):
            j = (i + 1) % 4
            m.poly((foot[i], foot[j], lip[j], lip[i]), "concrete", wall[i])
            m.poly((lip[i], lip[j], throat[j], throat[i]), "concrete", "#c3beaa")
            m.poly((throat[i], throat[j], bed[j], bed[i]), "concrete", "#918a77")
        m.poly(bed, "concrete", "#493b2c")

        for tuft, offset in enumerate((.32, .95, 1.61)):
            x = left + offset + .035 * (bay - 1)
            y = 1.26 + .027 * (tuft - 1)
            root = (x, y, 4.187)
            blades = ((.30, .13, 4.44, .031), (.14, .10, 4.62, .025),
                      (.25, .14, 4.50, .028))
            if (bay, tuft) in ((0, 1), (2, 0)):
                blades += ((.09, .064, 4.70 if bay == 0 else 4.66, .021),)
            for k, (reach, depth, height, width) in enumerate(blades):
                angle = .52 + .72 * bay + .93 * tuft + 2.25 * k
                dx, dy = reach * math.cos(angle), depth * math.sin(angle)
                length = math.hypot(dx, dy)
                wx, wy = -width * dy / length, width * dx / length
                cx, cy = x + .43 * dx, y + .43 * dy
                z = 4.189 + .69 * (height - 4.189)
                ridge = (cx, cy, z + .019)
                left_edge = (cx + wx, cy + wy, z)
                right_edge = (cx - wx, cy - wy, z + .006)
                tip = (x + dx, y + dy, height)
                dark, light = greens[(bay + tuft + k) % len(greens)]
                m.poly((root, ridge, left_edge), "paint", light)
                m.poly((left_edge, ridge, tip), "paint", light)
                m.poly((root, right_edge, ridge), "paint", dark)
                m.poly((ridge, right_edge, tip), "paint", dark)


def runner(m):
    color = "#286663"
    lift = 0.004
    weave_repeat = 0.6

    for x0, x1 in ((-6.07, -4.93), (4.93, 6.07)):
        u = (x1 - x0) / weave_repeat
        distance = 0.0
        for i in range(22):
            y0 = (1500 + 300 * i) / 1000
            y1 = (1800 + 300 * i) / 1000
            z0 = i * 3.947 / 22 + lift if i else 0.0
            z1 = (i + 1) * 3.947 / 22 + lift

            foot = distance / weave_repeat
            nose = (distance + z1 - z0) / weave_repeat
            distance += z1 - z0 + y1 - y0
            heel = distance / weave_repeat

            m.poly([(x0, y0, z0), (x1, y0, z0),
                    (x1, y0, z1), (x0, y0, z1)],
                   "weave", color, uv=[(0, foot), (u, foot), (u, nose), (0, nose)])
            m.poly([(x0, y0, z1), (x1, y0, z1),
                    (x1, y1, z1), (x0, y1, z1)],
                   "weave", color, uv=[(0, nose), (u, nose), (u, heel), (0, heel)])


def balcony(m):
    def loop(x0, x1, y0, y1, z):
        return [(x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z)]

    def surround(outer, inner, slot, color):
        for i in range(4):
            j = (i + 1) % 4
            m.poly([outer[i], outer[j], inner[j], inner[i]], slot, color)

    x0, x1 = -8.50, 8.50
    y0, y1 = 1.05, 3.32
    bay_left, bay_right = -8.31, 8.31
    bay_front, bay_back = 1.385, 2.985
    face_z = 3.563
    frame = '#173b3e'

    # Folded perimeter and a backer set below the mounting plane.
    m.box(x0, x1, y0, y1, face_z, 3.625, 'paint', '#142d30', skip='du')
    m.flat(x0, x1, y0, y1, 3.621, 'paint', '#142d30')
    for a, b, color in ((y0, 1.115, '#254d4f'), (1.115, bay_front, frame),
                        (bay_back, 3.255, frame), (3.255, y1, '#254d4f')):
        m.poly(loop(x0, x1, a, b, face_z), 'paint', color)
    for a, b in ((x0, bay_left), (bay_right, x1)):
        m.poly(loop(a, b, bay_front, bay_back, face_z), 'paint', frame)

    # Each bay has a flat flange, a sloped reveal, and an inset pan.
    edges = [bay_left + n * (bay_right - bay_left) / 6 for n in range(6)]
    edges.append(bay_right)
    for a, b in zip(edges, edges[1:]):
        flange = loop(a, b, bay_front, bay_back, face_z)
        rim = loop(a + .047, b - .047, bay_front + .052, bay_back - .052, face_z)
        pan = loop(a + .103, b - .103, bay_front + .112, bay_back - .112, 3.608)
        surround(flange, rim, 'paint', frame)
        surround(rim, pan, 'paint', '#2e5557')
        m.poly(pan, 'paint', '#204246')

    # Tapered metal channels end short of the perimeter.
    for y in (1.225, 3.145):
        mount = loop(-8.25, 8.25, y - .034, y + .034, face_z)
        lens = loop(-8.225, 8.225, y - .022, y + .022, 3.54)
        surround(mount, lens, 'metal', '#254245')
        m.poly(lens, 'glow', '#ffe8bd')


def clutter(m):
    # Enamel tray with a low front and a raised rear pen rest.
    plan = [(-.089, -.072), (.089, -.072), (.089, .072), (-.089, .072)]
    well = [(-.079, -.062), (.079, -.062), (.079, .062), (-.079, .062)]
    rim_z = (.036, .036, .114, .114)
    base = [(x, y, 0) for x, y in plan]
    outer = [(x, y, z) for (x, y), z in zip(plan, rim_z)]
    inner = [(x, y, z) for (x, y), z in zip(well, rim_z)]
    floor = [(x, y, .012) for x, y in well]
    m.poly(base[::-1], 'paint', '#263e39')
    m.poly(floor, 'paint', '#35514a')
    for i in range(4):
        j = (i + 1) % 4
        m.poly([base[i], base[j], outer[j], outer[i]], 'paint', '#40675d')
        m.poly([outer[i], outer[j], inner[j], inner[i]], 'gloss', '#587c6e')
        m.poly([inner[i], inner[j], floor[j], floor[i]], 'paint', '#36594f')

    # The pentagonal barrels bear on the floor and the rear inner lip.
    angles = [math.tau * i / 5 for i in range(5)]
    for x, top, lean, radius, ink in (
        (-.055, .179, .34, .0055, '#273c57'),
        (-.032, .160, .46, .0048, '#783e35'),
    ):
        vertical = 1 / math.hypot(1, lean)
        depth = lean * vertical
        y = .062 - radius * vertical - lean * (.114 - .012)
        z = .012 + radius * depth
        rise = top - z - radius * depth * math.cos(math.pi / 5)
        heel = [(x - radius * math.sin(a), y + radius * vertical * math.cos(a),
                 z - radius * depth * math.cos(a)) for a in angles]
        crown = [(px, py + lean * rise, pz + rise) for px, py, pz in heel]
        m.poly(heel[::-1], 'paint', '#343434')
        m.poly(crown, 'metal', '#aaa39b')
        for i in range(5):
            j = (i + 1) % 5
            m.poly([heel[i], heel[j], crown[j], crown[i]], 'gloss', ink)

    # Two separate receipts crease over the front edge.
    for left, right, start, end, height, paper in (
        (-.013, .036, .028, -.083, .048, '#eee7d4'),
        (.043, .074, .009, -.077, .058, '#ded5bf'),
    ):
        folded = [(start, .012), (-.062, .036), (end, height)]
        for (y0, z0), (y1, z1) in zip(folded, folded[1:]):
            m.poly([(right, y0, z0), (left, y0, z0),
                    (left, y1, z1), (right, y1, z1)], 'paint', paper)


def frames(m):
    brass, brass_edge = '#d9ae63', '#b18442'
    arrow = [(-.020, -.073), (.020, -.073), (.020, .013),
             (.057, .013), (0, .082), (-.057, .013), (-.020, .013)]
    for x in (-4.59, 4.59):
        z = 1.25 - .13 * math.sin(math.tau / 5)

        def ring(y, radius):
            return [(x + radius * math.cos(a), y, z + radius * math.sin(a))
                    for a in (math.tau * i / 10 for i in range(10))]

        def band(front, back, slot, color, smooth=False):
            for i in range(len(front)):
                j = (i + 1) % len(front)
                m.poly([front[i], back[i], back[j], front[j]], slot, color, smooth)

        # Enamel face in a tapered, spun-brass casing.
        front, back = ring(1.357, .121), ring(1.384, .13)
        m.poly(front, 'gloss', '#126664')
        band(front, back, 'metal', '#a97d45', True)
        m.poly(back[::-1], 'metal', '#775736')

        # Raised brass casting with its rear seated inside the enamel.
        face = [(x + u, 1.35, z + v) for u, v in arrow]
        seat = [(x + u * 1.05, 1.359, z + v * 1.05) for u, v in arrow]
        m.poly(face, 'chrome', brass)
        band(face, seat, 'metal', brass_edge)
        m.poly(seat[::-1], 'metal', brass_edge)

        # Concealed ends of the triangular bracket seat in the casing and newel.
        mount = [(-.024, -.024), (.024, -.024), (0, .026)]
        band([(x + u, 1.380, z + v) for u, v in mount],
             [(x + u, 1.500, z + v) for u, v in mount],
             'metal', '#775736')


def backs(m):
    for side in (-1, 1):
        x0, x1 = (4.2, 10.98) if side > 0 else (-10.98, -4.2)
        m.box(x0, x1, 19.488, 19.54, 3.947, 7.1, "paint", "#153436")

        # Enamel panels sit proud of the backing, with a recessed horizontal joint.
        for z0, z1, color in ((4.07, 4.94, "#193e40"), (4.98, 6.98, "#1d4547")):
            m.box(x0 + 0.27, x1 - 0.27, 19.468, 19.498, z0, z1, "paint", color)

        # Taper the brass faces so both vertical edges catch the light.
        for x in (x0 + 0.17, x1 - 0.17):
            profile = [
                (x - 0.026, 19.44), (x + 0.026, 19.44),
                (x + 0.045, 19.505), (x - 0.045, 19.505),
            ]
            m.prism(profile, 4.07, 6.98, "metal", "#bb9152")


def indicators(m):
    def face(x, y0, y1, z0, z1, slot, color):
        m.poly([(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)],
               slot, color)

    m.box(10.949, 10.99, 15.65, 18.85, 5.2, 6.25, 'paint', '#303737', skip='r')
    face(10.947, 15.81, 18.69, 6.145, 6.166, 'metal', '#b29564')

    heights = (5.80, 5.96, 5.73, 5.54, 5.65, 5.87)
    for i, z in enumerate(heights):
        y = 15.94 + 0.40 * i
        m.box(10.919, 10.953, y - 0.041, y + 0.041, 5.34, 6.08,
              'metal', '#171d20', skip='r')
        m.box(10.842, 10.925, y - 0.105, y + 0.105, z - 0.052, z + 0.052,
              'paint', '#c7c4b8', skip='r')
        face(10.84, y - 0.082, y + 0.082, z - 0.007, z + 0.007,
             'paint', '#4a504f')

    y = 18.48
    for z0, angle in ((5.42, 0.43), (5.76, -0.24)):
        m.box(10.895, 10.955, y - 0.24, y + 0.24, z0, z0 + 0.285,
              'metal', '#635b49', skip='r')
        face(10.893, y - 0.208, y + 0.208, z0 + 0.031, z0 + 0.254,
             'paint', '#dbc79c')
        pivot = z0 + 0.067
        x = 10.891
        m.poly([(x, y + 0.013, pivot), (x, y - 0.013, pivot),
                (x, y + 0.138 * math.sin(angle), pivot + 0.138 * math.cos(angle))],
               'paint', '#252727')
        for tick in (-0.69, 0.0, 0.69):
            dy, dz = math.sin(tick), math.cos(tick)
            tip_y, tip_z = y + 0.170 * dy, pivot + 0.170 * dz
            m.poly([(x, tip_y - 0.008 * dz, tip_z + 0.008 * dy),
                    (x, tip_y + 0.008 * dz, tip_z - 0.008 * dy),
                    (x, y + 0.148 * dy, pivot + 0.148 * dz)],
                   'paint', '#9b4937' if tick > 0 else '#514838')
