"""2015 roof study only. Verify both valley ends against B24 before building."""
from math import cos, sin

from shapely import Polygon
from shapely.ops import split
from shapely.geometry import LineString

NAME = "Offset Cape cross gable"
IDS = ["ma-113538_901754"]


def roof_faces(b):
    """Yield upward polygons in record space, clipped to the original returns."""
    c, s = cos(-0.29577), sin(-0.29577)
    ring = Polygon([(c*x+s*y, c*y-s*x) for x, y in b["ring"]])
    # Opposing slopes of the long roof and the shallower west projection.
    west = (0.973, 0.018, 7.078)
    east = (-0.982, -0.020, 9.553)
    south = (-0.004, 0.373, 6.866)
    north = (0.019, -0.374, 6.968)

    def divide(poly, first, second):
        a, d, h = (u-v for u, v in zip(first, second))
        k = -h / (a*a+d*d)
        axis = LineString([(a*k-d*t, d*k+a*t) for t in (-60, 60)])
        return split(poly, axis).geoms

    def height(face, x, y):
        a, d, h = face
        return a*x+d*y+h

    for side in divide(ring, west, east):
        point = side.representative_point()
        if height(east, point.x, point.y) < height(west, point.x, point.y):
            patches = [(side, east)]
        else:
            patches = []
            for half in divide(side, south, north):
                p = half.representative_point()
                end = min((south, north), key=lambda f: height(f, p.x, p.y))
                for piece in divide(half, west, end):
                    p = piece.representative_point()
                    top = max((west, end), key=lambda f: height(f, p.x, p.y))
                    patches.append((piece, top))
        for piece, face in patches:
            edge = piece.exterior
            if not edge.is_ccw:
                edge = edge.reverse()
            yield [(c*x-s*y, s*x+c*y, height(face, x, y)) for x, y in edge.coords[:-1]]
