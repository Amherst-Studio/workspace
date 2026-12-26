"""Amherst Woman's Club exterior on Triangle Street.

MEASURED: shallow main hip, roof tower, porch and north wing in the scan.
FOUND: clubhouse photograph shows cream siding, red shutters, paired crown
brackets, two brick stacks, projecting sash bay and columned east porch.
INFERRED: the west and north window locations.
MADE UP: unseen lower door hardware and porch baluster profiles.
"""
from math import pi, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely.geometry import box
from shapely.geometry.polygon import orient
from cloud_downtown_route9_common import Body, balustrade, roof, shutters, stand
from old_campus_common import W, bx, face, turned, wall

NAME = "cloud_survey_42_toa_9722"
IDS = ["toa-9722"]

CLAP = "#e2d8bf"
TRIM = "#eee4cd"
SHUTTER = "#5e0603"
BRICK = "#8b2e13"
GLASS = "#576561"
FOUNDATION = "#a29a86"


def draw(mesh, record, lod, pieces):
    main = [(.172, .001, 10.522), (-.125, -.007, 9.967),
            (-.005, .140, 10.662), (0, -.148, 9.727)]
    masses = [
        ("main", box(-8.63, -10.74, 6.62, 4.32), main, "#bfc0b5"),
        ("north wing", box(-2.01, 4.31, 4.61, 13.49), [(0, 0, 6.66)], "#646661"),
        ("north annex", box(-2.01, 13.48, 5.28, 17.93), [(0, -.04, 4.57)], "#646661"),
        ("west bay", box(-9.62, -9.50, -8.62, -2.77), [(0, 0, 4.27)], "#646661"),
    ]

    def facade(zone, neighbor, length, side, a, b):
        if neighbor and not neighbor["o"].get("open"):
            return dict(color=CLAP, slot="clapboard")
        main_wall = zone["name"] == "main"
        openings = []
        joins_wing = zone["name"] == "north wing" and side in ("N", "S")
        joins_annex = zone["name"] == "north annex" and side == "S"
        if length > 2.65 and not (joins_wing or joins_annex):
            count = max(1, round(length/3.6))
            for j in range(count):
                x = length*(j+.5)/count
                entry = main_wall and side in ("E", "S") and j == count//2
                for z in ((1.14, 5.35) if main_wall else (1.06,)):
                    if z < 2 and entry:
                        openings.append(W(x, 1.22, -.21, 1.89, door=True, case=TRIM,
                                          frame=TRIM, glass=GLASS, leaf="#706354", depth=.23))
                        continue
                    openings.append(W(x, 1.14, z, z+1.76, bars=(1, 1), case=TRIM,
                                      frame=TRIM, glass=GLASS, depth=.19))
                if main_wall and j < count:
                    openings.append(W(x, 1.23, 7.93, 8.34, bars=(1, 0),
                                      frame=TRIM, glass=GLASS, depth=.13))

        def details(face, width, used):
            if main_wall and width > .5:
                bx(face, .03, width-.03, 0, .36, 8.64, 8.80, TRIM, "wood", "b")
                bx(face, .03, width-.03, 0, .22, 8.43, 8.64, TRIM, "wood", "b")
            if lod:
                return
            shutters(face, [o for o in used if 5 < o["z0"] < 6], SHUTTER)
            if main_wall and width > 2.4:
                count = max(1, round(width/2.2))
                for n in range(count):
                    x = (n+.5)*width/count
                    for offset in (-.09, .09):
                        p = x+offset
                        bx(face, p-.035, p+.035, 0, .24, 8.34, 8.43, TRIM, "wood", "b")
                        bx(face, p-.035, p+.035, 0, .12, 8.18, 8.34, TRIM, "wood", "b")

        return dict(color=CLAP, slot="clapboard", ops=openings,
                    base=(.18, "stone", FOUNDATION), extra=details)

    for name, shape, planes, color in masses:
        shape = orient(shape)
        outer = shape.buffer(.36, join_style=2)
        body = Body(outer, planes, slot="roof_membrane", color=color,
                    trim=TRIM, thick=.18)
        zone = dict(name=name, poly=shape, deck=0, o=dict(bodies=[body]))
        stand(mesh, [zone], lod, -1.25, facade)

    mesh.box(6.59, 8.64, -10.58, 3.41, 4.12, 4.30, "roof_membrane", "#a5a49b")
    mesh.box(-2.95, 2.11, -13.42, -10.72, 4.02, 4.20, "roof_membrane", "#a5a49b")

    # The roof lantern is visible from above, beyond the deep cornice.
    lantern = Body(box(-3.82, -6.52, 2.10, -.92),
                   [(.24, 0, 13.9168), (-.24, 0, 13.504),
                    (0, .24, 14.5648), (0, -.24, 12.7792)],
                   slot="roof_asphalt", color="#72736a", trim=TRIM, thick=0)
    roof(mesh, [lantern], lod)
    corners = list(lantern.poly.exterior.coords)
    for a, b in zip(corners, corners[1:]):
        mesh.poly([(*a, 9.62), (*b, 9.62), (*b, lantern.z(*b)), (*a, lantern.z(*a))],
                  "clapboard", CLAP)
    for x, y in ((-5.92, -4.95), (4.41, -.98)):
        mesh.box(x-.30, x+.30, y-.39, y+.39, 9.03, 10.84, "brick", BRICK)
        mesh.box(x-.37, x+.37, y-.46, y+.46, 10.76, 10.93, "brick", BRICK)

    for y in (-9.45, -6.72, -3.95, -1.18, 1.58, 3.00):
        x = 8.12 if y < 2.5 else 6.38
        for width, z0, z1 in ((.32, -.10, .12), (.20, .12, 3.65),
                              (.31, 3.65, 3.88), (.40, 3.88, 4.19)):
            mesh.box(x-width/2, x+width/2, y-width/2, y+width/2, z0, z1, "wood", TRIM)
    # Solid spandrels follow the photographed segmental porch arches.
    for left, right in [(-9.45, -6.72), (-6.72, -3.95),
                        (-3.95, -1.18), (-1.18, 1.58)]:
        a, b = left+.13, right-.13
        count = 10 if not lod else 5
        curve = [(a+(b-a)*i/count, 3.14+.68*sin(pi*i/count)) for i in range(count+1)]
        for (y0, z0), (y1, z1) in zip(curve, curve[1:]):
            outer, inner, head = 8.28, 8.08, 3.91
            mesh.poly([(outer,y0,z0), (outer,y1,z1), (outer,y1,head), (outer,y0,head)],
                      "wood", TRIM)
            mesh.poly([(inner,y1,z1), (inner,y0,z0), (inner,y0,head), (inner,y1,head)],
                      "wood", TRIM)
            mesh.poly([(outer,y1,z1), (outer,y0,z0), (inner,y0,z0), (inner,y1,z1)],
                      "wood", TRIM)

    # Recessed paired sash in the projecting south bay.
    bay0, bay1, front, rear = -7.68, -5.04, -11.31, -10.73
    mesh.box(bay0-.15, bay1+.15, front-.13, rear, 4.94, 5.12, "wood", TRIM, "b")
    mesh.box(bay0-.16, bay1+.16, front-.15, rear, 7.77, 8.02, "wood", TRIM, "b")
    mesh.box(bay0, bay1, front, rear, 5.12, 7.77, "clapboard", CLAP, "fbdu")
    def bay(f, width):
        sash = [W(width*t, .85, 5.48, 7.29, bars=(1, 1), frame=TRIM,
                  glass=GLASS, depth=.15) for t in (.28, .72)]
        wall(f, width, 5.12, 7.77, CLAP, sash, lod, "clapboard")
    face(mesh, (bay0,front), (bay1,front), bay)
    mesh.box(6.62, 8.36, -9.65, 2.51, -.29, -.10, "wood", "#857c6b")
    mesh.box(8.00, 8.30, -9.49, 2.64, 3.90, 4.11, "wood", TRIM, "u")
    if not lod:
        balustrade(mesh, (8.15, -9.41), (8.15, 2.25), 4.30, h=.81,
                    color=TRIM, step=.20)
    for x in (-2.46, 1.52):
        mesh.box(x-.13, x+.13, -13.02, -12.77, -.36, 4.14, "wood", TRIM)
    for n in range(4):
        mesh.box(-2.56, 1.63, -13.01-.24*n, -12.77-.24*n,
                 -1.02, -.36-.15*n, "stone", FOUNDATION)


draw.angle = 1.4
build = turned(draw)
