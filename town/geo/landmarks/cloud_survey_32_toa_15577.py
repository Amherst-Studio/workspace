"""Shays Street contemporary residence with a wraparound deck.

MEASURED: a high central roof, a lower faceted south roof, a rotated
    northeast wing, surveyed decks, stairs and grade.
FOUND: MassGIS 2025 shows the connected gray roofs, the east drive and
    a broad wraparound deck.
INFERRED: east entry from the surveyed steps and paved approach.
MADE UP: glazing, wall treatment and door and rail details.
    LOOKS UNPROVEN below the eaves.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "landmarks"), str(ROOT / "engine")]
from old_campus_common import W, bx, face, lamp, wall
from roofs import TH, _Wing, _convex_parts, _emit, _rect_poly

NAME = "Shays Street contemporary residence with wraparound deck"
IDS = ["toa-15577"]
SIDING = "#ad9a81"
GABLE = "#a18e75"
TRIM = "#dfd5bc"
ROOF = "#717470"


def add_roof(wings, boundary, rect, angle, planes):
    c,s = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    polygon = Polygon([(c*u-s*v,s*u+c*v) for u,v in _rect_poly(rect,(.30,)*4)])
    clipped = boundary.intersection(polygon)
    for cell in getattr(clipped,"geoms",(clipped,)):
        if cell.geom_type == "Polygon" and cell.area > .025:
            corners = list(orient(cell).exterior.coords)[:-1]
            wings.extend(_Wing(piece,[(a,b,z-TH) for a,b,z in planes])
                         for piece in _convex_parts(corners))


def deck(m, ring, building, level, base, lod):
    clipped = Polygon(ring).buffer(0).difference(building.buffer(.015))
    for part in getattr(clipped,"geoms",(clipped,)):
        if part.geom_type != "Polygon" or part.area < .10:
            continue
        outline = list(orient(part).exterior.coords)[:-1]
        m.poly([(x,y,level) for x,y in outline],"wood","#a48462")
        placed = []
        for a,b in zip(outline,outline[1:]+outline[:1]):
            m.poly([(*a,level-.20),(*b,level-.20),(*b,level),(*a,level)],"wood","#917355")
            midpoint = Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            length = math.dist(a,b)
            if lod or length<.28 or building.distance(midpoint)<.11:
                continue
            m.tube((*a,level+.92),(*b,level+.92),.040,n=6,slot="wood",color=TRIM)
            count = max(1,math.ceil(length/1.26))
            for j in range(count):
                t = (j+.02)/count
                x,y = a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
                if any(math.dist((x,y),q) < .15 for q in placed):
                    continue
                m.box(x-.052,x+.052,y-.052,y+.052,base,level+.93,"wood",TRIM,"d")
                placed.append((x,y))
            pickets = max(1,math.ceil(length/.23))
            for j in range(pickets):
                t = (j+.5)/pickets
                x,y = a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
                if any(math.dist((x,y),q) < .14 for q in placed):
                    continue
                m.box(x-.018,x+.018,y-.018,y+.018,level+.10,level+.89,"wood",TRIM,"d")
                placed.append((x,y))


def build(record,lod,m,pieces):
    ring = record["ring"]
    building = Polygon(ring).buffer(0)
    boundary = building.buffer(.34,join_style="mitre")
    wings = []
    add_roof(wings,boundary,(-10.71,5.44,-8.1,4.70),-24.9,
             [(.315,.681,10.791),(-.300,-.660,7.93),(.670,-.304,13.815),(-.686,.304,9.351)])
    add_roof(wings,boundary,(-7.70,5.40,-14.22,-4.61),-24.9,
             [(.039,.435,9.177),(.441,-.009,8.684),(-.378,.303,7.035),(-.300,-.660,7.93)])
    add_roof(wings,boundary,(.03,18.43,-2.70,5.10),30.0,
             [(.287,-.491,6.461),(-.225,.390,5.04)])
    eave = 2.32
    _emit(m,wings,ring,{"z":eave},dict(to=lambda x,y,z:(x,y,z),slot="roof_asphalt",
          color=ROOF,wslot="board_batten",wcol=GABLE,trim=TRIM,lod=lod))

    def sash(x,width=1.13,bottom=.59):
        return W(x,width,bottom,bottom+1.26,frame=TRIM,bars=(1,1),head=None,depth=.21)

    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            openings = {
                0:[sash(2.45,1.2,.27)],3:[sash(1.37,1.08,.04)],
                4:[sash(1.43,1.12,.09)],5:[sash(1.45,1.11,.36)],
                6:[W(1.71,1.48,-.25,1.88,door=True,leaf="#5c5143",frame=TRIM,depth=.18)],
                7:[sash(1.56,1.13,.48),sash(3.79,1.1,.52)],
                10:[W(2.28,1.3,-.04,2.06,door=True,leaf="#655747",frame=TRIM,depth=.22),
                    sash(4.81,1.44),sash(6.7,1.18)],
                11:[sash(2.58,2.0),sash(6.32,1.78)],
                13:[sash(1.55,.96)],14:[sash(1.8,1.22),sash(4.49,1.22)],
                15:[sash(2.5,1.14),sash(6.9,1.31),sash(10.2,1.45),sash(14.1,1.23)],
                17:[W(2.49,1.66,.02,2.12,door=True,leaf="#605648",frame=TRIM,depth=.22),sash(5.65,1.48)],
                18:[sash(2.35,1.18,.36),sash(5.14,1.15,.35),sash(7.75,1.33,.22)],
                19:[sash(1.68,.95,.29)],
            }.get(i,[])
            ground = [-1.35,-1.35,-1.41,-1.47,-1.47,-1.25,-.72,-.70,-.34,-.31,
                      -.31,-.14,-.15,-.16,-.13,-.17,-.10,-.41,-.81,-.81]
            wall(f,L,ground[i],eave,SIDING,openings,lod,"board_batten")
            if lod:
                return
            if i in (10,18):
                u = 4.7 if i == 10 else 4.1
                for x in (u-.83,u+.83):
                    bx(f,x-.55,x+.55,.013,.07,3.07,4.29,TRIM,"wood")
                    bx(f,x-.43,x+.43,.072,.083,3.17,4.17,"#404f4e","glass")
                    bx(f,x-.43,x+.43,.085,.10,3.66,3.71,TRIM,"wood")
            if i == 10:
                x = 2.28
                bx(f,x-.85,x+.85,0,.62,-.19,.01,"#a7a18f","stone","bd")
                bx(f,x-.90,x+.90,.59,.89,-.32,-.16,"#a29b88","stone","bd")
                m0,m1 = x-1.0,x+1.0
                f.poly([(m0,-1.0,2.41),(m1,-1.0,2.41),(m1,.02,2.62),(m0,.02,2.62)],"roof_asphalt",ROOF)
                bx(f,m0,m1,.98,1.02,2.34,2.41,TRIM,"wood","bd")
                for sign in (-1,1):
                    u = x+sign*.83
                    f.tube((u,-.08,1.92),(u,-.94,2.38),.028,n=6,slot="wood",color=TRIM)
                lamp(f,x+1.18,2.18)
            if i in (4,7,11,15,18):
                bx(f,.12,.18,.018,.091,ground[i]+.15,eave,TRIM,"paint","bd")
        face(m,a,b,facade)

    for k,outline in enumerate(record["decks"]):
        deck(m,outline,building,-.29 if k == 0 else .10,-1.37 if k == 0 else -.53,lod)
