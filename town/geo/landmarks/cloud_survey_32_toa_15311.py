"""Long Station Road Cape and low side wings.

MEASURED: low south gable, higher broken-slope centre roof and northwest
    gable. The eastern wing has sparse returns below the trees.
FOUND: the 2025 MassGIS aerial shows both low wings and the long centre
    roof. The driveway approaches from the west.
INFERRED: recessed side entry by the survey stairs and east deck.
MADE UP: wall colours, sash and fixtures. LOOKS UNPROVEN.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, turned, uv, wall
from roofs import TH, _Wing, _emit, _rect_poly

NAME = "Station Road Cape and side wings"
IDS = ["toa-15311"]
ANGLE = 10.01
SIDING = "#b6b6a8"
TRIM = "#e5ded1"
ROOF = "#6b6963"


def wing(rect, planes):
    return _Wing(_rect_poly(rect,(.31,)*4),[(a,b,c-TH) for a,b,c in planes])


def draw(m,record,lod,pieces):
    ring = uv(record["ring"],ANGLE)
    wings = [
        wing((-7.56,.03,-16.15,-6.20),[(.585,0,8.00),(-.58,0,3.66)]),
        wing((-7.58,.09,-6.24,5.63),[(.585,0,9.12),(.13,0,6.93),(-.091,0,6.11)]),
        wing((-9.92,-7.53,-10.43,5.13),[(.49,0,8.20)]),
        wing((-13.73,-2.96,4.83,10.80),[(0,.556,.73),(0,-.555,9.56)]),
        wing((-.03,5.11,2.76,4.97),[(0,.105,2.44)]),
        wing((4.94,13.11,2.08,9.29),[(0,.415,.67),(0,-.36,5.47)]),
        wing((13.06,20.60,2.08,8.13),[(0,.34,1.00),(0,-.33,4.75)]),
    ]
    low = 1.50
    _emit(m,wings,ring,{"z":low},dict(to=lambda x,y,z:(x,y,z),slot="roof_asphalt",
          color=ROOF,wslot="clapboard",wcol=SIDING,trim=TRIM,lod=lod))

    def sash(x,width=.92,bottom=.23):
        return W(x,width,bottom,bottom+1.18,frame=TRIM,bars=(1,2),head=None,depth=.14)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            openings = {
                6:[sash(2.40,.92,-.30)],
                8:[sash(2.65,1.05,-.49),sash(6.33,1.18,-.60),sash(10.56,.99,-.70),sash(13.35,.94,-.76)],
                9:[sash(1.65,.95,-.86),sash(4.32,1.02,-.78)],
                10:[sash(2.54,1.14,-.53),sash(5.31,1.08,-.51)],
                12:[W(2.35,1.04,-.76,1.34,door=True,leaf="#535f5c",frame=TRIM,depth=.16)],
                13:[sash(2.16,.97,-.16)], 15:[sash(1.55,.85,-.04)],
                17:[sash(1.78,.93,-.02)],19:[sash(1.75,.92,.14)],
                20:[sash(1.7,1.11,.22),sash(4.9,1.11,.23)],
                21:[sash(2.60,1.04,.25)], 22:[sash(2.17,.91,.23)],
            }.get(i,[])
            siding = "#a8a99c" if 5 <= i <= 13 else SIDING
            wall(f,L,-1.48,low,siding,openings,lod,"clapboard")
            if lod:
                return
            # The ground rises along the west side. Set the higher windows
            # into surface casings above the low wing's ground-floor band.
            upper = {
                3:[(2.2,1.66),(5.25,1.66)],
                4:[(2.0,1.78),(5.4,1.78),(10.8,1.52),(15.1,1.52)],
                20:[(3.23,2.43)], 22:[(2.12,1.54),(6.18,1.57),(9.64,1.59)],
            }.get(i,[])
            for x,z in upper:
                bx(f,x-.49,x+.49,.015,.076,z,z+1.18,TRIM,"wood","bd")
                bx(f,x-.38,x+.38,.078,.089,z+.10,z+1.08,"#455451","glass")
                bx(f,x-.026,x+.026,.090,.11,z+.10,z+1.08,TRIM,"wood")
                bx(f,x-.38,x+.38,.094,.11,z+.59,z+.64,TRIM,"wood")
            if i == 12:
                bx(f,1.64,3.05,0,.51,-.92,-.75,"#a69d8d","stone","bd")
                bx(f,1.56,3.13,.49,.83,-1.06,-.89,"#a69d8d","stone","bd")
                lamp(f,3.23,1.48)
                canopy = [(1.52,-.84,1.61),(3.16,-.84,1.61),(3.16,.02,1.80),(1.52,.02,1.80)]
                f.poly(canopy,"roof_asphalt",ROOF)
                bx(f,1.51,3.17,.81,.86,1.54,1.61,TRIM,"wood","bd")
                for x in (1.69,2.99):
                    f.tube((x,-.12,1.23),(x,-.76,1.57),.026,n=6,slot="wood",color=TRIM)

            if i in (5,8,10,20,23):
                bx(f,.11,.17,.02,.077,-.62,low,"#898b81","metal","bd")
        face(m,a,b,facade)
    m.box(-2.77,-2.21,-6.42,-5.86,4.95,6.30,"brick","#8d6753","d")
    m.box(-2.82,-2.16,-6.47,-5.81,6.30,6.40,"stone","#8f8b81","d")


draw.angle = ANGLE
build = turned(draw)
