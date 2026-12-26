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
        0: ((2.3,1.22,.58,1.18,False),(6.1,1.13,.58,1.18,False),
            (10.7,1.38,.56,1.22,False)),
        4: ((2.0,1.24,.52,1.15,False),(4.65,.95,.04,2.1,True)),
        6: ((2.1,1.2,.54,1.15,False),(4.6,1.2,.54,1.15,False)),
        7: ((3.1,2.46,.04,2.16,True),(7.1,1.22,.55,1.13,False)),
        8: ((3.7,1.34,.55,1.22,False),(8.0,1.34,.55,1.22,False),
            (12.15,1.18,.06,2.1,True),(16.55,1.48,.56,1.20,False),
            (22.1,1.32,.56,1.19,False),(25.3,1.24,.56,1.19,False)),
        11: ((2.3,1.48,.59,1.20,False),),
    }
    house(mesh, record, lod, roofs, windows, "#bab9ae", "#e0dbcf", -.65)
