"""The Common School classroom wing on the Larch Hill campus.

MEASURED: the intersecting ridges, low south annex and exposed foundation.
FOUND: MassGIS 2025 shows the same outline, three main arrays and a smaller
       west array. The campus history identifies the school and shared drive.
INFERRED: shingle siding palette from the adjacent school building.
MADE UP: window rhythm, door leaves and details where the aerial is insufficient.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cloud_downtown_route9_common import Body, stand
from cloud_common import slope, square, tile
from old_campus_common import W, bays, bx, turned, uv

NAME = "The Common School classroom wing"
IDS = ["toa-16324"]
SEAT = {"toa-16324": 0.0}
ANGLE = 2.75
ROOF = "#838b8d"
WALL = "#8c7564"
TRIM = "#d6d1c5"
BASE = "#8b877f"
GLASS = "#455252"
PANEL = "#394750"

# Raised by one metre in the survey table. Add that metre back for SEAT=0.
GRADE = [
    (-2.35, -2.29), (-2.29, -2.34), (-2.34, -2.11), (-2.11, -2.05),
    (-2.05, -1.82), (-1.82, -2.21), (-2.21, -1.89), (-1.89, -1.91),
    (-1.91, -1.82), (-1.82, -1.87), (-1.87, -1.45, -1.17),
    (-1.17, -.76, -.21, .39, .80), (.80, .91), (.91, 1.05),
    (1.05, .77), (.77, .58), (.58, -1.07, -1.97), (-1.97, -2.35),
]


def panels(mesh, plane, rect, cols, rows, lod):
    a, b, c, d = rect
    dx, dy = (b-a)/cols, (d-c)/rows

    def sheet(x0, x1, y0, y1, lift, color, slot):
        points = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        mesh.poly([(x, y, plane.z(x, y)+lift) for x, y in points], slot, color)

    sheet(a, b, c, d, .075, "#7a8384", "metal_panel")
    if lod:
        sheet(a+.03, b-.03, c+.03, d-.03, .1, PANEL, "metal_panel")
        return
    for col in range(cols):
        for row in range(rows):
            sheet(a+col*dx+.024, a+(col+1)*dx-.024,
                  c+row*dy+.024, c+(row+1)*dy-.024, .104, PANEL, "metal_panel")


def draw(m, b, lod, pieces):
    ring = uv(b["ring"], ANGLE)
    ground = slope(ring, {i: [z+1 for z in values] for i, values in enumerate(GRADE)})
    outline = square(ring)
    roof_style = dict(color=ROOF, trim=TRIM, thick=.16)
    east = Body((-6.10, 14.14, -2.80, 8.67),
                [(0, .49, 8.00-.49*2.96), (0, -.49, 8.00+.49*2.96)],
                **roof_style)
    west = Body((-10.26, -.64, -12.78, 8.59),
                [(.66, 0, 8.17+.66*5.72), (-.69, 0, 8.17-.69*5.72)],
                **roof_style)
    porch = Body((-1.57, 5.06, -6.88, -2.40),
                 [(0, .18, 3.16+.18*2.85)], **roof_style)
    side_room = Body((-12.07, -9.95, -.20, 4.70),
                     [(0, .36, 6.64-.36*2.3), (0, -.36, 6.64+.36*2.3)],
                     **roof_style)
    shallow = Body((4.70, 9.52, -3.60, -2.43),
                   [(0, .18, 3.15+.18*2.85)], **roof_style)
    return_shed = Body((-1.47, -.19, -11.69, -8.14),
                       [(-.24, 0, 2.47)], **roof_style)
    west_plan = (-10.37, -.82, -12.78, 8.61)
    tiles = tile(outline, [
        ("west room", (-12.25, -10.01, -.30, 4.75), 0, dict(bodies=[side_room, west])),
        ("crossing", (-6.12, -.80, -2.65, 8.63), 0, dict(bodies=[west, east])),
        ("shallow annex", (4.89, 9.40, -3.54, -2.65), 0, dict(bodies=[shallow])),
        ("return shed", (-1.34, -.21, -11.58, -8.27), 0, dict(bodies=[return_shed, west])),
        ("east", (-.8, 14.20, -2.65, 8.63), 0, dict(bodies=[east])),
        ("west", west_plan, 0, dict(bodies=[west])),
        ("entrance", (-1.62, 5.16, -7.10, -2.65), 0, dict(bodies=[porch])),
    ], ("edge", 0, dict(bodies=[east, west, porch, side_room, shallow, return_shed])))

    def look(zone, neighbour, length, compass, a, c):
        name = zone["name"]
        if neighbour:
            return dict(color=WALL, slot="wall_shingle")
        t = lambda fraction: tuple(x+(y-x)*fraction for x, y in zip(a, c))
        level = ground(*t(.5))
        ops = []
        entry = length > 3.6 and ((name == "entrance" and compass == "S")
                                  or (name == "east" and compass == "N" and length > 8))
        door_x = length*(.53 if compass == "S" else .14)
        if entry:
            z = ground(*t(door_x/length))+.12
            ops.append(W(door_x, 1.72, z, z+2.1, door=True, frame=TRIM, leaf="#464f47",
                         glass=GLASS, depth=.2, sill=False, case=TRIM))
        if length > 2.5:
            for x in bays(length, max(1, round(length/3.0)), .25):
                if entry and abs(x-door_x) < 1.8:
                    continue
                z = max(-.15, level+1.05)
                width = 1.58 if length > 5.5 else 1.0
                ops.append(W(x, width, z, z+1.30, bars=(1, 1), frame=TRIM,
                             glass=GLASS, depth=.14, case=TRIM))
                if level < 1 and name in ("east", "west") and compass != "N":
                    ops.append(W(x, width*.81, 3.45, 4.60, bars=(1, 1), frame=TRIM,
                                 glass=GLASS, depth=.14, case=TRIM))

        def detail(f, length, openings):
            if lod:
                return
            for opening in (o for o in openings if o.get("door")):
                x0, x1, z = (opening[key] for key in ("x0", "x1", "z0"))
                bx(f, x0-.18, x1+.18, 0, .48, z-.16, z, BASE, "concrete", "")
                bx(f, x1+.18, x1+.34, 0, .14, z+1.76, z+2.04,
                   "#55554f", "metal", "")
            if length > 6:
                x = length-.21
                bx(f, x-.04, x+.04, .01, .09, ground(*t(x/length))+.14,
                   min(h for segment in f.top for _, h in segment)-.18,
                   "#877b6d", "metal", "")

        return dict(color=WALL, slot="wall_shingle", ops=ops, extra=detail,
                    base=(max(.37, level+.42), "concrete", BASE))

    stand(m, tiles, lod, -1.45, look, cope=TRIM, g=ground)
    # The arrays are laid out on each actual slope, with separate groups
    # on the long wing, the return, and the small west-facing head.
    panels(m, east, (-.55, 12.35, -2.15, 1.40), 14, 4, lod)
    panels(m, west, (-9.40, -6.43, -11.66, .66), 3, 13, lod)
    panels(m, west, (-4.99, -2.49, -11.52, -2.68), 2, 9, lod)
    panels(m, west, (-9.55, -6.58, 4.02, 7.57), 4, 2, lod)


draw.angle = ANGLE
build = turned(draw)
