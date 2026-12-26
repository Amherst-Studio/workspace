"""Shallow cross-gabled contemporary residence near Middle Street.

MEASURED: four roof sections, a grade change and the entry landing.
FOUND: MassGIS 2025 shows the shallow blue-gray roof, east walk and
    southwest terrace. The roof outline remains consistent with the scan.
INFERRED: east entry from the walk and surveyed stairs.
MADE UP: wall finishes, glazing and fixtures. LOOKS UNPROVEN.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, turned, uv, wall
from roofs import TH, _Wing, _emit, _rect_poly

NAME = "Middle Street contemporary cross-gabled residence"
IDS = ["toa-824"]
ANGLE = -12.05
ROOF = "#4e6164"
SIDING = "#a2a293"
TRIM = "#d1cfc1"


def gable(rect, along_x, centre, rise, ridge):
    """Express the two measured planes in local building coordinates."""
    plus, minus = ridge - rise*centre - TH, ridge + rise*centre - TH
    planes = [(0,rise,plus),(0,-rise,minus)] if along_x else [(rise,0,plus),(-rise,0,minus)]
    return _Wing(_rect_poly(rect,(.30,)*4),planes)


def draw(m, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
    wings = [
        gable((-9.80,9.94,-9.06,2.39), True, -2.83, .248, 5.40),
        gable((-5.72,5.20,-9.06,13.65), False, -.89, .25, 5.40),
        gable((-11.03,-5.67,6.10,12.84), True, 9.52, .245, 4.87),
        _Wing(_rect_poly((3.13,9.94,-15.86,-8.60),(.30,)*4),[(0,.248,6.02-TH)]),
    ]
    eave = 1.81
    _emit(m, wings, ring, {"z":eave}, dict(to=lambda x,y,z:(x,y,z),slot="roof_asphalt",
          color=ROOF,wslot="clapboard",wcol=SIDING,trim=TRIM,lod=lod))

    def sash(centre, width, bottom):
        return W(centre,width,bottom,bottom+1.00,bars=(1,1),frame=TRIM,head=None,depth=.16)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            openings = {
                1:[sash(2.8,2.3,.19),sash(7.1,1.8,.19)],
                2:[sash(2.1,1.2,.03),sash(5.0,1.2,.03)],
                3:[sash(3.30,2.1,-.10)],
                4:[sash(3.1,1.75,.10),sash(7.6,1.88,.14),W(13.1,1.21,-.94,1.17,door=True,frame=TRIM,depth=.19),sash(16.1,1.58,.38)],
                5:[sash(2.4,2.01,.52)],
                6:[sash(2.1,1.36,.56)],
                8:[sash(2.48,1.83,.52)],
                11:[sash(2.25,1.9,.51),sash(6.90,2.3,.51)],
                13:[sash(2.52,1.64,.54)],
                14:[sash(1.75,1.1,.45),sash(4.71,1.48,.45)],
                15:[sash(2.62,1.8,.53)],
                16:[sash(1.8,1.2,.50)],
                17:[sash(2.2,2.0,.28)],
                18:[sash(2.25,1.6,.48),W(5.2,1.65,-.37,1.73,door=True,frame=TRIM,depth=.19),sash(8.2,1.45,.19)],
                19:[sash(1.32,1.05,.11)],
            }.get(i,[])
            color = "#9e9f90" if i in (2,3,4,13,14) else SIDING
            wall(f,L,-1.46,eave,color,openings,lod,"clapboard")
            if not lod and i in (4,18):
                x,z = (13.1,-.94) if i == 4 else (5.2,-.37)
                bx(f,x-.83,x+.83,0,.78,z-.22,z,"#959588","concrete","bd")
                bx(f,x-.95,x+.95,.68,1.03,z-.36,z-.20,"#959588","concrete","bd")
                lamp(f,x+1.04,z+2.10)
                if i == 4:
                    # Small shed hood, pitched away from the doorway.
                    a0,a1 = x-.91,x+.91
                    high,low = z+2.44,z+2.25
                    f.poly([(a0,-.84,low),(a1,-.84,low),(a1,.012,high),(a0,.012,high)],"roof_asphalt",ROOF)
                    f.poly([(a0,-.84,low-.07),(a1,-.84,low-.07),(a1,-.84,low),(a0,-.84,low)],"paint",TRIM)
                    for k in (x-.76,x+.76):
                        f.tube((k,-.09,z+1.91),(k,-.74,low-.04),.028,n=6,slot="metal",color="#74746a")

            if not lod and i in (1,4,11,14,18):
                bx(f,.13,.20,.018,.09,-1.12,1.81,"#868b80","metal","bd")
        face(m,a,b,facade)
    for x,y in ((.85,2.75),(.46,4.15)):
        roof_z = 5.40-.25*abs(x+.89)
        m.box(x-.18,x+.18,y-.18,y+.18,roof_z-.18,roof_z+.14,"metal_panel","#666d6a","d")


draw.angle = ANGLE
build = turned(draw)
