"""White-roofed L-shaped agricultural storehouse west of Middle Street.

Measured: nearly level long ridge and shallow opposing planes.
Found: both MassGIS orthos show the pale roof and the west-side apron.
MHC points on the two legs describe agricultural or storage buildings.
Inferred: wall finish, loading bays, trim and drainage.
"""
import os
import sys

from shapely.geometry import Polygon

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110210_899087"
IDS = ["ma-110210_899087"]
ANGLE = .45
TRIM = "#b6b5a9"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    # Single continuous ridge through the L. The aerial shows no
    # separate ridge across the spur, and its scan follows the east plane.
    footprint = Polygon(ring)
    roof = Body(footprint.buffer(.31, join_style=2),
                [(.165, 0, 6.58), (-.165, 0, 6.99)],
                slot="roof_seam", color="#e4e1d7", trim=TRIM, thick=.18)
    zones = tile(ring, [], ("storehouse", 0, dict(bodies=[roof])))

    def elevations(zone, neighbour, length, side, start, end):
        road_court = side == "E" and start[0] < 5
        west_yard = side == "W"
        openings = []
        if road_court:
            openings.append(W(length * .58, 1.02, .16, 2.26,
                              frame=TRIM, leaf="#525b57", door=True))
        if length > 8 and not west_yard and not road_court:
            openings.append(W(length * .69, .89, 1.52, 2.46,
                              frame=TRIM, bars=(1, 0), depth=.13, head=None))

        def hardware(frame, run, visible):
            if lod:
                return
            if road_court or west_yard:
                x = run * (.36 if road_court else .46)
                half = 1.93 if road_court else 2.18
                z = -.04 if road_court else -.61
                bx(frame, x - half, x + half, .005, .075, z, z + 3.57,
                   "#827e70", "metal_panel")
                for k in range(1, 12):
                    h = z + k * .29
                    bx(frame, x - half, x + half, .074, .084,
                       h, h + .021, "#6b695f", "metal")
                for dx in (-half - .05, half):
                    bx(frame, x + dx, x + dx + .065, 0, .12,
                       z, z + 3.65, TRIM, "metal")
                bx(frame, x - half - .10, x + half + .10, 0, .20,
                   z + 3.56, z + 3.74, TRIM, "metal")
                bx(frame, x - .16, x + .16, .076, .105,
                   z + .83, z + .88, "#4d4c46", "metal")
                bx(frame, x - half - .06, x + half + .06, 0, .38,
                   z - .17, z, "#a09889", "concrete")
                if road_court:
                    bx(frame, x - .43, x + .43, 0, .055,
                       z + 4.58, z + 4.93, "#716d61", "metal")
                    for stripe in (4.64, 4.71, 4.78, 4.85):
                        bx(frame, x - .39, x + .39, .056, .073,
                           z + stripe, z + stripe + .024, TRIM, "metal")
            for opening in visible:
                if opening.get("door"):
                    left, right = opening["x0"], opening["x1"]
                    bx(frame, left - .17, right + .17, 0, .54,
                       -.21, .16, "#a9a192", "concrete")
                    bx(frame, left - .20, right + .20, 0, .54,
                       2.35, 2.46, TRIM, "metal")
            if run > 2:
                for x in (.18, run - .18):
                    bx(frame, x - .042, x + .042, 0, .08, -.43,
                       at(frame.top, x), TRIM, "metal")

        color = "#9d8472" if west_yard else "#a59b88"
        return dict(color=color, slot="metal_panel", ops=openings,
                    base=(.27, "concrete", "#989185"), extra=hardware)

    stand(mesh, zones, lod, -1.14, elevations)


draw.angle = ANGLE
build = turned(draw)
