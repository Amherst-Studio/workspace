"""Historical ranch roof study. No off-ring eastern object or unverified walls."""
from math import cos, sin

from shapely import LineString, Polygon
from shapely.ops import split

NAME = "Ranch with offset south ridge"
IDS = ["ma-113530_901917"]


def roof_faces(b):
    c, s = cos(-0.09009), sin(-0.09009)
    outline = Polygon([(c*x+s*y, c*y-s*x) for x, y in b["ring"]])
    # Separate the low extension at the actual south shoulder, vertex 3.
    shoulder = outline.exterior.coords[3][1]
    join = LineString([(-15, shoulder), (15, shoulder)])
    main_w = (0.493, 0.006, 5.780)
    main_e = (-0.487, -0.004, 6.139)
    end_n = (-0.001, -0.498, 7.618)
    end_s = (-0.014, 0.516, 3.101)
    leg_w = (0.463, 0.004, 4.619)
    leg_e = (-0.476, 0.008, 4.368)

    def z(plane, x, y):
        return plane[0]*x + plane[1]*y + plane[2]

    for mass in split(outline, join).geoms:
        leg = mass.representative_point().y < shoulder
        pairs = [(leg_w, leg_e)] if leg else [
            (main_w, main_e), (end_n, end_s), (main_w, end_s), (main_w, end_n)
        ]
        cells = [mass]
        for first, second in pairs:
            a, d, h = (u-v for u, v in zip(first, second))
            k = -h/(a*a+d*d)
            seam = LineString([(a*k-d*t, d*k+a*t) for t in (-50, 50)])
            cells = [q for cell in cells for q in split(cell, seam).geoms]
        for patch in cells:
            p = patch.representative_point()

            def at(f):
                return z(f, p.x, p.y)

            if leg:
                top = min(leg_w, leg_e, key=at)
            elif at(main_e) < at(main_w):
                top = main_e
            else:
                # West cross ridge terminates in two valleys on the main slope.
                top = max(main_w, min(end_s, end_n, key=at), key=at)
            edge = patch.exterior
            if not edge.is_ccw:
                edge = edge.reverse()
            yield [(c*x-s*y, s*x+c*y, z(top, x, y)) for x, y in edge.coords[:-1]]
