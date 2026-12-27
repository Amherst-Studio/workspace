"""Potwine Place contemporary residence.

Measured: main ridge and flanking roofs from scan, footprint from the town
record. Found: east driveway, pale west roof and dark east roof in 2025 MassGIS.
Inferred: wall materials, window groups and door locations. LOOKS UNPROVEN.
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

NAME = "cloud_survey_19_toa_683"
IDS = ["toa-683"]
ANGLE = -27
TRIM = "#d5d1c5"


def build(record, lod, mesh, pieces):
    ring = uv(record["ring"], ANGLE)
    foot = Polygon(ring)
    main = foot.intersection(box(-7.5,-11.22,12,12))
    west = main.intersection(box(-8,-12,.95,12))
    east = main.intersection(box(.95,-12,12,12))
    low_west = foot.intersection(box(-13,-1,-7.5,12))
    low_south = foot.intersection(box(-8,-17,0,-11.22))
    cross = main.intersection(box(3.4,-2.5,8.57,5.5))
    roofs = [
        Body(west, [(.51,0,8.11)], slot="roof_seam", color="#a6adaa", thick=0),
        Body(east, [(-.496,0,9.07), (0,0,8.60)], color="#74726a", thick=0),
        Body(low_west, [(.085,0,4.3)], color="#777b70", thick=0),
        Body(low_south, [(.36,0,6.01),(-.30,0,3.26)], color="#92938b", thick=0),
        Body(cross, [(0,.67,6.50),(0,-.65,8.30)], color="#756f68", thick=0),
    ]
    zones = tile(ring, [
        ("west addition", (-13,-7.5,-1,12), 0, {"bodies":roofs[2:3]}),
        ("south addition", (-8,0,-17,-11.22), 0, {"bodies":roofs[3:4]}),
    ], ("home", 0, {"bodies":[roofs[0],roofs[1],roofs[4]]}))

    def details(zone, neighbour, length, side, a, b):
        ops = []
        front = side == "E" and length > 11 and neighbour is None
        if front:
            ops.append(W(.46*length, 1.12, .09, 2.22, door=True,
                         leaf="#51443a", frame=TRIM, depth=.18))
            for t in (.18, .66, .83):
                ops.append(W(t*length, 1.46, .91, 2.49, frame=TRIM,
                             bars=(1,0), head=None, sill=True))
        elif length > 4 and neighbour is None:
            for t in ((.24,.50,.76) if length > 10 else (.5,)):
                ops.append(W(t*length, min(1.6,.23*length), .99, 2.28, frame=TRIM,
                             bars=(1,1), head=None, sill=True))
            if side == "N" and length > 15:
                ops.append(W(.53*length, 1.45, 3.55, 4.95, frame=TRIM,
                             bars=(1,0), head=None, sill=True))

        def finish(f, span, openings):
            if lod or not front or not any(o.get("door") for o in openings):
                return
            x = span*.46
            bx(f,x-.79,x+.79,0,.56,-.22,.06,"#a19b8b","concrete")
            bx(f,x+.72,x+.88,.01,.15,1.93,2.25,"#45413b","metal")
            f.extrude([(-.64,2.39),(0,2.65),(0,2.77),(-.64,2.51)],
                      x-.78,x+.78,"roof_asphalt","#716c5e")

        return dict(color="#98917f" if zone["name"] == "home" else "#918975",
                    slot="clapboard", ops=ops, base=(.27,"concrete","#958f81"), extra=finish)

    local = Mesh()
    stand(local, zones, lod, -.52, details)
    a,b=ring[4],ring[5]
    fraction=1.978/math.dist(a,b)
    start=tuple(x+(y-x)*fraction for x,y in zip(a,b))
    profile_top=profile(roofs,start,b)
    def return_wall(f, length):
        upwall(f,[[(0,-.52),(length,-.52)]],profile_top,
               "#98917f",(),lod,"clapboard",(.27,"concrete","#958f81"))
    face(local,start,b,return_wall)
    # Close the cross-gable end where it rises through the east slope.
    gable_end = 8.57
    eave = roofs[1].z(gable_end, 0)
    bottom = max(-2.5, (eave-6.50)/.67)
    top = min(5.5, (8.30-eave)/.65)
    ridge = (8.30-6.50)/1.32
    base = [(gable_end,bottom,eave),(gable_end,top,eave)]
    peaks = [(gable_end,v,roofs[4].z(gable_end,v)) for v in (top,ridge,bottom)
             if roofs[4].z(gable_end,v) > eave+.003]
    local.poly(base+peaks, "clapboard", "#98917f")
    mesh.add(local, yaw=math.radians(ANGLE))
