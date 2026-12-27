"""Historical hip study. Leave the northwest corner and east saddle open for B24."""
from math import cos, sin

from shapely import LineString, Polygon, box
from shapely.ops import split

NAME = "Stepped hip with opposed shallow roof projections"
IDS = ["ma-113584_901819"]


def roof_faces(b):
    c, s = cos(0.06640), sin(0.06640)
    outline = Polygon([(c*x+s*y, c*y-s*x) for x, y in b["ring"]])
    hips = [(0.710, -0.028, 11.217), (-0.723, 0.021, 10.599),
            (-0.022, -0.713, 9.302), (0.022, 0.716, 9.378)]
    west = (0.455, -0.019, 7.326)
    southwest = (0.000, 0.547, 9.112)
    north = (0.007, -0.126, 9.015)
    south = (0.009, 0.290, 9.121)

    def z(face, x, y):
        return face[0]*x + face[1]*y + face[2]

    def below(region, face, other):
        a, d, h = (u-v for u, v in zip(face, other))
        k = -h/(a*a+d*d)
        line = LineString([(a*k-d*t, d*k+a*t) for t in (-150, 150)])
        for piece in split(region, line).geoms:
            p = piece.representative_point()
            if a*p.x+d*p.y+h < 0:
                yield piece

    def draw(area, face):
        for piece in getattr(area, "geoms", [area]):
            if piece.area < 1e-8:
                continue
            if piece.interiors:
                y = Polygon(piece.interiors[0]).centroid.y
                for half in split(piece, LineString([(-15, y), (15, y)])).geoms:
                    yield from draw(half, face)
                continue
            edge = piece.exterior
            if not edge.is_ccw:
                edge = edge.reverse()
            yield [(c*x-s*y, s*x+c*y, z(face, x, y)) for x, y in edge.coords[:-1]]

    # Conservative sampling windows. These limits bound coherent old returns,
    # not final wall, cheek or dormer edges. Do not fill the east saddle.
    core = outline.intersection(box(-7.6, -4.55, 11, 5.2))
    core = core.difference(box(5.1, -2.0, 9.12, 1.86))
    projections = [(box(-1.74, 1.0, 0.78, 3.43), north),
                   (box(-2.33, -3.82, 0.03, -1.0), south)]
    for window, face in projections:
        yield from draw(window, face)
        core = core.difference(window)
    for face in hips:
        regions = [core]
        for other in hips:
            if other != face:
                regions = [q for cell in regions for q in below(cell, face, other)]
        for region in regions:
            yield from draw(region, face)
    yield from draw(outline.intersection(box(-9.2, -2.62, -8, 5.43)), west)
    yield from draw(outline.intersection(box(-6.8, -6.5, -3, -4.55)), southwest)
