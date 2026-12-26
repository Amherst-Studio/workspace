"""Hartsbrook School's yellow, solar-equipped classroom building.

MEASURED: The long roof has a steep north pitch and a shallow south pitch.
The west classroom wing drops about half a metre and the entry canopy lower
again. Eave heights come from the scan, excluding nearby tree returns.
FOUND: Hartsbrook's campus drone photograph shows yellow walls, white rake
trim and the timber entry canopy. The MassGIS ortho confirms the south
solar array, north roof penetrations and the campus approach from the west.
INFERRED: Opening sizes and the exact setback under the canopy.
MADE UP: Openings and utility fixtures where vegetation obscures the walls.
"""
from pathlib import Path
import sys

import numpy as np
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, downpipe, face, lamp, wall
from mesh import Mesh

NAME = 'cloud_survey_02_ma_112242_898190'
IDS = ['ma-112242_898190']

SIDING = '#e3d1a4'
TRIM = '#e2e2df'
ROOF = '#675153'
WOOD = '#735842'
BASE = '#8c8274'
RIM = np.array([[.97043688, .24135506], [-.24135506, .97043688]])
RIDGE = -3.74
STEP = -4.36
WING = -10.85


def pitch(v):
    return 6.42 - max((RIDGE - v) * .99, (v - RIDGE) * .34)


def roof(mesh, area, height, crest, color=ROOF, slot='roof_asphalt'):
    for half in (box(-40, -30, 40, crest), box(-40, crest, 40, 30)):
        cut = area.intersection(half)
        parts = cut.geoms if cut.geom_type == 'MultiPolygon' else (cut,)
        for part in parts:
            if part.geom_type == 'Polygon' and part.area > .01:
                points = list(orient(part, sign=1).exterior.coords)[:-1]
                mesh.poly([(x, y, height(y)) for x, y in points], slot, color)


def fascia(mesh, area, height, crest):
    points = list(orient(area, sign=1).exterior.coords)
    for (x, y), (u, v) in zip(points, points[1:]):
        prof = [(x, y), (u, v)]
        if min(y, v) < crest < max(y, v):
            prof.insert(1, (x + (u - x) * (crest - y) / (v - y), crest))
        for (a, b), (c, d) in zip(prof, prof[1:]):
            mesh.poly([(a, b, height(b) - .13), (c, d, height(d) - .13),
                       (c, d, height(d)), (a, b, height(b))], 'paint', TRIM)


def facade(mesh, area, height, lod, west=False):
    points = list(orient(area, sign=1).exterior.coords)
    for (x, y), (u, v) in zip(points, points[1:]):
        length = np.hypot(u - x, v - y)
        if length < .05:
            continue
        joint = abs(u - x) < .02 and abs(x - STEP) < .04
        if joint and west:
            continue
        zbase = min(height(y), height(v))
        middle = (RIDGE - y) / (v - y) if abs(v-y) > .02 else -1
        stations = [(0, height(y)), (length, height(v))]
        if 0 < middle < 1:
            stations.insert(1, (middle * length, height(RIDGE)))

        def build_edge(f, size):
            if joint:
                # The ridge makes this strip two planes.
                for a, b in zip(stations, stations[1:]):
                    f.poly([(a[0], 0, a[1] - .48), (b[0], 0, b[1] - .48),
                            (b[0], 0, b[1]), (a[0], 0, a[1])], 'clapboard', SIDING)
                return
            ops = []
            entry = west and abs(x - WING) < .07 and abs(u - WING) < .07
            if entry:
                ops.append(W(size * .58, 1.55, .02, 2.12, door=True,
                             frame=TRIM, glass='#363a37', bars=(1, 0)))
                ops.append(W(size * .27, .65, 1.12, 1.84, frame=TRIM, bars=(0, 0)))
                ops.append(W(size * .14, .94, .98, 2.13, frame=TRIM, bars=(0, 1)))
            elif size > 3.3:
                centers = np.linspace(1.25, size - 1.25, max(1, int(size / 2.8)))
                for index, center in enumerate(centers):
                    if y > 7 and v > 7 and index == 1:
                        ops.append(W(center, 1.00, .01, 2.11, door=True,
                                     frame=TRIM, glass='#4c4c43', bars=(0, 0)))
                    else:
                        ops.append(W(center, 1.05, .96, min(2.24, zbase - .12),
                                     frame=TRIM, bars=(0, 1), depth=.13))
            wall(f, size, -.36, -.02, BASE, slot='concrete')
            wall(f, size, -.02, zbase, SIDING, ops, lod, slot='clapboard')
            for (a, za), (b, zb) in zip(stations, stations[1:]):
                upper = [(s, 0, z) for s, z in ((b, zb), (a, za)) if z-zbase > .001]
                if upper:
                    f.poly([(a, 0, zbase), (b, 0, zbase), *upper], 'clapboard', SIDING)
            if lod == 0:
                bx(f, 0, .075, 0, .035, -.02, zbase, TRIM, 'paint')
                if size > 5 and not entry:
                    downpipe(f, size - .16, zbase)
                if entry:
                    lamp(f, size * .80, 2.24)
                    bx(f, size*.58+.4, size*.58+.58, -.105, -.06, .99, 1.035,
                       '#b7a88e', 'metal')

        face(mesh, (x, y), (u, v), build_edge)


def build(record, lod, mesh, pieces):
    local = Mesh()
    footprint = Polygon(np.asarray(record['ring']) @ RIM.T)
    main = footprint.intersection(box(STEP, -30, 40, 30))
    west = footprint.intersection(box(WING, -30, STEP, 30))
    canopy = footprint.intersection(box(-40, -30, WING, 30))
    west_pitch = lambda y: pitch(y) - .48
    porch_pitch = lambda y: 4.33 - abs(y + 4.72) * (.81 if y < -4.72 else .39)
    facade(local, main, pitch, lod)
    facade(local, west, west_pitch, lod, west=True)
    for area, elevation, crest in ((main, pitch, RIDGE), (west, west_pitch, RIDGE),
                                   (canopy, porch_pitch, -4.72)):
        # Extend the roof across the thin fascia and beyond the wall line.
        cover = area.buffer(.22, join_style=2)
        roof(local, cover, elevation, crest)
        fascia(local, cover, elevation, crest)
    local.box(-16.11, WING, -5.64, .25, -.18, .02, 'wood', '#867969')
    for y in (-5.33, -.12):
        local.box(-15.94, -15.74, y-.10, y+.10, .02, porch_pitch(y)-.03,
                  'wood', WOOD)
        local.box(-16.01, -15.67, y-.17, y+.17, -.13, .09, 'concrete', BASE)
    if lod == 0:
        for start, end in ((-5.29, -4.64), (-.16, -.81)):
            local.tube((-15.84, start, porch_pitch(start)-.52),
                       (-15.84, end, porch_pitch(end)-.08), .075,
                       n=4, slot='wood', color=WOOD)
        local.box(-16.03, -15.69, -5.42, -.03, 2.41, 2.54, 'wood', WOOD)
    local.box(-16.40, -16.11, -4.95, -.55, -.19, -.07, 'wood', '#766c5e')
    # The dark array occupies one strip near the lower south eave.
    for i in range(15):
        x = -1.75 + i * .84
        for j in range(2):
            y = 3.12 + j * .84
            panel = box(x, y, x+.80, y+.80)
            roof(local, panel, lambda v: pitch(v) + .095, RIDGE,
                 '#293a48', 'metal_panel')
    for x, y, h in ((4.8, -4.81, .72), (6.7, -4.64, .41),
                    (9.0, -5.08, .29), (1.1, -5.35, .31)):
        z = pitch(y)
        local.tube((x, y, z-.12), (x, y, z+h), .09, n=8,
                   slot='metal', color='#77756f')
    mesh.add(local, yaw=np.arctan2(RIM[0, 1], RIM[0, 0]))
