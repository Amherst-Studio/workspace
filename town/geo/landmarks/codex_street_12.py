"""toa-9315 — stepped residential gables.

MEASURED
    Public building record, 16-point footprint and 9.4 m height.
    Two parallel laser-fitted gables with ridges at 9.46 and 6.82 m.
    Roof axis (-0.0522, 0.9986). Raw scan returns show a central
    ridge around 8 m high between the fitted northern and southern gables.

FOUND
    Public records and supplied MassGIS 2023 aerial.
    Residential condominium, 1985.

INFERRED
    Simplified central slopes, gray asphalt roof and two-storey northern mass.
    Adjacent roof slopes continue over the small footprint projections.

MADE UP
    Exterior siding, trim, openings, entrance positions, lamps and
    foundation finish. No independently verified facade photographs.

LOOKS UNPROVEN.
"""

import math
from mesh import Mesh

NAME = "codex_stepped_gables_9315"
IDS = ["toa-9315"]

ANGLE = math.atan2(0.0522, 0.9986)
C = math.cos(ANGLE)
S = math.sin(ANGLE)

RIDGE_U = -0.13
# Raw returns show a shorter central ridge between the two recorded gables.
LOW_END = -3.08
HIGH_START = 1.47
MIDDLE = (8.02, 0.49)
HIGH = (9.46, math.tan(math.radians(36.8)))
LOW = (6.82, math.tan(math.radians(36.7)))

SIDING = "#a39f90"
SIDING_SHADE = "#999788"
TRIM = "#d4d0c2"
FASCIA = "#bcb9ae"
BASE = "#85837c"
ROOF = "#56595a"
ROOF_EDGE = "#45494a"
GLASS = "#465860"
DOOR = "#465953"
METAL = "#777c79"

EPS = 1e-7
ROOF_DEPTH = 0.135


def roof_at(v):
    return HIGH if v > HIGH_START else LOW if v < LOW_END else MIDDLE


def aligned(x, y):
    """Record XY to roof-aligned UV."""
    return C * x + S * y, -S * x + C * y


def height(u, roof):
    ridge, slope = roof
    return ridge - slope * abs(u - RIDGE_U)


def clean(poly):
    result = []
    for p in poly:
        if not result or math.dist(result[-1], p) > EPS:
            result.append(p)
    if len(result) > 1 and math.dist(result[0], result[-1]) < EPS:
        result.pop()
    return result


def clip(poly, axis, value, positive):
    """Clip this footprint against one axis-aligned half-plane."""
    if not poly:
        return []

    def distance(p):
        d = p[axis] - value
        return d if positive else -d

    out = []
    a = poly[-1]
    da = distance(a)
    for b in poly:
        db = distance(b)
        if (da >= -EPS) != (db >= -EPS):
            t = da / (da - db)
            out.append((
                a[0] + t * (b[0] - a[0]),
                a[1] + t * (b[1] - a[1]),
            ))
        if db >= -EPS:
            out.append(b)
        a, da = b, db
    return clean(out)


def split_edge(a, b):
    """Divide walls at the roof step and ridge, preserving the ring."""
    times = [0.0, 1.0]
    for axis, value in ((0, RIDGE_U), (1, LOW_END), (1, HIGH_START)):
        delta = b[axis] - a[axis]
        if abs(delta) > EPS:
            t = (value - a[axis]) / delta
            if EPS < t < 1.0 - EPS:
                times.append(t)
    times = sorted(set(times))
    return [
        (
            a[0] + t * (b[0] - a[0]),
            a[1] + t * (b[1] - a[1]),
        )
        for t in times
    ]


def build(b, lod, m, pieces):
    if b["id"] not in IDS or b.get("protected"):
        raise ValueError("Unexpected or protected building")

    ring = [aligned(x, y) for x, y in b["ring"]]
    if len(ring) != 16:
        raise ValueError("Expected the surveyed 16-corner footprint")

    shell = Mesh("stepped_gables")
    near = lod == 0

    # Roof surfaces are clipped to the actual surveyed perimeter.
    # The two fitted slopes meet at the same transverse coordinate.
    # No bounding-box roof is substituted for the surveyed outline.
    for section, roof in (
        (clip(ring, 1, HIGH_START, True), HIGH),
        (clip(clip(ring, 1, LOW_END, True), 1, HIGH_START, False), MIDDLE),
        (clip(ring, 1, LOW_END, False), LOW),
    ):
        for east in (False, True):
            face = clip(section, 0, RIDGE_U, east)
            if len(face) < 3:
                continue
            shell.poly(
                [(u, v, height(u, roof)) for u, v in face],
                "roof_asphalt", ROOF,
            )

    # Foundation, exterior walls and the exposed roof-edge depth.
    for i, a in enumerate(ring):
        b1 = ring[(i + 1) % len(ring)]
        pts = split_edge(a, b1)
        wall_color = SIDING_SHADE if i in (0, 4, 7, 11, 13) else SIDING

        for p, q in zip(pts, pts[1:]):
            u0, v0 = p
            u1, v1 = q
            roof = roof_at((v0 + v1) * 0.5)

            h0 = height(u0, roof)
            h1 = height(u1, roof)
            top0 = h0 - ROOF_DEPTH
            top1 = h1 - ROOF_DEPTH

            shell.poly([
                (u0, v0, -1.2),
                (u1, v1, -1.2),
                (u1, v1, 0.18),
                (u0, v0, 0.18),
            ], "concrete", BASE)

            shell.poly([
                (u0, v0, 0.18),
                (u1, v1, 0.18),
                (u1, v1, top1),
                (u0, v0, top0),
            ], "clapboard", wall_color)

            shell.poly([
                (u0, v0, top0),
                (u1, v1, top1),
                (u1, v1, h1),
                (u0, v0, h0),
            ], "paint", FASCIA)

    # Divide at both height changes and at the ridge. The northern
    # and middle profiles converge at the eaves.
    for v, lower, upper in ((LOW_END, LOW, MIDDLE), (HIGH_START, MIDDLE, HIGH)):
        xs = [RIDGE_U]
        for a, q in zip(ring, ring[1:] + ring[:1]):
            if (a[1] < v) != (q[1] < v):
                t = (v - a[1]) / (q[1] - a[1])
                xs.append(a[0] + t * (q[0] - a[0]))
        xs.sort()
        for left, right in zip(xs, xs[1:]):
            shell.poly([
                (left, v, height(left, lower)),
                (right, v, height(right, lower)),
                (right, v, height(right, upper)),
                (left, v, height(left, upper)),
            ], "clapboard", SIDING)

    # A narrow folded ridge covering, separately seated on each roof.
    if near:
        for roof, v0, v1 in (
            (HIGH, HIGH_START, 7.00),
            (MIDDLE, LOW_END, HIGH_START),
            (LOW, -7.79, LOW_END),
        ):
            ridge, slope = roof
            for side in (-1, 1):
                a = RIDGE_U
                q = RIDGE_U + side * 0.115
                z0 = ridge + 0.025
                z1 = ridge - slope * 0.115 + 0.015
                corners = [
                    (a, v0, z0),
                    (q, v0, z1),
                    (q, v1, z1),
                    (a, v1, z0),
                ]
                if side < 0:
                    corners.reverse()
                shell.poly(corners, "roof_asphalt", ROOF_EDGE)

    def wall_frame(edge):
        a = ring[edge]
        q = ring[(edge + 1) % len(ring)]
        dx, dy = q[0] - a[0], q[1] - a[1]
        length = math.hypot(dx, dy)
        return a, dx / length, dy / length, length, math.atan2(dy, dx)

    def point(edge, distance, outward=0.0):
        a, tx, ty, length, angle = wall_frame(edge)
        return (
            a[0] + tx * distance + ty * outward,
            a[1] + ty * distance - tx * outward,
        )

    def wall_box(edge, center, width, back, front, z0, z1, slot, color):
        """A box in wall coordinates, positive depth toward the exterior."""
        u, v = point(edge, center)
        yaw = wall_frame(edge)[4]
        if not near:
            # Only the outward panel survives at distance.
            panel = Mesh()
            panel.poly([(-width/2, -front, z0), (width/2, -front, z0),
                        (width/2, -front, z1), (-width/2, -front, z1)], slot, color)
            shell.add(panel, at=(u, v, 0), yaw=yaw)
            return
        part = Mesh()
        part.box(
            -width / 2, width / 2,
            -front, -back,
            z0, z1, slot, color, skip="b",
        )
        shell.add(part, at=(u, v, 0), yaw=yaw)

    def kit(edge, distance, z, name, sx=1.0, sz=1.0):
        if not near:
            return
        u, v = point(edge, distance, 0.006)
        yaw = wall_frame(edge)[4]
        pieces.append((
            name,
            C * u - S * v,
            S * u + C * v,
            z,
            ANGLE + yaw,
            sx,
            sz,
        ))

    def window(edge, distance, sill, kind="single", scale=1.0):
        options = {
            "single": ("win_dh_1x1", 0.92, 1.42),
            "pair": ("win_dh_pair", 1.85, 1.42),
            "slider": ("win_slider", 1.50, 1.05),
        }
        name, width, h = options[kind]
        width *= scale

        if near:
            kit(edge, distance, sill, name, scale, 1.0)
        else:
            wall_box(
                edge, distance, width + 0.14,
                0.008, 0.035, sill - 0.06, sill + h + 0.07,
                "paint", TRIM,
            )
            wall_box(
                edge, distance, width,
                0.036, 0.052, sill, sill + h,
                "glass", GLASS,
            )

    def entrance(edge, distance, glazed=False):
        kit(
            edge, distance, 0.085,
            "door_half_glass" if glazed else "door_panel",
            1.0, 2.10 / 2.05,
        )

        if not near:
            wall_box(
                edge, distance, 1.10, 0.01, 0.045,
                0.05, 2.30, "paint", TRIM,
            )
            wall_box(
                edge, distance, 0.91, 0.05, 0.07,
                0.085, 2.185, "paint", DOOR,
            )
            if glazed:
                wall_box(
                    edge, distance, 0.66, 0.075, 0.085,
                    1.05, 2.02, "glass", GLASS,
                )

        # Shallow concrete doorstep, with its top below the threshold.
        wall_box(
            edge, distance, 1.38, 0.0, 0.79,
            -0.28, 0.045, "concrete", "#a39f94",
        )

        if near:
            kit(edge, distance + 0.79, 1.61, "sconce")

    # East. The long recessed edge is the record's nominated front.
    # Main entrance is placed in the taller portion of that recess.
    entrance(6, 2.03)
    window(6, 4.73, 0.80, "pair")
    window(6, 2.03, 3.48)
    window(6, 4.73, 3.48, "pair")

    # East-facing projecting bays have lower eaves than the main wall.
    window(4, 1.78, 0.72, "slider", 0.88)
    window(8, 1.82, 0.78, "pair", 0.92)
    window(8, 1.82, 3.28, "slider", 0.90)

    # North gable, viewed from outside the back of the tall mass.
    window(9, 1.84, 0.83)
    window(9, 5.32, 0.78, "pair")
    window(9, 8.96, 0.83)
    window(9, 2.10, 3.52)
    window(9, 5.47, 3.52)
    window(9, 8.86, 3.52)

    # West. The projection and the two heights break up the long side.
    window(12, 1.46, 0.82, "pair", 0.87)
    window(12, 1.46, 3.24, "slider", 0.85)
    window(14, 1.24, 0.82)
    window(14, 3.82, 0.82)
    window(14, 1.24, 3.48)
    window(14, 3.82, 3.48)
    window(14, 7.27, 0.86, "slider")

    # South-facing low gable and the actual central footprint projection.
    entrance(1, 1.13, glazed=True)
    window(1, 2.91, 0.84, "single", 0.91)
    window(3, 1.94, 0.78, "pair", 0.93)
    window(15, 1.35, 0.82)

    if near:
        # Corner boards follow the true perimeter and terminate below
        # the relevant roof surface. Small return walls remain legible.
        for edge in range(len(ring)):
            a, tx, ty, length, yaw = wall_frame(edge)
            if length < 0.65:
                continue

            for d in (0.102, length - 0.102):
                u, v = point(edge, d)
                roof = roof_at(v)
                top = height(u, roof) - ROOF_DEPTH - 0.055
                wall_box(
                    edge, d, 0.098, 0.006, 0.036,
                    0.18, top, "paint", TRIM,
                )

        # Short drip edges over the two inferred entrances.
        for edge, d in ((6, 2.03), (1, 1.13)):
            wall_box(
                edge, d, 1.32, 0.012, 0.245,
                2.405, 2.465, "metal", METAL,
            )
            wall_box(
                edge, d, 1.34, 0.235, 0.265,
                2.365, 2.435, "paint", FASCIA,
            )

    # Rotate once from roof-aligned coordinates into the record's
    # east/north/up landmark frame. Kit placements were rotated above.
    m.add(shell, yaw=ANGLE)
