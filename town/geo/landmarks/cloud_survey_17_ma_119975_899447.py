"""Colonial residence, Amherst.

MEASURED: east-west main ridge and transverse rear gable, lower north wing,
its intersecting near-east ridge and the two lower rear projections.
FOUND: cool gray shingled roofs, northwest drive and grade-level approach in
MassGIS 2023 imagery. INFERRED: driveway-wing garage, west-facing pedestrian
entry. MADE UP: façade finishes, openings, trim and service hardware.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, wall

ID = 'ma-119975_899447'
NAME = 'cloud_survey_17_ma_119975_899447'
IDS = [ID]
SEAT = {ID: 0.0}

ROOF = '#717372'
SIDING = '#b1ada2'
TRIM = '#ded9ce'
BASE = '#8b8579'
METAL = '#4f5353'

# Planes a*u + b*v + c, grouped by volume. A cross gable is the maximum
# of the main roof and its transverse branch.
HOUSE = (
    ((.008,.574,11.59), (.011,-.558,6.25)),
    ((.41,0,8.48),(-.43,0,9.30),(0,-1.55,1.35),(0,0,8.88)),
    ((.55,0,6.84),(-.57,0,7.99),(0,-1.5,7.4),(0,1.04,8.72)),
)
GARAGE = (
    ((0,.58,3.23),(0,-.57,11.00)),
    ((0,.62,2.79),(0,-.185,8.41),(.77,0,2.29),(-.67,0,12.70)),
)
CONNECTOR = (((.34,0,5.22),(-.32,0,7.13),(0,.07,6.01)),)
SIDE = (((0,.60,6.16),(0,-.48,4.11)),)
REAR = (((0,.21,6.84),),)


def roof_height(roof, x, y):
    return max(min(a*x+b*y+c for a,b,c in group) for group in roof)


def make_block(mesh, bounds, roof, openings, lod, trim=TRIM):
    x0,y0,x1,y1 = bounds
    planes = [plane for branch in roof for plane in branch]
    lines = []
    for i, (p,q,r) in enumerate(planes):
        for a,b,c in planes[:i]:
            a,b,c = p-a,q-b,r-c
            if abs(a) > 1e-6 and abs(a) >= abs(b):
                lines.append(LineString([(-(b*y+c)/a,y) for y in (-30,30)]))
            elif abs(b)>1e-6:
                lines.append(LineString([(x,-(a*x+c)/b) for x in (-30,30)]))
    panels = [box(*bounds)]
    for line in lines:
        panels = [piece for panel in panels for piece in split(panel,line).geoms
                  if piece.area > 1e-5]
    for panel in panels:
        poly = MultiPoint([(round(x,5),round(y,5)) for x,y in panel.exterior.coords]).convex_hull.simplify(.0001)
        if poly.area > .0001:
            mesh.poly([(x,y,roof_height(roof,x,y)) for x,y in list(orient(poly).exterior.coords)[:-1]],
                      'roof_asphalt', ROOF)

    corners = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,p0 in enumerate(corners):
        p1 = corners[(i+1)%4]
        edge = LineString([p0,p1])
        splits = {0.,edge.length}
        for line in lines:
            hit = edge.intersection(line)
            if isinstance(hit,Point) and not hit.is_empty:
                splits.add(round(edge.project(hit),5))
        cuts = []
        for dist in sorted(splits):
            if not cuts or dist-cuts[-1] > .002:
                cuts.append(dist)
        heights = [roof_height(roof,*edge.interpolate(x).coords[0]) for x in cuts]
        cap = min(heights)-.13

        def side(f,length):
            ops = [o for o in openings[i] if o['z1'] < cap-.06]
            wall(f,length,-1.12,cap,SIDING,ops,lod,'clapboard')
            for l,r,h,k in zip(cuts,cuts[1:],heights,heights[1:]):
                if k-.13>cap+.001:
                    f.poly([(l,0,cap),(r,0,cap),(r,0,k-.13)],'clapboard',SIDING)
                if h-.13>cap+.001:
                    f.poly([(l,0,cap),(r,0,k-.13),(l,0,h-.13)],'clapboard',SIDING)
                f.poly([(l,0,h-.13),(r,0,k-.13),(r,0,k),(l,0,h)],'paint',trim)
            if not lod:
                for o in ops:
                    if o.get('door'):
                        bx(f,o['x0']-.17,o['x1']+.17,.01,.52,min(-.25,o['z0']-.13),o['z0'],BASE,'concrete')
                        bx(f,o['x1']+.17,o['x1']+.28,.015,.155,1.95,2.20,METAL,'metal')
        face(mesh,p0,p1,side)


def window(x,z,width=1.10,height=1.32):
    return W(x,width,z,z+height,frame=TRIM,bars=(1,1),depth=.19,head=False)


def door(x,z,width=1.02):
    return W(x,width,z,z+2.10,door=True,depth=.20,frame=TRIM,leaf='#575b52',head=False)


def draw(mesh,b,lod,pieces):
    make_block(mesh,(-5.79,-10.14,8.65,.89), HOUSE, (
        (window(2.25,.62,1.60),window(5.0,1.0),window(9.10,3.45),window(12,3.45)),
        (window(4.85,1.15),window(8.25,1.05),window(4.85,3.6),window(8.25,3.6)),
        (window(10.7,3.7),window(12.7,3.7)),
        (window(1.30,1.20),door(4.24,.10),window(7.20,1.20),window(9.42,1.22),
         window(1.30,3.48),window(4.24,3.48),window(7.2,3.48),window(9.42,3.48)),
    ),lod)
    make_block(mesh,(-3.49,2.56,10.66,11.77),GARAGE,(
        (window(1.8,1.02,1.7),), (window(4.4,1.16),),
        (window(2.7,1.16,1.54),), (window(.85,1.15,.78),),
    ),lod)
    make_block(mesh,(-.47,.86,9.55,3.06),CONNECTOR,(
        (), (window(.98,1.4,.85),), (), (window(1.10,1.02),),
    ),lod)
    make_block(mesh,(7.89,-4.40,11.53,1.26),SIDE,(
        (window(2.03,1.12,1.36),), (window(2.6,1.1,1.82),door(4.45,.13)), (), (),
    ),lod)
    make_block(mesh,(2.55,-13.35,7.41,-9.91),REAR,(
        (window(2.48,1.1,2.18),),(window(1.64,1.13),),(),(window(1.55,.99),),
    ),lod)

    def garage(f,length):
        for x in (3.22,6.45):
            bx(f,x-1.42,x+1.42,.008,.062,.14,2.45,TRIM,'paint')
            bx(f,x-1.30,x+1.30,.064,.085,.17,2.39,'#a4a69e','paint')
            if not lod:
                for z in (.58,1.02,1.46,1.90):
                    bx(f,x-1.29,x+1.29,.087,.099,z,z+.02,'#747b74','paint')
    face(mesh,(-3.49,11.77),(-3.49,2.56),garage)
    if not lod:
        def service(f,length):
            bx(f,1.15,1.60,.01,.14,.96,1.54,METAL,'metal')
            f.tube((1.37,-.11,.3),(1.37,-.11,.96),.025,.025,6,'metal',METAL)
        face(mesh,(11.53,-4.40),(11.53,1.26),service)


draw.angle = -14.9863
build = turned(draw)
