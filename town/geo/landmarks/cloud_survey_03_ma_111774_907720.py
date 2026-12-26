"""River Drive farm shed, the middle long roof beside the field.

MassGIS and Esri aerials separate this shed from the similar building
to the north. The shared drive is on its east and a cleared apron is
visible at the south gable. The roof planes and shell are from lidar
and the survey ring. The siding and equipment door are inferred.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_03_common import gabled_barn
from mesh import Mesh

NAME = "cloud_survey_03_ma_111774_907720"
IDS = ["ma-111774_907720"]


def build(b, lod, m, pieces):
    gabled_barn(b, lod, m, yaw=.263035,
                west=(.69198, .01028, 7.93774), east=(-.66523, -.00851, 8.97975),
                roof="#a6aca2", wall="#776859", trim="#60584d",
                grade=-.43, doors=(3.7, 0))
    apron = Mesh()
    apron.box(-2.8, 3.5, -26.1, -23.01, -.415, -.15, "concrete", "#a09d8d")
    m.add(apron, yaw=.263035)
