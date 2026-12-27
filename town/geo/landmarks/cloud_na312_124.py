"""Roadside curing shed, East Whately.
MEASURED: 2024 USGS transects, shifted peak and sloping grade.
FOUND: two grey metal pitches, field to west (MassGIS, see research).
INFERRED: timber ventilation leaves and end access.
MADE UP: board rhythm, slide hardware, timber stain and trim.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'whately_road_shed'
IDS = ['na312-124']


def build(b, lod, m, pieces):
    barn = Mesh()
    timber = '#67544a'
    steel = '#494541'
    # Section perpendicular to the ridge. The field falls away to the south.
    barn.extrude([(-5.19,-1.4),(5.19,-1.4),(5.19,5.30),(.48,8.38),
                  (-5.19,4.65)], -18.27,18.27,'board_batten',timber)
    for y,z in [(-5.40,4.66),(5.51,5.22)]:
        barn.extrude([(y,z),(.48,8.50),(.48,8.36),(y,z-.14)],
                     -18.47,18.47,'roof_seam','#aaa69f')
    barn.box(-18.48,18.48,.36,.60,8.43,8.55,'metal','#928e88')
    for sign in [-1,1]:
        side = Mesh()
        side.box(-18.27,18.27,-.09,.02,-1.42,.23,'stone','#817973')
        height = 4.31 if sign == -1 else 4.87
        side.box(-18.3,18.3,-.11,.01,height,height+.13,'wood','#584840')
        if not lod:
            for i in range(40):
                x = -17.55 + .90*i
                side.box(x-.15,x+.15,-.045,.01,.35,height-.08,
                         'wood',['#705d50','#655349','#736156'][i%3])
                for z in (.64,height-.35):
                    side.box(x-.12,x+.12,-.068,-.04,z,z+.045,'metal',steel)
            for x in (-18.2,18.2):
                side.box(x-.08,x+.08,-.12,.03,.22,height,'wood','#857566')
        barn.add(side,(0,sign*5.19,0),0 if sign<0 else pi)
    for end,sill in [(1,.24),(-1,-.06)]:
        door = Mesh()
        door.box(-2.1,2.1,-.34,.10,-.55,sill,'concrete','#918a7e')
        door.box(-2,2,-.05,.02,sill,4.30,'wood','#332d29')
        for x in [-.98,.98]:
            door.box(x-.96,x+.96,-.11,-.035,sill+.03,4.24,'board_batten','#806654')
            if not lod:
                for z in (sill+.16,2.24,4.02):
                    door.box(x-.94,x+.94,-.17,-.10,z,z+.13,'wood','#54453c')
                u = x*.15
                door.box(u-.03,u+.03,-.22,-.10,1.2,1.54,'metal',steel)
                for u in (x-.7,x+.7):
                    door.box(u-.05,u+.05,-.19,-.12,4.07,4.57,'metal',steel)
        door.box(-4.03,4.03,-.21,.02,4.38,4.53,'metal',steel)
        if not lod:
            door.box(-.66,.66,-.045,.015,5.54,6.50,'wood','#302e29')
            for j in range(8):
                z = 5.55+.12*j
                door.box(-.68,.68,-.12,-.04,z,z+.074,'wood','#817060')
        barn.add(door,(end*18.27,0,0),end*pi/2)
    m.add(barn,yaw=radians(10.4))
