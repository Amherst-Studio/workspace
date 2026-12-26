"""South East Street Cape with oblique wings and rows of shed dormers.

MEASURED: two principal roof bearings, their lidar planes, and the
    shorter east return, hips and repeated raised dormer planes.
FOUND: the mapped 2025 footprint has a southwest drive, dormer rows on
    both wings and a raised east terrace.
INFERRED: orientation of the front doors from the drive and terrace.
MADE UP: facade materials, door and sash patterns. LOOKS UNPROVEN.
"""
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, wall
from roofs import TH, _Wing, _convex_parts, _emit, _rect_poly
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

NAME = "South East Street angled Cape residence"
IDS = ["toa-622"]
SIDING = "#abb3ac"
TRIM = "#e7e2d7"
ROOF = "#646966"


def transform(angle):
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    return lambda u,v:(u*c-v*s,u*s+v*c)


def roof_section(rect, angle, slopes, over=.30):
    to = transform(angle)
    planes = [(*to(a,b),z-TH) for a,b,z in slopes]
    return _Wing([to(u,v) for u,v in _rect_poly(rect,(over,)*4)],planes)


def build(record,lod,m,pieces):
    ring = record["ring"]
    main = roof_section((-3.31,5.69,-14.35,10.31),36,
                        [(1.08,0,6.12),(-1.06,0,11.98),(0,.99,20.20)])
    end = roof_section((-.36,5.46,-19.12,-13.82),36,
                       [(.42,0,3.58),(-.40,0,5.70),(0,.39,10.62)])
    east = roof_section((5.47,9.74,-6.27,5.13),36,
                        [(-.72,0,10.19),(0,.63,8.36),(0,-.87,8.70)])
    west = roof_section((-16.56,-2.66,-.10,9.42),5.86,
                        [(0,-1.12,13.76),(0,1.216,3.10),(.92,0,21.0)])
    east_gable = roof_section((4.28,9.74,-.69,5.13),36,
                              [(0,-.873,10.616),(0,.89,6.95),(-.25,0,10.80)])
    wings = [main,end,east,east_gable,west]
    dormers = []
    for v in (-10.3,-6.61,-1.91):
        front = -1.56 if v == -6.61 else -2.08
        dormers.append((36,front,v,6.74+.464*(front-.06)))
        wings.append(roof_section((front,1.68,v-.85,v+.85),36,[(.464,0,6.74)],.06))
    for u in (-12.5,-9.04,-5.58):
        dormers.append((5.86,u,1.03,5.56))
        wings.append(roof_section((u-.775,u+.775,1.03,4.05),5.86,[(0,.83,4.72)],.06))

    outline = Polygon(ring).buffer(.33,join_style="mitre")
    roofs = []
    for wing in wings:
        clipped = outline.intersection(Polygon(wing.foot))
        for cell in getattr(clipped,"geoms",(clipped,)):
            if cell.geom_type == "Polygon" and cell.area > .02:
                corners = list(orient(cell).exterior.coords)[:-1]
                roofs.extend(_Wing(piece,wing.planes) for piece in _convex_parts(corners))

    low = 2.30
    _emit(m,roofs,ring,{"z":low},dict(to=lambda x,y,z:(x,y,z),slot="roof_asphalt",
          color=ROOF,wslot="clapboard",wcol=SIDING,trim=TRIM,lod=lod))

    def sash(x,width=1.03,bottom=.54):
        return W(x,width,bottom,bottom+1.29,frame=TRIM,bars=(1,2),head=None,depth=.18)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            openings = {
                1:[sash(2.6),sash(5.9),sash(8.42)],
                3:[sash(2.31)], 4:[sash(2.87,1.19)],
                5:[sash(3.21,1.2),sash(7.5,1.2),sash(10.31,1.0)],
                6:[sash(1.9,.91)],
                7:[sash(1.92,1.1),W(5.65,1.15,.02,2.12,door=True,frame=TRIM,leaf="#667567",depth=.19),sash(9.1,1.12)],
                8:[sash(1.91,.94)], 9:[sash(2.67,1.09)],10:[sash(2.74,1.15)],
                13:[sash(1.17,.91)],14:[sash(1.76,1.19),sash(5.35,1.19)],
                15:[sash(3.0,1.31),sash(6.48,1.26)],
                16:[sash(2.45,1.39),sash(5.82,1.27),W(10.26,1.14,.04,2.14,door=True,frame=TRIM,leaf="#5e685e",depth=.21)],
                17:[sash(1.62,.93)],
            }.get(i,[])
            color = "#a4aca4" if i in (2,3,4,5,6,7) else SIDING
            bases = [-.23,-.43,-.43,-.51,-.56,-.62,-1.09,-2.50,-2.50,
                     -2.26,-2.28,-1.49,-1.15,-1.11,-1.11,-.53,-.30,-.31]
            foot = bases[i]
            wall(f,L,foot,low,color,openings,lod,"clapboard")
            if foot < -.50:
                bx(f,0,L,0,.026,foot,-.41,"#8c8d81","stone","bd")
            if lod:
                return
            if i in (7,9):
                x = 7.0 if i == 7 else 2.8
                z = 3.45
                bx(f,x-.52,x+.52,.013,.067,z,z+1.22,TRIM,"wood")
                bx(f,x-.39,x+.39,.069,.083,z+.12,z+1.10,"#435152","glass")
                bx(f,x-.026,x+.026,.085,.11,z+.12,z+1.10,TRIM,"wood")
                bx(f,x-.39,x+.39,.086,.11,z+.59,z+.64,TRIM,"wood")
            if i in (7,16):
                x = 5.65 if i==7 else 10.26
                bx(f,x-.80,x+.80,0,.51,-.08,.07,"#acaa9c","stone","bd")
                bx(f,x-.86,x+.86,.49,.81,-.23,-.08,"#a3a193","stone","bd")
                canopy = [(x-.88,-.91,2.30),(x+.88,-.91,2.30),(x+.88,.01,2.51),(x-.88,.01,2.51)]
                f.poly(canopy,"roof_asphalt",ROOF)
                bx(f,x-.90,x+.90,.90,.94,2.23,2.30,TRIM,"wood","bd")
                for t in (-.72,.72):
                    f.tube((x+t,-.10,1.91),(x+t,-.84,2.26),.025,n=6,slot="wood",color=TRIM)
                lamp(f,x+.98,2.00)
            if i in (1,7,14,16):
                bx(f,.10,.165,.015,.08,-.25,low,TRIM,"wood","bd")
        face(m,a,b,facade)

    if not lod:
        for angle,u,v,head in dormers:
            to = transform(angle)
            if angle == 36:
                a,b = to(u-.067,v+.5),to(u-.067,v-.5)
            else:
                a,b = to(u-.5,v-.067),to(u+.5,v-.067)
            def dormer_sash(f,L):
                bx(f,0,L,.006,.055,head-.89,head-.09,TRIM,"wood")
                bx(f,.09,L-.09,.058,.073,head-.79,head-.19,"#435152","glass")
                bx(f,L/2-.023,L/2+.023,.078,.09,head-.79,head-.19,TRIM,"wood")
                bx(f,.09,L-.09,.079,.09,head-.51,head-.46,TRIM,"wood")
            face(m,a,b,dormer_sash)
