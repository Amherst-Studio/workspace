"""Middle Street civic building. LOOKS UNPROVEN.

MEASURED: rectangular plan, two roof planes with unequal eaves, ground profile.
FOUND: standing footprint and gray roof in 2025 MassGIS imagery; west approach.
INFERRED: west entrance from the walk. Unverified wall material, doors and sash
layout use a restrained interpretation of the two-storey civic record.
"""
from math import radians
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mesh import Mesh
from old_campus_common import W, bx, face, lamp, steps, wall


NAME = 'cloud_survey_14_middle_street_civic'
IDS = ['ma-110301_899643']
WALL = '#cfccc0'
TRIM = '#dedad0'
ROOF = '#aaa7a0'
WEST, EAST = -11.74, 11.74
SOUTH, NORTH = -7.92, 7.92
RIDGE_Y, RIDGE_Z = -1.269, 11.921
SILL = -.76


def height(y):
    pitch = .406 if y < RIDGE_Y else .391
    return RIDGE_Z - pitch * abs(y - RIDGE_Y)


def draw_wall(m, start, end, side, lod):
    level = height(SOUTH if side == 'south' else NORTH)
    count = 5 if side in ('south', 'north') else 3

    def elevation(f, length):
        openings = []
        for index in range(count):
            center = length * (index + .5) / count
            if side == 'west' and index == 1:
                openings.append(W(center, 1.86, .27, 2.64, door=True, bars=(1, 0), frame=TRIM))
            elif side == 'east' and index == 2:
                openings.append(W(center, 1.08, .12, 2.23, door=True, frame=TRIM))
            else:
                openings.append(W(center, 1.02, 1.26, 3.06, bars=(2, 1), frame=TRIM))
            openings.append(W(center, 1.12, 4.77, 7.20, bars=(2, 2), frame=TRIM))
        wall(f, length, SILL, level, WALL, openings, lod, 'clapboard')
        if lod:
            return
        for x in (0, length - .17):
            bx(f, x, x + .17, 0, .045, .26, level - .06, TRIM, 'wood')
        if side == 'west':
            center = length / 2
            bx(f, center-1.22, center+1.22, 0, .26, 2.64, 2.88, TRIM, 'wood')
            steps(f, center-1.30, center+1.30, .28)
            lamp(f, center+1.32, 2.12)
        if side == 'east':
            center = length * 2.5 / 3
            steps(f, center-.71, center+.71, .14)

    face(m, start, end, elevation)


def build(b, lod, m, pieces):
    local = Mesh()
    draw_wall(local, (WEST, SOUTH), (EAST, SOUTH), 'south', lod)
    draw_wall(local, (EAST, SOUTH), (EAST, NORTH), 'east', lod)
    draw_wall(local, (EAST, NORTH), (WEST, NORTH), 'north', lod)
    draw_wall(local, (WEST, NORTH), (WEST, SOUTH), 'west', lod)
    low = height(NORTH)
    for x, reverse in ((WEST, False), (EAST, True)):
        gable = [(x, NORTH, low), (x, SOUTH, low), (x, SOUTH, height(SOUTH)),
                 (x, RIDGE_Y, RIDGE_Z)]
        local.poly(gable[::-1] if reverse else gable, 'clapboard', WALL)
    overhang = .30
    a, b = WEST - overhang, EAST + overhang
    edges = (SOUTH - overhang, RIDGE_Y, NORTH + overhang)
    for y0, y1 in zip(edges, edges[1:]):
        top = [(a, y0, height(y0)), (b, y0, height(y0)),
               (b, y1, height(y1)), (a, y1, height(y1))]
        local.poly(top, 'roof_asphalt', ROOF)
        bottom = [(x, y, z - .14) for x, y, z in top]
        local.poly(bottom[::-1], 'wood', TRIM)
        for i in range(4):
            j = (i + 1) % 4
            if top[i][1] == top[j][1] == RIDGE_Y:
                continue
            local.poly([top[j], top[i], bottom[i], bottom[j]], 'wood', TRIM)
    m.add(local, yaw=radians(2.18))
