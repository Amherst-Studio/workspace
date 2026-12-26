"""Townehouse of Amherst, east row beside the central parking aisle.

MEASURED: footprint and independent roof-plane fits from this row's scan.
FOUND: matching stepped row and west approach in the aerial, façade family in
the HOA gallery at https://www.townehouseofamherst.com/.
INFERRED: this row's precise opening rhythm and courtyard-side treatment.
MADE UP: individual wall lamps, door shades and unphotographed end details.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_20_common import row

NAME = 'cloud_survey_20_toa_5149'
IDS = ['toa-5149']


def build(record, lod, mesh, pieces):
    row(record, lod, mesh, -80.65, [-11.1, -5.3, 5.5, 11.2],
        [(-.13, 7.14, .41), (1.75, 7.04, .40), (-.08, 6.92, .38),
         (1.59, 7.06, .41), (-.60, 7.17, .41)])
