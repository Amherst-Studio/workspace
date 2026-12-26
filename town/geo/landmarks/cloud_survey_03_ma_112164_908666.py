"""Cold Springs Lane field barn: survey ring and two laser fitted roof planes.

MassGIS orthophotos show a long grey gable roof, a field track along
the west side and a lighter strip near its south end. Wall cladding,
vent boards and equipment doors are inferred for this tobacco barn.
"""

from math import atan2, cos, sin

from mesh import Mesh

NAME = "cloud_survey_03_ma_112164_908666"
IDS = ["ma-112164_908666"]

YAW = atan2(9.0, 78.5)
WEST = (0.6975, 0.00137, 9.8816)
EAST = (-0.7155, -0.00156, 11.3459)
WALL = "#716b60"
TRIM = "#666258"
ROOF = "#c3c9c5"
GRADE = -0.47


def height(x, y, plane):
    a, b, c = plane
    return a * x + b * y + c


def ridge(y):
    return (height(0, y, EAST) - height(0, y, WEST)) / (WEST[0] - EAST[0])


def build(b, lod, m, pieces):
    shell = Mesh()
    c, s = cos(YAW), sin(YAW)
    aligned = [(c*x+s*y, -s*x+c*y) for x, y in b["ring"]]
    left, right = min(x for x, y in aligned), max(x for x, y in aligned)
    south, north = min(y for x, y in aligned), max(y for x, y in aligned)
    west_s, west_n = height(left, south, WEST), height(left, north, WEST)
    east_s, east_n = height(right, south, EAST), height(right, north, EAST)
    rs, rn = ridge(south), ridge(north)
    peak_s, peak_n = height(rs, south, WEST), height(rn, north, WEST)

    sw, se, ne, nw = (left, south), (right, south), (right, north), (left, north)
    shell.poly([(*sw, GRADE), (*nw, GRADE), (*ne, GRADE), (*se, GRADE)], "concrete", "#747169")
    shell.poly([(*sw, GRADE), (*se, GRADE), (*se, east_s), (rs, south, peak_s), (*sw, west_s)],
               "board_batten", WALL)
    shell.poly([(*ne, GRADE), (*nw, GRADE), (*nw, west_n), (rn, north, peak_n), (*ne, east_n)],
               "board_batten", WALL)
    shell.poly([(*nw, GRADE), (*sw, GRADE), (*sw, west_s), (*nw, west_n)], "board_batten", WALL)
    shell.poly([(*se, GRADE), (*ne, GRADE), (*ne, east_n), (*se, east_s)], "board_batten", WALL)
    shell.poly([(*sw, west_s), (rs, south, peak_s), (rn, north, peak_n), (*nw, west_n)],
               "roof_seam", ROOF)
    shell.poly([(rs, south, peak_s), (*se, east_s), (*ne, east_n), (rn, north, peak_n)],
               "roof_seam", ROOF)

    # The roof cap follows the meeting line of the two fitted planes.
    cap = .095
    shell.poly([(rs-cap, south, peak_s-.035), (rs, south, peak_s+.055),
                (rn, north, peak_n+.055), (rn-cap, north, peak_n-.035)],
               "roof_seam", "#a8b3ae")
    shell.poly([(rs, south, peak_s+.055), (rs+cap, south, peak_s-.035),
                (rn+cap, north, peak_n-.035), (rn, north, peak_n+.055)],
               "roof_seam", "#a8b3ae")

    for x, face in ((left, -1), (right, 1)):
        shell.box(x, x+face*.035, south, north, GRADE, .24, "concrete", "#898478", "l" if face > 0 else "r")
    for y, face in ((south, -1), (north, 1)):
        shell.box(left, right, y, y+face*.035, GRADE, .24, "concrete", "#898478", "f" if face > 0 else "b")

    if not lod:
        # Raised boards read at walking distance. The openings and their
        # positions are unverified, so keep the wall treatment restrained.
        for x, face, plane in ((left, -1, WEST), (right, 1, EAST)):
            for i in range(1, 145):
                y = south + (north-south)*i/145
                shell.box(x, x+face*.023, y-.026, y+.026, .25,
                          height(x, y, plane)-.09, "wood", TRIM, "l" if face > 0 else "r")
        for y, face, center in ((south, -1, rs), (north, 1, rn)):
            for i in range(1, 25):
                x = left + (right-left)*i/25
                bottom = 3.2 if abs(x-center) < 1.65 else .25
                shell.box(x-.026, x+.026, y, y+face*.023, bottom,
                          height(x, y, WEST if x < center else EAST)-.09,
                          "wood", TRIM, "f" if face > 0 else "b")
            shell.box(center-1.65, center+1.65, y, y+face*.065, .11, 3.19, "wood", "#605a50")
            shell.box(center-.024, center+.024, y+face*.065, y+face*.087, .12, 3.18, "wood", "#49453d")
            shell.box(center-1.80, center+1.80, y, y+face*.11, 3.19, 3.29, "wood", TRIM)
            for dx in (-.27, .27):
                shell.box(center+dx-.028, center+dx+.028, y+face*.06, y+face*.13, 1.16, 1.34,
                          "metal", "#454540")
    m.add(shell, yaw=YAW)
