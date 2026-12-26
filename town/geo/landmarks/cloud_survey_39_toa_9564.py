"""Two offset Salem Place townhouse rows, with opposite-side patios and walks."""
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_39_common import salem_facade, shell
from old_campus_common import turned, uv

NAME = 'cloud_survey_39_toa_9564'
IDS = ['toa-9564']
ANGLE = -6.62
ROOF = '#88837a'
# The paired ridges share a pitch. The eastern row sits lower on the lot
# and is offset by close to six metres south. End pieces have their own planes.
CELLS = [
    (box(-29, -14, -18.45, 15), [(.68, 0, 23.58), (-.72, 0, -4.57),
                                        (0, .65, 5.7), (0, -.68, 15.66)]),
    (box(-18.45, -14, -.02, 15), [(0, .728, 7.99), (0, -.728, 11.76)]),
    (box(-.02, -14, 18.18, 15), [(0, .73, 11.58), (0, -.73, 6.58)]),
    (box(18.18, -14, 29, 15), [(-.72, 0, 20.55), (0, .58, 8.64),
                                         (0, -.65, 6.84)]),
]
FACADE, SIDING = salem_facade(
    entries=(-21.3, -15.4, -9.6, -3.9, 2.7, 7.8, 12.9, 18.6, 22.4),
    patios=(-22, -15.5, -9.3, -3.9, 3.7, 9.0, 14.2, 20.4),
)


def draw(m, record, lod, pieces):
    outline = orient(Polygon(uv(record['ring'], ANGLE)), sign=1)
    shell(m, outline, CELLS, FACADE, ROOF, SIDING, lod)


draw.angle = ANGLE
build = turned(draw)
