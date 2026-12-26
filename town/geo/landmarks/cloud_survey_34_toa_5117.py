"""Townehouse of Amherst, north parking row.

MEASURED: surveyed walls, five gable runs and two lower end roofs.
FOUND: parking approach on the south, two bays projecting into the lawn.
INFERRED: brick, pale siding and shutters from the measured Townehouse family.
MADE UP: exact opening positions, porch fittings and service details.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_20_common import row

NAME = 'cloud_survey_34_toa_5117'
IDS = ['toa-5117']


def build(record, lod, mesh, pieces):
    row(
        record, lod, mesh, 9.0,
        [-23.37, -11.09, -5.29, 5.40, 11.13, 23.37],
        [(0, 0, 0), (.17, 7.12, .43), (1.61, 7.11, .42),
         (.18, 7.05, .43), (1.55, 7.14, .43), (.10, 7.13, .45),
         (0, 0, 0)],
        end_sheds=((-26.74, 2.51, .35), (26.85, 2.50, .35)),
    )
