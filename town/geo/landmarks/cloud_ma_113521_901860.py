"""Historical Cape roof sections, pending B24 verification of the eastern cuts."""
from math import cos, sin

from shapely import LineString, Polygon
from shapely.ops import split

NAME = "Cape with east shed and south cross return"
IDS = ["ma-113521_901860"]


def roof_faces(b):
    c, s = cos(-0.05957), sin(-0.05957)
    outline = Polygon([(c*x+s*y, c*y-s*x) for x, y in b["ring"]])
    west = (0.595, -0.003, 5.923)
    east = (-0.615, 0.004, 6.651)
    shed = (-0.159, -0.001, 6.317)
    low_w = (0.565, -0.001, 5.284)
    low_e = (-0.594, -0.004, 3.361)
    apron = (-0.314, -0.029, 3.483)
    return_n = (-0.010, -0.544, 0.269)
    return_s = (-0.004, 0.435, 7.242)

    def height(f, x, y):
        return f[0]*x + f[1]*y + f[2]

    def seam(f, g):
        a, d, h = (v-w for v, w in zip(f, g))
        k = -h/(a*a+d*d)
        return LineString([(a*k-d*t, d*k+a*t) for t in (-80, 80)])

    def across(y):
        return LineString([(-12, y), (12, y)])

    # The shallow east plane stops short of both gable ends. Limits read
    # from the last coherent 2015 returns, not opening or wall positions.
    shoulder = outline.exterior.coords[5][1]
    for part in split(outline, across(shoulder)).geoms:
        upper = part.representative_point().y > shoulder
        if upper:
            cuts = [seam(west, east), seam(east, shed), across(-0.27),
                    across(8.34), LineString([(4.85, -12), (4.85, 12)])]
        else:
            cuts = [seam(low_w, low_e), across(outline.exterior.coords[3][1]),
                    seam(low_w, apron), seam(return_n, return_s),
                    seam(return_n, apron), seam(return_s, apron)]
        cells = [part]
        for line in cuts:
            cells = [q for cell in cells for q in split(cell, line).geoms]
        for patch in cells:
            if patch.area < 1e-9:  # coincident plane intersections
                continue
            p = patch.representative_point()

            def at(f):
                return height(f, p.x, p.y)

            if upper:
                face = min(west, east, key=at)
                if face == east and -0.27 < p.y < 8.34 and p.x < 4.85:
                    face = max(east, shed, key=at)
            elif p.y > outline.exterior.coords[3][1]:
                face = min(low_w, low_e, key=at)
            else:
                face = min(low_w, apron, key=at)
                if face == apron:
                    face = max(apron, min(return_n, return_s, key=at), key=at)
            edge = patch.exterior
            if not edge.is_ccw:
                edge = edge.reverse()
            yield [(c*x-s*y, s*x+c*y, height(face, x, y)) for x, y in edge.coords[:-1]]
