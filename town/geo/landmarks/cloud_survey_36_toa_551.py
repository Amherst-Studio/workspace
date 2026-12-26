"""Long 1966 residential exterior. LOOKS UNPROVEN.

Measured from lidar and 2025 aerial: low west eave, long main ridge, raised
shed section over the west roof slope, and south driveway. Window pattern,
entrance details and wall finish are inferred.
"""
from pathlib import Path
import sys

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_survey_36_common import entry_canopy, residential_wall
from old_campus_common import W, bx, face, q, turned, uv

NAME = 'cloud_survey_36_toa_551'
IDS = ['toa-551']
ANGLE = 14.1
CLAPBOARD = '#aebc97'
FOUNDATION = '#a39f8f'
TRIM = '#faf1d9'
SASH = '#394447'
TOP = 2.36
SHED_START, SHED_END = -.68, 8.68
SHED_EDGE = -.92
RIDGE = 3.12


def roof(mesh, ring):
    footprint = Polygon(ring)
    overhang = footprint.buffer(.34,join_style=2)
    low = (.166,4.04)
    west = (.78,4.61)
    east = (-.77,9.45)
    shed = (.365,5.91)
    bands = (
        ((-12,-16,SHED_EDGE,14),low, '#616967'),
        ((SHED_EDGE,-16,RIDGE,SHED_START),west,'#616967'),
        ((SHED_EDGE,SHED_START,RIDGE,SHED_END),shed,'#606766'),
        ((SHED_EDGE,SHED_END,RIDGE,14),west,'#616967'),
        ((RIDGE,-16,12,14),east,'#6c7473'),
    )
    for bounds,(a,b),color in bands:
        shell = orient(footprint.intersection(box(*bounds)))
        xy = list(shell.exterior.coords)[:-1]
        pts = [(x,y,a*x+b) for x,y in xy]
        cover = orient(overhang.intersection(box(*bounds)))
        edge = list(cover.exterior.coords)[:-1]
        mesh.poly([(x,y,a*x+b) for x,y in edge],'roof_asphalt',color)
        for p,r in zip(edge,edge[1:] + edge[:1]):
            if LineString([p,r]).difference(overhang.boundary.buffer(.001)).length > .002:
                continue
            zp,zr = (a*x+b for x,y in (p,r))
            mesh.poly([(*p,zp-.15),(*r,zr-.15),(*r,zr),(*p,zp)],'wood',TRIM)
        apron = cover.difference(footprint)
        for poly in ([apron] if apron.geom_type == 'Polygon' else apron.geoms):
            if poly.geom_type != 'Polygon' or poly.interiors:
                continue
            base = list(orient(poly,sign=-1).exterior.coords)[:-1]
            mesh.poly([(x,y,a*x+b-.12) for x,y in base],'wood',TRIM)
        for p,r in zip(pts,pts[1:] + pts[:1]):
            if LineString([p[:2],r[:2]]).difference(footprint.boundary.buffer(.001)).length > .002:
                continue
            mesh.poly([(*p[:2],TOP),(*r[:2],TOP),r,p],'clapboard',CLAPBOARD)
    # Three raised shed cheeks meet the main roof surfaces.
    u = SHED_EDGE
    zl = low[0]*u+low[1]
    zh = shed[0]*u+shed[1]
    mesh.poly([(u,SHED_END,zl),(u,SHED_START,zl),
               (u,SHED_START,zh),(u,SHED_END,zh)],'clapboard',CLAPBOARD)
    for y,reverse in ((SHED_START,False),(SHED_END,True)):
        left = west[0]*u+west[1]
        pts = [(u,y,left),(RIDGE,y,west[0]*RIDGE+west[1]),(u,y,zh)]
        mesh.poly(pts[::-1] if reverse else pts,'clapboard',CLAPBOARD)


def draw(mesh, record, lod, pieces):
    ring = uv(record['ring'], ANGLE)
    roof(mesh,ring)
    for i,(a,b) in enumerate(zip(ring,ring[1:] + ring[:1])):
        def side(f,L):
            ops = []
            centers = {0:(.14,.32,.50,.69,.86), 2:(.17,.35,.80), 5:(.13,.32,.74,.89), 6:(.13,.30,.53,.77,.90)}
            for t in centers.get(i,()):
                ops.append(W(L*t,1.13,.45,2.02,bars=(1,1),
                             frame=TRIM,glass=SASH,depth=.13,head=None,sill=False))
            if i in (2,5):
                ops.append(W(L*(.57 if i == 2 else .56),1.06,.17,2.27,
                             door=True,frame=TRIM,head=None,depth=.18,leaf='#614735'))
            siding = CLAPBOARD
            gaps = ((L*.49-1.4,L*.49+1.4),) if i == 4 else ()
            shutters = tuple((L*t,'#626e55') for t in (.17,.35,.80)) if i == 2 else ()
            residential_wall(f,L,-.79,TOP,siding,TRIM,FOUNDATION,ops,lod,
                             excluded=gaps,shutters=shutters)
            if i == 4:
                cx = L*.49
                bx(f,cx-1.40,cx+1.40,0,.06,-.47,1.99,TRIM,'wood','b')
                q(f,cx-1.34,cx+1.34,-.46,1.92,.064,'#8b8e83','wood')
                if lod == 0:
                    for z in (-.03,.44,.91,1.38):
                        q(f,cx-1.33,cx+1.33,z,z+.016,.067,'#71746c','wood')
            if i in (2,5):
                x = L*(.57 if i == 2 else .56)
                entry_canopy(f,x,.17,width=1.76,depth=.89 if i == 2 else .48,
                             trim=TRIM,roof='#646c64',foundation=FOUNDATION,
                             style='gable' if i == 2 else 'shed',posts=i == 2,lod=lod)
        face(mesh,a,b,side)


draw.angle = ANGLE
build = turned(draw)
