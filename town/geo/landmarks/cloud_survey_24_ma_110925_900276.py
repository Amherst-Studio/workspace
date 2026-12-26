"""Long agricultural building by the Norwottuck Rail Trail, Hadley.

MEASURED  Roof planes, ridge and footprint from the survey scan.
FOUND     MassGIS 2025 shows the standing gable, red west end, grey roof
          and solar array near the west end of the south slope.
INFERRED  Agricultural form from the aerial and adjacent cultivated rows.
MADE UP   Openings, loading hardware and the walls below the aerial view.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, wall

NAME = "cloud_survey_24_ma_110925_900276"
IDS = ["ma-110925_900276"]

RED = "#a46a5c"
FADED = "#9b6759"
ROOF = "#a4a49b"
TRIM = "#b7aea0"
FOUNDATION = "#858075"
DOOR = "#755148"
WEST, EAST = -23.20, 23.20
SOUTH, RIDGE, NORTH = -5.43, -0.74, 4.24
EAVE_S, PEAK, EAVE_N = 5.20, 8.52, 4.94


def loading_door(f, x, width, height, grade, lod):
    left, right = x - width / 2, x + width / 2
    q(f, left, right, grade, height, .025, DOOR, "wood")
    if lod:
        return
    for edge in (left, right):
        bx(f, edge-.07, edge+.07, -.012, .10, grade, height, TRIM, "wood", "b")
    bx(f, left-.08, right+.08, -.012, .14, height, height+.14, TRIM, "wood", "b")
    bx(f, left+.17, right-.17, .017, .06, height-.60, height-.48, RED, "wood", "")
    bx(f, x-.14, x+.14, .018, .08, grade+1.02, grade+1.07, "#a39782", "metal", "")
    bx(f, left-.05, right+.05, -.012, .24, grade-.09, grade+.025, FOUNDATION, "concrete", "d")
    bx(f, left-.09, right+.09, .09, .16, height+.14, height+.21, DOOR, "metal", "")


def elevation(f, length, top, color, grade, lod, entries, cargo):
    wall(f, length, grade+.28, top, color, entries, lod, "board_batten")
    q(f, 0, length, -.42, grade+.28, 0, FOUNDATION, "concrete")
    for x, width, height in cargo:
        loading_door(f, x, width, height, grade, lod)
    if not lod:
        bx(f, .03, .16, -.012, .06, grade+.27, top, TRIM, "wood", "b")
        bx(f, length-.16, length-.03, -.012, .06, grade+.27, top, TRIM, "wood", "b")
        for x in range(1, int(length)):
            if any(abs(x-c) <= w/2+.13 for c,w,_ in cargo):
                continue
            if any(o["x0"]-.05 <= x <= o["x1"]+.05 for o in entries):
                continue
            bx(f, x-.018, x+.018, -.012, .027, grade+.28, top-.02, color, "wood", "b")


def draw(m, record, lod, pieces):
    # The scan's common eave/ridge section is constant along the bar.
    profile = [(SOUTH,EAVE_S), (RIDGE,PEAK), (NORTH,EAVE_N)]
    for (a,h), (b,k) in zip(profile, profile[1:]):
        m.poly([(WEST,a,h),(EAST,a,h),(EAST,b,k),(WEST,b,k)], "roof_seam", ROOF)
    face(m, (WEST,SOUTH), (EAST,SOUTH), lambda f,l: elevation(
        f,l,EAVE_S,FADED,-.08,lod,
        [W(7.9,.96,.21,2.31,door=True,frame=TRIM,leaf=DOOR,depth=.12)],
        [(3.1,3.0,2.85),(30.6,3.45,3.28)]))
    face(m, (EAST,NORTH), (WEST,NORTH), lambda f,l: elevation(
        f,l,EAVE_N,RED,-.14,lod,[],[(39.3,3.20,3.12)]))
    for x, forward in ((EAST, True), (WEST, False)):
        points = [(x,SOUTH,EAVE_S),(x,RIDGE,PEAK),(x,NORTH,EAVE_N),
                  (x,NORTH,4.90),(x,SOUTH,4.90)]
        m.poly(points[::-1] if forward else points, "board_batten", FADED if forward else RED)
    face(m, (EAST,SOUTH), (EAST,NORTH), lambda f,l: elevation(
        f,l,4.90,FADED,.01,lod,[],[]))
    face(m, (WEST,NORTH), (WEST,SOUTH), lambda f,l: elevation(
        f,l,4.90,RED,-.14,lod,[],[(5.1,3.2,2.95)]))
    # A single distinct array is visible in the recent ortho. Its cells
    # stay on the measured slope and do not change the roof silhouette.
    slope = (PEAK-EAVE_S)/(RIDGE-SOUTH)
    for row in range(3):
        for col in range(7):
            a = WEST+2.9+col*.94
            v = SOUTH+.58+row*1.08
            b, w = a+.91, v+1.04
            low = EAVE_S+(v-SOUTH)*slope+.07
            high = EAVE_S+(w-SOUTH)*slope+.07
            m.poly([(a,v,low),(b,v,low),(b,w,high),(a,w,high)], "glass", "#32414a")


draw.angle = 6.74
build = turned(draw)
