"""Low hall near Lawrence Plain Road in Hadley.

MEASURED: long ridge at 6.9 m, shallower outer skirts, lower transverse
hips at the ends. The western walk and gray roof are visible in MassGIS 2025.
INFERRED: the west walk serves the main public doors. The building record
classifies the property as charitable use and gives a 2014 construction year.
INVENTED: the wall openings, colors below the eaves, and service fixtures.
No operator or sign is verified.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cloud_common import square, tile
from cloud_downtown_2_common import Body, at, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_09_ma_111241_898259"
IDS = ["ma-111241_898259"]
ANGLE = 5.49
TRIM = "#dcdbd1"
SIDING = "#c6c3b5"
ROOF = "#c2c3be"


def draw(mesh, record, lod, pieces):
    ring = square(uv(record["ring"], ANGLE))
    west, south = map(min, zip(*ring))
    east, north = map(max, zip(*ring))
    overhang = .38
    fascia_height = 2.46
    extent = (west - overhang, east + overhang, south - overhang, north + overhang)
    options = dict(color=ROOF, trim=TRIM, thick=.17)

    # The two outer pitches form an uninterrupted fascia on the long walls.
    # End hips meet them inboard, so their valleys cannot raise the wall tops.
    west_pitch, east_pitch = .35, -.42
    west_level = fascia_height + west_pitch * overhang
    east_level = fascia_height - east_pitch * overhang
    skirt_planes = [
        (west_pitch, 0, west_level - west_pitch * west),
        (east_pitch, 0, east_level - east_pitch * east),
    ]
    skirt = Body(extent, skirt_planes, **options)
    hip_feet = [
        (1.12, 0, west_level - 1.12 * west),
        (-1.12, 0, east_level + 1.12 * east),
    ]

    # Bring the upper pitches into the same straight rake at the south end.
    # The north hip already falls back under the skirt before the north wall.
    south_rake = [(slope, 1.12, base - 1.12 * south)
                  for slope, _, base in skirt_planes]
    ridge = Body(extent, [
        (.66, 0, 6.94), (-.66, 0, 7.46),
        (0, -.70, 7.62), (0, .42, 10.81),
        *south_rake,
    ], **options)
    north_hip = Body((extent[0], extent[1], .65, extent[3]), [
        (0, .54, 2.92), (0, -.77, 8.13), *hip_feet,
    ], **options)
    south_hip = Body((extent[0], extent[1], extent[2], -6.8), [
        (0, -.58, -1.04), (0, .60, 10.68), *hip_feet, *south_rake,
    ], **options)
    zones = tile(ring, [], ("hall", 0, dict(bodies=[skirt, ridge, north_hip, south_hip])))

    def facade(zone, neighbour, length, side, start, end):
        openings = []

        def window(fraction, width):
            openings.append(W(length * fraction, width, .84, 2.05,
                              frame=TRIM, bars=(1, 0), head=None, depth=.13))

        def door(fraction, width, leaf):
            openings.append(W(length * fraction, width, -.03, 2.07,
                              door=True, depth=.17, leaf=leaf, frame=TRIM))

        if side == "W":
            for fraction in (.14, .32, .64, .81):
                window(fraction, 1.45)
            door(.47, 1.97, "#4f5452")
        elif side == "E":
            for fraction in (.21, .39, .67, .83):
                window(fraction, 1.22)
            door(.53, .97, "#66645e")
        elif side == "N":
            for fraction in (.25, .44, .75):
                window(fraction, 1.32)
        else:
            for fraction in (.19, .4, .64):
                window(fraction, 1.15)
            door(.85, .98, "#676b66")

        def fixtures(frame, run, visible):
            if lod:
                return
            for x in (.21, run - .21):
                top = at(frame.top, x)
                bx(frame, x - .04, x + .04, .03, .12, -.11, top, TRIM, "metal")
            for opening in visible:
                if not opening.get("door"):
                    continue
                x = (opening["x0"] + opening["x1"]) / 2
                bx(frame, x - .09, x + .09, .03, .16, 2.26, 2.44, "#565955", "metal")
                bx(frame, opening["x0"] - .2, opening["x1"] + .2, 0, .57,
                   -.29, -.04, "#aaa69c", "concrete")

        return dict(color=SIDING, slot="clapboard", extra=fixtures, ops=openings)

    stand(mesh, zones, lod, -.39, facade, g=lambda u, v: -.15)
    # The narrow pale margin visible on the west in the ortho is paved.
    mesh.box(west - 1.12, west + .01, south + .34, north - .18,
             -.26, .015, "concrete", "#b6b1a4", "db")
    if not lod:
        mesh.box(west - 1.75, west - 1.12, -1.3, 2,
                 -.26, .015, "concrete", "#b4afa3", "dr")
        # Plain service enclosure against the less visible east wall.
        mesh.box(east, east + .09, 3.8, 4.15, 1.15, 1.54,
                 "metal_panel", "#898b83", "l")
        mesh.tube((east + .06, 3.96, .05), (east + .06, 3.96, 1.18),
                  .019, n=6, slot="metal", color="#777b74")


draw.angle = ANGLE
build = turned(draw)
