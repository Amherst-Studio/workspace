"""North Hadley Village Hall, a former school and civic building on River Drive.

MEASURED: two perpendicular gables, the lower entrance cover and raised
roof structure, on the assessor footprint. The scan places the tower
above the western end of the north range.
FOUND: state historic inventory HAD.200 records an 1864 Italianate building
used as a school, meeting hall, office, library and fire house. The 2025
orthophoto confirms the current crossing roofs and street-facing tower.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/MHC_Inventory/FeatureServer/1
INFERRED: white clapboards from the bright east face in the aerial;
current operator, window pattern, tower trim and entrances unverified.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, local, roof, wall
from mesh import Mesh

NAME = "cloud_survey_06_ma_110987_904717"
IDS = ["ma-110987_904717"]
ANGLE = math.degrees(math.atan2(8.42, -18.88))
WALL = "#ddd9ca"
TRIM = "#e7e4d9"
ROOF = "#a4a9ad"


def main_roof(y):
    return 13.751 - .654*abs(y+2.604)


def wing_roof(x):
    return 12.939 - (.631 if x < -5.647 else .666)*abs(x+5.647)


def build(record, lod, m, pieces):
    building = Mesh()
    ring = local(record["ring"], ANGLE)
    ring = [(min((-11.77,-7.33,1.10,3.63,13.35), key=lambda a:abs(a-x)),
             min((-11.04,.57,2.43,4.49,13.7), key=lambda a:abs(a-y)))
            for x,y in ring]

    def roof_face(plan, height, edges, color=ROOF):
        roof(building, [(x, y, height(x,y)) for x,y in plan], color, edges, lod,
             t=.17, trim=TRIM, slot="roof_seam")

    # The south wing meets the higher roof just inside its eave.
    # Separate roof planes maintain the valley and the two gable ends.
    for y0, y1, fascia in ((-11.37, -2.604, (0, 1, 3)), (-2.604, 2.75, (1, 2, 3))):
        roof_face([(-7.66,y0),(13.68,y0),(13.68,y1),(-7.66,y1)],
                  lambda x,y: main_roof(y), fascia)
    for x0, x1, fascia in ((-12.10,-5.647,(0,2,3)),(-5.647,1.43,(0,1,2))):
        roof_face([(x0,.30),(x1,.30),(x1,14.03),(x0,14.03)],
                  lambda x,y: wing_roof(x), fascia, "#aeb1b1")
    roof_face([(1.10,2.40),(3.96,2.40),(3.96,4.82),(1.1,4.82)],
              lambda x,y: 4.98-.19*(x-1.1), (1,2), "#aeb3b3")

    def win(x, floor=0, width=1.04):
        z = (1.25, 5.08, 9.65)[floor]
        return O(x,width,z,z+1.67,cols=2,rows=1,trim=TRIM,glass="#485357")

    def civic_door(x):
        return O(x, 1.66, .31, 2.73, "door", leaf="#52615d",
                 trim=TRIM, side=.24, transom=.32)

    openings = {
        0:[win(x,k) for k in (0,1) for x in (2.4,5.8,9.1)],
        1:[win(x,k) for k in (0,1) for x in (2.6,6.5,10.4,14.3,18.1)],
        2:[civic_door(7.25),win(2.3),win(11.2)]+[win(x,1) for x in (2.3,7.25,11.2)]+[win(7.25,2,.87)],
        3:[win(2.5),win(6.7),win(2.5,1),win(6.7,1)],
        5:[O(1.27,1.20,.09,2.19,"door",trim=TRIM,leaf="#536361")],
        6:[win(x,k) for k in (0,1) for x in (2.5,6.6)],
        7:[win(x,k) for k in (0,1) for x in (2.7,6.7,10.0)],
        8:[win(x,k) for k in (0,1) for x in (2.0,5.4,8.8)],
        9:[win(2.3),win(2.3,1)],
    }
    # Plane breaks along the gables are exact, with straight eaves between.
    def z(i, x, y):
        if i in (0,1,2,3):
            return main_roof(y)
        if i in (4,5):
            return 4.98-.19*(x-1.1)
        return wing_roof(x)

    for i,s in enumerate(ring):
        e=ring[(i+1)%len(ring)]
        length=math.dist(s,e)
        cuts=[0.,1.]
        for idx,ridge in ((0,-5.647),(1,-2.604)):
            if e[idx]!=s[idx]:
                t=(ridge-s[idx])/(e[idx]-s[idx])
                if 0<t<1:
                    cuts.append(t)
        head=[(length*t,z(i,s[0]+(e[0]-s[0])*t,s[1]+(e[1]-s[1])*t)-.14)
              for t in sorted(set(cuts))]
        wall(building,s,e,-1.10,head,WALL,openings.get(i,()),lod,
             "clapboard",corners=(True,True),trim=TRIM)
    wall(building,(3.63,2.43),(1.10,2.43),4.29,main_roof(2.43)-.14,
         WALL,(),lod,"clapboard",trim=TRIM)
    wall(building,(1.10,2.43),(-7.33,2.43),7.84,main_roof(2.43)-.14,
         WALL,(),lod,"clapboard",trim=TRIM)
    wall(building,(1.10,.58),(1.10,4.49),4.28,wing_roof(1.10)-.14,
         WALL,(),lod,"clapboard",trim=TRIM)

    # The scanned roof tower has a shallow four-sided cap and inset louvers.
    x0,x1,y0,y1=9.37,12.97,-4.53,-.91
    tower=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for j,p in enumerate(tower):
        wall(building,p,tower[(j+1)%4],11.96,17.1,WALL,
             [O(1.99,1.12,14.85,15.97,"louvre",trim=TRIM)],lod,"clapboard",
             corners=(True,True),trim=TRIM)
    cap=[(x0-.16,y0-.16,17.02),(x1+.16,y0-.16,17.02),
         (x1+.16,y1+.16,17.02),(x0-.16,y1+.16,17.02)]
    crown=(11.17,-2.72,17.88)
    for j,p in enumerate(cap):
        roof(building,[p,cap[(j+1)%4],crown],"#879095",(0,),lod,t=.18,
             trim=TRIM,slot="roof_seam")

    if not lod:
        for n in range(3):
            building.box(13.35+n*.29,13.35+(n+1)*.29,-4.85,-2.68,
                         -.36,.29-n*.115,"concrete","#a5a296")
        roof_face([(13.32,-4.97),(14.27,-4.97),(14.27,-2.57),(13.32,-2.57)],
                  lambda x,y: 3.44-.22*(x-13.32), (0,1,2), "#959c9c")
        for x,y,z in ((-5.4,-2.95,main_roof(-2.95)),(-4.03,9.2,wing_roof(-4.03))):
            building.box(x-.20,x+.20,y-.23,y+.23,z-.4,z+.64,"brick","#987e6e")
    m.add(building,yaw=math.radians(ANGLE))
