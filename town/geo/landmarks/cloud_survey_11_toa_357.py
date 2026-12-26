"""South Amherst split level with a west wing and three stepped north–south roofs.

MEASURED: the scan resolves four ridges and the ground survey gives wall grades.
FOUND: MassGIS 2025 aerial shows pale shingles, solar arrays and the north drive.
INFERRED: entrance on the drive return, with a lower entrance at the rear.
MADE UP: wall materials, windows, trim and door placement.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, wall

NAME = "cloud_survey_11_toa_357"
IDS = ["toa-357"]
SIDING, TRIM, ROOF = "#b5b2a6", "#ddd9cd", "#949596"


def facade(mesh, a, b, za, zb, lod, openings=(), grade=-0.85):
    def draw(f, length):
        top = min(za, zb)
        wall(f, length, grade, top, SIDING, openings, lod, "clapboard")
        if abs(za - zb) > .01:
            f.poly([(0, 0, top), (length, 0, top),
                    (length, 0, zb) if zb > za else (0, 0, za)], "clapboard", SIDING)
        if not lod:
            bx(f, 0, length, 0, .025, grade - .25, grade + .22, "#9c9990", "concrete")
            for opening in openings:
                if opening.get("door"):
                    x0, x1, z = (opening[k] for k in ("x0", "x1", "z0"))
                    bx(f, x0-.14, x1+.14, 0, .35, z-.22, z, "#98988e", "concrete")
                    if x1 + .30 < length:
                        lamp(f, x1+.25, z+2.23)
    face(mesh, a, b, draw)


def window(x, width=1.2, bottom=.42):
    return W(x, width, bottom, bottom+1.1, frame=TRIM, depth=.13,
             bars=(0, 1), head=None, glass="#515e5d")


def door(x, bottom, width=.96):
    return W(x, width, bottom, bottom+2.10, door=True, depth=.17, frame=TRIM,
             head=None, sill=False, glass="#605d53")


def gable(mesh, lod, limits, ridge, eaves, openings, panels=()):
    x0, x1, y0, y1 = limits
    ridge_x, peak = ridge
    left, right = eaves

    def height(x):
        if x <= ridge_x:
            return left+(peak-left)*(x-x0)/(ridge_x-x0)
        return right+(peak-right)*(x1-x)/(x1-ridge_x)

    def plane(xa, xb, ya, yb, lift, slot, color):
        mesh.poly([(x, y, height(x)+lift) for x, y in
                   ((xa,ya), (xb,ya), (xb,yb), (xa,yb))], slot, color)

    plane(x0, ridge_x, y0, y1, 0, "roof_asphalt", ROOF)
    plane(ridge_x, x1, y0, y1, 0, "roof_asphalt", ROOF)
    for side, a, b, top in (("east", (x1,y0), (x1,y1), right),
                             ("west", (x0,y1), (x0,y0), left)):
        facade(mesh, a, b, top, top, lod, openings.get(side, ()))
    for side, y, direction in (("south",y0,1), ("north",y1,-1)):
        a, b = ((x0,y),(x1,y)) if direction == 1 else ((x1,y),(x0,y))
        top = min(eaves)
        facade(mesh, a, b, top, top, lod, openings.get(side, ()), grade=-1.05)
        profile = [(x0,y,top), (x1,y,top)]
        if right > top+.01:
            profile.append((x1,y,right))
        profile.append((ridge_x,y,peak))
        if left > top+.01:
            profile.append((x0,y,left))
        mesh.poly(profile[::direction], "clapboard", SIDING)
    if panels:
        xa, xb, ya, yb, rows = panels
        plane(xa, xb, ya, yb, .08, "metal", "#343c43")
        if not lod:
            for i in range(1, rows):
                y = ya+(yb-ya)*i/rows
                plane(xa, xb, y-.013, y+.013, .087, "metal", "#778083")
            mid = (xa+xb)/2
            plane(mid-.014, mid+.014, ya, yb, .087, "metal", "#778083")


def draw(mesh, record, lod, pieces):
    gable(mesh, lod, (-1.05,10.82,4.56,12.08), (5.0,4.27), (2.12,2.17),
          {"north": (door(4.0,-.97,2.65),window(8.7,1.2,-.15)),
           "east": (window(4.1,1.25,.12),),
           "west": (door(4.8,-.65),)})
    gable(mesh, lod, (.31,9.55,-7.49,4.56), (4.90,7.18), (5.24,5.19),
          {"east": (window(2.2,1.35),window(6.0,1.5),window(9.1,1.4)),
           "west": (window(2.1,1.4,2.9),window(5.6,1.3,2.9),
                    door(9.95,-.29),window(9.95,1.05,2.9))},
          (5.32,9.23,-7.04,3.97,8))
    gable(mesh, lod, (-.98,8.12,-14.66,-7.49), (5.28,6.02), (3.07,4.12),
          {"south": (window(1.75,1.2),door(4.2,.06),window(6.8,1.4)),
           "east": (window(2.0,1.35,.65),window(5.24,1.3,.65)),
           "west": (window(2.1,1.25,.43),)},
          (5.58,7.86,-14.21,-7.84,5))
    # The perpendicular west wing has an asymmetric roof and a shallow neck.
    x0, x1, y0, y1 = -17.30, -3.82, -2.71, 5.50
    ridge_y, peak = 1.07, 4.50
    def west_height(y):
        return peak - (.39 if y < ridge_y else .45)*abs(y-ridge_y)
    for a,b in ((y0,ridge_y),(ridge_y,y1)):
        mesh.poly([(x,y,west_height(y)) for x,y in
                   ((x0,a),(x1,a),(x1,b),(x0,b))], "roof_asphalt", ROOF)
    facade(mesh,(x0,y0),(x1,y0),west_height(y0),west_height(y0),lod,
           (window(3.3,1.65),window(8.0,1.55),window(12.2,1.25)))
    facade(mesh,(x1,y1),(x0,y1),west_height(y1),west_height(y1),lod,
           (door(7.8,-.65),window(10.5,1.25),window(14.4,1.65)))
    # Only the southern roof plane crosses the short connection.
    mesh.poly([(x,y,west_height(y)) for x,y in
               ((x1,y0),(.31,y0),(.31,1.96),(x1,1.96))], "roof_asphalt", ROOF)
    facade(mesh,(x1,y0),(.31,y0),west_height(y0),west_height(y0),lod)
    facade(mesh,(.31,1.96),(x1,1.96),west_height(1.96),west_height(1.96),lod)
    for x, direction in ((x0,-1),(x1,1)):
        for a,b in ((y0,ridge_y),(ridge_y,y1)):
            if direction < 0:
                a,b = b,a
            facade(mesh,(x,a),(x,b),west_height(a),west_height(b),lod,
                   (window(abs(b-a)/2,1.4),) if direction < 0 else ())


draw.angle = -8.9
build = turned(draw)
