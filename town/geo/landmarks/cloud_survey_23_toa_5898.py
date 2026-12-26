"""Two roofs at the Market Hill roadside property.

MEASURED: Town perimeter and grade, three main-roof planes and two
annex planes fitted to the point cloud. FOUND: MassGIS 2025 aerial
shows a gray main roof and a paler, visibly patched annex.
INFERRED: East approach between masses; a nearby historic inventory point
does not establish this building's identity. MADE UP: the elevations,
openings, siding, landing and their materials. LOOKS UNPROVEN.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = "cloud_survey_23_toa_5898"
IDS = ["toa-5898"]

MAIN = ((0.253, 6.267), (0.372, 7.212), (-0.410, 6.414))
ANNEX = ((0.568, 2.326), (-0.575, 13.901))
MAIN_BENDS = ((6.267 - 7.212) / (.372 - .253), (6.414 - 7.212) / (.372 + .410))
ANNEX_BENDS = ((13.901 - 2.326) / (.568 + .575),)
WOOD = "#77786f"
TRIM = "#aca99b"
STONE = "#85847b"


def clip(ring, axis, stop, side):
    result = []
    for p, q in zip(ring, ring[1:] + ring[:1]):
        a, b = side * (p[axis] - stop), side * (q[axis] - stop)
        if a <= 0:
            result.append(p)
        if a * b < 0:
            t = a / (a - b)
            result.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return result


def height(y, planes, bends):
    index = sum(y > bend for bend in bends)
    slope, intercept = planes[index]
    return slope * y + intercept


def roof(mesh, ring, annex):
    planes, bends = (ANNEX, ANNEX_BENDS) if annex else (MAIN, MAIN_BENDS)
    colors = ("#c5c4bb", "#788990") if annex else ("#8e9188", "#8e9188", "#737b78")
    for i, (slope, intercept) in enumerate(planes):
        patch = ring
        if i:
            patch = clip(patch, 1, bends[i - 1], -1)
        if i < len(bends):
            patch = clip(patch, 1, bends[i], 1)
        parts = [(patch, colors[i])]
        if annex and i == 0:
            parts = [(clip(patch, 0, 13.3, 1), colors[i]),
                     (clip(clip(patch, 0, 13.3, -1), 0, 19.2, 1), "#6f7368"),
                     (clip(patch, 0, 19.2, -1), colors[i])]
        for area, color in parts:
            mesh.poly([(x, y, slope * y + intercept) for x, y in area],
                      "roof_asphalt" if not annex else "roof_seam", color)


def band(mesh, p, q_, z0, z1):
    vertices = [(*p, z0[0]), (*q_, z0[1]), (*q_, z1[1]), (*p, z1[0])]
    if abs(z1[0] - z0[0]) < .003:
        vertices.pop()
    if abs(z1[1] - z0[1]) < .003:
        del vertices[2]
    if len(vertices) >= 3:
        mesh.poly(vertices, "wood", WOOD)


def facade(mesh, p, q_, edge, annex, lod):
    planes, bends = (ANNEX, ANNEX_BENDS) if annex else (MAIN, MAIN_BENDS)
    top = lambda point: height(point[1], planes, bends)
    eave = min(top(p), top(q_))

    def draw(section, length):
        def window(x):
            return W(x, .96, 1.18, 2.22, head=None, bars=(0, 1),
                     frame=TRIM, depth=.16, glass="#414540")

        openings = []
        if length > 8:
            locations = {0: (.22, .77), 1: (.73,), 2: (.33, .71),
                         3: (.24,), 4: (.29, .68), 5: (.37, .65),
                         6: (.21, .47, .81), 7: (.25, .76)}
            openings = [window(length * t) for t in locations[edge]]
        if edge in (1, 3, 7):
            z = .05 if edge != 3 else -.35
            openings += [W(length * .48, 1.1 if edge != 7 else 1.62, z, z + 2.1,
                           door=True, frame=TRIM, leaf="#5b5749")]
        wall(section, length, -1.12, eave, WOOD, openings, lod, "wood")
        if lod:
            return
        for x in (.03, length - .115):
            if length > .25:
                bx(section, x, x + .08, 0, .035, -.58, eave - .10, TRIM, "wood")
        if edge in (1, 3, 7):
            x = length * .48
            z = .05 if edge != 3 else -.35
            width = 1.05 if edge == 7 else .75
            bx(section, x - width, x + width, 0, .64, z - .26, z - .004, STONE, "stone")
            bx(section, x - width, x + width, .64, .93, z - .26, z - .15, STONE, "stone")
            if edge == 7:
                bx(section, x + .98, x + 1.09, .01, .17, 1.78, 2.03, "#49483f", "metal")
        if edge in (2, 4, 6):
            x = length - .30
            section.tube((x, -.08, -.38), (x, -.08, eave - .12), .036,
                         n=6, slot="metal", color="#6f726a")

    face(mesh, p, q_, draw)
    points = [(0., p), (1., q_)]
    for bend in bends:
        if (p[1] - bend) * (q_[1] - bend) < 0:
            t = (bend - p[1]) / (q_[1] - p[1])
            points.append((t, (p[0] + (q_[0] - p[0]) * t, bend)))
    points = [point for _, point in sorted(points)]
    for a, b in zip(points, points[1:]):
        band(mesh, a, b, (eave, eave), (top(a), top(b)))


def draw(mesh, b, lod, pieces):
    ring = uv(b["ring"], draw.angle)
    roof(mesh, [ring[i] for i in (0, 4, 5, 6, 7)], False)
    roof(mesh, [ring[i] for i in (0, 1, 2, 3, 4)], True)
    for i, (p, q_) in enumerate(zip(ring, ring[1:] + ring[:1])):
        facade(mesh, p, q_, i, i < 4, lod)
    p, q_ = ring[4], ring[0]
    band(mesh, p, q_,
         tuple(height(y, MAIN, MAIN_BENDS) for _, y in (p, q_)),
         tuple(height(y, ANNEX, ANNEX_BENDS) for _, y in (p, q_)))


draw.angle = 23.22
build = turned(draw)
