"""Olympia Oaks, northwest block.

MEASURED: footprint, two transverse gable ridges, center and link roof heights.
FOUND: MassGIS 2025 aerial footprint and stores, Way Finders gallery white
clapboards and trim, dark gable stores and gray asphalt roofs.
INFERRED: parking side entry from walks and outbuildings. Court side rhythm
continues the gallery treatment.
MADE UP: exact window positions, entrance trim and ground fixtures.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_40_common import measured_block

NAME = 'cloud_survey_40_ma_116925_905551'
IDS = ['ma-116925_905551']
build = measured_block(((-14, 0.039, 9.06), (5.31, 0.051, 9.02)), -4.73, 1, -1,
                       (-13.2, -6.6, 0.4, 7.6), panel_roof=None, link_ridges=(-0.801, 0.846))
