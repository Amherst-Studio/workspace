"""Multiwing ranch, Hadley. LOOKS UNPROVEN.

MEASURED: Two intersecting hip systems, offset garage ridge and low
rear plane, from the surveyed outline and LiDAR plane fit.
FOUND: The 2025 MassGIS aerial shows a pale main roof with converging
hips, a white rear section, and the approach on the west.
INFERRED: Ground-level cladding and every window and door arrangement.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_27_common import house
from old_campus_common import W, turned

NAME = 'cloud_survey_27_ma_111290_896367'
IDS = ['ma-111290_896367']


def openings(length, x, y, eave, base):
    if length < 1.65 or eave < 2.4:
        return []
    fmt = dict(frame='#d0c9b8', glass='#444e4d', depth=.17, head=None)
    if x < -10.15 and y < -1.5 and length > 4.3:
        return [W(length * .5, 3.15, .15, 2.25, door=True,
                  leaf='#a89e8a', garage=True, **fmt)]
    if -8 < x < -6 and y > 5.5 and length > 2.4:
        return [W(length * .5, 1.0, .15, 2.25, door=True,
                  leaf='#695643', **fmt)]
    if length > 4.6:
        return [W(length * k, 1.48, .89, 2.25, bars=(1, 1), **fmt)
                for k in (.29, .71)]
    return [W(length * .5, min(1.3, length * .64), .95, 2.19,
              bars=(0, 1), **fmt)]


SETTINGS = dict(
    angle=9, low=3.62, wall='#b5a58b', trim='#cfc9bb', roof='#98958c',
    flat='#d7d6cb',
    grade=lambda a, b: -.31,
    openings=openings,
    wings=[
        ((-10.6, -10.6, -1.2, 5.8), (.633, 10.598, -.669, 2.740, .755, 11.606, -.350, 8.800)),
        ((-10.6, -3.4, 11.5, 9.9), (.649, 7.293, -.660, 10.715, .208, 7.128, -.437, 8.498)),
    ],
)


def draw(mesh, record, lod, pieces):
    house(record, lod, mesh, SETTINGS)


draw.angle = SETTINGS['angle']
build = turned(draw)
