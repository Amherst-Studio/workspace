"""Western Mill Lane historic building, state inventory AMH.549.

MEASURED: west ridge and lean-to, eastern cross-section and the north
projections from LiDAR. FOUND: 2025 MassGIS image locates the drive, gated
walk and pale east roof. INFERRED: clapboard, casings and porch equipment.
Tree returns near the north projection are excluded from roof construction.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_downtown_route9_common import (
    Polygon, W, bx, gable, level, shed, stand, tile, turned, uv,
)

NAME = 'cloud_survey_31_toa_16151'
IDS = ['toa-16151']
TRIM = '#e0dbcc'
SASH = '#667064'
GLASS = '#3e4a4a'


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], draw.angle)
    roofs = [
        level(Polygon(ring).buffer(.16, join_style=2),3.28,color='#8a8c84'),
        gable(-14.29,-4.15,-8.22,4.51,8.29,10.34,axis='v',c=-9.16,
              eave2=8.11,over=.31,end=.32,color='#89857a',trim=TRIM),
        shed(-15.10,-13.94,-8.20,4.35,5.86,6.30,up='E',over=.27,end=.28,
             color='#6d7670',trim=TRIM),
        shed(-4.26,-.17,-8.22,-2.53,3.14,3.71,up='N',over=.30,end=.26,
             color='#989a90',trim=TRIM),
        gable(-4.22,20.41,-2.58,4.52,3.58,5.63,c=.98,eave2=3.67,
              over=.32,end=.30,color='#b0b4ad',trim=TRIM),
        shed(.77,4.64,4.20,9.00,3.84,4.56,up='S',over=.30,end=.28,
             color='#aeb0aa',trim=TRIM),
        shed(-11.12,-7.04,4.18,8.56,3.47,4.54,up='S',over=.28,end=.27,
             color='#9c9c91',trim=TRIM),
    ]
    for part in roofs[1:]:
        part.cheek = ('clapboard','#b4ac9a')

    def look(zone, neighbour, length, side, a, b):
        u,v = (a[0]+b[0])/2,(a[1]+b[1])/2
        ops = []
        entry = None
        if side == 'N' and .9 < u < 4.8 and v > 7.5:
            entry = (length*.54,.02,1.14)
        elif side == 'S' and u > 4 and length > 10:
            entry = (length*.69,.19,1.04)
        elif side == 'W' and length > 9:
            entry = (length*.58,-.18,1.02)
        if entry:
            x,z,w = entry
            ops.append(W(x,w,z,z+2.10,depth=.19,bars=(1,1),case=TRIM,
                         frame=SASH,glass=GLASS,sill=False))
        if length > 2.2:
            n = max(1, round(length/(2.81 if u < -5 else 3.49)))
            for j in range(n):
                x = (j+.5)*length/n
                if not entry or abs(x-entry[0]) > .61+entry[2]/2:
                    ops.append(W(x,.93,.93,2.36,depth=.17,bars=(1,1),
                                 frame=SASH,case=TRIM,glass=GLASS))
                if -14.5 < u < -4.4 and v < 6:
                    ops.append(W(x,.91,3.92,5.24,depth=.17,bars=(1,1),
                                 frame=SASH,case=TRIM,glass=GLASS))
                    if side in ('N','S') and length > 5:
                        ops.append(W(x,.78,6.51,7.65,depth=.15,bars=(0,1),
                                     frame=SASH,case=TRIM,glass=GLASS))

        def details(f, length, kept):
            if lod or not entry:
                return
            x,z,w = entry
            bx(f,x-w*.76,x+w*.76,.004,.71,z-.31,z-.16,'#a4a090','stone')
            bx(f,x-w*.67,x+w*.67,.004,.46,z-.16,z-.014,'#b4b0a1','stone')
            bx(f,x-w*.80,x+w*.80,.012,.54,z+2.22,z+2.38,TRIM,'wood')
            bx(f,x+.12,x+.16,-.16,-.09,z+1.00,z+1.14,'#5b5446','metal')
            if side == 'N':
                for light in (x-.73,x+.73):
                    bx(f,light-.055,light+.055,.014,.16,z+1.69,z+1.94,'#676759','metal')

        return dict(color='#c2baaa' if u <= -4 else '#d1c8b6',slot='clapboard',
                    ops=ops,base=(.49,'stone','#928d7e'),extra=details)

    stand(mesh,tile(ring,[],('mill-lane-west',0,dict(bodies=roofs))),
          lod,-1.25,look)
    mesh.box(3.92,5.54,.42,2.06,4.86,6.74,'brick','#887a6c','d')
    if not lod:
        mesh.box(3.83,5.63,.33,2.15,6.71,6.84,'stone','#a8a298','d')
        mesh.box(-9.82,-8.94,1.37,2.39,10.06,11.39,'brick','#817265','d')


draw.angle = -5.67
build = turned(draw)
