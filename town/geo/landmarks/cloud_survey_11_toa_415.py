"""Middle Street ranch whose north projection meets the main gable.

MEASURED: west–east main ridge, north cross roof and changes in wall grade.
FOUND: MassGIS 2025 aerial shows the T-plan, south solar array and west drive.
INFERRED: driveway return is the approach to the main door.
MADE UP: siding, trim, door and window layouts where the aerial cannot resolve them.
"""
from pathlib import Path
import sys


sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble
from cloud_survey_11_common import dress_house, finish_joins
from math import cos, radians, sin
from shapely import box

NAME = "cloud_survey_11_toa_415"
IDS = ["toa-415"]
ANGLE = -6.56
ROOF = "#797875"
TRIM = "#f0ebd6"
SIDING = "#a7b5a0"
SLOT = "roof_asphalt"


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    roof_parts = [
        angled(((-12, 6.25, -9.3, 2.8), [(0,.57,8.49), (0,-.57,4.60)],
                SLOT, ROOF), ANGLE),
        angled(((6.25, 10.15, -9.3, 2.8), [(0,.57,7.62), (0,-.56,4.36)],
                SLOT, ROOF), ANGLE),
        angled(((-3.55, 8.10, 6.50, 13.45),
                [(0,.37,3.81),(0,-.45,11.01),(.47,0,7.47),(-.62,0,9.63)],
                SLOT, "#83807a"), ANGLE),
        angled(((-3.55, 8.1, 1.6, 6.50), [(.43,.06,3.37),(-.42,.06,5.72)],
                SLOT, "#83807a"), ANGLE),
    ]
    wall_details = {
        0: ((1.7,1.25,.50,1.1,False),),
        2: ((1.55,.96,.05,2.1,True),),
        4: ((1.6,1.15,.47,1.05,False),),
        5: ((1.67, 1.03, 0.7, 1.36, False),
            (3.77, 1.03, 0.7, 1.36, False),
            (6.02, 1.03, 0.7, 1.36, False),
            (8.23, 1.03, 0.7, 1.36, False),
            (9.81, 1.03, 0.7, 1.36, False)),
        6: ((1.27, 1.03, 0.7, 1.36, False),
            (3.2, 1.03, 0.7, 1.36, False),
            (5.48, 1.06, 0.01, 2.1, True)),
        8: ((1.5, 1.06, 0.05, 2.1, True),),
        9: ((1.62, 1.03, 0.7, 1.36, False),
            (3.84, 1.03, 0.7, 1.36, False),
            (6.22, 1.03, 0.7, 1.36, False),
            (8.19, 1.03, 0.7, 1.36, False)),
        10: ((1.72, 1.03, 0.7, 1.36, False),
            (4.24, 1.03, 0.7, 1.36, False),
            (6.94, 1.03, 0.7, 1.36, False),
            (9.51, 1.03, 0.7, 1.36, False)),
        11: ((2.47, 1.03, 0.7, 1.36, False),
            (5.78, 1.03, 0.7, 1.36, False),
            (9.36, 1.03, 0.7, 1.36, False),
            (12.85, 1.03, 0.7, 1.36, False),
            (16.49, 1.03, 0.7, 1.36, False),
            (19.73, 1.03, 0.7, 1.36, False)),
        12: ((2.8,1.60,.53,1.1,False),(7.1,1.5,.53,1.1,False)),
    }
    def facade(index, length):
        return -.60, wall_details.get(index, ())

    assemble(mesh, ring, lod, roof_parts, facade, SIDING, TRIM)
    upper = {
        6: ((3.2, 0.84, 3.06, 1.06),)
    }
    dress_house(mesh, record["ring"], roof_parts, lod, wall_details, upper, TRIM,
                (6, 5.48, 0.01), '#53654b', hood='gable', footing=-0.6)
    finish_joins(mesh, record["ring"], roof_parts, SIDING, TRIM,
                 join_region=box(-3.2, 1.45, -.5, 4.2))
    # The rectangular array sits close to the south roof slope.
    c, s = cos(radians(ANGLE)), sin(radians(ANGLE))
    def xyz(x,y,z):
        return c*x-s*y, s*x+c*y, z

    # Close the central face of the north roof step. The assembler closes
    # its tapered ends, where the adjoining polygons share exact edges.
    for left, right in ((-2.67, 2.35/.85), (2.35/.85, 5.51)):
        neck = lambda x: min(.43*x+3.76, -.42*x+6.11)
        mesh.poly([xyz(left,6.5,neck(left)), xyz(right,6.5,neck(right)),
                   xyz(right,6.5,6.215), xyz(left,6.5,6.215)],
                  "clapboard", SIDING)

    # The lower east wing leaves an exposed rake along the main roof.
    for first, last in zip((-9.08, -3.417, -2.885), (-3.417, -2.885, 1.60)):
        main = lambda y: min(.57*y+8.49, -.57*y+4.60)
        wing = lambda y: min(.57*y+7.62, -.56*y+4.36)
        mesh.poly([xyz(6.25,first,wing(first)), xyz(6.25,last,wing(last)),
                   xyz(6.25,last,main(last)), xyz(6.25,first,main(first))],
                  "clapboard", SIDING)

    def solar(xa, xb, ya, yb, color, offset):
        mesh.poly([(c*x-s*y,s*x+c*y,.57*y+8.49+offset) for x,y in
                   ((xa,ya),(xb,ya),(xb,yb),(xa,yb))], "metal", color)
    solar(-7.05,4.6,-8.48,-5.06,"#343b41",.08)
    if not lod:
        for n in range(1,9):
            x = -7.05+n*(11.65/9)
            solar(x-.016,x+.016,-8.48,-5.06,"#687278",.088)
        solar(-7.05,4.6,-6.79,-6.75,"#687278",.088)
