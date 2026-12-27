"""Swallow Farms Cape with a long ridge facing the south entrance walk.

MEASURED: two levels along the main ridge and short roofs at both approaches.
FOUND: MassGIS 2025 aerial shows dark shingles, light trim and south access.
INFERRED: south center is the entrance and west faces the drive.
MADE UP: doors, sash patterns and the rear elevation.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_11_common import house

NAME = "cloud_survey_11_toa_382"
IDS = ["toa-382"]

def build(record, lod, mesh, pieces):
    a = 16.45
    roofs = [
        (16.45, (-14.0, -1.35, -6.6, 4.98), [(0.0049, 0.9785, 8.9383), (-0.024, -0.8244, 7.4211)], '#5a6261'),
        (16.45, (-4.0, 13.65, -6.6, 4.16), [(0.0022, 0.9278, 10.014), (0.0113, -0.4601, 8.1058)], '#555e5b'),
        (16.45, (13.05, 16.0, -1.77, 4.16), [(-0.24, 0.0747, 7.3915)], '#58615d'),
        (16.45, (-6.37, 3.32, 2.84, 10.25), [(0.9963, -0.0138, 9.095), (-0.9022, -0.0374, 7.3336), (-0.181, -0.8933, 11.3889)], '#56605b'),
        (16.45, (-5.15, 2.4, -6.62, 1.7), [(0.9842, 0.0575, 8.7024), (-0.8814, -0.0519, 7.5478)], '#59605d'),
        (16.45, (6.78, 12.89, -6.58, -1.75), [(0.9822, -0.0203, -1.4583), (-0.9314, 0.0224, 17.2059)], '#515954'),
    ]
    windows = {
        0: ((1.55, 1.03, 0.7, 1.36, False),
            (3.76, 1.03, 0.7, 1.36, False),
            (6.54, 1.03, 0.7, 1.36, False),
            (8.77, 1.03, 0.7, 1.36, False),
            (10.88, 1.03, 0.7, 1.36, False)),
        4: ((2.0,1.24,.52,1.15,False),(4.65,.95,.04,2.1,True)),
        6: ((2.1,1.2,.54,1.15,False),(4.6,1.2,.54,1.15,False)),
        7: ((3.0, 2.49, 0.04, 2.1, True),
            (6.5, 1.03, 0.7, 1.36, False),
            (8.35, 1.03, 0.7, 1.36, False),
            (10.05, 1.03, 0.7, 1.36, False)),
        8: ((1.75, 1.03, 0.7, 1.36, False),
            (4.22, 1.03, 0.7, 1.36, False),
            (7.2, 1.18, 0.59, 1.52, False),
            (9.7, 1.18, 0.59, 1.52, False),
            (14.9, 1.18, 0.59, 1.52, False),
            (17.72, 1.18, 0.59, 1.52, False),
            (20.25, 1.03, 0.7, 1.36, False),
            (23.08, 1.03, 0.7, 1.36, False),
            (25.41, 1.03, 0.7, 1.36, False),
            (12.15, 1.06, 0.06, 2.1, True)),
        11: ((2.3,1.48,.59,1.20,False),),
    }
    upper = {
        8: ((11.32, 0.88, 3.03, 1.32), (13.14, 0.88, 3.03, 1.32), (22.19, 0.93, 3.02, 1.31), (23.83, 0.93, 3.02, 1.31)),
        7: ((5.28, 0.88, 3.03, 1.25),),
        4: ((3.0, 0.85, 2.64, 1.13),)
    }
    house(mesh, record, lod, roofs, windows, "#bccda8", "#fff4de", -0.65,
          upper, (8, 12.15, 0.06), '#405d53', hood='gable', shutters=(8,))
