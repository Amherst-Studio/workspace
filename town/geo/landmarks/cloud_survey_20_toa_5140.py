"""Townehouse of Amherst, west row beside the central parking aisle.

MEASURED: footprint and independent roof-plane fits from this row's scan.
FOUND: matching stepped row and east approach in the aerial, façade family in
the HOA gallery at https://www.townehouseofamherst.com/.
INFERRED: this row's precise opening rhythm and courtyard-side treatment.
MADE UP: individual wall lamps, door shades and unphotographed end details.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_20_common import row

NAME = 'cloud_survey_20_toa_5140'
IDS = ['toa-5140']


def build(record, lod, mesh, pieces):
    row(record, lod, mesh, 99.35, [-11.0, -5.2, 5.4, 11.3],
        [(-.13, 7.23, .40), (1.81, 7.19, .40), (-.10, 7.04, .37),
         (1.60, 7.17, .40), (-.60, 7.26, .41)])
