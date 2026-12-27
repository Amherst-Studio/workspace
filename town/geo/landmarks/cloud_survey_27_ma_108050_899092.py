"""Unnamed riverside storage building near Elwell State Park. LOOKS UNPROVEN.

MEASURED: A 31 m footprint with an east wing set out on the landward
side. Clean LiDAR cells show lower and upper longitudinal gables. Tall
south-bank returns are tree canopy and do not set the roof height.
FOUND: MassGIS 2025 and OSM way 213391161 identify this outline as the
separate building southeast of the Smith Rowing boathouse.
INFERRED: Light trim, muted horizontal cladding and landward openings.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, wall

NAME = 'cloud_survey_27_ma_108050_899092'
IDS = ['ma-108050_899092']
LEFT, JOINT, RIGHT = -16.46, -3.40, 14.81
SOUTH, NORTH_WEST, NORTH_EAST = -6.53, 4.75, 7.54
SIDING = '#969b96'
TRIM = '#c3c5ba'
ROOF = '#666b6a'


def roof_profile(y, ridge, peak, slope_south, slope_north, low, tilt):
    return max(peak - max(slope_south * (ridge - y), slope_north * (y - ridge)), low + tilt * y)


def west(y):
    return roof_profile(y, 1.154, 5.007, .376, .382, 3.839, .042)


def east(y):
    return roof_profile(y, .032, 5.608, .387, .341, 3.923, -.003)


WEST_BREAKS = [SOUTH, -2.195, 1.154, 3.795, NORTH_WEST]
EAST_BREAKS = [SOUTH, -4.289, .032, 5.018, NORTH_EAST]


def shell_wall(mesh, a, b, profile, lod, front=False, service=False):
    def draw(model, length):
        level = min(z for _, z in profile) - .14
        for (x, z), (next_x, next_z) in zip(profile, profile[1:]):
            model.poly([(x, 0, level), (next_x, 0, level),
                        (next_x, 0, next_z), (x, 0, z)], 'wood', SIDING)
        wargs = dict(frame=TRIM, depth=.18, head=None)
        openings = []
        if front:
            openings = [
                W(length * .23, 1.12, .14, 2.24, door=True,
                  leaf='#657269', **wargs),
                W(length * .47, 2.12, 1.32, 2.47, bars=(2, 0), **wargs),
                W(length * .72, 2.12, 1.32, 2.47, bars=(2, 0), **wargs),
            ]
        elif service:
            openings = [W(length * .68, 1.10, .13, 2.23, door=True,
                          leaf='#656c66', **wargs)]
        elif length > 5.5:
            openings = [W(length * .64, 1.45, 1.33, 2.35, bars=(1, 0), **wargs)]
        wall(model, length, .12, level, SIDING, openings, lod, 'wood')
        q(model, 0, length, -.55, .12, 0, '#989287', 'concrete')
        if front and not lod:
            x = length * .23
            bx(model, x - .73, x + .73, 0, .35, -.04, .14, '#9e9989', 'concrete')
            bx(model, x - .79, x + .79, 0, .48, 2.53, 2.65, TRIM, 'wood')
            bx(model, x + .72, x + .85, 0, .08, 1.86, 2.08, '#505855', 'metal')
        if not lod and length > 4.0:
            bx(model, .26, .35, .015, .083, .25, level, TRIM, 'metal')
    face(mesh, a, b, draw)


def section(mesh, left, right, north, breaks, roof, lod, west_end):
    for a, b in zip(breaks, breaks[1:]):
        mesh.poly([(left, a, roof(a)), (right, a, roof(a)),
                   (right, b, roof(b)), (left, b, roof(b))], 'roof_asphalt', ROOF)
    width = right - left
    for y, start, end in [(SOUTH, (left, SOUTH), (right, SOUTH)),
                           (north, (right, north), (left, north))]:
        shell_wall(mesh, start, end, [(0, roof(y)), (width, roof(y))],
                   lod, front=(y == NORTH_EAST), service=(y == NORTH_WEST))
    if west_end:
        shell_wall(mesh, (left, north), (left, SOUTH),
                   [(north - y, roof(y)) for y in reversed(breaks)], lod)
    else:
        shell_wall(mesh, (right, SOUTH), (right, north),
                   [(y - SOUTH, roof(y)) for y in breaks], lod)


def draw(mesh, record, lod, pieces):
    section(mesh, LEFT, JOINT, NORTH_WEST, WEST_BREAKS, west, lod, True)
    section(mesh, JOINT, RIGHT, NORTH_EAST, EAST_BREAKS, east, lod, False)
    profile = [(NORTH_EAST - y, east(y)) for y in reversed(EAST_BREAKS)
               if NORTH_WEST < y <= NORTH_EAST]
    profile.append((NORTH_EAST - NORTH_WEST, east(NORTH_WEST)))
    shell_wall(mesh, (JOINT, NORTH_EAST), (JOINT, NORTH_WEST), profile, lod)

    breaks = sorted({*(y for y in EAST_BREAKS if y < NORTH_WEST), *WEST_BREAKS})
    for lo, hi in zip(breaks, breaks[1:]):
        da, db = east(lo) - west(lo), east(hi) - west(hi)
        if da * db < 0:
            crossing = lo + (hi - lo) * da / (da - db)
            spans = [(lo, crossing), (crossing, hi)]
        else:
            spans = [(lo, hi)]
        for a, b in spans:
            if abs(east((a + b) / 2) - west((a + b) / 2)) < .002:
                continue
            ring = [(JOINT, a, east(a)), (JOINT, b, east(b)),
                    (JOINT, b, west(b)), (JOINT, a, west(a))]
            if abs(east(a) - west(a)) < .0002:
                ring.pop()
            if abs(east(b) - west(b)) < .0002:
                ring.pop(2)
            mesh.poly(ring, 'wood', SIDING)


draw.angle = -39.75
build = turned(draw)
