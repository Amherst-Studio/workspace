"""Older Bay Road farmhouse at the head of a long east-side drive.

The scan and state orthos show an east-west main ridge, a tall rear ell,
and the narrower lower southern extension. MassGIS shows a pale facade
and a single dark stack on the main roof. Openings and sash are inferred.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stack, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_110834_898666"
IDS = ["ma-110834_898666"]
ANGLE = -9.4
TRIM = "#e1dbd2"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    head = Body((-7.72, 5.55, 5.46, 17.07),
                [(0, .52, 5.0), (0, -.72, 17.39)],
                color="#95938e", trim=TRIM)
    ell = Body((-3.38, 5.55, -9.91, 10.02),
               [(.54, 0, 7.79), (-.55, 0, 8.94)],
               color="#a39d91", trim=TRIM)
    tail = Body((-3.38, 3.63, -22.80, -8.96),
                [(.57, 0, 6.05), (-.59, 0, 6.87)],
                color="#959086", trim=TRIM)
    zones = tile(ring, [
        ("head", (-8, 6, 5.89, 17), 0, dict(bodies=[head, ell])),
        ("ell", (-3.4, 6, -9.58, 5.89), 0, dict(bodies=[head, ell, tail])),
    ], ("tail", 0, dict(bodies=[tail, ell])))

    def elevations(zone, neighbour, length, side, start, end):
        name = zone["name"]
        openings = []
        front = name == "head" and side == "N"

        def sash(x, sill, width=.9):
            openings.append(W(x, width, sill, sill + 1.21, frame=TRIM,
                              bars=(1, 1), head=None, depth=.16))

        def door(x):
            openings.append(W(x, 1.0, .18, 2.28, frame=TRIM,
                              leaf="#4d5a50", depth=.17, door=True))

        if not neighbour and front:
            for fraction in (.15, .32, .5, .68, .85):
                sash(length * fraction, 3.48)
                if fraction != .5:
                    sash(length * fraction, .93)
            door(length / 2)
        elif not neighbour and length > 3:
            count = 3 if length > 12 else 2 if length > 7 else 1
            for k in range(count):
                x = length * (k + .5) / count
                if side == "E" and k == 0:
                    door(x)
                else:
                    sash(x, .93)
                if name != "tail":
                    sash(x, 3.42, .83)

        def trim(frame, run, visible):
            if lod or neighbour:
                return
            for opening in visible:
                left, right = opening["x0"], opening["x1"]
                if not opening.get("door"):
                    low, high = opening["z0"], opening["z1"]
                    for x in (left - .075, right):
                        bx(frame, x, x + .075, 0, .034, low, high, TRIM, "wood")
                    bx(frame, left - .075, right + .075, 0, .034,
                       high, high + .075, TRIM, "wood")
                    continue
                for x in (left - .11, right):
                    bx(frame, x, x + .11, 0, .055, .18, 2.36, TRIM, "wood")
                bx(frame, left - .22, right + .22, 0, .135,
                   2.34, 2.50, TRIM, "wood")
                bx(frame, left - .19, right + .19, 0, .57,
                   -.18, .18, "#a29c8c", "stone")
                if side == "E":
                    bx(frame, left - .26, right + .26, 0, .72, 2.48, 2.61,
                       "#a7a094", "roof_asphalt")
                    for x in (left - .21, right + .14):
                        bx(frame, x, x + .075, .59, .665,
                           .17, 2.49, TRIM, "wood")
            if run > 2:
                x = .13
                bx(frame, x - .05, x + .05, .019, .075,
                   .37, at(frame.top, x), TRIM, "wood")

        color = {"head": "#d0d2c9", "ell": "#b9c0b8", "tail": "#a8afa8"}[name]
        return dict(color=color, slot="clapboard", ops=openings,
                    base=(.39, "stone", "#948b7d"), extra=trim)

    stand(mesh, zones, lod, -.84, elevations)
    vent_height = ell.z(-.12, -4.1)
    if not lod:
        mesh.tube((-.12, -4.1, vent_height - .04), (-.12, -4.1, vent_height + .45),
                  .13, n=8, slot="metal", color="#625d54")
    height = head.z(1.35, 10.10)
    stack(mesh, 1.35, 10.10, height - .25, height + .89, .78, .58, lod,
          color="#775d4e", pots=0)


draw.angle = ANGLE
build = turned(draw)
