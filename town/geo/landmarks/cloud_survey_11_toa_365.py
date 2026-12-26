"""South East Street outbuilding with flat rear and red cross-gable roofs.

MEASURED: two perpendicular ridges and a nearly level rear roof in the point cloud.
FOUND: MassGIS 2025 aerial shows the charcoal and muted red roofs above the yard.
INFERRED: working openings face the open yard to the west and south.
MADE UP: wall colours, cladding, service doors and window placements.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble
from old_campus_common import bx, face

NAME = "cloud_survey_11_toa_365"
IDS = ["toa-365"]
ANGLE = 27.56
WALL = "#a4a198"
TRIM = "#cdc6b7"


def build(record, lod, mesh, pieces):
    volumes = [
        angled(((-9.1,10.3,-.01,17.45),[(.006,-.025,7.23)],
                "roof_membrane","#484c4f"), ANGLE),
        angled(((-14.0,10.25,-9.8,6.0),[(0,.63,11.42),(0,-.50,8.06)],
                "roof_seam","#794e46"), ANGLE),
        angled(((-4.9,13.8,-17.05,-4.27),[(.65,0,1.70),(-.44,0,8.65)],
                "roof_asphalt","#646464"), ANGLE),
    ]
    edges = {
        0: ((2, .95, .05, 2.1, True),),
        1: ((3.0, 1.3, .7, 1.1, False),(7, 2.7, .01, 2.65, True),
            (11.3, 1.24, .7, 1.1, False)),
        2: ((3.8, 1.2, .7, 1.1, False),),
        4: ((1.45, .94, .05, 2.1, True),),
        6: ((3.15, 2.5, .05, 2.48, True),(9, 2.8, .05, 2.5, True)),
        7: ((3.2, 1.16, .7, 1.1, False),(8.2, 1.26, .7, 1.1, False)),
        9: ((4.4, 1.14, .63, 1.1, False),),
        11: ((5.8, 1.1, .7, 1.1, False), (8.2, .96, .07, 2.1, True)),
        12: ((3.7, 1.24, .66, 1.1, False),(9.3, 1.24, .66, 1.1, False),
             (14.0, 1.24, .66, 1.1, False)),
        13: ((3.7, 1.23, .58, 1.1, False),(8.1, 1.1, .58, 1.1, False)),
    }
    def facade(index, length):
        return -.70, edges.get(index, ())
    assemble(mesh, record["ring"], lod, volumes, facade, WALL, TRIM, "metal_panel")

    if not lod:
        # Two low bollards stand just outside the yard-side service door.
        ring = record["ring"]
        def service_detail(frame, length):
            for center in (5.40, 8.60):
                bx(frame, center-.06, center+.06, .27, .39, -.10, .83,
                   "#777369", "metal_panel")
        face(mesh, ring[1], ring[2], service_detail)
