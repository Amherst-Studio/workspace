"""Long converted residential building west of Crestview.

MEASURED: low offset west roofs, narrow link and taller raised east cross-gable.
FOUND: three main masses and the parking approach in the 2025 state aerial.
INFERRED: muted clapboard, simple sash, service door and small entry hood.
"""
import math
import sys
from pathlib import Path

from shapely import box, orient_polygons
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import keep_below, panel, shell
from old_campus_common import Mesh, W, bays, bx, face, uv, wall

NAME = 'cloud_survey_34_toa_4700'
IDS = ['toa-4700']

CLAPBOARD = '#a8aea4'
TRIM = '#e0ddca'
STONE = '#9b968a'
ROOF = '#777974'


def facade(model, a, b, h0, h1, lod):
    south = b[0] > a[0] and abs(b[1] - a[1]) < .22
    north = b[0] < a[0] and abs(b[1] - a[1]) < .22
    siding = CLAPBOARD if (a[0]+b[0])/2 > -2 else '#b7b7a8'

    def draw(m, length):
        top = min(h0, h1)
        openings = []
        doors = []
        if south:
            for u in (-17.5, -6.1, 1.4, 11.0, 18.2):
                x = length * (u-a[0]) / (b[0]-a[0])
                if .74 < x < length-.74 and top > 2.35:
                    openings.append(W(x, .98, .14, 2.24, door=True, frame=TRIM,
                                      leaf='#677467', depth=.18, head=None))
                    doors.append(x)
        if length > 2.6:
            for x in bays(length, max(1, round(length / 3.1)), .21):
                if top > 2.43 and all(abs(x-d) > 1.18 for d in doors):
                    openings.append(W(x, 1.00, .94, 2.30, frame=TRIM, bars=(0, 1),
                                      head=None, depth=.15))
                if top > 5.06:
                    openings.append(W(x, .94, 3.52, 4.83, frame=TRIM, bars=(0, 1),
                                      head=None, depth=.15))
        wall(m, length, -.78, .20, STONE, lod=lod, slot='block')
        wall(m, length, .20, top, siding, openings, lod, 'clapboard')
        panel(m, [(0, 0, top), (length, 0, top), (length, 0, h1), (0, 0, h0)],
              'clapboard', siding)
        if (south or north) and length > 3.0 and abs(h1-h0) < .10:
            m.poly([(0, -.32, h0-.11), (length, -.32, h1-.11),
                    (length, 0, h1), (0, 0, h0)], 'roof_asphalt', ROOF)
            bx(m, 0, length, .28, .32, top-.24, top-.11, TRIM, 'wood', '')
        if lod:
            return
        for x in doors:
            step = .62 if a[0] < -2 else .48
            bx(m, x-.65, x+.65, 0, step, -.28, .12, STONE, 'concrete', '')
            m.poly([(x-.70, -.60, 2.37), (x+.70, -.60, 2.37),
                    (x+.70, 0, 2.53), (x-.70, 0, 2.53)], 'roof_asphalt', ROOF)
            bx(m, x-.70, x+.70, .56, .60, 2.27, 2.37, TRIM, 'wood', '')
        if length > 5 and top > 2.7:
            x = length-.20
            bx(m, x-.035, x+.035, .02, .105, .25, top-.13, TRIM, 'metal', '')

    face(model, a, b, draw)


def build(record, lod, mesh, pieces):
    angle = 9.2
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    model = Mesh()
    east = box(4.8, -10, 19.8, 10)
    gable_planes = [(0, .57, 7.61), (0, -.57, 7.94)]
    cross = box(13.1, -3.3, 19.35, 3.55)
    for a, b, c in gable_planes:
        cross = keep_below(cross, -.51-a, -b, 14.62-c)
    cells = [
        (box(-30, -10, -13.2, 10), [(0, .40, 3.56), (0, -.40, 4.88)]),
        (box(-13.2, -10, -2.0, 10), [(0, .42, 5.09), (0, -.35, 4.69)]),
        (box(-2.0, -10, 4.8, 10), [(0, .40, 5.10), (0, -.30, 3.34)]),
        (east.difference(cross), [(.52, 0, 1.58), (-.51, 0, 14.62)]),
        (cross, gable_planes),
        (box(19.8, -10, 27, 10), [(-.14, 0, 7.39)]),
    ]
    shell(model, ring, cells, facade, ROOF, CLAPBOARD, lod, exact_walls=True)
    mesh.add(model, yaw=math.radians(angle))
