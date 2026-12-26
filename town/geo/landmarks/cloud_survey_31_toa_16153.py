"""Mill Lane long east building with attached return wing.

MEASURED: roof planes, main ridge, low east extension and west return
from LiDAR and 2025 MassGIS. Drive along the north wall, yard to the south.
INFERRED: board siding, double-hung windows, doors and base. No exterior
photo confirms those details. The adjacent inventory marker is a separate
building and does not identify this one.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_route9_common import (
    Polygon, W, bx, gable, level, shed, stand, tile, turned, uv,
)

NAME = 'cloud_survey_31_toa_16153'
IDS = ['toa-16153']
SLATE = '#737a73'
TRIM = '#ceccc2'
GLASS = '#3c4848'


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], draw.angle)
    roofs = [
        level(Polygon(ring).buffer(.13, join_style=2), 3.30, color='#707570'),
        gable(-11.46, 13.63, -9.25, 3.70, 6.27, 10.77, c=-3.03, eave2=6.26,
              over=.31, end=.28, color=SLATE, trim=TRIM),
        shed(-2.94, 14.44, -11.29, -7.4, 4.26, 7.52, up='N',
             over=.28, end=.16, color='#81877f', trim=TRIM),
        gable(12.45, 21.69, -5.84, 3.7, 5.69, 9.43, c=-.91, eave2=6.07,
              over=.29, end=.31, color='#63717a', trim=TRIM),
        gable(-11.48, -4.74, 2.77, 13.41, 4.99, 7.77, axis='v', c=-8.40,
              eave2=4.97, over=.29, end=.31, color='#788277', trim=TRIM),
        gable(-22.81, -10.72, 6.39, 13.42, 3.54, 5.86, c=9.94, eave2=3.88,
              over=.33, end=.30, color='#788277', trim=TRIM),
    ]
    for part in roofs[1:]:
        part.cheek = ('clapboard', '#929183')

    def look(zone, neighbour, length, side, a, b):
        x_c = (a[0] + b[0]) / 2
        y_c = (a[1] + b[1]) / 2
        ops = []
        entry = None
        if side == 'N' and length > 21:
            entry = (length*.61, .14, 1.36)
        elif side == 'S' and length > 14 and y_c < -7:
            entry = (length*.62, .14, 2.14)
        elif side == 'W' and x_c < -20:
            entry = (length*.48, -.23, 1.05)
        if entry:
            x, z, w = entry
            ops.append(W(x,w,z,z+2.10,depth=.22,bars=(1,1),case=TRIM,frame=TRIM,
                         glass=GLASS,sill=False))
        if length >= 2.9:
            n = max(1, round(length/3.32))
            for j in range(n):
                x = (j+.5)*length/n
                if entry and abs(x-entry[0]) < entry[2]/2+.73:
                    continue
                ops.append(W(x,1.08,1.02,2.39,depth=.18,bars=(1,1),
                             case=TRIM,frame=TRIM,glass=GLASS))
                if x_c > -13 and y_c < 6 and length > 7:
                    ops.append(W(x,1.04,3.56,4.79,depth=.17,bars=(1,1),
                                 case=TRIM,frame=TRIM,glass=GLASS))

        def details(f, length, kept):
            if lod or not entry:
                return
            x, z, w = entry
            bx(f,x-w*.68,x+w*.68,.004,.78,z-.31,z-.16,'#a4a194','stone')
            bx(f,x-w*.64,x+w*.64,.004,.43,z-.17,z-.012,'#b7b1a3','stone')
            bx(f,x-w*.76,x+w*.76,.004,.53,z+2.27,z+2.43,TRIM,'wood')
            bx(f,x+.12,x+.16,-.17,-.09,z+1.01,z+1.14,'#514f43','metal')
            if side == 'N':
                bx(f,x+.85,x+.98,.01,.14,z+1.87,z+2.11,'#59594d','metal')

        return dict(color='#a29e8f' if x_c < -9 else '#989184',
                    slot='clapboard', ops=ops, base=(.55,'stone','#89877a'),
                    extra=details)

    stand(mesh, tile(ring, [], ('mill-lane-east',0,dict(bodies=roofs))),
          lod, -1.31, look)


draw.angle = -5.95
build = turned(draw)
