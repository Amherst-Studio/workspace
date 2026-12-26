"""Connected agricultural ranges and house wings reached from River Drive.

MEASURED: six ridge groups and the low junctions between them. The survey
footprint treats the connected buildings as one exterior landmark.
FOUND: MassGIS 2025 confirms a weathered long northwestern barn, a large
gray range, a gray cross gable with a light square roof projection, and
the succession of smaller roofs around the drive court. MHC identifies
several historic farm buildings in the footprint.
https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: southwest and courtyard openings follow the likely circulation.
MADE UP: siding on unseen walls, most openings, colors other than sampled
roof planes, and door hardware. LOOKS UNPROVEN.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloud_north_amherst_homes_common import O, local, roof, wall
from mesh import Mesh

NAME="cloud_survey_06_ma_111449_905245"
IDS=["ma-111449_905245"]
ANGLE=math.degrees(math.atan2(-17.12,15.19))
TRIM="#c9c1ac"
BOARD="#86564b"
HOUSE="#d2c8b3"


def gable(bounds, axis, ridge, top, left_pitch, right_pitch, color, slot="roof_seam"):
    x0, y0, x1, y1 = bounds
    if axis == "x":
        return [
            (box(x0, y0, ridge, y1), left_pitch, 0, top-left_pitch*ridge, color, slot),
            (box(ridge, y0, x1, y1), -right_pitch, 0, top+right_pitch*ridge, color, slot),
        ]
    return [
        (box(x0, y0, x1, ridge), 0, left_pitch, top-left_pitch*ridge, color, slot),
        (box(x0, ridge, x1, y1), 0, -right_pitch, top+right_pitch*ridge, color, slot),
    ]


def farm_shell(mesh, record, angle, lod, planes, edges, trim):
    ring = local(record["ring"], angle)
    plan = Polygon(ring)
    available = plan
    surfaces = []
    for area, a, b, c, color, slot in planes:
        region = available.intersection(area)
        available = available.difference(area)
        for p in getattr(region, "geoms", [region]):
            if p.geom_type == "Polygon" and p.area > .002:
                surfaces.append((orient(p.simplify(.012,preserve_topology=True)), a, b, c, color, slot))

    def height(x, y, tolerance=.014):
        position = Point(x, y)
        return max((a*x+b*y+c for p,a,b,c,_,_ in surfaces if p.distance(position)<tolerance),
                   default=2.58)

    overhang = plan.buffer(.25, join_style="mitre").difference(plan)
    for p,a,b,c,color,slot in surfaces:
        points = list(p.exterior.coords)[:-1]
        for (x0,y0),(x1,y1) in zip(points,points[1:]+points[:1]):
            length = math.dist((x0,y0),(x1,y1))
            if length < .019:
                continue
            nx,ny=(y1-y0)/length,-(x1-x0)/length
            mid=Point((x0+x1)/2,(y0+y1)/2)
            if plan.exterior.distance(mid)<.012:
                dx,dy=.25*nx,.25*ny
                lip=overhang.intersection(Polygon([(x0,y0),(x0+dx,y0+dy),
                                                   (x1+dx,y1+dy),(x1,y1)]))
                overhang=overhang.difference(lip)
                for piece in getattr(lip,"geoms",[lip]):
                    if piece.geom_type=="Polygon" and piece.area>.003:
                        xy=list(piece.simplify(.016,preserve_topology=True).exterior.coords)[:-1]
                        fascia=[j for j,(x,y) in enumerate(xy)
                                if plan.exterior.distance(Point(
                                    (x+xy[(j+1)%len(xy)][0])/2,
                                    (y+xy[(j+1)%len(xy)][1])/2))>.17]
                        roof(mesh,[(x,y,a*x+b*y+c) for x,y in xy],color,
                             fascia,lod,t=.14,trim=trim,slot=slot)
                continue
            # Fill vertical changes between the lower and higher roof.
            count=math.ceil(length/.55)
            for j in range(count):
                span=[]
                for f in (j/count,(j+1)/count):
                    x,y=x0+(x1-x0)*f,y0+(y1-y0)*f
                    z=a*x+b*y+c-.12
                    z_lower=min(z,height(x+.075*nx,y+.075*ny)-.16)
                    xf,yf=x-.012*nx,y-.012*ny
                    span.append(((xf,yf,z_lower),(xf,yf,z)))
                (low0,high0),(low1,high1)=span
                if max(high0[2]-low0[2],high1[2]-low1[2])>.18:
                    band=[low0,low1,high1,high0]
                    band=[q for k,q in enumerate(band) if math.dist(q,band[k-1])>.001]
                    if len(band)>=3:
                        mesh.poly(band,"board_batten",trim)
        roof(mesh,[(x,y,a*x+b*y+c) for x,y in points],color,(),lod,t=.14,trim=trim,slot=slot)

    for i,p in enumerate(ring):
        q=ring[(i+1)%len(ring)]
        length=math.dist(p,q)
        n=math.ceil(length/.31)
        top=[(length*t,height(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t)-.13)
             for t in (j/n for j in range(n+1))]
        slot,tone,foot,openings=edges(i,length)
        wall(mesh,p,q,foot,top,tone,openings,lod,slot,corners=(True,True),trim=trim)
    return ring,height


def build(record,lod,m,pieces):
    farm=Mesh()
    planes=[
        *gable((-29,-16,-4.61,2.56),"y",-6.0,7.961,.628,.738,"#aba29a"),
        *gable((-4.61,-16,14.05,-1.92),"y",-7.683,9.844,.505,.497,"#8b8e89"),
        *gable((-4.65,-1.93,4.98,13.28),"x",.877,8.039,.674,.676,"#939799","roof_asphalt"),
        *gable((4.97,8.9,10.56,16.1),"y",12.653,5.754,.638,.607,"#7a7e7e","roof_asphalt"),
        *gable((10.56,7.41,21.18,16.1),"y",12.814,7.757,.827,.599,"#858786","roof_asphalt"),
        *gable((21.18,5.87,31.4,16.1),"y",13.142,9.379,.549,.632,"#727674","roof_asphalt"),
        (box(-30,-17,33,18),0,0,3.64,"#92918a","roof_seam"),
    ]

    def sash(x,z=1.19):
        return O(x,1.02,z,z+1.39,cols=2,rows=1,trim=TRIM)

    def door(x):
        return O(x,.99,.06,2.16,"door",trim=TRIM,leaf="#605a4e")

    def service(x,width=3.25):
        return O(x,width,-.10,2.97,"garage",trim=TRIM,leaf="#765148")

    openings={
        0:[sash(5.4),service(12.1),sash(18.5)],
        2:[sash(3.5,3.4),service(7.7,3.9),sash(12.8)],
        3:[door(2.7)], 5:[service(2.74,2.65)], 8:[sash(2.75),door(7.9),sash(12.0)],
        10:[door(2.2),sash(6.25)], 11:[sash(2.5),sash(5.9,3.25)],
        12:[sash(2.1)], 14:[sash(2.3),door(5.2),sash(8.0)],
        16:[sash(2.0),door(5.3)], 19:[door(2.4),sash(5.9),sash(4.1,4.6)],
        20:[sash(x,z) for x in (3.1,8.7,12.4,17.6,23.4) for z in (1.22,4.15)],
        22:[sash(2.15),sash(6.12,4.4)], 23:[door(2.15),sash(7.44)],
        24:[sash(6.0),service(12.2),sash(18.8)], 25:[service(5.5,3.5),sash(10.1)],
    }

    def face(i,length):
        house=9<=i<=23
        return ("clapboard" if house else "board_batten",HOUSE if house else BOARD,
                -.70 if i in (1,2,3,4) else -.48,openings.get(i,()))

    rim,height=farm_shell(farm,record,ANGLE,lod,planes,face,TRIM)
    if not lod:
        x,y=rim[19]
        farm.box(x-.03,x+.53,y+1.75,y+3.02,-.44,.052,
                 "concrete","#a5a090")

    # The light square projection is identifiable in both the scan and aerial.
    x,y=.92,7.6
    z=height(x,y)
    farm.box(x-1.04,x+1.04,y-1.17,y+1.17,z-.65,z+1.18,
             "clapboard","#dedbd0")
    p=[(x-1.18,y-1.31,z+1.12),(x+1.18,y-1.31,z+1.12),
       (x+1.18,y+1.31,z+1.12),(x-1.18,y+1.31,z+1.12)]
    for j,a in enumerate(p):
        roof(farm,[a,p[(j+1)%4],(x,y,z+1.87)],"#b4b8b5",(0,),lod,
             t=.12,trim=TRIM,slot="roof_seam")
    if not lod:
        for x,y in ((7.5,-5.6),(15.9,13.1),(27.5,12.5)):
            z=height(x,y)
            farm.box(x-.20,x+.20,y-.22,y+.22,z-.27,z+.62,"brick","#8b6f5e")
    m.add(farm,yaw=math.radians(ANGLE))
