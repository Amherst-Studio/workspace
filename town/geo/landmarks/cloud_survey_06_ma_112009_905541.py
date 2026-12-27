"""Long red-roofed farm building near Stockbridge Street, North Hadley.

MEASURED: footprint, ground and two roof slopes from the record and laser
scan. The ridge is shifted 1.1 m toward the southeast eave.
FOUND: the MassGIS 2025 aerial shows the red roof, a path approaching the
northwest wall, and circulation near both gables.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: northwest is the approach side, with access from the southwest
end too. Farm use comes from the parcel record and surrounding paddocks.
MADE UP: siding, openings, trim, door hardware and service details.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, bx, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_112009_905541"
IDS = ["ma-112009_905541"]
ROOF = "#bc8170"
SIDING = "#855249"
TRIM = "#b2a397"
DOOR = "#75453c"
IRON = "#494340"
RIDGE = -1.12
PEAK = 8.08


def height(v):
    return max(4.83 if v > RIDGE else 6.12, PEAK - 0.645 * abs(v - RIDGE))


def loading_door(m, a, b, center, width, base, top, lod):
    """Outside sliding leaves, track, pulls and a low concrete threshold."""
    x0, x1 = center - width / 2, center + width / 2
    edge = Mesh()
    for left, right in ((x0, center - .012), (center + .012, x1)):
        bx(edge, left, right, .022, .083, base, top, DOOR, "board_batten")
        if not lod:
            for z in (base + .17, top - .18):
                bx(edge, left + .045, right - .045, .083, .112,
                   z - .046, z + .046, SIDING, "wood")
    if not lod:
        bx(edge, x0 - .2, x1 + .2, .035, .14, top + .06, top + .125,
           IRON, "metal")
        for x in (center - .15, center + .15):
            bx(edge, x - .022, x + .022, .08, .145, base + .94, base + 1.14,
               IRON, "metal")
        bx(edge, x0 - .09, x1 + .09, 0, .21, -.30, base, "#9b9287", "concrete")
    m.add(edge, at=(*a, 0), yaw=math.atan2(b[1] - a[1], b[0] - a[0]))


def build(record, lod, m, pieces):
    angle = math.atan2(27.02, 18.55)

    building = Mesh()
    # The survey outline is rectangular within 8 mm in this rotated frame.
    half_length, half_width = 16.39, 5.05
    sw = (-half_length, -half_width)
    se = (half_length, -half_width)
    ne = (half_length, half_width)
    nw = (-half_length, half_width)
    width = 2 * half_width

    def window(x):
        return O(x, .82, 1.56, 2.29, cols=2, rows=1, trim=TRIM)

    def door(x):
        return O(x, .91, .01, 2.11, "door", leaf=DOOR, trim=TRIM)

    edges = (
        (sw, se, height(-half_width) - .145, [window(x) for x in (6, 13, 22)] + [door(28.4)]),
        (se, ne, [(0, height(-half_width) - .145), (RIDGE + half_width, PEAK - .145),
                  (width, height(half_width) - .145)], [door(7.8)]),
        (ne, nw, height(half_width) - .145,
         [window(x) for x in (5.1, 9.3, 22.7, 26.1)] + [door(18.9)]),
        (nw, sw, [(0, height(half_width) - .145), (half_width - RIDGE, PEAK - .145),
                  (width, height(-half_width) - .145)], []),
    )
    for a, b, head, openings in edges:
        wall(building, a, b, -.28, head, SIDING, openings, lod, "board_batten",
             corners=(True, True), trim=TRIM)
    loading_door(building, ne, nw, 15.7, 2.7, .01, 2.58, lod)
    loading_door(building, nw, sw, half_width - RIDGE, 3.3, .01, 3.22, lod)

    # The two slope planes meet along the measured ridge.
    u = half_length + .08
    for low, high, fascia in ((-half_width - .10, RIDGE, (0, 1, 3)),
                              (RIDGE, half_width + .10, (1, 2, 3))):
        corners = [(-u, low), (u, low), (u, high), (-u, high)]
        roof(building, [(x, y, height(y)) for x, y in corners], ROOF,
             fascia, lod, t=.135 if lod else .15, trim=TRIM, slot="roof_seam")
    m.add(building, yaw=angle)
