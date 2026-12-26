"""Older South East Street farmhouse with connected green roofs.

MEASURED: the clear portion of the 2015 scan shows the main ridge near 7.2 m.
FOUND: MassGIS 2025 aerial shows a green main roof and two narrow connected wings.
INFERRED: the northwest paved apron is the street approach.
MADE UP: wall cladding, door placements and rear openings.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_08_common import angled, assemble
from cloud_survey_11_common import dress_house, finish_eaves

NAME = "cloud_survey_11_toa_385"
IDS = ["toa-385"]
ANGLE = 41.9
ROOF = "#687d71"
WALL = "#eadcc8"
TRIM = "#fff2dd"


def build(record, lod, mesh, pieces):
    roofs = [
        angled(((-19.45, -0.53, -2.72, 10.85), [(0.4915, -0.003, 14.9099), (-0.0229, 0.31, 5.8404), (-0.0498, -0.4432, 8.8804)], "roof_seam", '#687d71'), ANGLE),
        angled(((-1.48, 7.15, -8.22, 1.75), [(-0.24, 0.21, 6.9348), (-0.015, -0.4676, 2.9631)], "roof_seam", '#5e7169'), ANGLE),
        angled(((6.85, 16.13, -8.22, -1.51), [(-0.0029, 0.489, 5.9858), (0.0064, -0.4753, 1.3912)], "roof_seam", '#687d71'), ANGLE),
        angled(((15.65, 25.45, -10.13, -1.51), [(0.06, 0.5228, 8.4223), (0.06, -0.7081, 1.4921)], "roof_seam", '#6d8178'), ANGLE),
    ]
    openings = {
        0: ((2.88, 1.03, 0.7, 1.36, False),
            (5.48, 1.03, 0.7, 1.36, False),
            (8.34, 1.03, 0.7, 1.36, False),
            (10.78, 1.03, 0.7, 1.36, False),
            (15.2, 1.03, 0.7, 1.36, False),
            (13.32, 1.06, 0.02, 2.1, True)),
        2: ((3.7,1.13,.67,1.12,False),(8.3,1.25,.67,1.10,False),
            (13.4,.94,.02,2.1,True)),
        4: ((3.4,1.17,.65,1.11,False),(6.95,1.20,.65,1.10,False)),
        5: ((2.7,1.20,.64,1.1,False),(6.1,.95,.02,2.1,True)),
        6: ((2.5,1.22,.50,1.10,False),(7.2,1.23,.52,1.1,False),
            (13.3,.96,.02,2.1,True)),
        8: ((2.1,1.24,.61,1.1,False),(4.55,1.21,.61,1.1,False)),
        9: ((4.0,.96,.02,2.1,True),(7.0,1.22,.52,1.1,False)),
        10: ((2.08, 1.03, 0.7, 1.36, False),
            (5.15, 1.16, 0.57, 1.57, False),
            (10.85, 1.16, 0.57, 1.57, False),
            (14.0, 1.03, 0.7, 1.36, False),
            (16.78, 1.03, 0.7, 1.36, False),
            (8.0, 1.06, 0.02, 2.1, True)),
        11: ((2.15, 1.03, 0.7, 1.36, False),
            (4.71, 1.03, 0.7, 1.36, False),
            (7.21, 1.03, 0.7, 1.36, False),
            (9.71, 1.03, 0.7, 1.36, False),
            (11.55, 1.03, 0.7, 1.36, False)),
    }
    def facade(index, length):
        return -.75, openings.get(index, ())
    assemble(mesh, record["ring"], lod, roofs, facade, WALL, TRIM)
    upper = {
        10: ((5.3, 0.91, 3.12, 1.26), (8.0, 0.89, 3.13, 1.26), (10.85, 0.91, 3.12, 1.26), (14.0, 0.91, 3.12, 1.26)),
        11: ((5.1, 0.88, 3.06, 1.33), (7.56, 0.88, 3.06, 1.33)),
        0: ((5.48, 0.9, 3.08, 1.31), (10.78, 0.9, 3.08, 1.31))
    }
    dress_house(mesh, record["ring"], roofs, lod, openings, upper, TRIM,
                (10, 8, 0.02), '#6f493c', hood='portico', footing=-0.75, shutters=(10,))
    finish_eaves(mesh, record["ring"], roofs, TRIM, minimum_height=2.25)

    # Gable cladding above the lower roofs at both service-wing returns.
    from math import cos, radians, sin
    c,s = cos(radians(ANGLE)),sin(radians(ANGLE))
    def middle(x,y):
        return min(-.0029*x+.489*y+5.9858,.0064*x-.4753*y+1.3912)

    for x, edge, direction, heights in (
        (7.15,(-7.94,-4.72,-3.49,-1.78),1,
         lambda x,y:min(-.24*x+.21*y+6.9348,-.015*x-.4676*y+2.9631)),
        (15.65,(-8.01,-6.06,-4.71,-1.71),-1,
         lambda x,y:min(.06*x+.5228*y+8.4223,.06*x-.7081*y+1.4921)),
    ):
        for a,b in zip(edge,edge[1:]):
            def xyz(y,z):
                return c*x-s*y,s*x+c*y,z
            lo_a,lo_b = middle(x,a),middle(x,b)
            hi_a,hi_b = max(lo_a,heights(x,a)),max(lo_b,heights(x,b))
            vertices = [xyz(a,lo_a),xyz(b,lo_b)]
            if hi_b-lo_b > .01:
                vertices.append(xyz(b,hi_b))
            if hi_a-lo_a > .01:
                vertices.append(xyz(a,hi_a))
            if len(vertices)>2:
                mesh.poly(vertices[::direction], "clapboard", WALL)
