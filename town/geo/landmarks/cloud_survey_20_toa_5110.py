"""Townehouse of Amherst, south row.

MEASURED: surveyed ring, five fitted gables and two lower shed ends, parking-side approach.
FOUND: brick base, pale siding, asphalt shingles, shutters and recessed doors.
https://www.townehouseofamherst.com/
INFERRED: entrance width, exact window counts and material variation for this row.
MADE UP: minor lamps and the placement of individual window frames on unseen faces.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_20_common import row

NAME = 'cloud_survey_20_toa_5110'
IDS = ['toa-5110']


def build(record, lod, mesh, pieces):
    row(record, lod, mesh, 9.0, [-23.40, -11.10, -5.30, 5.40, 11.10, 23.40],
        [(0, 0, 0), (-.18, 7.19, .40), (1.83, 7.27, .43), (.06, 7.15, .40),
         (1.74, 7.27, .43), (-.34, 7.22, .40), (0, 0, 0)],
        end_sheds=((-26.7, 2.86, .36), (26.8, 2.85, .34)))
