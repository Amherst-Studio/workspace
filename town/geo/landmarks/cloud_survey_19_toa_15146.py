"""Five-bay West Street block near Pomeroy Village.

Measured: roof slopes, ridge, street-facing dormer rhythm and rear parking
side. Found: 2025 MassGIS shows five repeated projections and a service lot.
Inferred: door, window and cladding details from the mixed residential record.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from mesh import Mesh
from old_campus_common import W, bx, face, uv, wall

NAME = "cloud_survey_19_toa_15146"
IDS = ["toa-15146"]
ANGLE = -26
TRIM = "#d9d5c9"


def build(record, lod, mesh, pieces):
    ring = uv(record["ring"], ANGLE)
    domain = Polygon(ring)
    main = Body(domain.buffer(.34, join_style=2), [(.317,0,10.59),(-.635,0,10.57),
                         (0,1.72,27.60),(0,-1.72,27.10)],
                color="#858580", trim=TRIM, thick=.14)
    rear = Body(domain.intersection(box(-9,-11,-6.65,12)), [(0,0,6.07)],
                color="#777b77", thick=0)
    dormers = []
    for centre in (-8.15,-4.13,-.08,4.02,8.03):
        dormers.append((centre, Body(domain.intersection(box(.62,centre-1.1,4.85,centre+1.1)),
                       [(0,.60,9.42-.60*centre),(0,-.60,9.42+.60*centre)],
                       color="#858580",thick=0)))
    roof_zones = tile(ring,[
        ("back skirt",(-9,-11,-6.63,12),0,{"bodies":[rear]})
    ],("main",0,{"bodies":[main]+[b for _,b in dormers]}))

    def finishes(zone, neighbour, length, side, a, b):
        ops = []
        street = side=="E" and length>19 and neighbour is None
        if neighbour is None and length > 4.5:
            if street:
                groups = (.14,.32,.5,.68,.86)
                for t in groups:
                    ops.append(W(length*t,1.17,3.51,4.85,frame=TRIM,bars=(1,1),head=None))
                ops.append(W(length*.5,1.59,.11,2.24,door=True,frame=TRIM,
                             leaf="#5a5549",depth=.21))
                for t in (.14,.32,.68,.86):
                    ops.append(W(length*t,1.52,.98,2.36,frame=TRIM,bars=(1,1),head=None))
            else:
                groups = (.16,.32,.5,.68,.84) if length>14 else (.28,.72)
                for t in groups:
                    ops.append(W(length*t,.97,3.48,4.66,frame=TRIM,bars=(1,1),head=None))
                    if side=="W" and length>14 and t in (.16,.50,.84):
                        ops.append(W(length*t,.94,.11,2.23,door=True,frame=TRIM))
                    else:
                        ops.append(W(length*t,1.09,1.02,2.28,frame=TRIM,bars=(1,1),head=None))
        def finish(f,span,openings):
            if not lod:
                for o in openings:
                    if o.get("door"):
                        a,b=o["x0"],o["x1"]
                        bx(f,a-.13,b+.13,0,.52,-.28,.065,"#a4a092","concrete")
                        bx(f,b+.08,b+.21,0,.14,1.92,2.17,"#49473e","metal")
                        if street:
                            f.extrude([(-.67,2.36),(0,2.58),(0,2.73),(-.67,2.49)],
                                      a-.24,b+.24,"roof_asphalt","#777b75")
        return dict(color="#b8b2a3" if zone["name"]=="main" else "#aaa595",
                    slot="clapboard",ops=ops,extra=finish,base=(.34,"concrete","#948c7c"))

    local=Mesh()
    stand(local,roof_zones,lod,-.49,finishes)
    for centre,body in dormers:
        a,b=(4.85,centre-1.1),(4.85,centre+1.1)
        base=main.z(*a)
        shoulder=body.z(*a)
        peak=body.z(4.85,centre)
        def elevation(f, span):
            wall(f,span,base,shoulder,"#b8b2a3",
                 [W(span/2,.82,base+.14,shoulder-.12,frame=TRIM,bars=(0,1),head=None)],
                 lod,slot="clapboard")
            f.poly([(0,0,shoulder),(span,0,shoulder),(span/2,0,peak)],
                   "clapboard","#b8b2a3")
        face(local,a,b,elevation)
        # Both cheeks descend to the main slope and stop at their intersection.
        meeting = (10.57-shoulder)/.635
        for v, orient_positive in ((centre-1.1, True), (centre+1.1, False)):
            cheek = [(meeting,v,shoulder),(4.85,v,main.z(4.85,v)),(4.85,v,shoulder)]
            local.poly(cheek if orient_positive else cheek[::-1], "clapboard","#b8b2a3")
    mesh.add(local,yaw=math.radians(ANGLE))
