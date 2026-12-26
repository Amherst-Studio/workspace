"""Three connected growing tunnels.
MEASURED: span, rounded section, differing crowns and rise along the field.
FOUND: https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
and https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
show six cloudy covers reduced to three on the north half.
INFERRED: film over metal ribs, approach at east. MADE UP: end frames,
sliding doors, grilles, skirt hardware and electrical fittings.
"""
from math import radians, pi
from mesh import Mesh

NAME = 'codex_tunnels'
IDS = ['ma-115000_901162']
FRAME = '#8d9390'
LIGHT = '#d9dcd5'


def build(b, lod, m, pieces):
    field = Mesh()
    stations = [-46.4, 0, 25, 46.4]
    if not lod:
        stations = [-46.4 + 92.8*i/32 for i in range(33)]

    def rise(x, row):
        return .008*min(25,x) - (.017-.007*row)*max(0,x-25)

    for row, tone in enumerate(('#babab4','#c2c4bc','#bbbdb9')):
        y = 3.56 + row*7.31
        crown = 3.78 + .14*row
        # Transverse section from the crown out to the roll-up curtain.
        half = [(0,0),(1,.10),(2,.44),(2.8,1.04),(3.33,1.78),(3.61,2.49)]
        arch = [(-u,crown-d) for u,d in half[:0:-1]] + [(u,crown-d) for u,d in half]
        for i,(a,c) in enumerate(zip(stations,stations[1:])):
            def point(x,p,dz=0):
                return (x,y+p[0],p[1]+rise(x,row)+dz)
            for p,q in zip(arch,arch[1:]):
                field.poly([point(a,p),point(c,p),point(c,q),point(a,q)],
                           'paint',tone if i%4 else '#bcbeb9',True)
                if not lod:
                    field.poly([point(a,p,.026),point(a+.21,p,.026),
                                point(a+.21,q,.026),point(a,q,.026)],'metal',LIGHT)
            for sign,p in ((-1,arch[0]),(1,arch[-1])):
                t = y+p[0]
                field.poly([(a,t,-1),(c,t,-1),point(c,p),point(a,p)][::-sign],
                           'metal_panel','#929f9d')
                if not lod and (row,sign) in ((0,-1),(2,1)):
                    field.tube(point(a,p),point(c,p),.073,n=6,slot='metal',color=FRAME,caps=False)
                    if i % 4 == 0:
                        # Foot clamps and skirt tensioners on the exposed runs.
                        field.box(a+.06,a+.28,t-.09,t+.09,-.16,.33,'metal',FRAME,'d')
                        field.tube((a+.17,t,.23),(a+.17,t+sign*.115,.23),.036,n=6,slot='metal',color=LIGHT)
                    field.box(a+.13,a+.21,t-.05,t+.05,-.6,point(a,p)[2],'metal',FRAME,'ud')
        for sign in (-1,1):
            f = Mesh()
            x = sign*46.4
            h = rise(x,row)
            # Clipped end sheets leave the central track opening clear.
            for side in (-1,1):
                outline = [(1.18,-1),(3.61,-1)] + [(u,crown-d) for u,d in half[:1:-1]] + [(1.18,crown-.16)]
                f.poly([(side*u,0,z) for u,z in outline][::side],'paint','#a8b5b3')
            f.poly([(-1.18,0,2.37),(1.18,0,2.37),(1.18,0,crown-.16),
                    (0,0,crown),(-1.18,0,crown-.16)],'paint',tone)
            f.box(-1.18,1.18,.17,.24,-.65,2.37,'metal_panel','#667571','lrud')
            if not lod:
                # Sliding panels run in a recessed track above the gravel.
                f.box(-1.22,1.22,-.24,.16,-.32,.15,'concrete','#8e897e','bd')
                f.box(-1.21,1.21,-.135,.18,.15,.2,'metal',FRAME,'bd')
                for t in (-.18,.18):
                    for z in (.96,1.29):
                        f.tube((t,-.075,z),(t,.175,z),.023,n=8,slot='metal',color=FRAME)
                    f.tube((t,-.075,.96),(t,-.075,1.29),.026,n=8,slot='metal',color='#454949')
                for t in (-.61,.61):
                    f.box(t-.49,t+.49,.096,.172,.24,.46,'metal',FRAME,'b')
                    f.box(t-.51,t+.51,-.025,.172,.765,.829,'metal',LIGHT,'b')
                    for u in (t-.45,t+.45):
                        f.box(u-.035,u+.035,-.02,.084,2.19,2.42,'metal',FRAME,'b')
                        f.tube((u,-.18,2.42),(u,-.155,2.42),.051,n=8,slot='metal',color=LIGHT)
                if sign > 0 and row == 0:
                    # Hand crank and control enclosure beside the access track.
                    f.box(1.51,1.95,-.165,.02,1.03,1.61,'metal',FRAME,'b')
                    f.box(1.56,1.9,-.183,-.16,1.28,1.55,'metal_panel','#5b6967','b')
                    f.tube((1.69,-.09,-.25),(1.69,-.09,1.04),.034,n=8,slot='metal',color=FRAME)
                    f.tube((-1.79,-.05,.52),(-1.79,-.05,2.41),.036,n=8,slot='metal',color=FRAME)
                    f.tube((-1.79,-.05,.52),(-1.52,-.05,.66),.025,n=8,slot='metal',color=FRAME)
                    f.tube((-1.52,-.05,.66),(-1.52,-.24,.66),.036,n=8,slot='metal',color='#4c514d')
                for p,q in zip(arch,arch[1:]):
                    f.tube((p[0],-.04,p[1]),(q[0],-.04,q[1]),.062,n=6,slot='metal',color=FRAME,caps=False)
                for t in (-1.18,0,1.18):
                    f.box(t-.055,t+.055,-.09,.18,-.42,crown-.18,'metal',LIGHT,'ud')
                for t in (-.59,.59):
                    f.box(t-.48,t+.48,.07,.16,.83,2.25,'metal',LIGHT,'b')
                    f.box(t-.405,t+.405,.055,.06,.91,2.17,'glass','#556c72','b')
                    f.box(t-.43,t+.43,.02,.05,1.48,1.54,'metal',LIGHT,'b')
                f.box(-2.36,2.36,-.16,.04,2.36,2.49,'metal',FRAME,'b')
                f.box(-.6,.6,-.14,0,2.64,3.25,'metal','#454e4e','b')
                for j in range(5):
                    z = 2.68+j*.115
                    f.box(-.59,.59,-.19,-.13,z,z+.042,'metal',FRAME,'b')
                if sign<0:
                    f.box(1.7,2.34,-.25,0,.8,1.46,'metal',FRAME,'b')
                    f.tube((2,-.11,-.33),(2,-.11,.82),.05,n=6,color=LIGHT)
            field.add(f,(x,y,h),sign*pi/2)
    m.add(field,yaw=radians(12.68))
