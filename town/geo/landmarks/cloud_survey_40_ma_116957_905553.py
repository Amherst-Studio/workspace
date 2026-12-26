"""Olympia Oaks, northeast block.

MEASURED: ring, two transverse roof ridges and the tall and low longitudinal roofs.
FOUND: 2025 MassGIS aerial and Way Finders exterior gallery show the asphalt gables,
white clapboards, white casings, dark stores.
INFERRED: eastern parking access from paths and stores. West garden elevation
continues the same gable and sash treatment.
MADE UP: casings, exact sash and door positions, lights and rear service details.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_40_common import measured_block

NAME = 'cloud_survey_40_ma_116957_905553'
IDS = ['ma-116957_905553']
build = measured_block(((-13.67,-.068,9.12),(5.68,-.060,8.98)), -4.28, 1, 1,
                       (-12.9,-6.6,.7,8.0))
