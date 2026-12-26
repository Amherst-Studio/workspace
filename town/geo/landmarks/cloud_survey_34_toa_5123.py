"""North Amherst dwelling conversion with two wings.

MEASURED: longer middle wing, high east gable, low east porch and west cross-wing.
FOUND: current state aerial shows the two light appendages and south paving.
INFERRED: blue-gray clapboard, restrained trim, simple wooden sash and entries.
MADE UP: exact window rhythm and service details on the unphotographed walls.
"""
import math
import sys
from pathlib import Path

from shapely import box, orient_polygons
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import panel, shell
from old_campus_common import Mesh, W, bays, bx, face, uv, wall

NAME = 'cloud_survey_34_toa_5123'
IDS = ['toa-5123']
BLUE = '#959fa0'
TRIM = '#e3decf'
STONE = '#999485'
ROOF = '#797976'
PORCH = '#bebdb1'


def facade(model, a, b, z0, z1, lod):
    south = b[0] > a[0] and abs(b[1]-a[1]) < .33
    east = min(a[0], b[0]) > 17.6
    average = (a[0]+b[0])/2
    color = '#aba99b' if average < -15.2 else BLUE
    grade = -.72 if average < -16 else .18 if average > -10 else -.16

    def draw(m, length):
        top = min(z0, z1)
        ops, entries = [], []
        starts = (11.55, -5.5) if south else ()
        for u in starts:
            x = (u-a[0]) * length / (b[0]-a[0])
            if .80 < x < length-.80:
                entries.append(x)
        if east and length > 6:
            entries.append(length*.45)
        for x in entries:
            ops.append(W(x, 1.06, grade+.13, grade+2.23, door=True,
                         leaf='#59695e', frame=TRIM, depth=.21, head=None))
        if length > 2.15:
            for x in bays(length, max(1, round(length/2.9)), .28):
                if top > grade+2.47 and all(abs(x-d) > 1.21 for d in entries):
                    ops.append(W(x, .99, grade+.94, grade+2.31, frame=TRIM,
                                 head=None, depth=.16, bars=(0, 1)))
                if top > 5.0:
                    ops.append(W(x, .93, 3.45, 4.72, frame=TRIM,
                                 head=None, depth=.16, bars=(0, 1)))
        foot = min(grade+.10, .31)
        wall(m, length, -1.44, foot, STONE, lod=lod, slot='stone')
        wall(m, length, foot, top, color, ops, lod, 'clapboard')
        panel(m, [(0, 0, top), (length, 0, top), (length, 0, z1), (0, 0, z0)],
              'clapboard', color)
        if length > 3 and abs(z0-z1) < .09:
            m.poly([(0, -.34, z0-.13), (length, -.34, z1-.13),
                    (length, 0, z1), (0, 0, z0)], 'roof_asphalt', ROOF)
            bx(m, 0, length, .30, .34, top-.26, top-.13, TRIM, 'wood', '')
        if lod:
            return
        for x in entries:
            floor = grade+.13
            bx(m, x-.76, x+.76, 0, .74, grade-.13, floor, STONE, 'concrete', '')
            bx(m, x-.78, x+.78, .68, .92, grade-.16, floor-.15, STONE, 'concrete', '')
            m.poly([(x-.89, -.87, floor+2.24), (x+.89, -.87, floor+2.24),
                    (x+.89, 0, floor+2.50), (x-.89, 0, floor+2.50)],
                   'roof_membrane', PORCH)
            bx(m, x-.89, x+.89, .82, .87, floor+2.11, floor+2.24, TRIM, 'wood', '')
            if average > 6:
                for post in (x-.75, x+.75):
                    bx(m, post-.047, post+.047, .63, .73, floor, floor+2.12,
                       TRIM, 'wood', '')

    face(model, a, b, draw)


def build(record, lod, mesh, pieces):
    angle = 12.8
    ring = orient_polygons(Polygon(uv(record['ring'], angle)))
    model = Mesh()
    cells = [
        (box(-26, -12, -15.35, 12), [(0, .57, 9.76), (0, -.56, 4.67)]),
        (box(-15.35, -12, 6.60, 12), [(0, .50, 5.93), (0, -.54, 6.54)]),
        (box(6.60, -12, 16.72, 12), [(0, .51, 7.93), (0, -.53, 8.76)]),
        (box(16.72, -12, 22, 12), [(0, .018, 3.73)]),
    ]

    def roofing(x, _y, _a, _b, _c):
        return ('roof_membrane', PORCH) if x > 16.72 else ('roof_asphalt', ROOF)

    shell(model, ring, cells, facade, roofing, BLUE, lod, exact_walls=True)
    mesh.add(model, yaw=math.radians(angle))
