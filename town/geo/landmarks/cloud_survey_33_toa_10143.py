"""Linked duplex at Canton Avenue.

MEASURED: roof axis and wing cuts from the supplied record and plane heights
from the scan. FOUND: the 2025 MassGIS exterior aerial shows the west approach,
the north wing's pale south roof run, and a pale cap on the east low roof.
INFERRED: west entrance. MADE UP: siding, doors, windows and service fixtures.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_33_common import Roof, draw_linked
from old_campus_common import turned

NAME = 'Canton Avenue linked duplex'
IDS = ['toa-10143']
ANGLE = -7.1
ASPHALT = ('roof_asphalt', '#82837c')
PALE = ('roof_seam', '#e6e4db')
ROOFS = (
    Roof((-30, -30, 30, -10.3), 0, -3.48, 4.71, (.292, .284), (ASPHALT,)*2),
    Roof((-30, -10.3, 1.61, -7.0), 0, -4.05, 4.94, (.29, .27), (ASPHALT,)*2),
    Roof((2.78, 14.47, 7.06, 20), 0, 4.89, 4.78, (.69, .69), (ASPHALT,)*2),
    Roof((-4.74, 4.83, -1.66, 7.05), 1, 6.74, 4.67, (.30, .35), (ASPHALT,)*2),
    Roof((-1.81, 4.75, 7.12, 14.50), 1, 6.83, 8.405, (1.27, .309), (PALE, ASPHALT)),
    Roof((-5.50, -.80, .54, 4.83), 0, -1.02, 7.17, (.348, .80), (ASPHALT,)*2),
    Roof((.54, -2.45, 7.25, 4.70), 0, 2.93, 5.125, (.30, .336), (ASPHALT,)*2),
    Roof((.21, -2.55, 30, 18.7), 0, 5.87, 5.10, (.078, .285), (ASPHALT,)*2),
    Roof((-30, -25, 30, 25), 1, -3.55, 5.09, (.307, .296), (ASPHALT,)*2),
)


def frontage(mid, normal, length):
    u, v = mid
    nx, _ = normal
    front = nx < -.45
    entry = front and u < -10.2 and -7.5 < v < 2.9 and length > 2.2
    grade = .13 if front else -.43 if v < -7 else -.23
    return front, entry, grade, v > 5


def draw(m, record, lod, pieces):
    draw_linked(m, record, lod, ANGLE, ROOFS, '#c2bfb4', frontage,
                ((4.45, -4.6, .48, .48, .39, 'metal', '#d5d1c5'),))


draw.angle = ANGLE
build = turned(draw)
