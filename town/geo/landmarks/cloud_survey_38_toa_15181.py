"""Hillside ranch, survey 38. See the exterior evidence in out/research/toa-15181.md.

MEASURED: footprint, sloping ground, two long roof planes, and lower rear projection.
FOUND: MassGIS 2025 aerial shows the north drive, northeast cross hip, gray roof,
    south solar banks and hardstanding. The roof survey fixes both ridge and pitch.
INFERRED: north entrance near the drive and lower level on the downslope side.
MADE UP: fenestration, siding below the visible white roof trim, and entry details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_38_toa_15181'
IDS = ['toa-15181']
ANGLE = -6.7
ROOF, TRIM, SIDING = '#878c83', '#dddcd4', '#b9b7a9'
FOUNDATION, PANEL = '#8c8780', '#303738'
RIDGE = -1.48
# z = ax + by + c, in the model frame. The three hip faces meet the
# north slope over the offset part of the north wall.
NORTH = (0, -.426, 7.91)
SOUTH = (0, .466, 9.23)
HIP_W = (.53, 0, 2.48)
HIP_E = (-.54, 0, 10.74)
HIP_N = (0, -.42, 8.48)
REAR_LOW = (0, .12, 5.25)


def z(plane, x, y):
    a, b, c = plane
    return a*x + b*y + c


def roof_plane(x, y):
    if -1.25 < x < 5.65 and y < -7.62:
        return REAR_LOW
    if y < RIDGE:
        return SOUTH
    if x > 3.61 and y > 3.85:
        hip = min((HIP_W, HIP_E, HIP_N), key=lambda p: z(p, x, y))
        if z(hip, x, y) > z(NORTH, x, y):
            return hip
    return NORTH


def split_lines():
    yield LineString([(-30, RIDGE), (30, RIDGE)])
    yield LineString([(-30, -7.62), (30, -7.62)])
    yield LineString([(-30, 3.85), (30, 3.85)])
    for x in (-1.25, 3.61, 5.65):
        yield LineString([(x, -30), (x, 30)])
    for i, p in enumerate((HIP_W, HIP_E, HIP_N)):
        for other in (NORTH, *(HIP_W, HIP_E, HIP_N)[:i]):
            a, b, c = (u-v for u, v in zip(p, other))
            if abs(a) < 1e-6:
                if abs(b) > 1e-6 and abs(c/b) < 30:
                    yield LineString([(-30, -c/b), (30, -c/b)])
            else:
                yield LineString([((30*b-c)/a, -30), ((-30*b-c)/a, 30)])


def roof(m, ring, lod):
    outline = Polygon(ring).buffer(.23, join_style='mitre')
    regions = [outline]
    for line in split_lines():
        regions = [p for r in regions for p in split(r, line).geoms if p.area > .00001]
    for region in regions:
        region = orient(region.simplify(.00005))
        p = region.representative_point()
        plane = roof_plane(p.x, p.y)
        xy = list(region.exterior.coords)[:-1]
        top = [(x, y, z(plane, x, y)) for x, y in xy]
        m.poly(top, 'roof_asphalt', ROOF)
        m.poly([(x, y, h-.15) for x, y, h in reversed(top)], 'paint', TRIM)
        for a, b in zip(top, top[1:]+top[:1]):
            edge = LineString([a[:2], b[:2]])
            if outline.boundary.distance(edge.interpolate(.5, normalized=True)) < .001:
                m.poly([(a[0], a[1], a[2]-.15), (b[0], b[1], b[2]-.15), b, a], 'paint', TRIM)
    # Clapboard above the rear projection closes its tie-in with the main roof.
    a, b, y = -1.49, 5.88, -7.39
    m.poly([(a, y, z(REAR_LOW, a, y)-.11),
            (b, y, z(REAR_LOW, b, y)-.11),
            (b, y, z(SOUTH, b, y)-.11),
            (a, y, z(SOUTH, a, y)-.11)], 'clapboard', SIDING)
    # The aerial shows two dark banks rather than a roof-long continuous strip.
    for left, right in ((-9.7, -.05), (.13, 10.24)):
        count = 7 if not lod else 1
        for col in range(count):
            a = left + (right-left)*col/count
            b = left + (right-left)*(col+1)/count - .035
            for low, high in [(-4.93, -3.61), (-3.58, -2.27)] if not lod else [(-4.93, -2.27)]:
                m.poly([(x, y, z(SOUTH, x, y)+.065)
                        for x, y in [(a, low), (b, low), (b, high), (a, high)]], 'paint', PANEL)
    for x, y, height, width in ((-5.3, -.8, .84, .66), (-2.65, -1.02, .44, .48)):
        base = z(NORTH, x, y)
        m.box(x-width/2, x+width/2, y-.24, y+.24, base-.22, base+height, 'metal_panel', '#8c8881', 'd')


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    roof(m, ring, lod)
    # Downhill foundation follows the survey's north-to-south grade change.
    grade = [-1.39,-1.36,-2.34,-2.0,-2.15,-1.91,-2.54,-2.66,
             -2.01,-2.43,-.25,-.28,.23,.11,0,-.19]

    def win(x, w, base=1.1, h=1.38):
        return W(x, w, base, base+h, bars=(int(w>1.5), 1), head=None, frame=TRIM, depth=.14)

    for edge, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        def facade(f, length):
            def top(t):
                x, y = (a[k] + (b[k]-a[k])*t for k in (0, 1))
                if edge in (5, 6, 7):
                    return z(REAR_LOW, x, y)-.12
                return z(roof_plane(x, y), x, y)-.12

            # The planar section closes to the underside of the roof. A finer
            # division keeps the two gable ends on their surveyed roof slopes.
            count = max(2, math.ceil(length/.3))
            levels = [(j/count, top(j/count)) for j in range(count+1)]
            cap = min(h for _, h in levels)-.006
            openings = {
                2: [win(length*.46, 1.7)],
                4: [win(length*.48, 1.82)],
                6: [W(length*.47, 1.75, -2.31, -.21, door=True, depth=.14, frame=TRIM)],
                8: [win(length*.5, 1.75)],
                9: [win(length*.28, 1.12), win(length*.76, 1.65)],
                11: [win(length*.53, 1.24)],
                12: [win(length*.33, 1.2), win(length*.71, 1.18)],
                14: [win(3.1, 2.35), win(6.5, 1.4),
                     W(10.05, 1.18, .10, 2.20, door=True, depth=.18, frame=TRIM),
                     win(13.35, 1.73)],
                15: [win(length*.3, 1.23), win(length*.73, 1.08)],
            }.get(edge, [])
            if edge in (4, 8):
                openings.append(win(length*.55, .86, -1.58, .63))
            foot = min(-.54, grade[edge]-.20, grade[(edge+1) % len(ring)]-.20)
            wall(f, length, foot, cap, SIDING, openings, lod, 'clapboard')
            prev, h0 = levels[0]
            for t, h1 in levels[1:]:
                f.poly([(prev*length, 0, cap), (t*length, 0, cap),
                        (t*length, 0, h1), (prev*length, 0, h0)], 'clapboard', SIDING)
                prev, h0 = t, h1
            if edge != 6:
                foundation_top = -.71 if edge in (2, 4, 8) else -.07
                start = 0.
                for opening in sorted(openings, key=lambda item: item['x0']):
                    if opening['z0'] >= foundation_top:
                        continue
                    left, right = opening['x0'], opening['x1']
                    q(f, start, left, foot, foundation_top, .012, FOUNDATION, 'concrete')
                    q(f, left, right, foot, opening['z0'], .012, FOUNDATION, 'concrete')
                    start = right
                q(f, start, length, foot, foundation_top, .012, FOUNDATION, 'concrete')
            if edge in (6, 14):
                x, w, sill = (length*.47, 2.5, -2.31) if edge == 6 else (10.05, 1.7, .10)
                bx(f, x-w/2, x+w/2, 0, .66, foot, sill, FOUNDATION, 'concrete', 'bd')
                if not lod:
                    bx(f, x-.13, x+.13, .01, .17, sill+2.25, sill+2.47, '#43423f', 'metal_panel')
                    bx(f, x-.09, x+.09, .055, .14, sill+2.23, sill+2.27, '#d9cba4', 'lit_glass')
                    if edge == 6:
                        bx(f, x-w/2, x+w/2, .66, .97, foot, sill-.18, FOUNDATION, 'concrete', 'bd')
            if not lod and edge in (2, 9, 14, 15):
                x = length-.24
                bx(f, x-.044, x+.044, .025, .11, max(foot+.22, -1.2),
                   top(x/length)-.1, TRIM, 'paint')
        face(m, a, b, facade)


draw.angle = ANGLE
build = turned(draw)
