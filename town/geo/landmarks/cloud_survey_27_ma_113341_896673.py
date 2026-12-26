"""Split-grade hip-roof residence near Chmura Road. LOOKS UNPROVEN.

MEASURED: The scan resolves four connected hip-roof volumes and the
grade drops to the north. The roof planes follow that footprint rather
than extending across the central rear recess.
FOUND: MassGIS 2025 shows muted roofs, the recessed north yard, and a
drive wrapping the west end. No ground facade is verified.
INFERRED: Blue-gray siding, contrasting casing, and driveway-side entry.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_27_common import house
from old_campus_common import W, turned

NAME = 'cloud_survey_27_ma_113341_896673'
IDS = ['ma-113341_896673']


def grade(a, b):
    north = (a[1] + b[1]) / 2
    return max(-1.32, -.23 - .155 * max(0, north - 1.3))


def openings(length, x, y, eave, base):
    if length < 1.55 or eave < 2.4:
        return []
    fmt = dict(frame='#dddbce', glass='#394b53', depth=.18, head=None)
    if -10.0 < x < -7.8 and -1.6 < y < .2 and length > 2.35:
        return [W(length * .56, 1.0, .14, 2.24, door=True,
                  leaf='#51473e', **fmt)]
    if x < -12.9 and length > 4.3:
        return [W(length * .50, 3.12, .12, 2.22, door=True,
                  garage=True, leaf='#b0b9b7', **fmt)]
    if length > 5.0:
        return [W(length * k, 1.29, .91, 2.27, bars=(0, 1), **fmt)
                for k in (.28, .72)]
    width = min(1.34, length * .68)
    return [W(length * .50, width, .98, 2.28, bars=(0, 1), **fmt)]


SETTINGS = dict(
    angle=-1.5, low=3.90, wall='#839491', trim='#d4d5cc', roof='#797972',
    flat='#747872', gable_finish='#839491', gable_slot='wood', grade=grade, openings=openings,
    wings=[
        ((-13.5, .9, -1.6, 10.9), (.517, 11.828, -.121, 6.680, .961, 2.465, -.319, 6.614)),
        ((-8.6, -7.8, 15.9, 1.7), (.120, 7.529, -.442, 12.811, .791, 9.067, -1.006, 4.485)),
        ((-8.6, -10.7, 1.8, 6.1), (.763, 9.775, -.875, 4.418, .288, 6.856, -.296, 8.895)),
        ((8.1, -6.2, 15.9, 3.8), (.803, -2.992, -.956, 18.227, .675, 7.370, -.902, 15.939)),
    ],
)


def draw(mesh, record, lod, pieces):
    house(record, lod, mesh, SETTINGS)


draw.angle = SETTINGS['angle']
build = turned(draw)
