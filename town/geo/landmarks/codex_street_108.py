"""Two measured gables at toa-15224. Local metres, east/north/up.

MEASURED  Two ridge pitches, footprint, front edge and chimney from the survey.
FOUND     The MassGIS 2023 aerial shows the eastern block and smaller west wing.
INFERRED  The gables meet at the step in the footprint.
MADE UP   Trim, colours, sash arrangement and doors. LOOKS UNPROVEN.
"""
import math
from pathlib import Path

from kit import G, module
from mesh import Mesh

NAME = "codex_stepped_gables"
IDS = ["toa-15224"]


def cut_edge(a, b, t):
    return tuple(x + t * (y - x) for x, y in zip(a, b))


def build(b, lod, m, pieces):
    if b["id"] not in IDS or b.get("protected"):
        raise ValueError("Unexpected or protected record")
    ring = [tuple(p) for p in b["ring"]]
    main, wing = sorted(b["roof"]["parts"], key=lambda p: -p["ridge"])
    ax, ay = main["axis"]
    length = math.hypot(ax, ay)

    def across(p):
        return (-ay * p[0] + ax * p[1]) / length

    def ridge_line(part):
        values = [across(p) for p in part["ring"]]
        return (min(values) + max(values)) / 2

    def height(part, p):
        run = abs(across(p) - ridge_line(part))
        return part["ridge"] - run * math.tan(math.radians(part["pitch"]))

    def point(p, z):
        return (*p, z)

    def roof_panel(loop, part, side):
        # Each half-plane cuts this footprint in one connected polygon.
        clipped = []
        for a, c in zip(loop[-1:] + loop[:-1], loop):
            da = side * (across(a) - ridge_line(part))
            dc = side * (across(c) - ridge_line(part))
            if da * dc < 0:
                clipped.append(cut_edge(a, c, da / (da - dc)))
            if dc >= 0:
                clipped.append(c)
        m.poly([point(p, height(part, p)) for p in clipped],
               "roof_asphalt", "#555457")

    def wall(a, c, upper, lower=None):
        va, vc = across(a), across(c)
        breaks = [0.0, 1.0]
        for part in (upper, lower):
            if part and abs(vc - va) > 1e-8:
                t = (ridge_line(part) - va) / (vc - va)
                if 0 < t < 1:
                    breaks.append(t)
        stops = sorted(breaks)
        for t, u in zip(stops, stops[1:]):
            p, q = cut_edge(a, c, t), cut_edge(a, c, u)
            base = [height(lower, v) if lower else -1.1 for v in (p, q)]
            top = [height(upper, v) for v in (p, q)]
            m.poly([point(p, base[0]), point(q, base[1]),
                    point(q, top[1]), point(p, top[0])],
                   "clapboard", "#bab8af")
            if lower is None and not lod:
                dx, dy = q[0] - p[0], q[1] - p[1]
                length = math.hypot(dx, dy)
                nx, ny = dy / length, -dx / length
                def band(z0, z1, width, depth, slot, colour):
                    left = p[0] + nx*depth, p[1] + ny*depth
                    right = q[0] + nx*depth, q[1] + ny*depth
                    m.poly([point(left, z0-width), point(right, z1-width),
                            point(right, z1), point(left, z0)], slot, colour)
                    m.poly([point(p, z0), point(left, z0), point(right, z1),
                            point(q, z1)], slot, colour)
                band(top[0], top[1], .19, .065, "paint", "trim")
                band(.27, .27, 1.37, .023, "stone", "#857f72")

    # Edge 1→8 carries only the exposed wall between roof surfaces.
    for part, indices in ((main, [0, 1, 8, 9, 10]), (wing, list(range(1, 9)))):
        loop = [ring[i] for i in indices]
        for side in (-1, 1):
            roof_panel(loop, part, side)
        for i, j in zip(indices, indices[1:] + indices[:1]):
            if (i, j) != (8, 1):
                wall(ring[i], ring[j], part, wing if (i, j) == (1, 8) else None)

    x, y, top = b["roof"]["chimney"]
    m.box(x - .31, x + .31, y - .26, y + .26,
          height(main, (x, y)) - .45, top - .10, "brick", "#82685a")
    m.box(x - .35, x + .35, y - .30, y + .30,
          top - .10, top, "stone", "#77746e")

    modules = {}

    def opening(edge, fraction, sill, kit):
        a, c = ring[edge], ring[(edge + 1) % len(ring)]
        x, y = cut_edge(a, c, fraction)
        yaw = math.atan2(c[1] - a[1], c[0] - a[0])
        if kit not in modules:
            item = module(str(Path(G) / "kit" / (kit + ".py")))
            piece = Mesh(kit)
            (item.lod1 if lod else item.lod0)(piece)
            modules[kit] = piece
        m.add(modules[kit], (x, y, sill), yaw)

    # Facade design assumptions. Edge 9 is the record's suggested frontage.
    opening(9, .50, .34, "door_panel")
    a, c = ring[9:11]
    stoop = Mesh()
    stoop.box(-.90, .90, -.95, -.015, -.36, .30, "stone", "#9d9789")
    stoop.box(-.90, .90, -1.29, -.95, -.36, .15, "stone", "#979286")
    if not lod:
        stoop.box(-.74, .74, -.29, 0, 2.61, 2.73, "paint", "trim")
        stoop.box(-.80, .80, -.34, 0, 2.73, 2.79, "metal", "#645e57")
    m.add(stoop, (*cut_edge(a, c, .50), 0), math.atan2(c[1]-a[1], c[0]-a[0]))
    for edge, lower, upper, upper_sill in (
        (9, (.16, .84), (.16, .50, .84), 3.72),
        (10, (.27, .73), (.27, .73), 3.72),
        (0, (.23, .65), (.23, .65), 3.72),
        (7, (.21, .53, .83), (.21, .83), 3.18),
        (6, (.31, .71), (.50,), 3.18),
        (5, (.36,), (.36, .77), 3.18),
    ):
        for fraction in lower:
            opening(edge, fraction, .82, "win_dh_6x6")
        for fraction in upper:
            opening(edge, fraction, upper_sill, "win_dh_6x6")
