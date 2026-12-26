"""Mount Warner Road Colonial with two low wings and a west cross gable.

MEASURED: Laser planes for the raised centre and low wings. Survey floor datum.
FOUND: MassGIS 2025 shows a north approach, roof steps and south deck.
INFERRED: Main door faces Mount Warner Road along the north eave.
MADE UP: Clapboard, opening arrangements and service fittings below the eaves.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_28_common import Finish, cuts, draw_house, local, sash
from old_campus_common import bx, face

NAME = "cloud_survey_28_ma_111689_903163"
IDS = ["ma-111689_903163"]
ANGLE = -22.45
LOW = ((-.203, -.440, 5.179), (.179, .401, 5.336))
HIGH = ((-.188, -.438, 8.246), (.230, .496, 8.165))
CROSS = ((.594, -.256, 13.872), (-.601, .269, -2.329))
BUMP = ((-.304, .153, 8.282), (.369, -.16, -.49))


def group(x, y):
    u, v = local(ANGLE)(x, y)
    if v < -4 and u > 9.28:
        return (BUMP,)
    if -1.38 < u < 9.28:
        return (HIGH,)
    return (LOW, CROSS) if u < -1.38 else (LOW,)


def build(record, lod, mesh, pieces):
    window_layouts = {
        0: sash((.28, .74)), 2: sash((.13, .30, .67, .86))+sash((.59, .78), 3.28),
        4: sash((.31, .68)), 7: [(t, -.29, "garage") for t in (.26, .74)],
        8: sash((.31, .73)), 10: sash((.18, .34, .68, .86))+sash((.21, .49, .79), 3.32)
        +[(.50, .29, "entry")], 12: sash((.13, .34, .64, .86)), 13: sash((.23, .68)),
    }
    draw_house(record, lod, mesh, cuts(ANGLE, u=(-1.38, 9.28), v=(-4,)), group,
               Finish("#ead69e", "#f3e9d1", "#594338", "#969184", .89, (2, 1), "portico", "#57634f"), "#9da5a0", window_layouts)
    ring = record["ring"]

    def deck(frame, length):
        bx(frame, .18, 6.15, .00, 3.65, -.19, .02, "#b49a82", "wood")
        bx(frame, 4.45, 6.12, 3.65, 4.03, -.31, -.12, "#978873", "wood")
        if not lod:
            for x in (.27, 3.17, 6.03):
                bx(frame, x-.06, x+.06, 3.42, 3.56, -.55, -.11, "#867b6b", "wood")

    face(mesh, ring[2], ring[3], deck)
