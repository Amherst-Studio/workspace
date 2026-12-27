"""South Amherst split level with a west wing and three stepped north–south roofs.

MEASURED: the scan resolves four ridges and the ground survey gives wall grades.
FOUND: MassGIS 2025 aerial shows pale shingles, solar arrays and the north drive.
INFERRED: entrance on the drive return, with a lower entrance at the rear.
MADE UP: wall materials, windows, trim and door placement.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, q, turned, wall

NAME = "cloud_survey_11_toa_357"
IDS = ["toa-357"]
SIDING, TRIM, ROOF = "#9abfc2", "#fff4dd", "#949596"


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
                    if x1-x0 > 2.1:
                        # The low gable faces the drive. A pale sectional garage
                        # leaf with a glazed top row follows that approach.
                        q(f,x0+.07,x1-.07,z+.05,z+1.98,.018,TRIM,"wood")
                        for zz in (z+.49,z+.93,z+1.37):
                            q(f,x0+.075,x1-.075,zz,zz+.021,.026,"#a7a49a","wood")
                        for j in range(4):
                            mid = x0+(x1-x0)*(j+.5)/4
                            q(f,mid-.22,mid+.22,z+1.56,z+1.84,.03,"#526a70","glass")
                    elif z+2.50 < top:
                        bx(f,x0-.34,x1+.34,.25,.87,grade-.11,z-.14,"#b5a992","concrete")
                        bx(f,x0-.25,x1+.25,.16,.62,grade-.10,z-.018,"#ded0b4","concrete")
                        for left,right in ((x0-.07,x0+.055),(x1-.055,x1+.07)):
                            q(f,left,right,z,z+2.16,.06,TRIM,"wood")
                        bx(f,x0-.32,x1+.32,.67,.78,z+2.30,z+2.43,TRIM,"wood")
                        f.poly([(x0-.32,-.78,z+2.43),(x1+.32,-.78,z+2.43),
                                (x1+.32,0,z+2.57),(x0-.32,0,z+2.57)],
                               "roof_asphalt","#635f56")
                        for x in (x0-.20,x1+.20):
                            bx(f,x-.054,x+.054,.64,.75,z-.13,z+2.30,TRIM,"wood")
                else:
                    x0,x1,z0,z1 = (opening[k] for k in ("x0","x1","z0","z1"))
                    bx(f,x0-.09,x0+.03,0,.075,z0,z1+.10,TRIM,"wood")
                    bx(f,x1-.03,x1+.09,0,.075,z0,z1+.10,TRIM,"wood")
                    bx(f,x0+.03,x1-.03,0,.078,z1-.025,z1+.10,TRIM,"wood")
                    bx(f,x0-.12,x1+.12,0,.115,z0-.075,z0+.015,TRIM,"wood")
    face(mesh, a, b, draw)


def window(x, width=1.2, bottom=.42):
    return W(x, width, bottom, bottom+1.32, frame=TRIM, depth=.13,
             bars=(0, 1), head=None, sill=False, glass="#4e626b")


def door(x, bottom, width=.96):
    return W(x, width, bottom, bottom+2.10, door=True, depth=.17, frame=TRIM,
             head=None, sill=False, glass="#605d53")


def gable(mesh, lod, limits, ridge, eaves, openings, panels=(), gable_sash=False):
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
    # These long eaves project beyond the split-level walls. The gable ends
    # and wing joins retain their existing edges.
    for x,sign,eave in ((x0,-1,left),(x1,1,right)):
        outside = x+sign*.31
        roof_edge = eave-(peak-eave)*.31/abs(x-ridge_x)
        band = [(x,y0,eave),(outside,y0,roof_edge),
                (outside,y1,roof_edge),(x,y1,eave)]
        mesh.poly(band[::sign], "roof_asphalt", ROOF)
        fascia = [(outside,y0,roof_edge-.13),(outside,y1,roof_edge-.13),
                  (outside,y1,roof_edge),(outside,y0,roof_edge)]
        mesh.poly(fascia[::sign],"wood",TRIM)
        mesh.poly([(p[0],p[1],p[2]-.13) for p in band[::-sign]],"wood",TRIM)
        near = [(x,y0,eave),(x,y0,eave-.13),
                (outside,y0,roof_edge-.13),(outside,y0,roof_edge)]
        far = [(x,y1,eave),(outside,y1,roof_edge),
               (outside,y1,roof_edge-.13),(x,y1,eave-.13)]
        mesh.poly(near[::sign], "wood", TRIM)
        mesh.poly(far[::sign], "wood", TRIM)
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
        if side == "north" and gable_sash:
            # Small upper sash show above the lower drive-side gable.
            def upper_sash(f,length):
                for center in (length*.37,length*.63):
                    low,high = 4.78,5.68
                    xlo,xhi = center-.40,center+.40
                    q(f,xlo,xhi,low,high,.024,"#4e626b","glass")
                    if not lod:
                        q(f,xlo-.071,xlo+.04,low,high+.073,.062,TRIM,"wood")
                        q(f,xhi-.04,xhi+.071,low,high+.073,.062,TRIM,"wood")
                        q(f,xlo+.04,xhi-.04,high-.037,high+.073,.062,TRIM,"wood")
                        q(f,xlo-.11,xhi+.11,low-.067,low+.025,.075,TRIM,"wood")
                        q(f,xlo+.04,xhi-.04,5.202,5.244,.061,TRIM,"wood")
            face(mesh,a,b,upper_sash)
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
          {"north": (window(1.20,1.02,-.11),door(4.0,-.97,2.65),
                     window(7.3,1.12,-.12),window(9.43,1.08,-.12)),
           "east": (window(4.1,1.25,.12),),
           "west": (door(4.8,-.65),)})
    gable(mesh, lod, (.31,9.55,-7.49,4.56), (4.90,7.18), (5.24,5.19),
          {"east": (window(2.2,1.35),window(6.0,1.5),window(9.1,1.4)),
           "west": (window(2.1,1.4,2.9),window(5.6,1.3,2.9),
                    door(9.95,-.29),window(9.95,1.05,2.9))},
          (5.32,9.23,-7.04,3.97,8), gable_sash=True)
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
    facade(mesh,(x0,y0),(.31,y0),west_height(y0),west_height(y0),lod,
           (window(3.3,1.65),window(8.0,1.55),window(12.2,1.25)))
    # Project the straight street-side eave over the entry wing.
    eave = west_height(y1)
    projection = .34
    fascia_z = eave-.45*projection
    mesh.poly([(x0,y1,eave),(x1,y1,eave),(x1,y1+projection,fascia_z),
               (x0,y1+projection,fascia_z)],"roof_asphalt",ROOF)
    mesh.poly([(x1,y1+projection,fascia_z-.13),(x0,y1+projection,fascia_z-.13),
               (x0,y1+projection,fascia_z),(x1,y1+projection,fascia_z)],"wood",TRIM)
    mesh.poly([(x1,y1,eave-.13),(x0,y1,eave-.13),(x0,y1+projection,fascia_z-.13),
               (x1,y1+projection,fascia_z-.13)],"wood",TRIM)
    facade(mesh,(x1,y1),(x0,y1),west_height(y1),west_height(y1),lod,
           (window(1.52,1.12,.47),window(4.07,1.12,.47),door(7.8,-.65),
            window(10.65,1.54,.44),window(12.34,.95,.47)))
    # The neck continues both planes only as far as the recessed return.
    return_y = 1.96
    for a,b in ((y0,ridge_y),(ridge_y,return_y)):
        mesh.poly([(x,y,west_height(y)) for x,y in
                   ((x1,a),(.31,a),(.31,b),(x1,b))], "roof_asphalt", ROOF)
    facade(mesh,(.31,return_y),(x1,return_y),west_height(return_y),
           west_height(return_y),lod)
    facade(mesh,(x1,return_y),(x1,y1),west_height(return_y),
           west_height(y1),lod)
    for a,b in ((y1,ridge_y),(ridge_y,y0)):
        facade(mesh,(x0,a),(x0,b),west_height(a),west_height(b),lod,
               (window(abs(b-a)/2,1.4),))


draw.angle = -8.9
build = turned(draw)
