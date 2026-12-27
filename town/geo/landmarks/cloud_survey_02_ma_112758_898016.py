"""The long light-roofed agricultural complex near the Bay Road milk marker.

Measured: the long barn pitch, much taller adjoining barn, low connector,
and northwest side block. Found: the ortho shows pale and gray standing
seam runs and a small red-brown connector. The yard runs along Bay Road.
Inferred: walls, service openings and entry fittings. The map marker
does not establish a business name or the use of any single wing.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mesh import Mesh
from old_campus_common import W, bx, face, lamp, wall

NAME = 'cloud_survey_02_ma_112758_898016'
IDS = ['ma-112758_898016']
ANGLE = math.atan2(-.73811793,.67467171)
C,S = math.cos(ANGLE),math.sin(ANGLE)
SIDING, TRIM, SHINGLE = '#a9a294','#a2a6a4','#a8afaf'
# Limits along the building group, section ridge axis, crest and pitches.
SECTIONS = (
    (-60.,-28.5,0,-32.56,7.59,.65,.41),
    (-28.5,-25.90,1,1.0,7.10,.12,.12),
    (-25.90,-7.10,1,-9.25,10.72,.54,.468),
    (-7.10,60.,1,2.46,5.76,.368,.408),
)


def section(u):
    return next(r for r in SECTIONS if r[0] <= u < r[1])


def elevation(r,u,v):
    delta = (u,v)[r[2]]-r[3]
    height = r[4] - max(-delta*r[5],delta*r[6])
    if r == SECTIONS[-1]:
        height += .005*u
    return height


def surfaces(m,site):
    cells = []
    for r in SECTIONS:
        left,right,axis,ridge,*_ = r
        zone = box(left,-30,right,30)
        halves = (box(-60,-30,ridge,30),box(ridge,-30,60,30)) if axis == 0 else (
            box(-60,-30,60,ridge),box(-60,ridge,60,30))
        for half in halves:
            outline = site.intersection(zone).intersection(half)
            regions = outline.geoms if outline.geom_type == 'MultiPolygon' else (outline,)
            for cell in regions:
                if cell.geom_type != 'Polygon' or cell.area < .005:
                    continue
                ring = list(orient(cell.simplify(.002),sign=1).exterior.coords)[:-1]
                color = '#806451' if r == SECTIONS[1] else (
                    '#a3a8a6' if r == SECTIONS[-1] and half.bounds[3] == ridge else SHINGLE)
                m.poly([(x,y,elevation(r,x,y)) for x,y in ring],'roof_seam',color)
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
        ticks = sorted({y0,y1,*(r[3] for r in (before,after)
                               if r[2] == 1 and y0 < r[3] < y1)})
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
        foundation_top = .02
        # Some roof profiles dip below grade where two wings meet. Keep the
        # siding above the footing and clip only the wall to that joint.
        lower = max(foundation_top, min(min(c,d) for _,_,c,d in profiles))
        entry = edge.length > 15 and a[1] > 8.7 and b[1] > 8.7 and min(a[0],b[0]) > .4

        def draw(f,L):
            doors = [W(L*.36,1.10,.07,2.17,door=True,frame=TRIM,glass='#454749')] if entry else []
            count = max(1,int(L/6.5))
            windows = [W(L*(k+.5)/count,1.08,1.08,min(2.06,lower-.15),
                         frame=TRIM,glass='#4f5555',bars=(0,1))
                       for k in range(count)] if L > 3.7 and lower > 2.05 else []
            wall(f,L,-.68,foundation_top,'#89837b',slot='concrete')
            wall(f,L,foundation_top,lower,SIDING,doors or windows,lod,slot='board_batten')
            for x,y,c,d in profiles:
                if max(c,d) > lower + .002:
                    left,right = x,y
                    if c < lower:
                        left = x+(y-x)*(lower-c)/(d-c)
                    if d < lower:
                        right = x+(y-x)*(lower-c)/(d-c)
                    tail = [(u,0,z) for u,z in ((y,d),(x,c)) if z > lower + .002]
                    f.poly([(left,0,lower),(right,0,lower),*tail],'board_batten',SIDING)
                f.poly([(x,-.014,c-.15),(y,-.014,d-.15),(y,-.014,d),(x,-.014,c)],'paint',TRIM)
            if entry and not lod:
                bx(f,L*.36-.81,L*.36+.81,0,.86,-.14,.06,'#a09a91','concrete')
                lamp(f,L*.36+.86,2.30)
                for t in (.61,.76):
                    center = L*t
                    bx(f,center-1.42,center+1.42,.015,.062,.00,2.63,'#817875','metal_panel')
                    for j in range(1,6):
                        z = j*.423
                        bx(f,center-1.38,center+1.38,.062,.075,z,z+.018,'#655f5a','metal')

        face(m,a,b,draw)


def build(record,lod,mesh,pieces):
    local = Mesh()
    site = orient(Polygon([(C*x+S*y,-S*x+C*y) for x,y in record['ring']]),sign=1)
    cells = surfaces(local,site)
    for before,after in zip(SECTIONS,SECTIONS[1:]):
        seam(local,site,before,after)
    facade(local,site,cells,lod)
    for x,y in ((-21.8,-10.7),(-14.3,-10.7),(8.2,2.43),(28.5,2.43)):
        h = elevation(section(x),x,y)
        local.box(x-.13,x+.13,y-.13,y+.13,h-.25,h+.18,'metal','#9c9e9b')
    mesh.add(local,yaw=ANGLE)
