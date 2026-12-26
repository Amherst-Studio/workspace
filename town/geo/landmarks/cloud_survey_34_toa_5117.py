"""Townehouse of Amherst, north parking row.

MEASURED: surveyed walls, five gable runs and two lower end roofs.
FOUND: parking approach on the south, two bays projecting into the lawn.
INFERRED: brick, pale siding and shutters from the measured Townehouse family.
MADE UP: exact opening positions, porch fittings and service details.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import orient_polygons
from shapely.geometry import Polygon

from cloud_survey_20_common import ROOF, TRIM, row
from old_campus_common import Mesh, uv

NAME = 'cloud_survey_34_toa_5117'
IDS = ['toa-5117']


ANGLE = 9.0
CUTS = (-23.37, -11.09, -5.29, 5.40, 11.13, 23.37)
PROFILES = (
    (0, 0, 0), (.17, 7.12, .43), (1.61, 7.11, .42),
    (.18, 7.05, .43), (1.55, 7.14, .43), (.10, 7.13, .45),
    (0, 0, 0),
)


def eaves(record, mesh):
    """Carry each sloped roof over its long wall with a closed fascia."""
    eave = Mesh()
    ring = list(orient_polygons(Polygon(uv(record['ring'], ANGLE))).exterior.coords)
    for (x, y), (u, v) in zip(ring, ring[1:]):
        if abs(u-x) < 2.9 or abs(v-y) > .25:
            continue
        inner_u = sorted((x, u))
        for left, right, (ridge, peak, pitch) in zip(CUTS, CUTS[1:], PROFILES[1:-1]):
            a, b = max(left, inner_u[0]), min(right, inner_u[1])
            if b-a < .02:
                continue
            if u < x:
                a, b = b, a
            ya, yb = (y+(v-y)*(point-x)/(u-x) for point in (a,b))
            overhang = -.34 if u > x else .34
            def z(py):
                return peak-pitch*abs(py-ridge)
            p, q = (a, ya+overhang, z(ya+overhang)), (b, yb+overhang, z(yb+overhang))
            eave.poly([p, q, (b, yb, z(yb)), (a, ya, z(ya))], 'roof_asphalt', ROOF)
            eave.poly([(p[0], p[1], p[2]-.14), (q[0], q[1], q[2]-.14),
                       q, p], 'wood', TRIM)
    mesh.add(eave, yaw=math.radians(ANGLE))


def build(record, lod, mesh, pieces):
    row(record, lod, mesh, ANGLE, CUTS, PROFILES,
        end_sheds=((-26.74, 2.51, .35), (26.85, 2.50, .35)))
    eaves(record, mesh)
