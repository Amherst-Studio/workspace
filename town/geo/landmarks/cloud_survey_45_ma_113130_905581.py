"""Knightly Road ranch, Hadley.

MEASURED: broad hipped house with west and east crossing gables and a
short central projecting roof. The scan determines pitch and crest level.
FOUND: 2023 and 2025 MassGIS aerials show a long western drive, the same
roof arrangement and a paved terrace to the south.
INFERRED: driveway entry, slate-blue siding and pale wood frame trim.
MADE UP: sash, door, covered entry and terrace access details.
"""
from math import hypot, radians
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import triangulate
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, uv, wall

NAME = 'cloud_survey_45_ma_113130_905581'
IDS = ['ma-113130_905581']
SIDING = '#9faeb4'
TRIM = '#e4e2d7'
ROOF = '#706f68'
EAVE = 3.03

# Each roof is the lower envelope of its own measured planar slopes.
# Coefficients express z = ax + by + c in the building frame.
VOLUMES = [
    ((-13.70,-8.0,15.62,6.67),
     ((0,.65,7.97),(0,-.49,6.20),(.58,0,10.92),(-.66,0,15.62))),
    ((-13.68,-.45,-3.81,9.83),
     ((.62,0,11.36),(-.68,0,.07),(0,-.63,11.70))),
    ((-13.68,-9.82,-3.80,.50),
     ((0,.62,9.46),(0,-.54,4.97),(-.84,0,-.30))),
    ((6.75,.10,13.91,8.01),
     ((.65,0,-1.33),(-.63,0,12.11),(0,-.55,9.84))),
    ((-1.45,-9.10,4.95,4.86),
     ((.69,0,5.36),(-.73,0,7.79),(0,-.70,9.50),(0,.82,12.23))),
]


def z(plane,xy):
    return sum(a*b for a,b in zip(plane,(*xy,1)))


def clip(points,first,second):
    """Keep the side of the intersection where the first slope is lower."""
    result=[]
    for a,b in zip(points,points[1:]+points[:1]):
        da,db=z(first,a)-z(second,a),z(first,b)-z(second,b)
        if da<=0:
            result.append(a)
        if (da<0<db) or (db<0<da):
            t=da/(da-db)
            result.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
    return result


def mesh_roofs(mesh,ring):
    footprint=Polygon(ring)
    outline=footprint.buffer(.33,join_style=2)
    for bounds,planes in VOLUMES:
        volume=box(*bounds)
        region=outline.intersection(volume)
        for i,plane in enumerate(planes):
            points=list(volume.exterior.coords)[:-1]
            for j,other in enumerate(planes):
                if i!=j and points:
                    points=clip(points,plane,other)
            if len(points)<3:
                continue
            shape=Polygon(points).intersection(region)
            for triangle in triangulate(shape):
                if not shape.covers(triangle.representative_point()) or triangle.area<.003:
                    continue
                coordinates=list(orient(triangle,1).exterior.coords)[:-1]
                color='#7a786d' if plane[1]>0 or plane[0]<0 else ROOF
                mesh.poly([(*p,z(plane,p)) for p in coordinates],'roof_asphalt',color)


def height_at(p):
    x,y=p
    heights=[min(z(plane,p) for plane in slopes)
             for (a,b,c,d),slopes in VOLUMES if a-.018<=x<=c+.018 and b-.018<=y<=d+.018]
    return max(heights,default=EAVE)


def wall_top(mesh,a,b):
    # Split at roof ridges and where the exterior meets a crossing gable.
    ax,ay=a
    dx,dy=b[0]-ax,b[1]-ay
    cuts={0.,1.}
    all_planes=[plane for _,slopes in VOLUMES for plane in slopes]
    for i,p in enumerate(all_planes):
        for q in all_planes[i+1:]:
            v0=z(p,a)-z(q,a)
            v1=z(p,b)-z(q,b)
            if abs(v1-v0)>1e-8 and 0 < -v0/(v1-v0) < 1:
                cuts.add(-v0/(v1-v0))
    for x0,y0,x1,y1 in (bounds for bounds,_ in VOLUMES):
        for origin,span,edge in ((ax,dx,x0),(ax,dx,x1),(ay,dy,y0),(ay,dy,y1)):
            if abs(span)>1e-8 and 0 < (edge-origin)/span < 1:
                cuts.add((edge-origin)/span)
    cuts=sorted(cuts)
    for t0,t1 in zip(cuts,cuts[1:]):
        if (t1-t0)*hypot(dx,dy)<.008:
            continue
        p0=(ax+dx*t0,ay+dy*t0)
        p1=(ax+dx*t1,ay+dy*t1)
        h0,h1=max(EAVE,height_at(p0)),max(EAVE,height_at(p1))
        if max(h0,h1)>EAVE+.002:
            mesh.poly(list(dict.fromkeys([(*p0,EAVE),(*p1,EAVE),(*p1,h1),(*p0,h0)])),
                      'clapboard',SIDING)


def elevation(mesh,a,b,index,lod):
    def draw(part,length):
        count={0:4,3:2,10:3,11:3,14:2,16:4,18:3}.get(index,0)
        door={0:.56,16:.71,10:.59}.get(index)
        if index in (7,8):
            count=1
        openings=[]
        for f in ((j+.5)/count for j in range(count)):
            if door is not None and abs(f-door)*length < 1.45:
                continue
            w=min(.96,length*.56)
            x=f*length
            openings.append(W(x,w,.86,2.22,bars=(0,1),head=None,sill=False,
                              frame=TRIM,depth=.15))
            if not lod:
                for h in (.804,2.22):
                    bx(part,x-w/2-.075,x+w/2+.075,0,.07,h,h+.056,TRIM,'wood')
        if door is not None:
            x=door*length
            openings.append(W(x,1.08,.29,2.39,door=True,sill=False,
                              head=None,frame=TRIM,leaf='#526461',depth=.17))
            bx(part,x-.75,x+.75,0,.61,-.12,.26,'#a6a193','concrete')
            if index in (0,16):
                bx(part,x-.94,x+.94,0,.69,2.68,2.85,TRIM,'wood')
                bx(part,x-.94,x+.94,0,.69,2.85,2.91,ROOF,'roof_asphalt')
        wall(part,length,-.58,EAVE,SIDING,openings,lod,'clapboard')
        if not lod:
            bx(part,.012,length-.012,0,.10,-.58,-.11,'#9a9589','concrete')
            bx(part,.012,length-.012,0,.29,EAVE-.17,EAVE,TRIM,'wood')
    face(mesh,a,b,draw)


def build(record,lod,mesh,pieces):
    local=Mesh()
    ring=uv(record['ring'],5.70)
    mesh_roofs(local,ring)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        elevation(local,a,b,i,lod)
        wall_top(local,a,b)
    # Close the two exposed ends of the intersecting central roof.
    front=4.86
    local.poly([(4.95,front,3.81),(-1.45,front,3.81),(-1.45,front,4.3595),
                (1.07,front,6.098),(2.32,front,6.098),(4.95,front,4.1765)],
               'clapboard',SIDING)
    local.box(3.66,4.28,-1.29,-.64,6.41,7.11,'brick','#87796b','d')
    local.box(3.60,4.34,-1.35,-.58,7.11,7.22,'stone','#aaa69a','d')
    local.box(4.22,13.95,-8.31,-6.61,-.54,.15,'concrete','#b5b0a2','d')
    mesh.add(local,yaw=radians(5.70))
