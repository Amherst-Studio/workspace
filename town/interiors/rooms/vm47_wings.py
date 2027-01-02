"""R03 stage in metres. X right, Y inward, Z up."""
import math
from lib import Mesh


def stairs(m):
    height = 3.947
    walnut, cheek = "#75472f", "#5b3929"
    oak, edge = "#d1ad78", "#bc9563"
    brass = "#b68d48"
    for left, right in ((-9., -6.35), (6.35, 9.)):
        for step in range(22):
            front = 7.25 + 0.30 * step
            back = 13.85 if step == 21 else 7.25 + 0.30 * (step + 1)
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
            m.poly([(b, 13.85, 0), (a, 13.85, 0),
                    (a, 13.85, height), (b, 13.85, height)], "grain", color)


def handrail(m):
    start, end = 7.25, 13.85
    rise = 3.947 / (end - start)
    brass, shoe, iron = "#b89455", "#493c33", "#302a27"
    angles = [math.tau * i / 10 for i in range(10)]
    stretch = math.sqrt(1 + rise * rise)

    for x in (-8.94, -6.41, 6.41, 8.94):
        outer = abs(x) > 7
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

        for y in (7.43, 10.55, 13.67):
            # The cast shoes follow the pitch and seat slightly into it.
            foot = [(.053, -.003), (.053, .021), (.028, .049)]
            if y == 10.55:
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


def runner(m):
    color = "#286663"
    lift = 0.004
    weave_repeat = 0.6

    for x0, x1 in ((-8.435, -6.915), (6.915, 8.435)):
        u = (x1 - x0) / weave_repeat
        distance = 0.0
        for i in range(22):
            y0 = (7250 + 300 * i) / 1000
            y1 = (7550 + 300 * i) / 1000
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
