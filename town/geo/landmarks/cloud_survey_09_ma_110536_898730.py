"""1812 Bay Road farmhouse with two rear wings.

Measured: three ridges and the stepped outline from the scan.
Found: the district nomination documents a three-bay front with paired
half-columns; MassGIS shows the gray roofs and west entry projections.
Inferred: sash details, door colors and the service elevations.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stack, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110536_898730"
IDS = ["ma-110536_898730"]
ANGLE = -5
TRIM = "#dedbd0"
SIDING = "#d2cbbc"
ROOF = "#a4a5a1"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    finish = dict(color=ROOF, trim=TRIM, thick=.16)
    house = Body((-7.18, 5.95, 3.53, 15.65),
                 [(0, .76, 2.56), (0, -.66, 15.70)], **finish)
    ell = Body((-5.11, 5.94, -5.65, 5.65),
               [(.59, 0, 6.70), (-.57, 0, 6.94)], **finish)
    ell_eaves = Body((-5.11, 5.94, -5.04, 4.73),
                     [(0, .012, 3.58)], **finish)
    rear = Body((-4.21, 4.32, -17.16, -5.6),
                [(.67, 0, 5.54), (-.61, 0, 5.58)], **finish)
    shed = Body((-4.21, 4.32, -19.69, -5.02),
                [(.11, 0, 3.31), (0, .22, 6.84)], **finish)
    zones = tile(ring, [
        ("house", (-8, 7, 4.3, 16), 0, dict(bodies=[house, ell])),
        ("ell", (-6, 7, -5.64, 4.3), 0, dict(bodies=[house, ell, ell_eaves, rear])),
    ], ("rear", 0, dict(bodies=[rear, shed])))

    def facade(zone, neighbour, length, side, start, end):
        name = zone["name"]
        front = name == "house" and side == "N"
        openings = []

        def sash(x, z, width=.94, height=1.24):
            if .18 + width / 2 < x < length - .18 - width / 2:
                openings.append(W(x, width, z, z + height, depth=.13,
                                  frame=TRIM, bars=(1, 1), head=None))

        def entry(x, width=1.02):
            openings.append(W(x, width, .19, 2.29, depth=.17,
                              door=True, leaf="#554b42", frame=TRIM))

        if not neighbour and front:
            for fraction in (.19, .50, .81):
                sash(length * fraction, 3.58)
            sash(length * .19, 1.03)
            sash(length * .81, 1.03)
            entry(length / 2)
        elif not neighbour and length > 2.7:
            count = max(1, int(length / (3.05 if name == "house" else 3.65)))
            for index in range(count):
                x = (index + .5) * length / count
                if side == "W" and name == "ell" and index == 0:
                    entry(x)
                else:
                    sash(x, .98, .86 if name != "house" else .95)
                if name == "house":
                    sash(x, 3.52, .85, 1.09)

        def details(frame, run, drawn):
            if lod or neighbour:
                return
            if front:
                middle = run / 2
                for x in (middle - .84, middle - .65, middle + .65, middle + .84):
                    frame.tube((x, -.045, .21), (x, -.045, 2.43),
                               .046, n=8, slot="wood", color=TRIM)
                    bx(frame, x - .065, x + .065, .011, .103,
                       .19, .29, TRIM, "wood")
                bx(frame, middle - 1.02, middle + 1.02, 0, .16,
                   2.39, 2.55, TRIM, "wood")
                bx(frame, middle - .86, middle + .86, 0, .56,
                   -.27, .19, "#aaa391", "stone")
            if run > 2.1:
                x = run - .16
                bx(frame, x - .04, x + .04, .015, .09,
                   -.21, at(frame.top, x), TRIM, "metal")

        return dict(color=SIDING if name == "house" else "#bcb7a8",
                    slot="clapboard", ops=openings,
                    base=(.34, "stone", "#948d7f"), extra=details)

    stand(mesh, zones, lod, -.79, facade)
    for x, y in ((-3.8, 9.02), (1.9, 9.05)):
        seat = house.z(x, y)
        stack(mesh, x, y, seat - .22, seat + .85, .72, .55, lod,
              color="#795d51", pots=0)


draw.angle = ANGLE
build = turned(draw)
