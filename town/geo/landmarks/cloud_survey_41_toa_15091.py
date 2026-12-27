"""Station Road residence, survey 41.

MEASURED: the long ridge, shallow south skirt and west cross gable from the scan.
FOUND: MassGIS 2025 shows the standing envelope, east drive, south patio and
pairs of small projections toward the east end of the roof.
INFERRED: the entrance faces the eastern drive and the roof projections are dormers.
MADE UP: wall finish, door, glazing, window spacing and trim.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from shapely.geometry import Polygon, box

from cloud_common import parts, tile
from cloud_downtown_route9_common import Body, stand
from old_campus_common import W, bx, q, turned, uv
from mesh import Mesh, ears

NAME = "Station Road residence"
IDS = ["toa-15091"]
ANGLE = -14.97
SIDING = "#a75946"
CASING = "#f0e5d4"
STONE = "#8c887f"
ROOF = "#747572"


class HouseMesh(Mesh):
    """Remove collinear points at the intersections of clipped roof faces."""

    def poly(self, points, slot, color, smooth=False):
        ring = list(points)
        while len(ring) > 2:
            for i, middle in enumerate(ring):
                left, right = ring[i-1], ring[(i+1) % len(ring)]
                if dist(left, middle)+dist(middle, right)-dist(left, right) < 1e-5:
                    ring.pop(i)
                    break
            else:
                vertices = np.asarray(ring)
                normal = np.cross(vertices, np.roll(vertices, -1, axis=0)).sum(axis=0)
                if np.linalg.norm(normal) < 1e-5:
                    return
                for a, b, c in ears(vertices, normal):
                    face = vertices[[a, b, c]]
                    area = np.cross(face[1]-face[0], face[2]-face[0])
                    if np.linalg.norm(area) > 1e-5:
                        super().poly(face if area @ normal > 0 else face[::-1],
                                     slot, color, smooth)
                return


def draw(m, b, lod, pieces):
    roof_outline = Polygon(uv(b["ring"], ANGLE)).simplify(.045, preserve_topology=True)
    walls = roof_outline.buffer(-.31, join_style=2)
    pitch_break = (5.56-7.48)/(.9713-.3889)
    main = Body(roof_outline.intersection(box(-18, pitch_break, 19, 12)), [(0, .9713, 7.48), (0, -.9886, 9.56)],
                color=ROOF, trim=CASING, thick=.18)
    apron = [Body(p, [(0, .3889, 5.56)], color="#797a72", trim=CASING, thick=.12)
             for p in parts(roof_outline.intersection(box(-18, -12, 19, pitch_break)))]
    cross = Body(roof_outline.intersection(box(-14.3, -8.6, -7.15, -.7)),
                 [(.982, 0, 17.22), (-.982, 0, -4.14)],
                 color=ROOF, trim=CASING, thick=.19)
    north_hood = Body(roof_outline.intersection(box(-4.62, 5.92, .6, 8.0)),
                      [(0, -.31, 6.55)], color=ROOF, trim=CASING, thick=.14)
    masses = [main, *apron, cross, north_hood]
    zones = tile(list(walls.exterior.coords)[:-1], [],
                 ("house", 0, dict(bodies=masses)))

    def look(zone, adjacent, length, side, a, c):
        primary = side == "E" and min(a[0], c[0]) > 13.9 and length > 4.3
        openings = []
        if primary:
            openings.append(W(length*.48, 1.08, .22, 2.32, door=True, head=None,
                              depth=.17, frame=CASING, case=CASING, leaf="#314849"))
        else:
            fractions = (.17, .39, .63, .84) if length > 10.5 else ((.24, .52, .78) if length > 9.5 else ((.35, .72) if length > 5.6 else (.50,)))
            for x in fractions:
                if length > 2.6:
                    openings.append(W(length*x, .99, .71, 2.18, bars=(1, 1),
                                      depth=.19, frame=CASING, case=CASING, sill=False))
                if length > 6 and side in "EW" and .28 < x < .76:
                    openings.append(W(length*x, .89, 3.28, 4.60, bars=(0, 1),
                                      depth=.17, frame=CASING, case=CASING, sill=False))
        if side == "S" and length > 10:
            patio = W(length*.52, 1.78, .02, 2.12, door=True,
                      frame=CASING, case=CASING, leaf="#686957", depth=.18)
            openings = [o for o in openings if o["z0"] > patio["z1"] or
                        o["x1"] < patio["x0"]-.20 or o["x0"] > patio["x1"]+.20]
            openings.append(patio)

        def finish(f, width, kept):
            if lod:
                return
            for cut in kept:
                if not cut.get("door"):
                    continue
                left, right, sill = cut["x0"], cut["x1"], cut["z0"]
                bx(f, left-.24, right+.24, 0, .46, sill-.32, sill, STONE, "concrete")
                bx(f, left-.27, right+.27, .46, .77, sill-.32, sill-.15, STONE, "concrete", "")
                if primary:
                    # A shallow shed hood with timber knee braces over the blue-green door.
                    f.extrude([(-.86, 2.44), (.03, 2.63), (.03, 2.77), (-.86, 2.57)],
                              left-.35, right+.35, "roof_asphalt", ROOF)
                    for x in (left-.19, right+.19):
                        f.extrude([(-.61, 2.47), (.01, 2.31), (.01, 2.42), (-.48, 2.53)],
                                  x-.042, x+.042, "wood", CASING)
                    q(f, left+.18, right-.18, sill+.43, sill+1.46, -.122, "#314849", "wood")
                    x = left-.34
                    bx(f, x-.073, x+.073, .03, .19, 1.68, 1.91, "#423b31", "metal")
                    bx(f, x-.049, x+.049, .19, .199, 1.71, 1.86, "#dfc588", "glass")

        return dict(color=SIDING, slot="clapboard", ops=openings, extra=finish,
                    base=(.19, "stone", STONE))

    shell = HouseMesh()
    stand(shell, zones, lod, -.82, look)
    m.add(shell)



    for x in (10.15, 13.0):
        # Each dormer is a shed that ends where its plane meets the main roof.
        # Clipping that meeting line avoids a hanging cheek inside the roof.
        for outer, rz, pitch, north in ((-3.10, 5.94, .38, False),
                                         (4.32, 5.70, -.37, True)):
            main_pitch, main_height = (-.9886, 9.56) if north else (.9713, 7.48)
            c = rz-pitch*outer
            inner = (c-main_height)/(main_pitch-pitch)
            v0, v1 = sorted((outer, inner))
            u0, u1 = x-.70, x+.70
            r = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            shell = HouseMesh()
            shell.poly([(u, v, pitch*v+c) for u, v in r], "roof_asphalt", ROOF)
            for a, d in zip(r, r[1:]+r[:1]):
                za, zd = pitch*a[1]+c, pitch*d[1]+c
                ga, gd = main.z(*a)-.025, main.z(*d)-.025
                shell.poly([(*a, ga), (*d, gd), (*d, zd), (*a, za)], "clapboard", SIDING)
            if not lod:
                z0, z1 = rz-.64, rz-.14
                if north:
                    shell.poly([(u1-.23, outer+.005, z0), (u0+.23, outer+.005, z0),
                                (u0+.23, outer+.005, z1), (u1-.23, outer+.005, z1)],
                               "glass", "#495653")
                else:
                    shell.poly([(u0+.23, outer-.005, z0), (u1-.23, outer-.005, z0),
                                (u1-.23, outer-.005, z1), (u0+.23, outer-.005, z1)],
                               "glass", "#495653")
            m.add(shell)


draw.angle = ANGLE
build = turned(draw)
