"""College Street service building.

MEASURED: roof planes and the two roof steps in the laser survey.
FOUND: white membrane and small rooftop units in the 2025 MassGIS aerial.
INFERRED: parking-side entrances and service access from paved approaches.
MADE UP: wall finish, opening widths and counts, and entrance hardware.
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import runs, side, tile
from cloud_downtown_route9_common import Body, profile, roof, upwall
from old_campus_common import W, bx, face

NAME = "cloud_survey_42_toa_9073"
IDS = ["toa-9073"]

MEMBRANE = "#f0eee8"
BLOCK = "#b3ab9b"
TRIM = "#7a7b74"
GLASS = "#49575a"


def build(record, lod, mesh, pieces):
    sections = [
        ("east", (3.0, 25, -20, 20), (0, .026, 5.36)),
        ("raised west", (-24, 3.0, 2.8, 20), (0, .018, 6.33)),
    ]
    zones = tile(record["ring"], [
        (name, extent, 0, dict(plane=plane)) for name, extent, plane in sections
    ], ("west", 0, dict(plane=(.005, .035, 5.70))))
    for zone in zones:
        zone["o"] = dict(bodies=[Body(zone["poly"], [zone["o"]["plane"]],
                                    slot="roof_membrane", color=MEMBRANE, thick=0)])

    def facade(zone, neighbor, length, side, start, end):
        if neighbor:
            return dict(color=BLOCK, slot="block")
        openings = []
        north = (start[1] + end[1])/2 > 7
        south = (start[1] + end[1])/2 < -7
        if north and length > 8:
            openings.append(W(length*.25, 1.12, .08, 2.18, door=True, frame=TRIM,
                              glass=GLASS, bars=(0, 1), depth=.20))
            for t in (.48, .72, .88):
                openings.append(W(length*t, 1.68, 1.06, 2.44, frame=TRIM,
                                  glass=GLASS, bars=(1, 1), depth=.17))
        elif south and length > 10:
            for t in (.25, .54, .80):
                openings.append(W(length*t, 2.62, -.23, 2.92, door=True, frame=TRIM,
                                  leaf="#8e928b", solid=True, depth=.22))
        elif length > 8:
            for t in (.24, .53, .79):
                openings.append(W(length*t, 1.23, 2.28, 3.47, frame=TRIM,
                                  glass=GLASS, bars=(1, 0), depth=.16))

        def details(face, width, used):
            if lod:
                return
            bx(face, .10, width-.10, 0, .07, 4.28, 4.39, TRIM, "metal", "")
            for opening in used:
                if opening.get("door"):
                    a, b = opening["x0"], opening["x1"]
                    z = opening["z0"]
                    bx(face, a-.05, b+.05, 0, .20, z-.12, z, "#aaa79d", "concrete", "")
                    bx(face, b-.22, b-.18, -.08, -.015, z+.94, z+1.12,
                       "#555852", "metal", "")

        return dict(color=BLOCK if north else "#a79f90", slot="block", ops=openings,
                    base=(.29, "concrete", "#9d9a90"), extra=details if length > 8 else None)

    bodies = [zone["o"]["bodies"][0] for zone in zones]
    for zone, neighbor, a, b in runs(zones):
        if neighbor is None:
            continue
        length = ((b[0]-a[0])**2+(b[1]-a[1])**2)**.5
        nx, ny = (b[1]-a[1])*.05/length, (a[0]-b[0])*.05/length
        top = profile(zone["o"]["bodies"], a, b, -.015)
        bottom = profile(neighbor["o"]["bodies"],
                         (a[0]+nx,a[1]+ny), (b[0]+nx,b[1]+ny), -.024)
        if bottom and min(z for run in bottom for _,z in run) > 2:
            face(mesh, a, b, lambda f, l: upwall(f, bottom, top, BLOCK, [], lod, "block"))
    # Build each exterior wall once, even where the higher roof meets it.
    ring = record["ring"]
    for start, end in zip(ring, ring[1:] + ring[:1]):
        dx, dy = end[0]-start[0], end[1]-start[1]
        cuts = [0., 1.]
        for coordinate, delta, at in ((start[0], dx, 3.0), (start[1], dy, 2.8)):
            if abs(delta) > .001:
                fraction = (at-coordinate)/delta
                if .006 < fraction < .994:
                    cuts.append(fraction)
        cuts.sort()
        for left, right in zip(cuts, cuts[1:]):
            a = (start[0]+dx*left, start[1]+dy*left)
            b = (start[0]+dx*right, start[1]+dy*right)
            crown = profile(bodies, a, b, -.02)

            def wall(f, length):
                opts = facade(None, None, length, side(a,b), a, b)
                openings = upwall(f, [[(0, -.66), (length, -.66)]], crown,
                                  opts["color"], opts["ops"], lod, opts["slot"], opts["base"])
                if opts["extra"]:
                    opts["extra"](f, length, openings)

            face(mesh, a, b, wall)
    roof(mesh, bodies, lod)
    for x, y, w, d, z in [(-10.4, -2.2, .85, .60, 5.58), (-5.8, 6.3, 1.10, .80, 6.38),
                          (11.1, -5.0, 1.15, .78, 5.19), (9.9, -4.1, .44, .54, 5.22)]:
        mesh.box(x-w/2, x+w/2, y-d/2, y+d/2, z-.08, z+.48, "metal", "#9b9a90")
