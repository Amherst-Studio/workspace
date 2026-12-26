"""Farm buildings on South East Street, Amherst.

MEASURED: 2025 MassGIS aerial shows four metal gables and a south-facing
solar array. The assigned laser scan fixes their eaves, ridge heights and pitch.
FOUND: Farm drive on the west, tanks to the east outside this record.
INFERRED: Wall color, doors, windows and service details. Ground views unproven.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, downpipe, face, lamp, q, turned, wall

NAME = 'cloud_survey_08_toa_15713'
IDS = ['toa-15713']
ROOF = '#e8eae7'
TRIM = '#c2c6c1'
SIDING = '#b0b4af'
BASE = '#92918a'
DOOR = '#9ea49f'


def barn(m, lod, bounds, ridge, runs_east, grades, openings, solar=False):
    """Build a surveyed two-plane metal roof and its four exterior walls."""
    x0, x1, y0, y1 = bounds
    peak, center, low_pitch, high_pitch = ridge
    u0, u1, v0, v1 = bounds if runs_east else (y0, y1, -x1, -x0)
    if not runs_east:
        center = -center
        low_pitch, high_pitch = high_pitch, low_pitch

    def point(u, v, z):
        return (u, v, z) if runs_east else (-v, u, z)

    def height(v):
        return peak - (center-v)*low_pitch if v < center else peak - (v-center)*high_pitch

    for a, b in ((v0, center), (center, v1)):
        m.poly([point(u0,a,height(a)), point(u1,a,height(a)),
                point(u1,b,height(b)), point(u0,b,height(b))], 'roof_seam', ROOF)
    for i, (a, b) in enumerate(zip(
        [(u0,v0),(u1,v0),(u1,v1),(u0,v1)],
        [(u1,v0),(u1,v1),(u0,v1),(u0,v0)],
    )):
        p0, p1 = point(*a, 0)[:2], point(*b, 0)[:2]
        ground_a, ground_b = grades[i], grades[(i+1)%4]
        top = min(height(a[1]),height(b[1]))
        floor = max(ground_a, ground_b) + .12
        if a[1] != b[1]:
            profile = [point(*a,top), point(*b,top)]
            if height(b[1]) > top + .001:
                profile.append(point(*b,height(b[1])))
            profile.append(point(a[0],center,peak))
            if height(a[1]) > top + .001:
                profile.append(point(*a,height(a[1])))
            m.poly(profile, 'metal_panel', SIDING)

        def finish(f, length):
            features = []
            for fraction, width, sill, tall, kind in openings.get(i, ()):
                x = length*fraction
                if kind == 'equipment':
                    if not lod:
                        bx(f,x-width/2,x+width/2,0,.06,sill,sill+tall,DOOR,'metal_panel','b')
                        for offset in (.24,.50,.76):
                            q(f,x-width/2+.10,x+width/2-.10,sill+tall*offset,sill+tall*offset+.028,
                              .066,'#858c87','metal')
                    else:
                        q(f,x-width/2,x+width/2,sill,sill+tall,.035,DOOR,'metal_panel')
                    continue
                if not lod and kind == 'door':
                    grade = ground_a + fraction*(ground_b-ground_a)
                    if sill > grade+.06:
                        bx(f,x-width*.62,x+width*.62,0,.48,grade-.06,sill,
                           BASE,'concrete','b')
                features.append(W(x,width,sill,sill+tall,door=kind=='door',depth=.13,
                                  sill=kind!='door',head=None,frame=TRIM,glass='#566463',bars=(1,0)))
            wall(f,length,floor,top,SIDING,features,lod,'metal_panel')
            f.poly([(0,0,ground_a-.25),(length,0,ground_b-.25),
                    (length,0,floor),(0,0,floor)], 'concrete',BASE)
            if not lod and i in (0,2):
                bx(f,0,length,0,.08,top-.13,top,TRIM,'metal','b')
                downpipe(f,.23,top)
            if not lod and any(item[-1]=='door' for item in openings.get(i,())):
                lamp(f,length*.72,min(top-.23,floor+2.55))

        face(m,p0,p1,finish)

    if solar:
        # Array on the western part of the south plane, as seen in 2025.
        for row in range(5):
            va = v0+1.25+row*.92
            vb = va+.85
            for col in range(10):
                ua = u0+.6+col*1.13
                ub = ua+1.07
                m.poly([point(ua,va,height(va)+.078),point(ub,va,height(va)+.078),
                        point(ub,vb,height(vb)+.078),point(ua,vb,height(vb)+.078)],
                       'metal_panel','#394a51' if col%4 else '#405059')


def draw(m, b, lod, pieces):
    barn(m,lod,(-8.22,18.36,-8.32,5.57),(11.21,-1.16,.67,.655),True,
         (-.85,-3.06,-2.76,-.87),
         {0:((.16,2.4,.65,1.1,'window'),),1:((.68,1.1,-2.40,2.10,'door'),),
          2:((.24,1.12,.2,1.15,'window'),(.60,1.12,.2,1.15,'window')),
          3:((.52,4.5,-.56,3.65,'equipment'),(.17,1.05,-.56,2.10,'door'))},True)
    barn(m,lod,(-21.16,-7.11,4.61,18.37),(10.99,-14.17,.644,.643),False,
         (-1.09,-2.09,-.14,.04),
         {1:((.57,3.4,.23,3.30,'equipment'),),2:((.23,1.0,.29,2.1,'door'),),
          3:((.24,1.13,1.2,1.0,'window'),(.74,1.13,1.2,1.0,'window'))})
    barn(m,lod,(-.16,10.80,-20.53,-8.17),(4.32,5.34,.395,.411),False,
         (-2.83,-3.06,-2.37,-1.69),
         {1:((.52,4.2,-2.28,3.60,'equipment'),),
          2:((.58,1.1,-1.52,2.10,'door'),)})
    barn(m,lod,(3.33,7.90,5.52,11.07),(3.18,5.57,.596,.598),False,
         (-2.15,-2.83,-2.56,-2.03),
         {1:((.51,1.05,-2.38,2.10,'door'),)})


draw.angle = -2.9
build = turned(draw)
