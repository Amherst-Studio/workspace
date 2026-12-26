"""Antique saltbox near South East Street.

MEASURED: tall asymmetric west roof and two lower ridges to the east.
FOUND: MassGIS 2025 shows green roofs and solar panels on the south slope.
INFERRED: the west approach and south walk suggest the southwest entry.
MADE UP: cladding, woodwork, sash and service-door details. LOOKS UNPROVEN.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, turned, uv, wall
from roofs import TH, _Wing, _emit, _envelope, _rect_poly

NAME = "South East Street antique saltbox residence"
IDS = ["toa-15193"]
ANGLE = -15.34
ROOF = "#60746b"
SIDING = "#c8bd9c"
TRIM = "#ece3c9"
DOOR = "#596a55"


def draw(m, record, lod, pieces):
    ring = uv(record["ring"], ANGLE)
    west = _Wing(_rect_poly((-12.60,3.64,-6.30,7.61),(.32,)*4),
                 [(0,.654,6.205-TH),(0,-.763,9.97-TH)])
    middle = _Wing(_rect_poly((3.59,11.84,-6.30,3.38),(.31,)*4),
                   [(0,.441,5.10-TH),(0,-.458,5.13-TH)])
    east = _Wing(_rect_poly((11.78,16.58,-3.56,3.38),(.30,)*4),
                 [(0,.445,4.35-TH),(0,-.429,4.35-TH)])
    ell = _Wing(_rect_poly((-12.61,-10.88,-9.04,-6.27),(.30,)*4),
                [(0,.105,2.76-TH)])
    wings = [west,middle,east,ell]
    eave = 1.80
    _emit(m,wings,ring,{"z":eave},dict(to=lambda x,y,z:(x,y,z),slot="roof_seam",
          color=ROOF,wslot="clapboard",wcol=SIDING,trim=TRIM,lod=lod))

    def sash(x, bottom=.55, width=.84):
        return W(x,width,bottom,bottom+1.08,frame=TRIM,bars=(1,3),head=None,depth=.16)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            # Ground-floor openings fit below the lowest roofs.
            openings = {
                0:[sash(2.4,.49)], 1:[sash(2.0,.43),sash(4.83,.43)],
                2:[sash(2.0,.46),sash(6.0,.46),sash(10.3,.46)],
                3:[sash(1.85,.51)],
                4:[sash(x,.55) for x in (2.6,5.5,9.7,13.0)],
                5:[sash(x,.52) for x in (2.44,5.6,9.1,12.77)],
                8:[W(2.56,1.03,-.29,1.81,door=True,frame=TRIM,leaf=DOOR,depth=.19),
                   sash(5.56,.34),sash(8.75,.34),sash(12.7,.34),sash(17.7,.34),
                   W(20.16,1.0,-.29,1.81,door=True,frame=TRIM,leaf=DOOR,depth=.17)],
            }.get(i,[])
            wall(f,L,-.62,eave,SIDING,openings,lod,"clapboard")
            if not lod and i == 8:
                for x,z in ((2.56,-.14),(20.16,-.14)):
                    bx(f,x-.76,x+.76,0,.48,z-.12,z,"#9e9784","stone","bd")
                    bx(f,x-.81,x+.81,.43,.74,z-.25,z-.12,"#a6a28f","stone","bd")
                    lamp(f,x+.77,1.77)
            if not lod and i in (4,5,8):
                bx(f,0,.10,.006,.045,-.42,eave,TRIM,"wood","bd")
        face(m,a,b,facade)

    # Upper sash sits on the closed gable walls, forward of the cladding.
    a,b = ring[5],ring[6]
    def upper(f, centres):
        for x,z in centres:
            bx(f,x-.48,x+.48,.008,.075,z,z+1.23,TRIM,"wood")
            bx(f,x-.36,x+.36,.076,.085,z+.10,z+1.12,"#3d4744","glass")
            bx(f,x-.025,x+.025,.09,.11,z+.10,z+1.12,TRIM,"wood")
            bx(f,x-.36,x+.36,.091,.112,z+.58,z+.63,TRIM,"wood")
    if not lod:
        face(m,a,b,lambda f,L: upper(f,[(4.8,3.13),(8.1,3.13),(5.27,5.17)]))
        face(m,ring[4],ring[5],lambda f,L: upper(f,[(2.6,2.68),(5.5,2.68),(9.7,2.68),(13.0,2.68)]))

    def panels(x0,x1,y0,y1):
        count = 1 if lod else round((x1-x0)/1.03)
        for i in range(count):
            a,b = x0+(x1-x0)*i/count,x0+(x1-x0)*(i+1)/count-.035
            polygon = [(a,y0),(b,y0),(b,y1),(a,y1)]
            m.poly([(x,y,_envelope(wings,x,y)+TH+.045) for x,y in polygon],
                   "paint","#34434b" if i%2 else "#38464e")
    panels(-8.5,-4.9,-5.88,-3.35)
    panels(-3.4,3.32,-6.02,-4.06)
    panels(3.95,9.7,-6.02,-4.06)


draw.angle = ANGLE
build = turned(draw)
