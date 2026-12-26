"""Single growing tunnel in the Station Road field group.

MEASURED: semicircular crown, cross section, and longitudinal rise from lidar.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows the individual film cover, repeated ribs, and clear access along both sides.
INFERRED: opaque lower curtain and metal framing. MADE UP: end openings,
sliding door leaves, hardware and fan. LOOKS UNPROVEN at ground level.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'cloud_survey_35_ma_114991_901208'
IDS = ['ma-114991_901208']
FILM = '#c5c8bf'
SKIRT = '#a1a9a4'
FRAME = '#afb5ab'
METAL = '#7d8580'
LENGTH = 90.6


def build(b, lod, m, pieces):
    tunnel = Mesh()
    # Transverse samples from the scan near the mid-point. The neighbouring
    # row begins outside the broad light strip and is a different record.
    section = [
        (-3.68, 1.39), (-3.1, 1.82), (-2.55, 2.49), (-2, 3.01),
        (-1.4, 3.39), (-.7, 3.57), (.45, 3.65), (1.13, 3.48),
        (1.8, 3.14), (2.44, 2.64), (3, 2.08), (3.62, 1.50),
    ]

    def rise(x):
        return .0175*x - .002*max(x-30, 0)

    def point(x, station, dz=0):
        y, z = station
        return x, y, z + rise(x) + dz

    count = 4 if lod else 45
    for i in range(count):
        x, end = ((j/count-.5)*LENGTH for j in (i, i+1))
        for p, q in zip(section, section[1:]):
            tunnel.poly([point(x,p), point(end,p), point(end,q), point(x,q)], 'paint', FILM, True)
            if not lod:
                tunnel.poly([point(x,p,.025), point(x+.08,p,.025),
                             point(x+.08,q,.025), point(x,q,.025)], 'paint', '#d5d9d1')
        for sign, p in ((-1, section[0]), (1, section[-1])):
            y = p[0]
            wall = [(x,y,-1.45), (end,y,-1.45), point(end,p), point(x,p)]
            tunnel.poly(wall[:: -sign], 'paint', SKIRT)
            if not lod:
                tunnel.tube(point(x,p), point(end,p), .035, n=5,
                            slot='metal', color=FRAME, caps=False)
                post = x + .17 if i == 0 else x
                tunnel.box(post,post+.07,y-.046,y+.046,rise(post)-.62,point(post,p)[2],
                           'metal', METAL, 'ud')

    for sign in (-1, 1):
        endwall = Mesh()
        x = sign*LENGTH/2
        # With the field grade rising along the axis, the end thresholds
        # follow the grade rather than a common absolute elevation.
        base = -.52
        opening = (-1.2, 1.2)
        lintel = base + 2.18
        end_section = section if sign > 0 else [(-y,z) for y,z in reversed(section)]
        for left, right in zip(end_section, end_section[1:]):
            u, zu = left
            v, zv = right
            endwall.poly([(u,0,base-.1), (v,0,base-.1), (v,0,zv), (u,0,zu)], 'paint', FILM)
        # Overlaid sliding leaves sit inboard of the rails and frame.
        endwall.box(*opening,-.09,-.065,base,lintel,'metal_panel',SKIRT,'b')
        if not lod:
            for u in (-1.27, 0, 1.27):
                endwall.box(u-.046,u+.046,-.18,-.055,base,lintel+.08,'metal',FRAME,'b')
            for z in (base,base+.59,lintel):
                endwall.box(-1.31,1.31,-.17,-.06,z-.04,z+.04,'metal',FRAME,'b')
            for u in (-.6,.6):
                endwall.box(u-.43,u+.43,-.097,-.09,base+.72,lintel-.12,'glass','#72888b','b')
            for u in (-.17,.17):
                for z in (base+.89,base+1.16):
                    endwall.tube((u,-.16,z),(u,-.085,z),.022,n=6,color=METAL)
                endwall.tube((u,-.16,base+.89),(u,-.16,base+1.16),.022,n=6,color=METAL)
            endwall.box(-1.44,1.44,-.27,0,base-.12,base,'concrete','#99958a','bd')
            vent = 2.18 if sign > 0 else -2.14
            endwall.box(vent-.37,vent+.37,-.12,-.01,base+1.39,base+2.02,'metal',METAL,'b')
            for j in range(7):
                z = base+1.42+j*.08
                endwall.box(vent-.33,vent+.33,-.16,-.12,z,z+.028,'metal',FRAME,'b')
        u0, u1 = end_section[0][0], end_section[-1][0]
        endwall.poly([(u0,0,-1.45-rise(x)), (u1,0,-1.45-rise(x)),
                      (u1,0,base-.1), (u0,0,base-.1)], 'paint', SKIRT)
        tunnel.add(endwall,(x,0,rise(x)),sign*pi/2)
    m.add(tunnel,yaw=radians(12.21))
