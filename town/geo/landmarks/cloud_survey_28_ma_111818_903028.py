"""Autumn View Drive Colonial with detached-looking garage and solar arrays.

MEASURED: Main gable, lower southeast roof, rear cross gable and garage ridge.
FOUND: 2025 MassGIS shows twin dark arrays on the southwest roof slopes.
INFERRED: Access lies northeast of the house and garage.
MADE UP: Window schedule, paint and precise panel subdivisions.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_28_common import Finish, cuts, draw_house, local, sash, z

NAME = "cloud_survey_28_ma_111818_903028"
IDS = ["ma-111818_903028"]
ANGLE = -52.45
MAIN = ((-.509, -.403, 9.828), (.531, .410, 9.683))
GARAGE = ((.360, -.452, 13.487), (-.351, .447, .220))
LOWER = ((-.515, -.404, 7.152), (.524, .414, 7.975))
CROSS = ((-.305, .330, 6.233), (.236, -.430, 5.504))
LINK = ((-.06, .097, 3.9),)
# A shallow return carries the northeast eave beyond the cross-gable valley.
RETURN = ((-.095, -.073, 5.16),)


def group(x, y):
    u, v = local(ANGLE)(x, y)
    if u < -6.17:
        return (GARAGE,)
    if u < -4.12:
        return (LINK,)
    if u > 6.55:
        return (LOWER, CROSS, RETURN) if v > 5.05 and u < 11.05 else (LOWER,)
    return (MAIN, CROSS, RETURN) if v > 5.05 else (MAIN,)


def solar(mesh, lod):
    a = math.radians(ANGLE)
    c, s = math.cos(a), math.sin(a)
    for u0, u1, v0, v1, plane, count in (
        (-3.7, 4.8, -4.80, -1.59, MAIN[1], 8),
        (7.00, 12.45, -5.92, -3.70, LOWER[1], 5),
    ):
        n = 1 if lod else count
        for i in range(n):
            left = u0+(u1-u0)*i/n
            right = u0+(u1-u0)*(i+1)/n-.025
            corners = []
            for u, v in ((left, v0), (right, v0), (right, v1), (left, v1)):
                x, y = c*u-s*v, s*u+c*v
                corners.append((x, y, z(plane,x,y)+.045))
            mesh.poly(corners, "metal_panel", "#354044")


def build(record, lod, mesh, pieces):
    layouts = {
        0: [(t, -.13, "garage") for t in (.27, .66)], 1: sash((.39, .73)),
        2: sash((.19, .46, .77)), 6: sash((.18, .37, .70, .85))+sash((.23, .48, .76), 3.29),
        8: sash((.30, .70)), 9: sash((.26, .68)), 10: sash((.46,)),
        11: sash((.44,)), 12: sash((.15, .40, .91))+[(.73, 1, "pair")]+sash((.20, .49, .78), 3.10)
        +[(.51, .14, "entry")], 13: sash((.40,)), 15: sash((.36,)),
    }
    draw_house(record, lod, mesh, cuts(ANGLE, u=(-6.17, -4.12, 6.55, 11.05), v=(5.05,)),
               group, Finish("#e4ddc4", "#f5ebd2", "#40596a", "#a39b89", .90, (1, 1), "porch"), "#9fa7a3", layouts)
    solar(mesh, lod)
