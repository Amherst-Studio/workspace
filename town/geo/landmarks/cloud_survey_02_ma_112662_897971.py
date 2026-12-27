"""Bay Road farmstead wing with a tall west gable and low east roofs.

The MassGIS image and survey distinguish the north-south main pitches and
two shallower east roof runs. The overhead image does not establish that
the surviving portions are as old as the parcel record. Pale roofing is
visible. Cladding and the working-yard entry details remain inferred.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_02_ma_112662_897971'
IDS = ['ma-112662_897971']
ANGLE = math.atan2(.42772,.90391)
C,S = math.cos(ANGLE),math.sin(ANGLE)
SIDING, TRIM, SHINGLE = '#ada294','#b0aca2','#888786'
# Three successively lower roof masses from the farm lane toward the east.
SECTIONS = (
    (-60.,-4.52,1,-1.24,9.18,.589,.553),
    (-4.52,8.0,1,4.14,7.48,.565,.55),
    (8.0,60.,1,5.17,6.22,.42,.481),
)


def section(u):
    return next(r for r in SECTIONS if r[0] <= u < r[1])


def roof_breaks(r):
    if r != SECTIONS[1]:
        return [r[3]]
    meet = (4.82-.286*6.15-r[4]+r[5]*r[3])/(.286+r[5])
    return [-6.15,meet,r[3]]


def elevation(r,u,v):
    delta = (u,v)[r[2]]-r[3]
    h = r[4] - max(-delta*r[5],delta*r[6])
    # The low attached roof runs below the upper gable across the north notch.
    if r == SECTIONS[1]:
        shed = 4.82 - max((-6.15-v)*.187, (v+6.15)*.286)
        return max(3.12,h,shed)
    return h


def surfaces(m,site,lod):
    cells = []
    for r in SECTIONS:
        left,right,axis,ridge,*_ = r
        zone = box(left,-30,right,30)
        limits = [-30,*roof_breaks(r),30]
        for a,b in zip(limits,limits[1:]):
            half = box(-60,a,60,b)
            outline = site.intersection(zone).intersection(half)
            regions = outline.geoms if outline.geom_type == 'MultiPolygon' else (outline,)
            for cell in regions:
                if cell.geom_type != 'Polygon' or cell.area < .005:
                    continue
                ring = list(orient(cell.simplify(.002),sign=1).exterior.coords)[:-1]
                color = '#878e8d' if r == SECTIONS[2] else SHINGLE
                if r == SECTIONS[0]:
                    # The ortho shows aged gray and brown panels, not bright bare metal.
                    color = '#8a8980' if a < -2 else '#6e6155'
                # The matte native roof slot represents the aged paint on
                # these sheets; the standing seams are narrow metal ribs.
                m.poly([(x,y,elevation(r,x,y)) for x,y in ring],'roof_membrane',color)
                if not lod:
                    for i in range(math.floor(cell.bounds[0]/.81),
                                   math.ceil(cell.bounds[2]/.81)):
                        x = i*.81
                        line = LineString([(x,-30),(x,30)])
                        seams = cell.buffer(-.035).intersection(line)
                        for part in seams.geoms if hasattr(seams,'geoms') else (seams,):
                            if part.geom_type != 'LineString' or part.length < .09:
                                continue
                            y0,y1 = sorted((part.coords[0][1],part.coords[-1][1]))
                            rim = [(x-.014,y0),(x+.014,y0),(x+.014,y1),(x-.014,y1)]
                            m.poly([(u,v,elevation(r,u,v)+.018) for u,v in rim],
                                   'metal_panel','#717573')
                cells.append(cell)
    return cells


def seam(m,site,before,after):
    u = before[1]
    cut = site.buffer(-.002).intersection(LineString([(u,-30),(u,30)]))
    segments = cut.geoms if cut.geom_type == 'MultiLineString' else (cut,)
    for line in segments:
        if line.geom_type != 'LineString' or line.length < .01:
            continue
        y0,y1 = sorted((line.coords[0][1],line.coords[-1][1]))
        ticks = sorted({y0,y1,*(v for r in (before,after)
                               for v in roof_breaks(r) if y0 < v < y1)})
        for a,b in zip(ticks,ticks[1:]):
            ha,hb = elevation(before,u,a),elevation(before,u,b)
            ja,jb = elevation(after,u,a),elevation(after,u,b)
            if (ha-ja)*(hb-jb) < 0:
                ix = a+(b-a)*(ha-ja)/(ha-ja-hb+jb)
                zh = elevation(before,u,ix)
                strips = ((a,ix,ha,zh,ja,zh),(ix,b,zh,hb,zh,jb))
            else:
                strips = ((a,b,ha,hb,ja,jb),)
            for c,d,pa,pb,qa,qb in strips:
                pts = [(u,c,pa),(u,d,pb),(u,d,qb),(u,c,qa)]
                unique = list(dict.fromkeys((x,y,round(z,5)) for x,y,z in pts))
                if len(unique) >= 3:
                    m.poly(unique[::-1],'board_batten',SIDING)


def facade(m,site,cells,lod):
    ring = list(site.exterior.coords)
    for a,b in zip(ring,ring[1:]):
        edge = LineString([a,b])
        if edge.length < .05:
            continue
        cuts = {0.,round(edge.length,5)}
        for cell in cells:
            for p in cell.exterior.coords:
                if edge.distance(Point(p)) < .001:
                    cuts.add(round(edge.project(Point(p)),5))
        ticks = sorted(cuts)
        profiles = []
        for x,y in zip(ticks,ticks[1:]):
            if y-x < .005:
                continue
            r = section(edge.interpolate((x+y)/2).x)
            profiles.append((x,y,elevation(r,*edge.interpolate(x).coords[0]),
                             elevation(r,*edge.interpolate(y).coords[0])))
        lower = min(min(c,d) for _,_,c,d in profiles)
        entry = edge.length > 5 and min(a[1],b[1]) > 7.5 and max(a[0],b[0]) > 8

        def draw(f,L):
            doors = [W(L*.36,1.10,.07,2.17,door=True,frame=TRIM,glass='#454749')] if entry else []
            count = max(1,int(L/6.5))
            windows = [W(L*(k+.5)/count,1.08,1.08,min(2.06,lower-.15),
                         frame=TRIM,glass='#4f5555',bars=(0,1))
                       for k in range(count)] if L > 3.7 and lower > 2.05 else []
            wall(f,L,-.68,.02,'#89837b',slot='concrete')
            wall(f,L,.02,lower,SIDING,doors or windows,lod,slot='board_batten')
            for x,y,c,d in profiles:
                tail = [(u,0,z) for u,z in ((y,d),(x,c)) if z-lower>.002]
                if tail:
                    f.poly([(x,0,lower),(y,0,lower),*tail],'board_batten',SIDING)
                f.poly([(x,-.014,c-.15),(y,-.014,d-.15),(y,-.014,d),(x,-.014,c)],'paint',TRIM)
            if entry and not lod:
                bx(f,L*.36-.81,L*.36+.81,0,.86,-.14,.06,'#a09a91','concrete')
                lamp(f,L*.36+.86,2.30)
                if L > 8:
                    center = L*.72
                    bx(f,center-1.42,center+1.42,.015,.062,.00,2.63,
                       '#817875','metal_panel')
                    for j in range(1,6):
                        z = j*.423
                        bx(f,center-1.38,center+1.38,.062,.075,z,z+.018,
                           '#655f5a','metal')

        face(m,a,b,draw)


def build(record,lod,mesh,pieces):
    local = Mesh()
    site = orient(Polygon([(C*x+S*y,-S*x+C*y) for x,y in record['ring']]),sign=1)
    cells = surfaces(local,site,lod)
    for before,after in zip(SECTIONS,SECTIONS[1:]):
        seam(local,site,before,after)
    facade(local,site,cells,lod)
    for x,y in ((-9.5,-1.31),(1.8,3.87)):
        h = elevation(section(x),x,y)
        local.box(x-.14,x+.14,y-.13,y+.13,h-.24,h+.22,'metal','#77746f')
    mesh.add(local,yaw=ANGLE)
