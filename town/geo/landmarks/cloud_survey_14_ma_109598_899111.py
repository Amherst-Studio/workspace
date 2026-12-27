"""West Street residence and connected wings. LOOKS UNPROVEN.

MEASURED: main north-south gable, low west wings, small east cross-gable.
FOUND: the 2025 MassGIS aerial shows the bright main roof, dark west roof,
and short east projection toward the road. The drive is south.
INFERRED: access is through the east projection and from the south drive.
MADE UP: siding, trim, windows, door design, steps and exterior lights.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mesh import Mesh
from cloud_survey_14_common import trimmed_plane
from cloud_north_amherst_homes_common import O, wall
from old_campus_common import bx, face, lamp, steps


NAME = 'cloud_survey_14_hadley_linked_wings'
IDS = ['ma-109598_899111']
WALL = '#d4c9b5'
WING_WALL = '#b9b1a1'
TRIM = '#e2ded1'
METAL = '#dddeda'
SHINGLE = '#696763'
S, N = -5.62, 8.62
A, B, C, D = -19.55, -12.66, -2.74, 1.72
RIDGE = 8.814
E, F, PORCH = 13.98, 14.40, 16.15
PORCH_S, PORCH_N, PORCH_PEAK = -.82, 3.59, 1.15


def ridge(q, peak, z, left, right):
    return z - abs(q-peak) * (left if q < peak else right)


def house(x):
    return ridge(x, RIDGE, 10.165, .679, .668)


def porch(y):
    return ridge(y, PORCH_PEAK, 7.34, .48, .52)


def build(record, lod, m, pieces):
    local = Mesh()

    def win(center, width=1.0, z=1.12):
        return O(center, width, z, z+1.36, cols=2, rows=2, trim=TRIM)

    def door(center, width=1.17):
        return O(center, width, .19, 2.33, 'door', leaf='#4e554b', trim=TRIM)

    def panel(points, height, slot, color, fascia=()):
        trimmed_plane(local, points, height, slot, color, fascia, lod, TRIM)

    def elevation(a, b, height, openings=(), breaks=(), color=WALL, entry=None):
        distance = math.dist(a, b)
        knots = [(0, height(*a)), (distance, height(*b))]
        knots.extend((math.dist(a, p), height(*p)) for p in breaks)
        wall(local, a, b, -.73, sorted(knots), color, openings, lod,
             corners=(True, True), trim=TRIM)
        if entry is not None and not lod:
            def entrance(f, length):
                steps(f, entry-.70, entry+.70, .19)
                lamp(f, entry+.79, 2.03)
                bx(f, entry-.77, entry+.77, 0, .39, 2.38, 2.51, TRIM, "wood")

            face(local, a, b, entrance)

    def closure_x(x, low, high, z_left, z_right):
        cuts = {low, high}
        for y in (-3.102, -2.796, -1.949):
            if low < y < high:
                cuts.add(y)
        cuts = sorted(cuts)
        for y0, y1 in zip(cuts, cuts[1:]):
            a, b = z_left(x, y0), z_left(x, y1)
            c, d = z_right(x, y0), z_right(x, y1)
            if (a-c)*(b-d) < 0:
                ym = y0 + (y1-y0) * (a-c) / ((a-c)-(b-d))
                mid = z_left(x, ym)
                local.poly([(x,y0,c),(x,ym,mid),(x,y0,a)], 'clapboard', WING_WALL)
                local.poly([(x,ym,mid),(x,y1,d),(x,y1,b)], 'clapboard', WING_WALL)
            else:
                local.poly([(x,y0,c),(x,y1,d),(x,y1,b),(x,y0,a)], 'clapboard', WING_WALL)

    wings = (
        (A, B, 3.34, -3.102, 4.964, .646, .428, SHINGLE),
        (B, C, 1.32, -2.796, 5.062, .577, .618, SHINGLE),
        (C, D, 2.81, -1.949, 5.857, .623, .650, '#bfc0bb'),
    )
    last = None
    for index, (x0, x1, y1, axis, peak, left, right, color) in enumerate(wings):
        def z(x, y, axis=axis, peak=peak, left=left, right=right):
            return ridge(y, axis, peak, left, right)

        for y0, y2 in ((S, axis), (axis, y1)):
            panel([(x0,y0),(x1,y0),(x1,y2),(x0,y2)], z,
                  'roof_asphalt' if index < 2 else 'roof_seam', color,
                  ((0,) if y0 == S else (2,)) + ((3,) if index == 0 else ()))
        length = x1-x0
        elevation((x0,S),(x1,S),z, [win(length*.28), win(length*.73)] if index < 2
                  else [door(length*.53)], color=WING_WALL, entry=length*.53 if index == 2 else None)
        elevation((x1,y1),(x0,y1),z,[win(length*.54,.85)], color=WING_WALL)
        if last is None:
            elevation((x0,y1),(x0,S),z,[win(2.22),win(6.22)],[(x0,axis)],WING_WALL)
        else:
            prior_north, prior_z = last
            common = min(prior_north, y1)
            closure_x(x0,S,common,prior_z,z)
            if prior_north > y1:
                elevation((x0,y1),(x0,prior_north),prior_z,color=WING_WALL)
            if prior_north < y1:
                elevation((x0,y1),(x0,prior_north),z,color=WING_WALL)
        last = (y1,z)

    height = lambda x, y: house(x)
    panel([(D,S),(RIDGE,S),(RIDGE,N),(D,N)],height,'roof_seam',METAL,(0,2,3))
    elevation((D,S),(F,S),height,[win(2.1),win(6.1),win(10.1),win(6.8, z=4.15)],[(RIDGE,S)])
    elevation((E,N),(D,N),height,[win(2.05),win(6.0),win(9.8),win(5.15,z=4.27)],[(RIDGE,N)])
    elevation((D,N),(D,2.81),height,[win(2.40)])
    closure_x(D,S,2.81,last[1],height)

    # The porch roof penetrates the east slope where the two surfaces agree.
    def meet(y):
        return RIDGE+(10.165-porch(y))/.668

    p0, pm, p1 = meet(PORCH_S), meet(PORCH_PEAK), meet(PORCH_N)
    panel([(RIDGE,S),(F,S),(F,PORCH_S),(p0,PORCH_S),(pm,PORCH_PEAK),
           (p1,PORCH_N),(E,PORCH_N),(E,N),(RIDGE,N)],height,'roof_seam',METAL,(0,1,2,5,6,7))
    for y0, y1, x0, x1 in ((PORCH_S,PORCH_PEAK,p0,pm),(PORCH_PEAK,PORCH_N,pm,p1)):
        panel([(x0,y0),(PORCH,y0),(PORCH,y1),(x1,y1)],
              lambda x,y:porch(y),'roof_seam','#c9cac6',(0,1) if y0 == PORCH_S else (1,2))

    elevation((F,S),(F,PORCH_S),height,[win(2.1),win(2.1,z=4.05)])
    elevation((F,PORCH_S),(PORCH,PORCH_S),lambda x,y:porch(y),[win(.84,.61)])
    elevation((PORCH,PORCH_S),(PORCH,PORCH_N),lambda x,y:porch(y),[door(2.05)],
              [(PORCH,PORCH_PEAK)],entry=2.05)
    elevation((PORCH,PORCH_N),(E,PORCH_N),lambda x,y:porch(y),[win(1.08,.68)])
    elevation((E,PORCH_N),(E,N),height,[win(2.43),win(2.43,z=4.10)])
    m.add(local, yaw=.0676)
