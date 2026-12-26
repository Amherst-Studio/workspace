"""Potwine Lane Cape, measured from town outline and laser roof.

2025 MassGIS imagery shows the north cross gable, east low wing, and pale
rows on the south roof. The exterior wall finish and all openings are
inferred from the 1971 Cape record. LOOKS UNPROVEN.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, profile, stand, upwall
from mesh import Mesh
from old_campus_common import W, bx, face, uv

NAME = "cloud_survey_19_toa_623"
IDS = ["toa-623"]
ANGLE = -3.6
TRIM = "#d6d1c5"


def build(record, lod, mesh, pieces):
    ring = uv(record["ring"], ANGLE)
    domain = Polygon(ring)
    house = domain.intersection(box(-11,-5.20,7.56,12))
    north = house.intersection(box(-11,-.50,2.12,12))
    high = house.intersection(box(-11,-5.20,8,3.05))
    south = domain.intersection(box(-11,-10,8,-5.20))
    east = domain.intersection(box(7.56,-6,15,4))
    main = Body(high, [(0,.327,8.11),(0,-.565,6.43)], color="#74756c", thick=0)
    cross = Body(north, [(.408,0,7.33),(-.30,0,5.10)], color="#82827c", thick=0)
    lean = Body(south, [(0,.24,5.82)], color="#797e78", thick=0)
    lower = Body(east, [(0,.235,4.42),(0,-.236,4.54)], color="#868883", thick=0)
    corner = ring[3]
    a, b = ring[9], ring[10]
    fraction = (corner[1]-a[1])/(b[1]-a[1])
    west_join = (a[0] + fraction*(b[0]-a[0]), corner[1])
    north_wing = [*ring[3:10], west_join]
    zones = tile(ring, [
        ("east wing",(7.56,15,-9,5),0,{"bodies":[lower]}),
        ("north cross wing",north_wing,0,{"bodies":[cross]}),
        ("south lean-to",(-11,7.56,-10,-5.2),0,{"bodies":[lean]}),
    ], ("main",0,{"bodies":[main,cross]}))

    def facade(zone, neighbour, length, side, a, b):
        ops = []
        entrance = neighbour is None and ((side == "N" and length > 10 and
                    min(a[1],b[1]) > 7) or (side == "E" and zone["name"] == "east wing"))
        if entrance:
            ops.append(W(length*.56, 1.03, .08, 2.19, door=True, frame=TRIM, leaf="#4b563f"))
        if length > 5.4 and neighbour is None:
            for t in ((.22,.78) if entrance else (.25,.53,.80)):
                ops.append(W(length*t, min(1.44,length*.155), .98, 2.30,
                             frame=TRIM, bars=(1,1), head=None))
        if side == "N" and length > 9 and min(a[1],b[1]) > 7:
            ops.append(W(length*.52, 1.04, 3.35, 4.37, frame=TRIM, bars=(1,1),head=None))

        def threshold(f, span, openings):
            if not lod and any(o.get("door") for o in openings):
                x = span*.56
                bx(f,x-.69,x+.69,0,.58,-.32,.055,"#929084","concrete")
                bx(f,x+.67,x+.82,.01,.13,1.97,2.24,"#47453b","metal")
                f.extrude([(-.58,2.35),(0,2.57),(0,2.69),(-.58,2.47)],
                          x-.72,x+.72,"roof_asphalt","#73756b")

        return dict(color="#a19d86" if zone["name"] in ("main","north cross wing") else "#97957e",
                    slot="clapboard", ops=ops, extra=threshold,
                    base=(.23,"concrete","#888573"))

    local = Mesh()
    stand(local,zones,lod,-.57,facade)
    # Two outside wall runs cross a step in the roof. Keep the wall
    # continuous under the roof even where the zone boundary meets it.
    for edge, start, end in ((2,6.839,10.179),(9,10.129,12.637)):
        a,b=ring[edge],ring[edge+1]
        length=math.dist(a,b)
        segment=[tuple(x+(y-x)*t/length for x,y in zip(a,b)) for t in (start,end)]
        ztop=profile([main,cross,lean,lower],*segment)
        def closure(f, span):
            upwall(f,[[(0,-.57),(span,-.57)]],ztop,"#a19d86",(),lod,
                   "clapboard",(.23,"concrete","#888573"))
        face(local,*segment,closure)
    # Pale roof rows in the aerial. The frames are simplified into separate panels.
    for r, u0, u1, v0, top in [(0,-8.3,4.6,-4.65,main),
                               (1,-8.1,6.0,-3.43,main),
                               (2,8.1,13.9,-2.54,lower)]:
        columns = 1 if lod else (10 if r < 2 else 5)
        width = (u1-u0)/columns
        for index in range(columns):
            u = u0+width*index
            outline = [(u,v0),(u+width-.042,v0),(u+width-.042,v0+.92),(u,v0+.92)]
            local.poly([(x,y,top.z(x,y)+.075) for x,y in outline],"metal","#a3a6a0")
    mesh.add(local,yaw=math.radians(ANGLE))
