"""Northern condominium wing beside the internal West Street court.

Measured: west hip, low link, two main ridge heights and projections in
the survey. Found: footprint and court in 2025 MassGIS. Inferred: sash,
entry spacing, wall finish and materials. LOOKS UNPROVEN.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import Point, Polygon, box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_common import tile
from cloud_downtown_route9_common import Body, stack, stand
from mesh import Mesh
from old_campus_common import W, bx, face, uv, wall

NAME = "cloud_survey_19_toa_15131"
IDS = ["toa-15131"]
ANGLE = -17.7
TRIM = "#d7d3c9"


def build(record, lod, mesh, pieces):
    ring = uv(record["ring"],ANGLE)
    domain = Polygon(ring)
    bounds = [
        ("west skirt",(-31,-26.4,-12,4),[(0,.016,3.95)],"#878782"),
        ("hip",(-26.4,-16.95,-12,4),[(.89,0,30.87),(-.82,0,-6.76),
            (0,.49,10.61),(0,-.51,8.48)],"#737771"),
        ("link",(-16.95,-11.68,-11,8),[(0,.11,4.64),(0,-.18,4.44)],"#84847e"),
        ("middle",(-11.68,6.9,-11,12),[(0,.451,9.19),(0,-.403,9.72)],"#767872"),
        ("east",(6.9,27,-11,12),[(0,.456,9.36),(0,-.443,10.52)],"#73756f"),
    ]
    settings=[]
    for name,extent,planes,colour in bounds:
        x0,x1,y0,y1=extent
        outer=domain.buffer(.33,join_style=2).intersection(box(x0,y0,x1,y1))
        body=Body(outer,planes,color=colour,thick=0,trim=TRIM)
        settings.append((name,extent,0,{"bodies":[body]}))
    zones=tile(ring,settings,("edge",0,{"bodies":[]}))

    def facade(zone, neighbour, length, side, a, b):
        opts=[]
        residential=zone["name"] in ("middle","east","hip")
        is_court=side=="S" and residential and neighbour is None
        if length>4.4 and neighbour is None:
            bays=max(2,round(length/3.45))
            for i in range(bays):
                x=(i+.5)*length/bays
                width=min(1.25,length/bays*.43)
                if is_court and i%2==0:
                    opts.append(W(x,1.02,.08,2.20,door=True,frame=TRIM,
                                  leaf="#574a3e" if i%4==0 else "#525e50"))
                else:
                    opts.append(W(x,width,.98,2.25,frame=TRIM,bars=(1,1),head=None))
                if residential:
                    opts.append(W(x,width,3.48,4.82,frame=TRIM,bars=(1,1),head=None))
        def stoops(f,span,openings):
            if lod:
                return
            for opening in openings:
                if opening.get("door"):
                    a,b=opening["x0"],opening["x1"]
                    bx(f,a-.16,b+.16,0,.63,-.29,.068,"#a29e92","concrete")
                    bx(f,b+.09,b+.21,0,.14,1.96,2.21,"#4d4b42","metal")
                    if is_court:
                        f.extrude([(-.69,2.36),(0,2.62),(0,2.75),(-.69,2.49)],
                                  a-.19,b+.19,"roof_asphalt","#79766e")
        return dict(color="#b8b3a6" if residential else "#aaa598",slot="clapboard",
                    ops=opts,extra=stoops,base=(.27,"concrete","#929084"))

    local=Mesh()
    stand(local,zones,lod,-.54,facade)
    # Fascia follows only the exterior, not the shared roof steps.
    outside=domain.buffer(.33,join_style=2).boundary
    for _,_,_,info in settings:
        body=info["bodies"][0]
        edge=body.poly.boundary.intersection(outside)
        for line in getattr(edge,"geoms",[edge]):
            if line.geom_type!="LineString":
                continue
            coords=list(line.coords)
            for a,b in zip(coords,coords[1:]):
                dx,dy=b[0]-a[0],b[1]-a[1]
                centre=((a[0]+b[0])/2,(a[1]+b[1])/2)
                if domain.distance(Point(centre[0]+.07*dy,centre[1]-.07*dx)) < domain.distance(Point(*centre)):
                    a,b=b,a
                local.poly([(*a,body.z(*a)-.15),(*b,body.z(*b)-.15),
                            (*b,body.z(*b)),(*a,body.z(*a))],"wood",TRIM)
    stack(local,-4.15,1.0,9.45,11.44,w=1.06,d=.92,lod=lod,color="#8e8072")
    for centre in (11.3,21.55):
        # Pitched roof projections visible on the court slope.
        back=-.72
        front=-4.4
        ridge_front=9.15
        ridge_back=9.79
        half=1.16
        eave=ridge_front-.59
        top=9.36+.456*front
        local.poly([(centre-half,front,eave),(centre,front,ridge_front),
                    (centre,back,ridge_back),(centre-half,back,ridge_back-.59)],
                   "roof_asphalt","#767870")
        local.poly([(centre,front,ridge_front),(centre+half,front,eave),
                    (centre+half,back,ridge_back-.59),(centre,back,ridge_back)],
                   "roof_asphalt","#767870")
        for sign in (-1,1):
            x=centre+sign*half
            outline=[(x,front,top),(x,back,9.36+.456*back),
                     (x,back,ridge_back-.59),(x,front,eave)]
            local.poly(outline if sign==1 else outline[::-1],"clapboard","#b8b3a6")
        roof_at_back=9.36+.456*back
        local.poly([(centre+half,back,roof_at_back),(centre-half,back,roof_at_back),
                    (centre-half,back,ridge_back-.59),(centre,back,ridge_back),
                    (centre+half,back,ridge_back-.59)], "clapboard","#b8b3a6")
        def front_face(f,span):
            wall(f,span,top,eave,"#b8b3a6",
                 [W(span/2,.78,top+.12,eave-.12,frame=TRIM,bars=(0,1),head=None)],
                 lod,slot="clapboard")
            f.poly([(0,0,eave),(span,0,eave),(span/2,0,ridge_front)],
                   "clapboard","#b8b3a6")
        face(local,(centre-half,front),(centre+half,front),front_face)
    mesh.add(local,yaw=math.radians(ANGLE))
