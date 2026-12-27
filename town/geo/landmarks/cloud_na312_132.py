"""Field barn behind the farmyard.
MEASURED: USGS 2024, 0.64 pitches and 8.09 m ridge.
FOUND: blue-grey pitched cover and west access, MassGIS aerials.
INFERRED: timber curing barn, through loading.
MADE UP: plank colours, vent spacing, hinges, door framing.
"""
from math import pi, radians
from mesh import Mesh

NAME = 'whately_field_barn'
IDS = ['na312-132']


def build(b, lod, m, pieces):
    frame = Mesh()
    wood, iron = '#765849', '#453e39'
    frame.extrude([(-5,-.65),(5,-.65),(5,4.72),(0,7.97),(-5,4.72)],
                  -18.29,18.29,'board_batten',wood)
    for s in (-1,1):
        frame.extrude([(0,8.1),(s*5.32,4.69),(s*5.32,4.55),(0,7.95)],
                      -18.65,18.65,'roof_seam','#adb6b8')
        frame.box(-18.32,18.32,4.99*s,5.12*s,-.68,.31,'stone','#837f74')
        frame.box(-18.5,18.5,s*5.23,s*5.34,4.46,4.62,'wood','#a99983')
        if not lod:
            for i in range(12):
                x = -16.72 + 3.04*i
                frame.box(x-1.46,x+1.46,4.98*s,5.045*s,.34,4.51,
                          'board_batten',['#73564a','#785847','#795e4f'][i%3])
                for dx in (-1.03,0,1.03):
                    u = x+dx
                    frame.box(u-.125,u+.125,5.035*s,5.11*s,.46,4.43,'wood','#8b7060')
                    for z in (.75,3.92):
                        frame.box(u-.11,u+.11,s*5.10,s*5.14,z,z+.06,'metal',iron)
    frame.box(-18.66,18.66,-.10,.10,8.04,8.14,'metal','#959e9f')
    for sign,step in [(-1,.15),(1,.02)]:
        end = Mesh()
        end.box(-2,2,-.32,.12,-.42,step,'concrete','#88847c')
        for x in (-1.84,1.84):
            end.box(x-.09,x+.09,-.14,.02,step,4.26,'wood','#b3a88f')
        end.box(-1.94,1.94,-.19,.04,4.24,4.44,'wood','#a59b85')
        for side in (-1,1):
            end.box(.016*side,1.76*side,-.07,.03,step+.015,4.23,'board_batten','#604538')
            if not lod:
                for z in (step+.15,2.05,3.96):
                    end.box(.02*side,1.74*side,-.13,-.06,z,z+.12,'wood','#9b7c62')
                    end.box(1.22*side,1.81*side,-.16,-.12,z+.03,z+.085,'metal',iron)
                end.tube((.12*side,-.12,1.23),(.12*side,-.12,1.56),.024,slot='metal',color=iron)
                for z in (1.23,1.56):
                    end.box(.08*side,.16*side,-.135,-.04,z-.03,z+.03,'metal',iron)
                end.box(1.3*side,1.91*side,-.04,.01,4.99,5.96,'wood','#372f28')
                for j in range(7):
                    z = 5.02+.134*j
                    end.box(1.28*side,1.93*side,-.104,-.02,z,z+.082,'wood','#977961')
        frame.add(end,(18.29*sign,0,0),sign*pi/2)
    m.add(frame,yaw=radians(-8.53))
