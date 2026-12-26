"""Long Main Street condominium block with a dark north roof and white decks.

Footprint, low side sheds and two raised roof levels follow the survey.
MassGIS 2025 shows the membrane colors, parking on the east and the south steps.
Lower wall and opening details are inferred.
"""
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, shell
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_39_toa_9602'
IDS = ['toa-9602']
ANGLE = -.89
WALL = '#a8a49a'
TRIM = '#d3d0c5'
BASE = '#8c8880'
WHITE = '#eef0ef'
DARK = '#515a5c'
SKIRT = '#a5a8a5'

CELLS = [
    (box(-8, 1.10, 2.30, 31), [(.126, 0, 6.15), (-.126, 0, 5.87)]),
    (box(2.30, -3.42, 8, 31), [(-.17, 0, 3.84)]),
    (box(-4.23, -6.92, 2.30, 1.10), [(.1, -.073, 8.44), (1.49, -.066, 12.68)]),
    (box(-9, -6.92, -4.23, 1.10), [(0, .035, 4.1)]),
    (box(2.30, -6.92, 4.95, -3.42), [(-.69, -.44, 7.50), (0, .66, 11.91)]),
    (box(4.95, -6.92, 9, -3.42), [(-.18, 0, 4.94)]),
    (box(-5.03, -17.62, 5.20, -6.92), [(.92, 0, 13.16), (-.31, 0, 11.49),
                                                   (0, .075, 11.40), (0, -.055, 9.95)]),
    (box(-9, -17.62, -5.03, -6.92), [(0, .022, 4.07)]),
    (box(5.20, -17.62, 9, -6.92), [(-.18, 0, 4.97)]),
    (box(-9, -23, 9, -17.62), [(0, .07, 5.20)]),
]


def surface(u, v, a, b, c):
    if v > 1.10 and u < 2.3:
        return 'roof_asphalt', DARK
    if a*u + b*v + c > 8.1 and abs(a) < .40:
        return 'roof_membrane', WHITE
    return 'roof_asphalt', SKIRT


def grade(v):
    return max(-1.28, min(.28, -.555 + .0295*v))


def facade(m, p0, p1, h0, h1, lod):
    top = min(h0, h1)
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    south = dx > 2*abs(dy)
    east = dy > 2*abs(dx)
    ground0, ground1 = grade(p0[1]), grade(p1[1])

    def draw_wall(f, length):
        entries = []
        if south and min(p0[1], p1[1]) < -19 and p0[0] < 2.8 < p1[0]:
            entries = [((2.8-p0[0])*length/dx, -.64, 1.30)]
        elif east and length > 3.2:
            for target in (-11.2, 8.8, 23.1):
                x = (target-p0[1])*length/dy
                if .8 < x < length-.8:
                    entries.append((x, grade(target)+.17, 1.05))
        ops = [W(x, width, z, z+2.13, door=True, frame=TRIM,
                 leaf='#555955', depth=.21) for x, z, width in entries]
        ground = (ground0+ground1)/2
        if length > 1.55:
            count = max(1, round(length/2.75))
            for i in range(count):
                x = length*(i+.5)/count
                if all(abs(x-at) > width/2+.75 for at, z, width in entries):
                    ops.append(W(x, 1.17, ground+1.14, ground+2.40, bars=(1, 0),
                                 head=None, frame=TRIM))
                if top > ground+5.3:
                    ops.append(W(x, 1.17, ground+3.86, ground+5.02, bars=(1, 0),
                                 head=None, frame=TRIM))
        base0 = max(-1.39, min([ground0+.22]+[z-.015 for _,z,_ in entries]))
        base1 = max(-1.39, min([ground1+.22]+[z-.015 for _,z,_ in entries]))
        floor = max(base0, base1)
        wall(f, length, floor, top, WALL, ops, lod, 'clapboard')
        f.poly([(0, 0, -1.46), (length, 0, -1.46), (length, 0, base1),
                (0, 0, base0)], 'concrete', BASE)
        if abs(base0-base1) > .003:
            panel(f, [(0, 0, base0), (length, 0, base1),
                      (length, 0, floor), (0, 0, floor)], 'clapboard', WALL)
        if abs(h0-h1) > .003:
            panel(f, [(0, 0, top), (length, 0, top),
                      (length, 0, h1), (0, 0, h0)], 'clapboard', WALL)
        f.poly([(0, -.018, h0-.15), (length, -.018, h1-.15),
                (length, -.018, h1), (0, -.018, h0)], 'wood', TRIM)
        if not lod:
            for x, z, width in entries:
                rise = .18
                n = 3 if south else 1
                for step in range(n):
                    bx(f, x-width/2-.15, x+width/2+.15, .29*step, .29*(step+1),
                       z-rise*n, z-rise*step, BASE, 'concrete', 'd')
                bx(f, x+width/2+.10, x+width/2+.19, 0, .09,
                   z+1.75, z+1.92, '#666963', 'metal', '')
    face(m, p0, p1, draw_wall)


def upper_windows(m, lod):
    """Inferred windows in the exposed walls above the low skirt roof."""
    faces = [
        ((-5.03, -17.62), (5.20, -17.62), (2.5, 5.1, 7.7)),
        ((5.20, -17.62), (5.20, -6.92), (2.6, 5.3, 8.0)),
        ((-5.03, -6.92), (-5.03, -17.62), (2.6, 5.3, 8.0)),
    ]
    for a, b, centers in faces:
        def draw_band(f, length):
            for x in centers:
                z = 5.11
                if lod:
                    q(f, x-.51, x+.51, z, z+1.20, .025, '#3a4648', 'glass')
                    continue
                q(f, x-.51, x+.51, z+.075, z+1.17, .021, '#3a4648', 'glass')
                for u in (x-.56, x-.035, x+.49):
                    bx(f, u, u+.073, .02, .093, z+.075, z+1.17, TRIM, 'wood', '')
                bx(f, x-.56, x+.56, .02, .10, z+1.17, z+1.24, TRIM, 'wood', '')
                bx(f, x-.63, x+.63, .02, .18, z, z+.075, TRIM, 'stone', '')
        face(m, a, b, draw_band)


def draw(m, record, lod, pieces):
    outline = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    shell(m, outline, CELLS, facade, surface, WALL, lod, exact_walls=True)
    upper_windows(m, lod)
    # Small roof vent visible on the northern dark roof.
    m.box(-1.45, -.99, 9.6, 10.03, 5.87, 6.47, 'metal', '#8e9390', 'd')


draw.angle = ANGLE
build = turned(draw)
