"""2012 Hadley ranch exterior. LOOKS UNPROVEN.

MEASURED: scan and aerial show a main hip with intersecting lower hips.
FOUND: 2025 MassGIS shows gray shingle tones and west drive apron.
INFERRED: garage faces the apron. Door, sash and siding are unverified.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_14_common import ranch


NAME = 'cloud_survey_14_hadley_2012_ranch'
IDS = ['ma-110315_898416']
ELEVATIONS = {
    0: [('window',.51,1.16)],
    1: [('short',.28,.9),('window',.72,1.35)],
    2: [('window',.32,1.40),('window',.69,1.18)],
    4: [('window',.52,1.45)],
    7: [('patio',.56,1.94)],
    9: [('short',.52,.82)],
    10: [('window',.53,1.36)],
    11: [('door',.23,1.24),('window',.65,1.94)],
    12: [('short',.57,1.12)],
    13: [('garage',.28,2.62),('garage',.72,2.62)],
}


def build(record, lod, m, pieces):
    ranch(record,lod,m,eave=3.67,pitch=32,siding='#a5a99c',trim='#e5dfd0',
          shingles='#a3a39c',elevations=ELEVATIONS)
