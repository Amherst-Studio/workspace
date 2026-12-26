"""Long structure across the farmyard from the Main Animal Barn.

Measured: divided shallow roof runs and ground from the survey. Found:
the working-yard position and separate light and blue-gray roofs in the
2025 MassGIS aerial. Inferred: siding, equipment bays and yard doors.
No dedicated building name or facade photograph was verified.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, stand
from mesh import Mesh
from old_campus_common import W, bx, q, uv

NAME = "cloud_survey_19_toa_614"
IDS = ["toa-614"]
ANGLE = 2.45


def build(record, lod, mesh, pieces):
    outline = uv(record["ring"],ANGLE)
    footprint = Polygon(outline)
    ranges = [
        ("west", -25, -10.8, [(0,.45,4.72),(0,-.46,4.67)], "#bac2bd"),
        ("centre", -10.8, 6.65, [(0,.27,4.46),(0,-.234,3.61)], "#899b9d"),
        ("step", 6.65, 14.45, [(0,.31,4.41),(0,-.279,4.32)], "#9ba8a7"),
        ("east", 14.45, 23, [(0,.37,4.44),(0,-.37,4.21)], "#838f91"),
    ]
    zones = []
    for name, low, high, planes, colour in ranges:
        roof = Body(footprint.intersection(box(low,-6,high,7)), planes,
                    slot="roof_seam", color=colour, thick=0)
        zones.append((name,(low,high,-6,7),0,{"bodies":[roof]}))
    sections = tile(outline,zones,("edge",0,{"bodies":[]}))

    def facade(zone, neighbour, length, side, a, b):
        ops = []
        yard = side == "S" and neighbour is None and length > 4
        if yard:
            ops.append(W(length*.8,.94,.08,2.18,door=True,frame="#c3c3b2",
                         leaf="#5e6255", solid=True, depth=.13))
        elif side == "N" and length > 6 and neighbour is None:
            ops.extend(W(length*t,.77,1.27,2.10,bars=(0,1),frame="#c3c3b2",
                         head=None,sill=True) for t in (.3,.65))

        def hardware(f, span, openings):
            if not yard or span < 6:
                return
            centres = (.25,.5) if span > 11 else (.34,)
            for x in (span*t for t in centres):
                a, b = x-1.06, x+1.06
                q(f,a,b,.19,2.43,.027,"#777b6d","metal_panel")
                if lod:
                    continue
                bx(f,a-.08,b+.08,.008,.08,2.44,2.54,"#565d56","metal")
                for z in (.58,1.02,1.46,1.90):
                    q(f,a+.03,b-.03,z,z+.035,.042,"#646858","metal")
                bx(f,b-.25,b-.15,.049,.11,1.0,1.14,"#46483f","metal")

        colour = {"west":"#8e8d7c","centre":"#9b9b88",
                  "step":"#a39b87","east":"#909484"}[zone["name"]]
        return dict(color=colour, slot="metal_panel", ops=ops, extra=hardware,
                    base=(.27,"concrete","#868478"))

    local=Mesh()
    stand(local,sections,lod,-.63,facade)
    mesh.add(local,yaw=math.radians(ANGLE))
