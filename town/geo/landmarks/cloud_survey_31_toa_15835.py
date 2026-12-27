"""East Hadley Road residential block, with opposing cross-gabled ends.

MEASURED: 2025 aerial locates the east parking approach and the two cross
roofs. LiDAR sets the lower west ridge, taller east cross ridge, and main
roof planes. LOOKS UNPROVEN: windows, siding, door trim and fittings inferred.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_route9_common import (
    Polygon, W, bx, gable, level, stand, tile, turned, uv,
)

NAME = 'cloud_survey_31_toa_15835'
IDS = ['toa-15835']
TRIM = '#d3cac0'
SHINGLE = '#8b7d70'
GLASS = '#39484b'


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], draw.angle)
    roofs = [
        level(Polygon(ring).buffer(.14, join_style=2), 3.05, color='#6b655f'),
        gable(-15.90, -7.78, -9.20, 5.77, 4.06, 6.04, axis='v',
              c=-12.29, eave2=3.17, over=.19, end=.17, color=SHINGLE),
        gable(-8.1, -3.46, -3.45, 5.49, 5.65, 6.15, c=-.73,
              eave2=3.38, over=.18, color='#81756a'),
        gable(-4.72, 7.12, -3.43, 5.50, 5.66, 8.38, c=1.27,
              eave2=5.76, over=.19, color=SHINGLE),
        gable(7.06, 13.2, -3.92, 5.50, 3.07, 7.16, c=1.35,
              eave2=5.07, over=.17, color=SHINGLE),
        gable(11.34, 19.80, -3.91, 5.53, 6.39, 8.43, axis='v',
              c=15.79, eave2=5.48, over=.19, end=.2, color='#8c7f74'),
    ]

    def look(zone, neighbour, length, side, a, b):
        ops = []
        door = None
        if side == 'E' and min(a[0], b[0]) > 18:
            door = (length * .62, -.24, 1.30)
        elif side == 'N' and length > 15:
            door = (length * .32, .04, 1.08)
        elif side == 'W' and length > 8:
            door = (length * .36, .04, 1.02)
        if door:
            x, z, w = door
            ops.append(W(x, w, z, z + 2.10, depth=.22, bars=(1, 1), frame=TRIM,
                         glass=GLASS, sill=False))
        if length > 2.7:
            count = max(1, round(length / (3.05 if length > 9 else 2.55)))
            for i in range(count):
                x = (i + .5) * length / count
                if not door or abs(x - door[0]) > .72 + door[2] * .5:
                    ops.append(W(x, 1.35 if i % 3 == 1 else 1.02, .77, 1.98,
                                 depth=.15, bars=(0, 1), frame=TRIM, glass=GLASS))
                if length > 5:
                    ops.append(W(x, 1.04, 3.32, 4.61, depth=.14, bars=(0, 1),
                                 frame=TRIM, glass=GLASS))

        def details(f, length, kept):
            if lod or not door:
                return
            x, z, w = door
            bx(f, x-w*.66, x+w*.66, .01, .64, z-.20, z-.015, '#a9a196', 'concrete')
            bx(f, x-w*.76, x+w*.76, .006, .37, z+2.26, z+2.40, TRIM, 'wood')
            bx(f, x+.10, x+.14, -.17, -.09, z+.96, z+1.09, '#555550', 'metal')
            if side == 'E':
                bx(f, x-w*.59-.17, x-w*.59-.05, .025, .14, z+1.80, z+2.04, TRIM, 'metal')

        return dict(color='#b3a798' if side in ('E', 'S') else '#a99c8d',
                    slot='clapboard', ops=ops, base=(.39, 'brick', '#887164'),
                    extra=details)

    stand(mesh, tile(ring, [], ('house', 0, dict(bodies=roofs))),
          lod, -1.31, look)


draw.angle = 5.56
build = turned(draw)
