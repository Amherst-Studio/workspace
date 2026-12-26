"""Middle Street contemporary with long roofs beside a recessed south patio.

MEASURED: continuous middle roof and two higher wings in the scan.
FOUND: MassGIS 2025 aerial shows the patio notch, roof arrays and north drive.
INFERRED: hall and entry on the drive side and wider openings on the patio.
MADE UP: openings, siding, doors and trim.
"""
from math import cos, radians, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble

NAME = "cloud_survey_11_toa_506"
IDS = ["toa-506"]
ANGLE = -6.55
ROOF = "#7e807e"
WALL = "#ad9b85"
TRIM = "#c8c4b6"


def build(record, lod, mesh, pieces):
    volumes = [
        angled(((-20.4,-11.3,-5.15,4.60),
                [(.69,0,18.82),(-.64,0,-3.98)], "roof_asphalt", ROOF), ANGLE),
        angled(((-13.0,11.1,-5.05,4.60),
                [(0,.56,5.24),(0,-.21,6.94)], "roof_asphalt", ROOF), ANGLE),
        angled(((3.0,13.9,4.15,7.45),
                [(0,-.16,4.50)], "roof_asphalt", "#858582"), ANGLE),
        angled(((9.0,15.45,-9.60,4.70),
                [(.53,0,1.02),(-.73,0,16.50)], "roof_asphalt", ROOF), ANGLE),
    ]
    openings = {
        1: ((1.9,1.35,.52,1.12,False),(5.0,.98,.02,2.10,True),
            (8.2,1.23,.52,1.10,False)),
        3: ((2.7,1.13,.52,1.10,False),(5.7,1.06,.02,2.1,True),
            (8.8,1.45,.52,1.10,False),(12.45,1.5,.52,1.10,False)),
        5: ((1.7,1.2,.57,1.1,False),(5.5,1.2,.57,1.1,False)),
        6: ((2.6,1.3,.67,1.10,False),(5.9,1.4,.67,1.10,False)),
        7: ((3.2,1.6,.56,1.12,False),(5.8,1.15,.56,1.10,False)),
        11: ((1.5,1.4,.48,1.12,False),(4.5,2.05,.02,2.1,True)),
        13: ((2.3,1.4,.6,1.12,False),(5.4,2.1,.02,2.1,True),
             (9.2,1.5,.6,1.1,False)),
        15: ((2.5,1.35,.51,1.1,False),),
        16: ((3.5,1.30,.51,1.1,False),(8.7,1.25,.51,1.1,False)),
    }
    def facade(index, length):
        return -.58, openings.get(index, ())
    assemble(mesh, record["ring"], lod, volumes, facade, WALL, TRIM)
    c, s = cos(radians(ANGLE)), sin(radians(ANGLE))
    def xyz(x,y,z):
        return c*x-s*y, s*x+c*y, z

    # Cladding on the two visible returns above the lower northern roof.
    def north_step(a,b,y,left,right):
        if b > a:
            mesh.poly([xyz(b,y,4.50-.16*y), xyz(a,y,4.50-.16*y),
                       xyz(a,y,left), xyz(b,y,right)], "clapboard", WALL)

    north_step(3.13,9.0,4.60,5.974,5.974)
    north_step(9.0,12.2857,4.70,5.79,7.53)
    north_step(12.2857,13.66,4.70,7.53,6.53)

    # The lower central slope meets the east wing's blank side wall.
    # Split where the roof planes cross so an edge does not turn inside out.
    edge_z = .53*9.0+1.02
    for low, high, base_low, base_high in (
        (-4.11, (.53*9.0+1.02-5.24)/.56, 5.24-.56*4.11, edge_z),
    ):
        mesh.poly([xyz(9,high,base_high), xyz(9,low,base_low),
                   xyz(9,low,edge_z)], "clapboard", WALL)

    def panel(a,b,d,e):
        mesh.poly([(c*x-s*y,s*x+c*y,.56*y+5.33) for x,y in
                   ((a,d),(b,d),(b,e),(a,e))], "metal", "#3d4648")
    panel(-8.9,-4.2,-1.7,.2)
    panel(.32,7.55,-2.9,1.65)
