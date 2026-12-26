"""Cold Springs Lane green roof field shed.

MassGIS shows a continuous green gable roof in a clearing, with an
approach from the west end. Shell dimensions and both roof planes
are from the survey. Board siding and the equipment door are inferred.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_03_common import gabled_barn

NAME = "cloud_survey_03_ma_111691_908311"
IDS = ["ma-111691_908311"]


def build(b, lod, m, pieces):
    gabled_barn(b, lod, m, yaw=-1.400125,
                west=(.69070, .00961, 8.19152), east=(-.70440, .00052, 9.41229),
                roof="#9ac0a3", wall="#7d7667", trim="#555b50",
                grade=-.53, doors=(3.3, 0))
