"""North Whitney Street apartment row.

MEASURED: eight separate transverse roof ridges and the long footprint.
FOUND: 2025 MassGIS shows eight dark gable runs, north steps and south decks.
INFERRED: sash rhythm, clapboard finish and paired residential entries.
MADE UP: exact lower openings and small fixtures.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, turned, uv

NAME = "cloud_survey_42_toa_9921"
IDS = ["toa-9921"]

CLAP = "#b0ada2"
TRIM = "#d8d4c6"
ROOF = "#686967"
GLASS = "#505c60"


def draw(mesh, record, lod, pieces):
    outline = uv(record["ring"], draw.angle)
    ridges = (-17.35, -12.43, -7.50, -2.60, 2.49, 7.37, 12.30, 17.04)
    divides = [-22] + [(a+b)/2 for a, b in zip(ridges, ridges[1:])] + [22]
    zones = tile(outline, [
        (f"gable {i}", (left, right, -10, 10), 0, dict(ridge=ridge))
        for i, (left, right, ridge) in enumerate(zip(divides, divides[1:], ridges))
    ], ("end", 0, dict(ridge=17.04)))
    for zone in zones:
        ridge = zone["o"]["ridge"]
        body = Body(zone["poly"], [(.94, 0, 10.07-.94*ridge),
                                   (-.94, 0, 10.07+.94*ridge)],
                    color=ROOF, trim=TRIM, thick=0)
        zone["o"] = dict(bodies=[body])

    def facade(zone, neighbor, length, side, a, b):
        if neighbor:
            return dict(color=CLAP, slot="clapboard")
        openings = []
        north = side == "N" and length > 3.48
        grade = -.93-.020*(a[0]+b[0])/2 if north else .18
        if north:
            openings.append(W(length*.30, .92, grade+.26, grade+2.36,
                              door=True, frame=TRIM, case=TRIM, glass=GLASS, depth=.18))
            openings.append(W(length*.71, 1.03, grade+1.03, grade+2.29,
                              frame=TRIM, case=TRIM, glass=GLASS, bars=(0, 1), depth=.16))
        if length > 2.85:
            for t in ((.30, .71) if length > 4.1 else (.51,)):
                for z in (3.18, 5.71):
                    openings.append(W(length*t, 1.03, z, z+1.35, frame=TRIM,
                                      case=TRIM, glass=GLASS, bars=(0, 1), depth=.16))
                if not north and length > 4.1:
                    openings.append(W(length*t, 1.13, grade+.96, grade+2.25,
                                      frame=TRIM, glass=GLASS, bars=(0, 1), depth=.16))

        def details(face, width, used):
            for run in face.top:
                for (l, z0), (r, z1) in zip(run, run[1:]):
                    if r-l < .04:
                        continue
                    d = -.34 if north or side == "S" else -.25
                    z0, z1 = z0+.020, z1+.020
                    face.poly([(l,d,z0), (r,d,z1), (r,0,z1), (l,0,z0)],
                              "roof_asphalt", ROOF)
                    face.poly([(l,d,z0-.12), (r,d,z1-.12), (r,d,z1), (l,d,z0)],
                              "wood", TRIM)
                    face.poly([(l,0,z0-.12), (r,0,z1-.12), (r,d,z1-.12), (l,d,z0-.12)],
                              "wood", TRIM)
            for opening in used:
                if not opening.get("door"):
                    continue
                left, right = opening["x0"]-.12, opening["x1"]+.12
                base = min(opening["z0"]-.14, grade+.09)
                bx(face, left-.06, right+.06, .01, .55, opening["z1"]+.20,
                   opening["z1"]+.30, TRIM, "wood", "b")
                if lod:
                    continue
                for n in range(3):
                    bx(face, left, right, .24*n, .24*(n+1), grade-.06,
                       opening["z0"]-.07*n, "#9a9688", "concrete", "b")
                bx(face, right+.13, right+.22, -.01, .12, base+1.70, base+1.89,
                   "#5b5c55", "metal", "")
            if north and not lod:
                x = width-.21
                bx(face, x-.035, x+.035, .02, .098, grade+.36, 6.97, TRIM, "metal", "")

        return dict(color=CLAP, slot="clapboard", ops=openings,
                    base=(grade+.45, "concrete", "#9e988b"), extra=details)

    stand(mesh, zones, lod, -1.44, facade)


draw.angle = -5.65
build = turned(draw)
