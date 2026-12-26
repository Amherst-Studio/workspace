"""River Drive house, connector, barn, and south wing.

LOOKS UNPROVEN: MassGIS and Esri resolve the plan and roof colors.
The wall finishes and openings are inferred by use. The roof planes
are placed from the laser scan, in the footprint's own frame.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_2_common import Body, W_, E_, S_, N_, W, stand, stack
from cloud_common import square, tile, slope
from old_campus_common import uv, turned

NAME = "cloud_survey_03_ma_111404_908536"
IDS = ["ma-111404_908536"]
ANGLE = -5.483
TRIM = "#e1ded2"
GROUND = {
    0: [-.74, -.72, -1.26], 1: [-1.26, -1.34], 2: [-1.34, -2.05, -2.04],
    3: [-2.04, -2], 4: [-2, -2.04, -1.87], 5: [-1.87, -2.04, -1.74],
    6: [-1.74, -.8], 7: [-.8, -.64, -.43, -.22], 8: [-.22, -.34],
    9: [-.34, -.16], 10: [-.16, -.41], 11: [-.41, -.22, -.19],
    12: [-.19, .05, -.01], 13: [-.01, -.03, -.07, -.20, -.36, -.47, -.65, -.84, -.93, -.63, -.74],
}


def draw(m, b, lod, pieces):
    ring = square(uv(b["ring"], ANGLE))
    ground = slope(ring, GROUND)
    barn = Body((-21.3, 1.8, -4.92, 8.45),
                [S_(1.7, 10.35, .74), N_(1.7, 10.35, .73)],
                color="#86714e", trim="#89776a")
    wing = Body((-19.8, -11.61, -19.45, -4.38),
                [W_(-15.1, 5.66, .49), E_(-15.1, 5.66, .47)],
                slot="roof_seam", color="#78976c", trim="#696f60")
    link = Body((1.24, 20.67, -.11, 8.46),
                [S_(4.81, 7.45, .78), N_(4.81, 7.45, .56)],
                color="#9b9e8e")
    house = Body((20.0, 30.51, -4.83, 8.45),
                 [W_(26.55, 8.97, .50), E_(26.55, 8.97, .52)],
                 color="#6b7460")
    zones = tile(ring, [
        ("wing", (-25, -10, -22, -4.69), 0, dict(bodies=[wing])),
        ("barn", (-24, 1.42, -6, 10), 0, dict(bodies=[barn])),
        ("house", (20.29, 32, -6, 10), 0, dict(bodies=[house])),
    ], ("link", 0, dict(bodies=[link])))

    def appearance(zone, other, length, side, start, end):
        name = zone["name"]
        domestic = name in ("house", "link")
        wall, slot = ("#dddcd0", "clapboard") if domestic else ("#776359", "board_batten")
        openings = []
        if not other and length >= 2.5:
            if domestic:
                count = max(1, round(length / (2.45 if name == "house" else 3.5)))
                for i in range(count):
                    x = length*(i+.5)/count
                    if name == "house" and side in "ES" and i == count//2:
                        openings.append(W(x, 1, .18, 2.30, door=True, solid=True,
                                          leaf="#555e58", depth=.15, frame=TRIM))
                    else:
                        openings.append(W(x, .89, 1.10, 2.50, frame=TRIM, bars=(1, 1), depth=.16))
                    if side != "W" or name == "house":
                        openings.append(W(x, .86, 3.90, 5.18, frame=TRIM, bars=(1, 1), depth=.16))
            elif side in ("S", "W") and length > 5:
                z = max(ground(*start), ground(*end), -1.55) + .18
                openings.append(W(length/2, min(3.4, length*.51), z, z+2.75, door=True,
                                  solid=True, leaf="#514840", frame="#85776a", depth=.16))
        return dict(color=wall, slot=slot, ops=openings,
                    base=(.22, "stone", "#8e8b7e") if domestic else (-.06, "concrete", "#8a8376"))

    stand(m, zones, lod, -2.21, appearance, cope=TRIM, g=ground)
    stack(m, 26.12, 3.30, 8.43, 9.48, .61, .57, lod)


draw.angle = ANGLE
build = turned(draw)
