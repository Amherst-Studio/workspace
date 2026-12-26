"""Three-dormer Hadley house and its east wing.

MEASURED: roof heights, main ridge, east cross ridge, and eave breaks.
FOUND: MassGIS 2025 aerial shows three north dormers and a north drive.
INFERRED: the east wing is approached by that drive.
MADE UP: wall colours and opening details that the aerial does not resolve.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, lamp, turned, wall

NAME = "cloud_survey_18_ma_111215_897557"
IDS = ["ma-111215_897557"]

WALL, TRIM, ROOF = "#bfb9a6", "#ddd9cb", "#84827a"


def window(x, width=1.1, bottom=1.0):
    return W(x, width, bottom, bottom + 1.42, depth=0.15, frame=TRIM,
             glass="#465256", bars=(1, 1), head=None)


def entry(x):
    return W(x, 1.05, 0.18, 2.28, door=True, depth=0.14, frame=TRIM,
             glass="#4a5657", leaf="#687067", head=None, sill=False)


def wall_run(mesh, a, b, za, zb, lod, ops=(), low=-0.32):
    top = min(za, zb)

    def elevation(f, length):
        wall(f, length, low, top, WALL, ops, lod, "clapboard")
        if not lod:
            bx(f, 0, length, 0, 0.07, top - 0.14, top, TRIM, "wood")
            for op in ops:
                if op.get("door"):
                    x0, x1 = op["x0"], op["x1"]
                    bx(f, x0 - 0.20, x1 + 0.20, 0, 0.32, 0.01, 0.18,
                       "#aaa598", "concrete")
                    lamp(f, (x0 + x1) / 2, 2.48)
    face(mesh, a, b, elevation)
    if za > zb + 0.005:
        mesh.poly([(*a, top), (*b, top), (*a, za)], "clapboard", WALL)
    if zb > za + 0.005:
        mesh.poly([(*a, top), (*b, top), (*b, zb)], "clapboard", WALL)


def roof_y(mesh, left, right, south, north, zs, zn, color=ROOF):
    mesh.poly([(left, south, zs), (right, south, zs), (right, north, zn), (left, north, zn)],
              "roof_asphalt", color)


def roof_x(mesh, left, right, south, north, zl, zr, color=ROOF):
    mesh.poly([(left, south, zl), (right, south, zr), (right, north, zr), (left, north, zl)],
              "roof_asphalt", color)


def main_north(y):
    return 8.23 - (y + 0.20) * 0.67


def dormer(mesh, cx, half_width, ridge, north, lod):
    left, right = cx - half_width, cx + half_width
    eave = ridge - 1.14
    direction = 1 if north else -1
    pitch = 0.67 if north else 0.78
    end = 5.90 if north else -5.60
    ridge_seat = -0.20 + direction * (8.23 - ridge) / pitch
    eave_seat = -0.20 + direction * (8.23 - eave) / pitch
    roof_at_end = 8.23 - pitch * abs(end + 0.20)
    for a, za, ya, b, zb, yb in (
        (left, eave, eave_seat, cx, ridge, ridge_seat),
        (cx, ridge, ridge_seat, right, eave, eave_seat),
    ):
        polygon = [(a, ya, za), (b, yb, zb), (b, end, zb), (a, end, za)]
        mesh.poly(polygon if north else polygon[::-1], "roof_asphalt", ROOF)
    for x, east in ((left, False), (right, True)):
        corners = [(x, eave_seat, eave), (x, end, roof_at_end), (x, end, eave)]
        mesh.poly(corners if east == north else corners[::-1], "clapboard", WALL)
    a, b = (right, left) if north else (left, right)
    wall_run(mesh, (a, end), (b, end), eave, eave, lod,
             (window(half_width, 0.88, roof_at_end + 0.10),), low=roof_at_end)
    mesh.poly([(a, end, eave), (b, end, eave), (cx, end, ridge)], "clapboard", WALL)


def draw(mesh, record, lod, pieces):
    left, right, south, north, r = -13.39, 4.27, -4.95, 7.80, -0.20
    zs, zn, peak = 4.52, main_north(north), 8.23
    roof_y(mesh, left, right, south, r, zs, peak)
    roof_y(mesh, left, right, r, north, peak, zn)
    wall_run(mesh, (right, north), (left, north), zn, zn, lod,
             (window(3.6), window(8.8), window(14.2)))
    wall_run(mesh, (left, south), (-9, south), zs, zs, lod, (window(2.0),))
    for x, eastward in ((left, False), (right, True)):
        for a, b, za, zb in ((south, r, zs, peak), (r, north, peak, zn)):
            p, q, z0, z1 = (a, b, za, zb) if eastward else (b, a, zb, za)
            wall_run(mesh, (x, p), (x, q), z0, z1, lod,
                     (window(2.5),) if b - a > 4.0 else ())
    for center, width, peak in ((-11.46, 1.83, 7.32), (-6.25, 2.05, 7.57), (-0.93, 1.75, 7.30)):
        dormer(mesh, center, width, peak, True, lod)
    for center, width, peak in ((-11.46, 1.68, 7.28), (-6.11, 2.33, 6.80), (-0.91, 1.75, 7.24)):
        dormer(mesh, center, width, peak, False, lod)

    # Shallow south skirt and the east wing with a perpendicular ridge.
    join_n, join_s = south, -7.59
    roof_y(mesh, -9, right, join_s, join_n, 3.76, zs)
    wall_run(mesh, (-9, join_s), (right, join_s), 3.76, 3.76, lod,
             (window(2.8), entry(7.2), window(10.45)))
    wall_run(mesh, (-9, join_n), (-9, join_s), zs, 3.76, lod)

    wl, wr, ws, wn, ridge = right, 16.64, -7.67, 1.42, 10.75
    eave, peak = 4.11, 7.49
    roof_x(mesh, wl, ridge, ws, wn, eave, peak, "#8b8981")
    roof_x(mesh, ridge, wr, ws, wn, peak, eave, "#8b8981")
    wall_run(mesh, (wr, ws), (wr, wn), eave, eave, lod, (window(3.2),))
    wall_run(mesh, (wl, ws), (ridge, ws), eave, peak, lod, (window(3.2),))
    wall_run(mesh, (ridge, ws), (wr, ws), peak, eave, lod, (window(2.8),))
    for a, b, za, zb in ((wr, ridge, eave, peak), (ridge, wl, peak, eave)):
        door = W(abs(a - b) * 0.5, 2.82, 0.13, 2.56, depth=0.18,
                 frame=TRIM, glass="#898e84", bars=(0, 3), sill=False, head=None)
        wall_run(mesh, (a, wn), (b, wn), za, zb, lod, (door,))
    wall_run(mesh, (wl, south), (wl, ws), eave, eave, lod)
    seam = join_s + (join_n - join_s) * (eave - 3.76) / (zs - 3.76)
    mesh.poly([(wl, seam, eave), (wl, join_n, eave), (wl, join_n, zs)],
              "clapboard", WALL)
    if not lod:
        mesh.box(wl + 0.12, wr - 0.12, wn, wn + 0.85, -0.06, 0.05,
                 "concrete", "#a6a499", "d")


draw.angle = 2.65
build = turned(draw)
