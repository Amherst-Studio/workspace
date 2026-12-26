"""Olympia Oaks, southeast block.

MEASURED: footprint, two transverse gable ridges, center and link roof heights.
FOUND: MassGIS 2025 aerial footprint and stores, Way Finders gallery white
clapboards and trim, dark gable stores and gray asphalt roofs. The aerial shows solar panels on the south roof plane of the north cross-gable.
INFERRED: parking side entry from walks and outbuildings. Court side rhythm
continues the gallery treatment.
MADE UP: exact window positions, entrance trim and ground fixtures.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_40_common import measured_block

NAME = 'cloud_survey_40_ma_116956_905502'
IDS = ['ma-116956_905502']
build = measured_block(((-6.77, 0.094, 9.12), (12.52, 0.088, 9.09)), 3.24, -1, 1,
                       (-10.4, -3.5, 3.1, 10.1), panel_roof=1, link_ridges=(-0.495, -1.157))
