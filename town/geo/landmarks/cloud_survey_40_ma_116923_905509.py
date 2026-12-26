"""Olympia Oaks, southwest block.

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

NAME = 'cloud_survey_40_ma_116923_905509'
IDS = ['ma-116923_905509']
build = measured_block(((-7.86, -0.117, 9.05), (11.58, -0.112, 9.09)), 2.43, -1, -1,
                       (-11.7, -4.8, 2.7, 9.2), panel_roof=None, link_ridges=(-0.259, 0.006))
